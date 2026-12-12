"""Exporta posições, normais e materiais do configurador para o filme de estúdio."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,sys
site=Path(__file__).resolve().parents[1]/'site'
html=(site/'configurador.html').read_text()
html=html[:html.index('carregaMalha().then(()=>{ vp.classList')]+'''
window.pronto=Promise.all([carregaMalha(),window.__MODELOS_PRONTOS]).then(()=>{
 aplicaCfg(false); preset('p-ext'); scene.updateMatrixWorld(true);
 window.exportar=(grupo)=>{
 const data=[],p=new THREE.Vector3(),n=new THREE.Vector3();
 layers[grupo].traverseVisible(o=>{
  if(!o.isMesh)return;
  const g=o.geometry,a=g.attributes.position,b=g.attributes.normal,idx=g.index;
  if(!b)return;
  for(let j=0;j<(o.isInstancedMesh?o.count:1);j++){
   const m=o.matrixWorld.clone();
   if(o.isInstancedMesh){const inst=new THREE.Matrix4();o.getMatrixAt(j,inst);m.multiply(inst)}
   const normal=new THREE.Matrix3().getNormalMatrix(m);
   for(const part of (Array.isArray(o.material)?g.groups:[{start:0,count:idx?idx.count:a.count}])){
    const mat=Array.isArray(o.material)?o.material[part.materialIndex]:o.material;
    if(!mat?.visible||!mat.colorWrite||!mat.color||mat.opacity<.02)continue;
    const c=mat.color, e=mat.emissive||new THREE.Color(0);
    for(let t=part.start;t+2<part.start+part.count;t+=3){
     for(let k=t;k<t+3;k++){
      const i=idx?idx.getX(k):k;
      p.fromBufferAttribute(a,i).applyMatrix4(m);
      n.fromBufferAttribute(b,i).applyMatrix3(normal);
      data.push(p.x,p.y,p.z,n.x,n.y,n.z);
     }
     data.push(c.r,c.g,c.b,mat.metalness||0,mat.roughness??1,mat.opacity,e.r,e.g,e.b);
    }
   }
  }
 });
 const bytes=new Uint8Array(new Float32Array(data).buffer);
 let s='';for(let k=0;k<bytes.length;k+=32768)s+=String.fromCharCode(...bytes.subarray(k,k+32768));
 return btoa(s);
 };
});
</script></body></html>'''
with sync_playwright() as pw,open(sys.argv[1],'wb') as out:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':320,'height':240})
    page.on('pageerror',lambda e: print(e,flush=True))
    page.route('**/configurador.html',lambda r:r.fulfill(body=html,content_type='text/html'))
    page.goto('http://localhost:3000/configurador.html')
    page.evaluate('window.pronto')
    for key in 'carcaca vidro aberturas detalhes rodas solar cabine'.split():
        block=base64.b64decode(page.evaluate('k=>window.exportar(k)',key))
        print(key,len(block)//108,flush=True)
        out.write(block)
    b.close()
