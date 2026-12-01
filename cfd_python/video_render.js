// Renderiza o vídeo 3D: STL do motorhome + plano de velocidade + partículas de fumaça com rastro.
// Uso: node cfd_python/video_render.js [pasta-de-saída]   (depois de video_sim.py e video_prep.py)
//   THREE_DIR=<pasta do pacote three@0.160.0> serve o three.js local quando o CDN não está acessível.
// Saída: quadros PNG em resultados/video/render/ ; o mp4 sai com ffmpeg (cfd_python/video.sh faz tudo).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const AQUI = __dirname, D = path.join(AQUI, 'resultados', 'video');
const STL = path.join(AQUI, '..', 'cad', 'cfd', '01_aerodinamica');
const OUT = process.argv[2] || path.join(D, 'render');
const meta = JSON.parse(fs.readFileSync(path.join(D, 'meta.json')));
const W = 1920, H = 1080;

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#0a0d11;overflow:hidden;font-family:Inter,Segoe UI,Arial,sans-serif}
#tit{position:absolute;left:56px;top:44px;color:#f3f5f7}
#tit b{display:block;font-size:40px;font-weight:700;letter-spacing:.01em}
#tit span{display:block;margin-top:8px;font-size:21px;color:#aab3bc}
#leg{position:absolute;right:56px;bottom:52px;width:360px;color:#cfd5da;font-size:17px}
#bar{height:14px;border-radius:7px;background:linear-gradient(90deg,#30123b,#4662d7,#36aaf9,#1ae4b6,#72fe5e,#c8ef34,#faba39,#f66b19,#ca2a04,#7a0403)}
#leg .esc{display:flex;justify-content:space-between;margin-top:6px;color:#9aa3ab;font-size:15px}
#t{position:absolute;left:56px;bottom:52px;color:#9aa3ab;font-size:17px}
</style></head><body>
<div id="tit"><b>Motorhome Solar · escoamento a 100 km/h</b><span>Simulação 3D Lattice Boltzmann (Python) · STL do projeto · chão andando e rodas girando</span></div>
<div id="leg">velocidade do ar / velocidade do carro<div id="bar"></div><div class="esc"><span>0</span><span>0,5</span><span>1,0</span><span>1,5</span></div></div>
<div id="t"></div>
<script type="importmap">{"imports":{"three":"https://x/three/build/three.module.js","three/addons/":"https://x/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three'; import {STLLoader} from 'three/addons/loaders/STLLoader.js';
const r=new THREE.WebGLRenderer({antialias:true}); r.setSize(${W},${H}); r.setPixelRatio(1); document.body.prepend(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.15; r.outputColorSpace=THREE.SRGBColorSpace;
const s=new THREE.Scene(); s.background=new THREE.Color('#0a0d11'); s.fog=new THREE.Fog('#0a0d11',22,48);
const cam=new THREE.PerspectiveCamera(32,${W}/${H},0.1,200); cam.up.set(0,0,1);
s.add(new THREE.HemisphereLight(0xdfe8f5,0x2a3038,1.6));
const sol=new THREE.DirectionalLight(0xffffff,2.2); sol.position.set(6,-8,10); s.add(sol);
const rim=new THREE.DirectionalLight(0x9fc3ff,1.0); rim.position.set(-8,10,4); s.add(rim);
const chao=new THREE.Mesh(new THREE.PlaneGeometry(80,60),new THREE.MeshStandardMaterial({color:'#15191e',roughness:0.8,metalness:0.1}));
chao.position.set(0,0,-1.292); s.add(chao);
const grade=new THREE.GridHelper(60,60,0x26303a,0x1c232b); grade.rotation.x=Math.PI/2; grade.position.z=-1.29; s.add(grade);
const L=new STLLoader();
const carro=new THREE.Mesh(await L.loadAsync('https://x/stl/veiculo.stl'),new THREE.MeshPhysicalMaterial({color:'#3d8fa8',roughness:0.35,metalness:0.15,clearcoat:0.9,clearcoatRoughness:0.15,side:THREE.DoubleSide}));
carro.geometry.computeVertexNormals(); s.add(carro);
for(const f of ['rodas_dianteiras','rodas_traseiras']){ const g=await L.loadAsync('https://x/stl/'+f+'.stl'); s.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:'#16191c',roughness:0.7,side:THREE.DoubleSide}))); }
// plano de velocidade na linha de centro (X = 0)
const P=${JSON.stringify(meta.plano)};
const pg=new THREE.PlaneGeometry(P.y1-P.y0,P.z1-P.z0); pg.rotateX(Math.PI/2); pg.rotateZ(Math.PI/2);  // fica no plano YZ
const pm=new THREE.MeshBasicMaterial({transparent:true,side:THREE.DoubleSide,depthWrite:false,opacity:0.85});
const plano=new THREE.Mesh(pg,pm); plano.position.set(0,(P.y0+P.y1)/2,(P.z0+P.z1)/2); s.add(plano);
const TL=new THREE.TextureLoader();
// partículas (lado real X>0 e espelho X<0) com rastro de 4 quadros
const N=${meta.particulas}, NT=4;
const geoP=new THREE.BufferGeometry(); const pp=new Float32Array(N*2*3), pc=new Float32Array(N*2*3);
geoP.setAttribute('position',new THREE.BufferAttribute(pp,3)); geoP.setAttribute('color',new THREE.BufferAttribute(pc,3));
const pts=new THREE.Points(geoP,new THREE.PointsMaterial({size:0.045,vertexColors:true,transparent:true,opacity:0.95,depthWrite:false})); s.add(pts);
const geoL=new THREE.BufferGeometry(); const lp=new Float32Array(N*2*NT*2*3), lc=new Float32Array(N*2*NT*2*3);
geoL.setAttribute('position',new THREE.BufferAttribute(lp,3)); geoL.setAttribute('color',new THREE.BufferAttribute(lc,3));
const trilhas=new THREE.LineSegments(geoL,new THREE.LineBasicMaterial({vertexColors:true,transparent:true,opacity:0.45,depthWrite:false})); s.add(trilhas);
const turbo=v=>{ const c=new THREE.Color(); const stops=[[0,'#30123b'],[.11,'#4662d7'],[.22,'#36aaf9'],[.33,'#1ae4b6'],[.44,'#72fe5e'],[.55,'#c8ef34'],[.66,'#faba39'],[.77,'#f66b19'],[.88,'#ca2a04'],[1,'#7a0403']];
  for(let i=1;i<stops.length;i++) if(v<=stops[i][0]){ const a=new THREE.Color(stops[i-1][1]),b=new THREE.Color(stops[i][1]); return c.lerpColors(a,b,(v-stops[i-1][0])/(stops[i][0]-stops[i-1][0])); }
  return new THREE.Color(stops[stops.length-1][1]); };
const LUT=[...Array(256)].map((_,i)=>turbo(i/255));
window.quadro=async(n,hist,vels,ang)=>{
  pm.map=await TL.loadAsync('https://x/q/p'+String(n).padStart(4,'0')+'.png'); pm.map.colorSpace=THREE.SRGBColorSpace; pm.needsUpdate=true;
  const cur=hist[0];
  // só a fumaça da faixa do carro (por cima, por baixo e na esteira); a que passa pela lateral cobriria o carro
  const ve=i=>{ const x=cur[3*i], y=cur[3*i+1]; return x<=1.2 || y>3.8; };
  for(let i=0;i<N;i++){ const x=cur[3*i],y=cur[3*i+1],z=ve(i)?cur[3*i+2]:-50, c=LUT[vels[i]];
    for(let m=0;m<2;m++){ const o=(i*2+m)*3; pp[o]=m?-x:x; pp[o+1]=y; pp[o+2]=z; pc[o]=c.r; pc[o+1]=c.g; pc[o+2]=c.b; } }
  let e=0;
  for(let i=0;i<N;i++){ const c=LUT[vels[i]];
    for(let k=0;k+1<hist.length;k++){ const a=hist[k],b=hist[k+1];
      const dx=a[3*i]-b[3*i],dy=a[3*i+1]-b[3*i+1],dz=a[3*i+2]-b[3*i+2]; const ok=ve(i)&&dx*dx+dy*dy+dz*dz<0.6;
      for(let m=0;m<2;m++){ const sg=m?-1:1, f=1-k/NT;
        lp.set(ok?[sg*a[3*i],a[3*i+1],a[3*i+2],sg*b[3*i],b[3*i+1],b[3*i+2]]:[0,0,-9,0,0,-9],e*6);
        lc.set([c.r*f,c.g*f,c.b*f,c.r*f*.4,c.g*f*.4,c.b*f*.4],e*6); e++; } } }
  geoL.setDrawRange(0,e*2);
  geoP.attributes.position.needsUpdate=geoP.attributes.color.needsUpdate=true; geoL.attributes.position.needsUpdate=geoL.attributes.color.needsUpdate=true;
  // câmera: do lado do motorista, da frente 3/4 até a traseira 3/4, descendo um pouco
  const e2=ang<.5?2*ang*ang:1-Math.pow(-2*ang+2,2)/2;            // aceleração suave
  const R=17.5-2.5*Math.sin(ang*Math.PI), fi=(34+108*e2)*Math.PI/180, h=3.6-1.1*e2;
  cam.position.set(R*Math.sin(fi), -R*Math.cos(fi)+1.5, h); cam.lookAt(0,1.5,-0.25);
  document.getElementById('t').textContent='visualização do padrão do escoamento · Cd do projeto (Fluent, k-ω SST) ≈ 0,365';
  r.render(s,cam); return 1; };
document.title='PRONTO';
</script></body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log(m.text()); });
  const T = process.env.THREE_DIR || path.join(AQUI, '..', 'site', 'node_modules', 'three');
  await p.route('https://x/**', r => { const u = decodeURIComponent(r.request().url().slice(10));
    if (u.startsWith('three/')) return r.fulfill({ path: path.join(T, u.slice(6)), contentType: 'application/javascript' });
    if (u.startsWith('stl/')) return r.fulfill({ path: path.join(STL, u.slice(4)) });
    if (u.startsWith('q/')) return r.fulfill({ path: path.join(D, 'quadros', u.slice(2)), contentType: 'image/png' });
    r.fulfill({ status: 200, contentType: 'text/html', body: html }); });
  await p.goto('https://x/v.html'); await p.waitForFunction(() => document.title === 'PRONTO', null, { timeout: 300000 });
  const NQ = meta.quadros, N = meta.particulas;
  const pos = new Float32Array(fs.readFileSync(path.join(D, 'pos.bin')).buffer.slice(0));
  const vel = new Uint8Array(fs.readFileSync(path.join(D, 'vel.bin')));
  for (let n = 0; n < NQ; n++) {
    const hist = []; for (let k = 0; k < 5 && n - k >= 0; k++) hist.push(Array.from(pos.subarray((n - k) * N * 3, (n - k + 1) * N * 3)));
    await p.evaluate(([n, h, v, a]) => window.quadro(n, h, v, a), [n, hist, Array.from(vel.subarray(n * N, (n + 1) * N)), n / (NQ - 1)]);
    await p.screenshot({ path: path.join(OUT, `f${String(n).padStart(4, '0')}.png`) });
    if (n % 20 === 0) console.log(`quadro ${n + 1}/${NQ}`);
  }
  await b.close();
})();
