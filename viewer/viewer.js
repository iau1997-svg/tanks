import * as T from 'three';
import {GLTFLoader} from './lib/loaders/GLTFLoader.js';
import {HDRLoader} from './lib/loaders/HDRLoader.js';
import {EffectComposer} from './lib/post/EffectComposer.js';
import {RenderPass} from './lib/post/RenderPass.js';
import {GTAOPass} from './lib/post/GTAOPass.js';
import {ShaderPass} from './lib/post/ShaderPass.js';
import {loadVehicle} from '../vehicle.js';
const Q=new URLSearchParams(location.search),$=i=>document.getElementById(i);
const R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:Q.has('shot')});
R.setPixelRatio(Math.min(devicePixelRatio,1.5)); R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.AgXToneMapping; R.toneMappingExposure=1.25; document.body.prepend(R.domElement);
const S=new T.Scene(),C=new T.PerspectiveCamera(32,1,.05,400);
const sun=new T.DirectionalLight(0xfff0da,3.6); sun.castShadow=true; sun.shadow.mapSize.set(2048,2048); sun.shadow.bias=-.0002; sun.shadow.normalBias=.012; sun.shadow.radius=2.2;
Object.assign(sun.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:1,far:40}); S.add(sun,sun.target);
const tl=new T.TextureLoader(),tx=(f,c)=>{const t=tl.load('./env/'+f);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(62,62);t.anisotropy=8;if(c)t.colorSpace=T.SRGBColorSpace;return t};
const G=new T.Mesh(new T.PlaneGeometry(160,160),new T.MeshStandardMaterial({map:tx('asphalt_02.jpg',1),normalMap:tx('asphalt_02_nor.jpg'),roughnessMap:tx('asphalt_02_rough.jpg'),color:0xd8c6a8})); G.rotation.x=-Math.PI/2; G.receiveShadow=true; S.add(G);
S.fog=new T.Fog(0xb3aeb4,35,78);
const env=await new HDRLoader().loadAsync('./env/sky.hdr'); env.mapping=T.EquirectangularReflectionMapping; S.background=env; S.environment=env; S.backgroundBlurriness=.03; S.environmentIntensity=1; S.backgroundIntensity=1.15;
// orbit camera
const o={t:new T.Vector3(.2,1.15,.4),r:15,th:.66,ph:1.36}; let drag=null;
const cam=()=>{const s=Math.sin(o.ph);C.position.set(o.t.x+o.r*s*Math.sin(o.th),Math.max(.12,o.t.y+o.r*Math.cos(o.ph)),o.t.z+o.r*s*Math.cos(o.th));C.lookAt(o.t)};
const el=R.domElement; el.style.touchAction='none';
el.onpointerdown=e=>{drag=[e.clientX,e.clientY,e.button||e.shiftKey];el.setPointerCapture(e.pointerId)}; el.onpointerup=()=>drag=null; el.oncontextmenu=e=>e.preventDefault();
el.onpointermove=e=>{if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];drag[0]=e.clientX;drag[1]=e.clientY;if(drag[2]){const k=o.r*.0011,r=new T.Vector3().setFromMatrixColumn(C.matrix,0),u=new T.Vector3().setFromMatrixColumn(C.matrix,1);o.t.addScaledVector(r,-dx*k).addScaledVector(u,dy*k)}else{o.th-=dx*.006;o.ph=Math.min(1.56,Math.max(.05,o.ph-dy*.005))}};
el.addEventListener('wheel',e=>{e.preventDefault();o.r=Math.min(40,Math.max(.8,o.r*Math.exp(e.deltaY*.001)))},{passive:false});
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})); comp.addPass(new RenderPass(S,C));
const ao=new GTAOPass(S,C,4,4); ao.updateGtaoMaterial({radius:.45,distanceExponent:1.5,thickness:1,scale:1,samples:8}); ao.blendIntensity=.85; comp.addPass(ao);
comp.addPass(new ShaderPass({uniforms:{tDiffuse:{value:null}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position,1.);}',fragmentShader:'uniform sampler2D tDiffuse;varying vec2 v;void main(){gl_FragColor=texture2D(tDiffuse,v);gl_FragColor.rgb*=vec3(1.07,1.,.86);\n#include <tonemapping_fragment>\n vec3 c=max(gl_FragColor.rgb,0.);c=pow(c,vec3(1.30))*1.13;c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.22);gl_FragColor.rgb=clamp(c,0.,1.);\n#include <colorspace_fragment>\n}'}));
const size=()=>{const w=innerWidth,h=innerHeight;R.setSize(w,h);comp.setPixelRatio(R.getPixelRatio());comp.setSize(w,h);C.aspect=w/h;C.updateProjectionMatrix()}; addEventListener('resize',size); size();
let V=null,lod='auto',st={tur:0,gun:0,spd:0,hat:0};
const list=await (await fetch('../vehicles/index.json')).json();
async function open(v){ if(V)S.remove(V.root); $('name').textContent='Loading…'; V=await loadVehicle(new GLTFLoader(),Q.get('glb')||'../vehicles/'+v.dir+'/'+v.web,{collision:Q.get('glb')?null:'../vehicles/'+v.dir+'/'+v.collision}); S.add(V.root); V.root.traverse(m=>{if(m.isMesh&&!m.userData.collision){m.castShadow=m.receiveShadow=true}}); $('name').textContent=v.name; $('sub').textContent=v.sub;
 $('lod').innerHTML=''; for(const k of ['auto',...V.levels.keys()]){const b=document.createElement('button');b.textContent=k==='auto'?'Auto detail':'LOD'+k;b.onclick=()=>{lod=k;mark()};b.dataset.k=k;$('lod').append(b)} mark()}
const mark=()=>{for(const b of $('lod').children)b.setAttribute('aria-pressed',b.dataset.k==String(lod)); V.setLevel(lod==='auto'?null:+lod)};
for(const v of list){const q=document.createElement('option');q.textContent=v.name;$('veh').append(q)} $('veh').onchange=e=>open(list[e.target.selectedIndex]); $('veh').hidden=list.length<2;
const U={tur:'°',gun:'°',spd:' km/h',hat:'%',sun:'°'}; const put=()=>{for(const k in U){st[k]=+$(k).value;$(k).nextElementSibling.textContent=st[k]+U[k]} const a=st.sun*Math.PI/180;sun.position.set(Math.sin(a)*12,13,Math.cos(a)*12)}; for(const k in U)$(k).oninput=put; put();
const VW={'Front':[.72,1.36,13.5],'Side':[1.5708,1.5,14],'Rear':[2.55,1.36,13.5],'Above':[.9,.75,14],'Close':[.95,1.25,4.6]}; for(const k in VW){const b=document.createElement('button');b.textContent=k;b.onclick=()=>{[o.th,o.ph,o.r]=VW[k];o.t.set(k=='Close'?.9:0,k=='Close'?1.7:1.15,k=='Close'?1:.4)};$('views').append(b)}
$('bcol').onclick=e=>{V.collision.visible=!V.collision.visible;e.target.setAttribute('aria-pressed',V.collision.visible)}; $('bwire').onclick=e=>{const w=e.target.getAttribute('aria-pressed')!='true';e.target.setAttribute('aria-pressed',w);V.root.traverse(m=>{if(m.isMesh&&!m.userData.collision)m.material.wireframe=w})};
await open(list[0]);
const ck=new T.Clock(); let fr=0,ft=0,man=false;
function frame(dt){V.turret=st.tur;V.gun=st.gun;V.hatches=st.hat/100;V.speed=st.spd/3.6;V.update(dt,C);comp.render(dt)}
R.setAnimationLoop(()=>{if(man)return;const dt=Math.min(.05,ck.getDelta());cam();R.info.autoReset=false;R.info.reset();frame(dt);fr++;ft+=dt;if(ft>.5){$('info').textContent=`LOD${V.level}: ${V.stats[V.level].tris.toLocaleString()} triangles, ${V.stats[V.level].calls} draw calls\n${Math.round(fr/ft)} frames per second`;fr=ft=0}});
window.VW={o,C,S,R,sun,ao,G,T,get V(){return V},set(k,v){$(k).value=v;put()},lod(k){lod=k;mark()},
 // fixed-size still: shot([cam],[target],fov,w,h) -> posts a PNG back to the dev server
 async shot(p,t,f=32,w=1600,h=1000,name){man=true;R.setPixelRatio(1);R.setSize(w,h,false);comp.setPixelRatio(1);comp.setSize(w,h);C.aspect=w/h;C.fov=f;C.updateProjectionMatrix();C.position.set(...p);C.lookAt(...t);C.updateMatrixWorld();frame(0);frame(0);const b=await new Promise(r=>R.domElement.toBlob(r,'image/png'));await fetch('/shot/'+name,{method:'POST',body:b});man=false;R.setPixelRatio(Math.min(devicePixelRatio,1.5));C.fov=32;size();return b.size}};
document.title+=' ready';
