// Exporta o modelo 3D do configurador para STL, uma peça por arquivo, em modelos_3d/stl/<grupo>/<peça>.stl.
// Uso: (cd site && python3 -m http.server 8765) e, na raiz do repositório:
//   node ferramentas/exporta_stl.js
//   THREE_DIR=<pasta do pacote three@0.160.0> serve o three.js local quando o CDN não está acessível.
// Coordenadas (as mesmas do STL da equipe no Fusion), em metros:
//   X = lateral (+ esquerda, lado do motorista)  Y = s - 3,5 (+ para trás)  Z = h - 1,1 (+ para cima)
//   O chão fica em Z = -1,29 (vão livre de 0,19 m abaixo do fundo, h = 0).
// Peças com planos de corte no 3D (ex.: banquetas recortadas rente à parede) saem já cortadas.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
// ABERTO=1 exporta com as gavetas solares abertas e o degrau elétrico estendido (carro estacionado);
// SAIDA=<pasta> troca a pasta de saída (padrão: modelos_3d/stl).
const RAIZ = path.resolve(__dirname, '..'), SAIDA = process.env.SAIDA ? path.resolve(process.env.SAIDA) : path.join(RAIZ, 'modelos_3d', 'stl');
const ABERTO = process.env.ABERTO === '1' ? 1 : 0;

const NA_PAGINA = `(async()=>{
  await window.__MODELOS_PRONTOS; await window.__PROPS_PRONTOS;
  for(const a of Object.values(ABRE)){ a.alvo=a.t=0; a.apl(0); }          // portas, janela e toldo fechados
  aberturaAlvo=abertura=__ABERTO__; setAbertura(__ABERTO__);                // gavetas solares (0 = recolhidas)
  Object.keys(GRUPOS).forEach(k=>setLayer(k,true)); setOpacity(100); setCut(250);
  scene.updateMatrixWorld(true);
  const dono=new Map(); for(const [id,o] of Object.entries(compObj)) dono.set(o.g,id);
  const visivel=o=>{ for(let p=o;p;p=p.parent) if(!p.visible) return false; return true; };
  const saida={}, v=new THREE.Vector3(), m4=new THREE.Matrix4();
  const corta=(tri,pl)=>{ // Sutherland-Hodgman de um polígono contra um plano (mantém distância >= 0)
    const out=[]; for(let i=0;i<tri.length;i++){ const a=tri[i], b=tri[(i+1)%tri.length], da=pl.distanceToPoint(a), db=pl.distanceToPoint(b);
      if(da>=0) out.push(a); if((da>=0)!==(db>=0)) out.push(a.clone().lerp(b,da/(da-db))); } return out; };
  for(const [grupo,layer] of Object.entries(layers)){
    layer.traverse(o=>{
      if(!o.isMesh || !o.geometry || !visivel(o)) return;
      const ms=Array.isArray(o.material)?o.material:[o.material];
      if(!ms.some(m=>m && m.visible && m.colorWrite!==false)) return;      // caixas de clique invisíveis
      let id=null; for(let p=o;p&&!id;p=p.parent) id=dono.get(p)||null;
      const chave=grupo+'/'+(id||grupo);
      const planos=[...new Set(ms.flatMap(m=>m.clippingPlanes||[]))].filter(p=>p!==clip);
      const g=o.geometry, pos=g.attributes.position, idx=g.index;
      const n=idx?idx.count:pos.count, inst=o.isInstancedMesh?o.count:1;
      const arr=saida[chave]||(saida[chave]=[]);
      for(let k=0;k<inst;k++){
        m4.copy(o.matrixWorld); if(o.isInstancedMesh){ const mi=new THREE.Matrix4(); o.getMatrixAt(k,mi); m4.multiply(mi); }
        for(let t=0;t+2<n;t+=3){
          let tri=[0,1,2].map(j=>new THREE.Vector3().fromBufferAttribute(pos,idx?idx.getX(t+j):t+j).applyMatrix4(m4));
          for(const pl of planos){ tri=corta(tri,pl); if(tri.length<3) break; }
          for(let j=1;j+1<tri.length;j++) for(const p of [tri[0],tri[j],tri[j+1]]) arr.push(p.z, p.x, p.y-1.29);  // X=x, Y=s-3,5, Z=h-1,1
        }
      }
    });
  }
  const res={}; for(const [k,a] of Object.entries(saida)) if(a.length){
    const f=new Float32Array(a); let s=''; const u=new Uint8Array(f.buffer); for(let i=0;i<u.length;i+=0x8000) s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));
    res[k]=btoa(s); }
  return res;
})()`;

function stlBinario(nome, tri) {          // tri: Float32Array com 9 valores por triângulo
  const nt = tri.length / 9, b = Buffer.alloc(84 + nt * 50);
  b.write(('motorhome-solar ' + nome).slice(0, 80)); b.writeUInt32LE(nt, 80);
  for (let t = 0, o = 84; t < nt; t++, o += 50) {
    const p = i => tri[t * 9 + i];
    const ux = p(3) - p(0), uy = p(4) - p(1), uz = p(5) - p(2), vx = p(6) - p(0), vy = p(7) - p(1), vz = p(8) - p(2);
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1;
    b.writeFloatLE(nx / l, o); b.writeFloatLE(ny / l, o + 4); b.writeFloatLE(nz / l, o + 8);
    for (let i = 0; i < 9; i++) b.writeFloatLE(p(i), o + 12 + i * 4);
    b.writeUInt16LE(0, o + 48);
  }
  return b;
}

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 800, height: 500 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  if (process.env.THREE_DIR) await p.route(/cdn\.jsdelivr\.net\/npm\/three@0\.160\.0\/(.*)/, r => {
    const f = path.join(process.env.THREE_DIR, r.request().url().match(/three@0\.160\.0\/(.*)/)[1]);
    fs.existsSync(f) ? r.fulfill({ path: f, contentType: 'application/javascript' }) : r.fulfill({ status: 404 }); });
  await p.route(/fonts\.(googleapis|gstatic)/, r => r.fulfill({ status: 200, body: '' }));
  await p.route(/configurador\.html/, async r => {   // expõe o escopo do módulo para a exportação
    const res = await r.fetch(); let t = await res.text(); const i = t.lastIndexOf('</script>');
    t = t.slice(0, i) + '\nwindow.__ev=c=>eval(c);\n' + t.slice(i);
    r.fulfill({ response: res, body: t, headers: { 'content-type': 'text/html' } }); });
  await p.goto('http://localhost:8765/configurador.html', { waitUntil: 'load' });
  await p.waitForFunction(() => window.__ev && document.querySelector('#vp.pronto'), null, { timeout: 300000 });
  const res = await p.evaluate(c => window.__ev(c), NA_PAGINA.replace(/__ABERTO__/g, String(ABERTO)));
  await b.close();
  fs.rmSync(SAIDA, { recursive: true, force: true });
  let total = 0;
  for (const [k, b64] of Object.entries(res).sort()) {
    const buf = Buffer.from(b64, 'base64'), tri = new Float32Array(buf.buffer, buf.byteOffset, buf.length / 4);
    const arq = path.join(SAIDA, k + '.stl'); fs.mkdirSync(path.dirname(arq), { recursive: true });
    fs.writeFileSync(arq, stlBinario(k, tri)); total += tri.length / 9;
    console.log(k.padEnd(28), String(tri.length / 9).padStart(8), 'triângulos');
  }
  console.log('total', total, 'triângulos em', Object.keys(res).length, 'arquivos');
})();
