// Loads and animates a vehicle from this library in three.js. No other dependencies.
//   const tank = await loadVehicle(new GLTFLoader(), 'vehicles/m1a2-abrams/m1a2_abrams_web.glb');
//   scene.add(tank.root);  each frame:  tank.turret=30; tank.gun=5; tank.speed=8; tank.update(dt, camera);
import * as T from 'three';
const R=Math.PI/180;
export async function loadVehicle(loader,url,{collision=null,distances=[14,35,90]}={}){
  const g=await loader.loadAsync(url),root=new T.Group(); root.name='vehicle';
  const tops=g.scene.children.filter(c=>c.userData.lod!==undefined); const levels=(tops.length?tops:[...g.scene.children]).slice();
  for(const l of levels)root.add(l);
  const parts=levels.map(l=>{const m={};l.traverse(o=>{m[o.name.replace(/_LOD\d$/,'')]=o});return m});
  const stats=levels.map(l=>{let tris=0,calls=0;l.traverse(o=>{if(o.isMesh){tris+=o.geometry.index.count/3;calls++;o.castShadow=o.receiveShadow=true}});return{tris,calls}});
  const ud=levels[0].userData, pitch=ud.trackPitch??.19368, wr=ud.wheelRadius??.3175, teeth=ud.sprocketTeeth??11, rr=ud.rollerRadius??.11;
  const hatch=ud.hatches??{};
  const col=new T.Group(); col.visible=false; root.add(col);
  if(collision)try{const c=await loader.loadAsync(collision);c.scene.traverse(o=>{if(o.isMesh){o.userData.collision=true;o.material=new T.MeshBasicMaterial({color:0x58e07a,wireframe:true})}});col.add(c.scene)}catch(e){console.warn(e)}
  const v={root,levels,parts,stats,collision:col,level:0,turret:0,gun:0,hatches:0,speed:0,steer:0,dist:{L:0,R:0},forced:null,
    setLevel(k){v.forced=k},
    update(dt,camera){
      let k=v.forced; if(k===null){k=0; if(camera){const d=camera.getWorldPosition(new T.Vector3()).distanceTo(root.getWorldPosition(new T.Vector3()));while(k<levels.length-1&&d>distances[k])k++}}
      v.level=k; levels.forEach((l,i)=>l.visible=i===k);
      // steer: -1..1 slows one track and speeds the other
      v.dist.L+=v.speed*(1-v.steer)*dt; v.dist.R+=v.speed*(1+v.steer)*dt;
      const p=parts[k]; if(p.turret)p.turret.rotation.y=v.turret*R; if(p.gun)p.gun.rotation.x=-v.gun*R;
      for(const n in hatch){const h=p[n];if(h){const[a,d]=hatch[n];h.rotation[a]=d*R*v.hatches}}
      for(const n in p){const s=n.endsWith('_L')?'L':n.endsWith('_R')?'R':0;if(!s)continue;const d=v.dist[s];
        if(/^(wheel|idler)/.test(n))p[n].rotation.x=d/wr%(2*Math.PI);
        else if(/^roller/.test(n))p[n].rotation.x=d/rr%(2*Math.PI);
        else if(/^sprocket/.test(n))p[n].rotation.x=(d/pitch*2*Math.PI/teeth)%(2*Math.PI);
        else if(/^track/.test(n)){const st=(ud.lodTrackStep?.[k]??1)*pitch;const f=((d/st)%1+1)%1;p[n].traverse(o=>{if(o.morphTargetInfluences)o.morphTargetInfluences[0]=f})}}
      if(col.visible)col.traverse(o=>{if(/turret/.test(o.name))o.rotation.y=v.turret*R;if(/^gun/.test(o.name))o.rotation.x=-v.gun*R});
    }};
  v.update(0); return v;
}
