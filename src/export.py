"""Track solver, mesh assembly and GLB writing."""
import json,struct,math,numpy as np
from geo import *
from kit import MATS
TOG=lambda V:np.asarray(V)[...,[1,2,0]]         # model (X fwd,Y left,Z up) -> glTF (X left,Y up,Z fwd)

def track_path(M,inner=.030,sag=.018):
    """Pin line of the track. Moves the (really adjustable) idler so that LINKS*PITCH closes exactly."""
    P=M.PITCH;Rw=.3175+inner; Rs=P/(2*math.sin(math.pi/M.SPROCKET_T))
    def loop(ix):
        C=[(M.WHEEL_X[0],M.WHEEL_Z,Rw),(M.WHEEL_X[-1],M.WHEEL_Z,Rw),(*M.SPROCKET,Rs)]+[(x,z,M.ROLLER_R+inner) for x,z in M.ROLL[::-1]]+[(ix,M.IDLER_Z,M.IDLER_R+inner)]
        T=[]; n=len(C)
        for i in range(n):
            (x0,z0,r0),(x1,z1,r1)=C[i],C[(i+1)%n]; d=np.array([x1-x0,z1-z0]); L=np.linalg.norm(d); d/=L
            # outward normal o with o.d=(r0-r1)/L ; travelling -x along the bottom, outward is down => o = d rotated +90
            s=(r0-r1)/L; p=np.array([-d[1],d[0]]); o=d*s+p*math.sqrt(1-s*s)
            T.append((np.array([x0,z0])+o*r0,np.array([x1,z1])+o*r1,o))
        pts=[];tag=[]
        for i in range(n):
            a,b,o=T[i]; m=max(2,int(np.linalg.norm(b-a)/.01)); t=np.linspace(0,1,m,endpoint=False)
            top=i in range(2,n-1); q=a+(b-a)*t[:,None]
            if top: q=q-np.array([0,1])*(sag*np.linalg.norm(b-a)/2.3*4*t*(1-t))[:,None]
            pts.append(q); tag+=[-1]*m
            x,z,r=C[(i+1)%n]; o2=T[(i+1)%n][2]; a0=math.atan2(o[1],o[0]); a1=math.atan2(o2[1],o2[0])
            da=(a1-a0+math.pi)%(2*math.pi)-math.pi
            if i+1==2 or i+1==n-1:
                if da>0: da-=2*math.pi
            k=max(2,int(abs(da)*r/.01)); an=a0+da*np.linspace(0,1,k,endpoint=False)
            pts.append(np.stack([x+r*np.cos(an),z+r*np.sin(an)],1)); tag+=[(i+1)%n]*k
        p=np.concatenate(pts); return p,np.array(tag)
    ln=lambda p:np.linalg.norm(np.roll(p,-1,0)-p,axis=1).sum()
    tgt=M.LINKS*P; lo,hi=M.IDLER_X-.35,M.IDLER_X+.35
    for _ in range(40):
        mid=(lo+hi)/2
        if ln(loop(mid)[0])>tgt: hi=mid
        else: lo=mid
    p,tag=loop(lo); s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))]; pc=np.vstack([p,p[:1]])
    J=np.array([[np.interp(k*P,s,pc[:,0]),np.interp(k*P,s,pc[:,1])] for k in range(M.LINKS)])
    c=np.array(M.SPROCKET); on=[k for k in range(M.LINKS) if abs(np.linalg.norm(J[k]-c)-Rs)<.002]
    k=on[len(on)//2]; d=J[k]-c
    return dict(J=J,idler_x=lo,len=s[-1],ang=math.atan2(d[1],d[0]),nengaged=len(on))

def link_frames(J,pitch):
    """link i spans joint i -> i+1"""
    A=J; B=np.roll(J,-1,0); t=(B-A); t/=np.linalg.norm(t,axis=1,keepdims=True); c=(A+B)/2
    T=np.stack([t[:,0],0*t[:,0],t[:,1]],1); Y=np.tile([0.,1,0],(len(J),1)); O=np.cross(T,Y)
    return np.stack([c[:,0],0*c[:,0],c[:,1]],1),np.stack([T,Y,O],2)

class Glb:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='vehicle-assets/src/export.py'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)])
    def view(s,d,target=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d)); 
        if target: v['target']=target
        s.b+=d; s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,a,ty,target=34962):
        a=np.asarray(a); idx=a.dtype.kind in'ui'; a=a.astype(np.uint32 if idx and a.max()>65535 else np.uint16 if idx else np.float32)
        d=dict(bufferView=s.view(a.tobytes(),target),componentType=5125 if a.dtype==np.uint32 else 5123 if idx else 5126,count=len(a),type=ty)
        if not idx and ty=='VEC3': d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def prim(s,V,N,F,mat,uv=None,T=None,morph=None):
        at=dict(POSITION=s.acc(V,'VEC3'),NORMAL=s.acc(N,'VEC3'))
        if uv is not None: at['TEXCOORD_0']=s.acc(uv,'VEC2')
        if T is not None: at['TANGENT']=s.acc(T,'VEC4')
        p=dict(attributes=at,indices=s.acc(np.asarray(F,np.uint32).reshape(-1),'SCALAR',34963),material=mat)
        if morph is not None: p['targets']=[dict(POSITION=s.acc(a,'VEC3'),NORMAL=s.acc(b,'VEC3')) for a,b in morph]
        return p
    def mesh(s,name,prims,weights=None,names=None):
        m=dict(name=name,primitives=prims)
        if weights: m['weights']=weights; m['extras']=dict(targetNames=names)
        s.j['meshes'].append(m); return len(s.j['meshes'])-1
    def node(s,name,parent=None,t=None,r=None,mesh=None,extras=None):
        n=dict(name=name)
        if t is not None: n['translation']=[float(x) for x in t]
        if r is not None: n['rotation']=[float(x) for x in r]
        if mesh is not None: n['mesh']=mesh
        if extras: n['extras']=extras
        s.j['nodes'].append(n); i=len(s.j['nodes'])-1
        if parent is None: s.j['scenes'][0]['nodes'].append(i)
        else: s.j['nodes'][parent].setdefault('children',[]).append(i)
        return i
    def image(s,data,name,mime='image/jpeg'):
        s.j['images'].append(dict(bufferView=s.view(data),mimeType=mime,name=name)); s.j['textures'].append(dict(source=len(s.j['images'])-1,sampler=0)); return len(s.j['textures'])-1
    def save(s,path):
        j={k:v for k,v in s.j.items() if not(isinstance(v,list) and not v)}; j['buffers']=[dict(byteLength=len(s.b))]
        t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); b=bytes(s.b)+b'\0'*(-len(s.b)%4)
        open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(b))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b); return 28+len(t)+len(b)

qx=lambda a:[math.sin(a/2),0,0,math.cos(a/2)]
QY180=[0,1,0,0]
def assemble(g,M,L,meshes,track_mesh,path,parent=None,suffix=''):
    """node tree for one level of detail. meshes: node name -> mesh index (geometry already relative to its pivot)"""
    ids={}; sfx=suffix
    root=g.node(f'{M.NAME}{sfx}',parent,extras=dict(lod=L)); 
    piv={k:np.array(v[1],float) for k,v in M.NODES.items()}
    for k,(par,p) in M.NODES.items():
        if k in M.PROTO or k not in meshes and k not in('turret',): continue
        pp=ids.get(par); t=piv[k]-(piv[par] if par else 0)
        ids[k]=g.node(k+sfx,root if pp is None else pp,TOG(t),mesh=meshes.get(k))
    h=ids['hull']
    def wheel(nm,mk,x,y,z,ang=None,both=True):
        if mk not in meshes: return
        for s,tag in((1,'L'),(-1,'R')):
            n=g.node(f'{nm}_{tag}{sfx}',h,TOG((x,s*y,z)))
            # fixed child: turns the shared mesh to face outwards (and lines sprocket teeth up with the track)
            r=QY180 if s<0 else None
            if ang is not None:
                a=-ang if s>0 else -(math.pi-ang)     # model rotation about +Y
                q=qx(a); 
                if s<0: # 180 about up first, then phase about the axle
                    from_=np.array(QY180,float); x1,y1,z1,w1=q; x2,y2,z2,w2=from_
                    q=[w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2]
                r=q
            g.node(f'{nm}_{tag}_mesh{sfx}',n,r=r,mesh=meshes[mk])
    for i,x in enumerate(M.WHEEL_X): wheel(f'wheel_{i+1}','roadwheel',x,M.TY,M.WHEEL_Z)
    wheel('idler','roadwheel',path['idler_x'],M.TY,M.IDLER_Z)
    wheel('sprocket','sprocket',M.SPROCKET[0],M.TY,M.SPROCKET[1],ang=path['ang'])
    for i,(x,z) in enumerate(M.ROLL): wheel(f'roller_{i+1}','roller',x,M.TY,z)
    for s,tag in((1,'L'),(-1,'R')): g.node(f'track_{tag}{sfx}',h,TOG((0,s*M.TY,0)),mesh=track_mesh)
    return root

def track_arrays(M,J,V,N,uv=None,T=None,step=1):
    """repeat one shoe along the path; morph target moves every shoe one place on"""
    c,R=link_frames(J,M.PITCH); ix=np.arange(0,len(J),step); nx=(ix+step)%len(J)
    f=lambda i:(np.concatenate([V@R[k].T+c[k] for k in i]),np.concatenate([N@R[k].T for k in i]))
    V0,N0=f(ix); V1,N1=f(nx); out=dict(V=V0,N=N0,dV=V1-V0,dN=N1-N0,n=len(ix))
    if uv is not None: out['uv']=np.tile(uv,(len(ix),1)); out['T']=np.concatenate([np.c_[T[:,:3]@R[k].T,T[:,3]] for k in ix])
    return out
