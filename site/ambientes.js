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

export function ambientes({vp,scene,pmrem,envTex,controls,sun,hemi,rim,fill,pisoEst,transicao,atualizar}){
  const locais={serra:'Estrada',campo:'Campo',estudio:'Estúdio'};
  const seletor=document.createElement('div');
  seletor.className='ambiente';
  const thumb=key=>`<img src="img/amb-${key}.webp" alt="" width="64" height="40">`;
  seletor.innerHTML=`
    <button class="local-atual" type="button" aria-expanded="false" aria-controls="locais">
      ${thumb('serra')}<span>Estrada</span>
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="m5 8 5 5 5-5"/></svg>
    </button>
    <div id="locais" role="group" aria-label="Escolher ambiente" inert>
      ${Object.entries(locais).map(([key,nome])=>`
        <button type="button" data-local="${key}" aria-pressed="false">
          ${thumb(key)}${nome}
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="m4 10 4 4 8-9"/></svg>
        </button>`).join('')}
    </div>
    <span role="status"></span>`;
  vp.append(seletor);
  const botao=seletor.querySelector('.local-atual');
  const lista=seletor.querySelector('#locais');
  const aviso=seletor.querySelector('[role=status]');
  const opcoes=[...lista.children];
  function indicar(key){
    seletor.dataset.atual=key;
    botao.setAttribute('aria-label','Ambiente atual, '+locais[key]+'. Escolher ambiente');
    botao.querySelector('img').src='img/amb-'+key+'.webp';
    botao.querySelector('span').textContent=locais[key];
    opcoes.forEach(b=>b.setAttribute('aria-pressed',b.dataset.local===key));
  }
  function abrir(sim){
    botao.setAttribute('aria-expanded',sim);
    lista.inert=!sim;
    if(sim) lista.querySelector('[aria-pressed=true]').focus({preventScroll:true});
  }
  botao.onclick=()=>abrir(lista.inert);
  seletor.addEventListener('keydown',e=>{
    const i=opcoes.indexOf(document.activeElement);
    if(e.key==='Escape'&&!lista.inert){
      e.preventDefault(); e.stopPropagation(); abrir(false); botao.focus();
    }else if(['ArrowDown','ArrowUp','Home','End'].includes(e.key)){
      e.preventDefault();
      if(lista.inert) abrir(true);
      const j=e.key==='Home'?0:e.key==='End'?opcoes.length-1:
        (i+(e.key==='ArrowDown'?1:-1)+opcoes.length)%opcoes.length;
      opcoes[j].focus();
    }
  });
  document.addEventListener('pointerdown',e=>{if(!seletor.contains(e.target)) abrir(false)});
  seletor.addEventListener('focusout',e=>{if(!seletor.contains(e.relatedTarget)) abrir(false)});
  window.addEventListener('blur',()=>abrir(false));
  opcoes.forEach(b=>b.onclick=()=>{
    abrir(false);
    botao.focus({preventScroll:true});
    carregar(b.dataset.local);
  });
  indicar('serra');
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
  let current=null, pedido=0, timer;
  async function carregar(key='serra'){
    const vez=++pedido;
    seletor.setAttribute('aria-busy','true');
    aviso.textContent='';
    clearTimeout(timer);
    try{
      if(key!=='estudio'&&!cache.has(key)){
        const tex=await loader.loadAsync('tex/'+key+'.webp');
        if(vez!==pedido){ tex.dispose(); return; }
        tex.colorSpace=THREE.SRGBColorSpace;
        tex.wrapS=THREE.RepeatWrapping;
        tex.minFilter=THREE.LinearFilter;
        tex.generateMipmaps=false;
        cache.set(key,{key,tex,env:pmrem.fromEquirectangular(tex).texture});
      }
      if(vez!==pedido) return;
      const proximo=cache.get(key);
      const aplicarLocal=()=>{
        if(vez!==pedido) return;
        current=proximo;
        indicar(key);
        atualizar();
        seletor.setAttribute('aria-busy','false');
      };
      if(vez===1||current===proximo) aplicarLocal();
      else transicao(aplicarLocal);
    }catch(err){
      if(vez!==pedido) return;
      console.warn('Panorama indisponível',err);
      indicar(current?.key||'estudio');
      seletor.setAttribute('aria-busy','false');
      aviso.textContent='Não foi possível carregar o ambiente. Tente novamente.';
      timer=setTimeout(()=>aviso.textContent='',4800);
    }
  }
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
