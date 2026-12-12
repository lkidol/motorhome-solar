import * as THREE from 'three';

// A esfera representa o horizonte. A parte inferior é projetada no plano
// dos pneus para que o piso permaneça fixo quando a câmera se aproxima.
function panorama() {
  const material = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite:false, toneMapped:false,
    uniforms:{ mapa:{value:null}, luz:{value:new THREE.Vector3()}, altura:{value:3} },
    vertexShader:`
      varying vec3 pos;
      void main(){
        pos=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);
      }`,
    fragmentShader:`
      #include <common>
      varying vec3 pos;
      uniform sampler2D mapa;
      uniform float altura;
      uniform vec3 luz;
      void main(){
        vec3 d=normalize(pos-cameraPosition);
        vec3 origem=cameraPosition-vec3(0.,altura,0.);
        float b=dot(origem,d);
        float t=sqrt(max(0.,b*b+6400.-dot(origem,origem)))-b;
        if(d.y<0.) t=min(t,-cameraPosition.y/d.y);
        vec3 p=origem+t*d;
        // O relevo distante acompanha só a rotação da câmera.
        vec3 direcao=mix(normalize(p),d,smoothstep(5.,17.,length(p.xz)));
        vec2 uv=equirectUv(normalize(direcao));
        vec3 cor=texture2D(mapa,uv).rgb;
        // Mistura as bordas na emenda do panorama.
        float borda=min(uv.x,1.-uv.x);
        cor=mix(cor,texture2D(mapa,vec2(1.-uv.x,uv.y)).rgb,0.5*(1.-smoothstep(0.,0.035,borda)));
        gl_FragColor=vec4(cor*luz,1.);
        #include <colorspace_fragment>
      }`
  });
  const sky=new THREE.Mesh(new THREE.SphereGeometry(175,48,28),material);
  sky.renderOrder=-10;
  return sky;
}

export function ambientes({vp,scene,pmrem,envTex,controls,sun,hemi,rim,fill,pisoEst,atualizar}){
  const seletor=document.createElement('label');
  seletor.className='ambiente';
  seletor.innerHTML='<svg viewBox="0 0 24 24" width="21" height="21" stroke="currentColor" stroke-width="1.7" fill="none" aria-hidden="true"><circle cx="17" cy="6" r="3"/><path d="M2 20 9 7l5 9 3-5 5 9Z"/></svg><select aria-label="Ambiente"><option value="serra">Estrada</option><option value="campo">Campo</option><option value="estudio">Estúdio</option></select>';
  vp.append(seletor);
  const select=seletor.querySelector('select');
  const sky=panorama();
  const ground=new THREE.Mesh(new THREE.CircleGeometry(36,64),new THREE.ShadowMaterial({opacity:0.56,depthWrite:false}));
  ground.rotation.x=-Math.PI/2;
  ground.receiveShadow=true;
  ground.renderOrder=-2;
  sky.visible=ground.visible=false;
  scene.add(sky,ground);
  const studioFog=scene.fog;
  const loader=new THREE.TextureLoader();
  const cache=new Map();
  let current=null;
  async function carregar(){
    const key=select.value;
    seletor.setAttribute('aria-busy','true');
    try {
      if(key!=='estudio'&&!cache.has(key)){
        const tex=await loader.loadAsync('tex/'+key+'.webp');
        tex.colorSpace=THREE.SRGBColorSpace;
        tex.wrapS=THREE.RepeatWrapping;
        // Evita que o salto de U na emenda selecione o nível de mip mais distante.
        tex.minFilter=THREE.LinearFilter;
        tex.generateMipmaps=false;
        if(select.value!==key||cache.has(key)){ tex.dispose(); return; }
        cache.set(key,{key,tex,env:pmrem.fromEquirectangular(tex).texture});
      }
      if(select.value!==key) return;
      current=cache.get(key);
    } catch(err){
      if(select.value!==key) return;
      console.warn('Panorama indisponível',err);
      select.value='estudio';
      current=null;
    } finally {
      if(select.value===key||select.value==='estudio'){
        seletor.setAttribute('aria-busy','false');
        atualizar();
      }
    }
  }
  select.onchange=carregar;
  function aplicar(noite,tecnico){
    const active=tecnico?null:current;
    scene.fog=studioFog;
    sky.visible=ground.visible=!!active;
    controls.maxPolarAngle=tecnico?Math.PI:Math.PI/2;
    controls.maxDistance=tecnico?Infinity:36;
    if(active){
      const estrada=active.key==='serra';
      const u=sky.material.uniforms;
      u.mapa.value=active.tex;
      u.altura.value=estrada?3.6:3;
      u.luz.value.set(...(noite?[0.022,0.048,0.105]:[0.88,0.88,0.88]));
      scene.fog=new THREE.Fog(0xb5c4cf,50,90);
      scene.background=null;
      pisoEst.visible=false;
      if(!noite){
        scene.environment=active.env;
        sun.position.set(...(estrada?[-8,5,10]:[-7,12,-6]));
        sun.color.set(estrada?0xffcb92:0xfff4df);
        sun.intensity=estrada?2.7:2.3;
        hemi.intensity=estrada?1.26:1.1;
        fill.intensity=0.82;
        rim.intensity=0.65;
      }
    }
    // Os materiais de carroceria e vidros têm reflexo próprio.
    const maps=new Set([envTex,...Array.from(cache.values(),e=>e.env)]);
    scene.traverse(o=>{
      if(!o.material||o===pisoEst) return;
      for(const m of [].concat(o.material)){
        if(maps.has(m.envMap)) m.envMap=active?.env||envTex;
      }
    });
  }
  return {carregar,aplicar};
}
