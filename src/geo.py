"""Small hard-surface modelling kit: numpy + manifold3d. Units are metres.
Model space: X forward, Y left, Z up, ground at z=0."""
import numpy as np, math
import manifold3d as m3

def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def mat4(R=None,t=(0,0,0)):
    M=np.eye(4)
    if R is not None: M[:3,:3]=R
    M[:3,3]=t; return M
def rot(axis,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a)
    x,y,z=unit({'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis] if isinstance(axis,str) else axis)
    return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def frame(n,up=(0,0,1)):
    """rotation whose local z axis is n"""
    n=unit(n); u=np.asarray(up,float)
    if abs(n@unit(u))>.98: u=np.array([1.,0,0])
    x=unit(np.cross(u,n)); return np.stack([x,np.cross(n,x),n],1)

class Mesh:
    def __init__(s,V,F): s.V=np.asarray(V,float).reshape(-1,3); s.F=np.asarray(F,int).reshape(-1,3)
    def tf(s,R=None,t=(0,0,0)):
        V=s.V if R is None else s.V@np.asarray(R).T
        F=s.F if R is None or np.linalg.det(R)>0 else s.F[:,::-1]
        return Mesh(V+np.asarray(t,float),F)
    def mirror(s): return Mesh(s.V*[1,-1,1],s.F[:,::-1])
    def scale(s,k): return Mesh(s.V*np.asarray(k),s.F)
def join(ms):
    V=[];F=[];n=0
    for m in ms: V.append(m.V);F.append(m.F+n);n+=len(m.V)
    return Mesh(np.concatenate(V),np.concatenate(F))
def _from(M):
    k=M.to_mesh(); return Mesh(np.array(k.vert_properties)[:,:3],np.array(k.tri_verts))
def _to(m):
    # weld first: manifold needs shared vertices
    V,inv=np.unique(np.round(m.V,6),axis=0,return_inverse=True); F=inv.reshape(-1)[m.F]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    M=m3.Manifold(m3.Mesh(V.astype(np.float32),F.astype(np.uint32)))
    assert M.status()==m3.Error.NoError,M.status(); return M
def cut(a,*bs):
    A=_to(a)
    for b in bs: A=A-_to(b)
    return _from(A)
def union(*ms):
    A=_to(ms[0])
    for b in ms[1:]: A=A+_to(b)
    return _from(A)
def conv(pts): return _from(m3.Manifold.hull_points(np.asarray(pts,np.float32)))
def box(c,s,R=None):
    s=np.asarray(s,float)/2
    V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*s
    F=[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]
    return Mesh(V,F).tf(R,c)
def cbox(c,s,b=.01,R=None):
    """chamfered box"""
    s=np.asarray(s,float)/2; b=min(b,*(s*.49)); P=[]
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1):
                for k in range(3):
                    q=s-b; q[k]=s[k]; P.append(np.array([x,y,z])*q)
    return conv(P).tf(R,c)
def ext(poly,h0,h1,plane='xz',holes=()):
    """extrude a 2D polygon. plane 'xz' -> along y, 'xy' -> along z, 'yz' -> along x"""
    def ccw(p):
        p=np.asarray(p,float); a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); return p if a>0 else p[::-1]
    cs=m3.CrossSection([ccw(poly).astype(np.float32)])
    for h in holes: cs=cs-m3.CrossSection([ccw(h).astype(np.float32)])
    m=_from(m3.Manifold.extrude(cs,abs(h1-h0))); lo=min(h0,h1); V=m.V.copy(); V[:,2]+=lo
    if plane=='xy': return Mesh(V,m.F)
    if plane=='xz': return Mesh(V[:,[0,2,1]],m.F[:,::-1])
    return Mesh(V[:,[2,0,1]],m.F)
def circ(cx,cy,r,n,a0=0): return [(cx+r*math.cos(a0+2*math.pi*i/n),cy+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)]
def lathe(prof,n,c=(0,0,0),axis=(0,0,1),phase=0.,closed=False):
    """revolve [(r,h)...] about axis. Poles (r=0) are collapsed. Outward normals when h increases along the outer side."""
    prof=[(max(r,0),h) for r,h in prof]; V=[];rings=[]
    for r,h in prof:
        if r<1e-6: rings.append([len(V)]*n); V.append((0,0,h))
        else:
            rings.append(list(range(len(V),len(V)+n)))
            V+=[(r*math.cos(phase+2*math.pi*i/n),r*math.sin(phase+2*math.pi*i/n),h) for i in range(n)]
    F=[]
    pairs=list(zip(rings[:-1],rings[1:]))+([(rings[-1],rings[0])] if closed else [])
    for a,b in pairs:
        for i in range(n):
            j=(i+1)%n
            if a[i]!=a[j]: F.append((a[i],a[j],b[j]))
            if b[i]!=b[j]: F.append((a[i],b[j],b[i]))
    return Mesh(V,F).tf(frame(axis),c)
def cyl(p0,p1,r,n,r1=None,b=0.):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); L=np.linalg.norm(p1-p0); r1=r if r1 is None else r1
    pr=[(0,0),(r-b,0),(r,b),(r1,L-b),(r1-b,L),(0,L)] if b else [(0,0),(r,0),(r1,L),(0,L)]
    return lathe(pr,n,p0,p1-p0)
def pipe(p0,p1,ro,ri,n,depth=None):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); L=np.linalg.norm(p1-p0); d=L if depth is None else depth
    return lathe([(0,0),(ro,0),(ro,L),(ri,L),(ri,L-d),(0,L-d)],n,p0,p1-p0)
def tube(path,r,n,cap=True,round_=0,rs=3):
    P=[np.asarray(p,float) for p in path]
    if round_:
        Q=[P[0]]
        for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
            da,dc=a-b,c-b; k=min(round_,np.linalg.norm(da)*.45,np.linalg.norm(dc)*.45); A=b+unit(da)*k; C=b+unit(dc)*k
            Q+=[(1-t)**2*A+2*t*(1-t)*b+t*t*C for t in np.linspace(0,1,rs+1)]
        P=Q+[P[-1]]
    T=[]
    for i in range(len(P)):
        a=P[i]-P[i-1] if i else P[1]-P[0]; b=P[i+1]-P[i] if i<len(P)-1 else a
        T.append(unit(unit(a)+unit(b)))
    X=frame(T[0])[:,0]; V=[]
    rr=r if hasattr(r,'__len__') else [r]*len(P)
    for i,(p,t) in enumerate(zip(P,T)):
        X=unit(X-t*(X@t)); Y=np.cross(t,X)
        # mitre so the tube keeps its width round corners
        d=unit(P[i]-P[i-1]) if i else t; k=1/max(.5,abs(d@t))
        V+=[p+rr[i]*(math.cos(a)*X+math.sin(a)*Y)*(k if 0<i<len(P)-1 else 1) for a in np.arange(n)*2*math.pi/n]
    F=[]
    for i in range(len(P)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    if cap:
        V+=[P[0],P[-1]]; c0,c1=len(V)-2,len(V)-1; e=(len(P)-1)*n
        for j in range(n): F+=[(c0,(j+1)%n,j),(c1,e+j,e+(j+1)%n)]
    return Mesh(V,F)
def superell(c,s,e=.5,nu=20,nv=12,R=None,warp=None):
    """superellipsoid: soft box used for bags and rolls"""
    f=lambda w,k: np.sign(w)*np.abs(w)**k
    V=[];n=nu
    for j in range(nv+1):
        v=-math.pi/2+math.pi*j/nv
        for i in range(n):
            u=2*math.pi*i/n
            V.append((f(math.cos(v),e)*f(math.cos(u),e),f(math.cos(v),e)*f(math.sin(u),e),f(math.sin(v),e)))
    V=np.array(V)*np.asarray(s)/2; F=[]
    for j in range(nv):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n
            if j>0: F.append((a,b,b+n))
            if j<nv-1: F.append((a,b+n,a+n))
    if warp is not None: V=warp(V)
    V,inv=np.unique(np.round(V,7),axis=0,return_inverse=True); F=inv.reshape(-1)[np.array(F)]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    return Mesh(V,F).tf(R,c)
def plate(pts,th):
    """flat polygon in 3D (ordered, convex or not) thickened by th along its normal (ccw seen from outside)"""
    P=np.asarray(pts,float); c=P.mean(0); n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a-c,b-c)
    R=frame(n); q=(P-c)@R; m=ext(q[:,:2],0,th,'xy'); return m.tf(R,c)

def vnormals(m,ang):
    """split vertices by smoothing angle: returns V,N,F with per-corner normals merged"""
    V,inv=np.unique(np.round(m.V,6),axis=0,return_inverse=True); F=inv.reshape(-1)[m.F]
    e1=V[F[:,1]]-V[F[:,0]]; e2=V[F[:,2]]-V[F[:,0]]; fn=np.cross(e1,e2); A=np.linalg.norm(fn,axis=1); ok=A>1e-12
    F,fn,A=F[ok],fn[ok],A[ok]; fn=fn/A[:,None]
    P=V[F]; w=np.zeros((len(F),3))
    for k in range(3):
        a=P[:,(k+1)%3]-P[:,k]; b=P[:,(k+2)%3]-P[:,k]
        w[:,k]=np.arccos(np.clip((a*b).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-12),-1,1))*A
    N=np.zeros((len(F),3,3)); ca=math.cos(math.radians(ang)); inc=[[] for _ in V]
    for i,f in enumerate(F):
        for k in range(3): inc[f[k]].append((i,k))
    for L in inc:
        if not L: continue
        fi=np.array([a for a,_ in L]); ki=np.array([b for _,b in L]); n=fn[fi]
        S=(n@n.T)>ca-1e-6; s=S@(n*w[fi,ki][:,None]); l=np.linalg.norm(s,axis=1,keepdims=True); s=np.where(l>1e-12,s/np.maximum(l,1e-12),n)
        N[fi,ki]=s
    return V[F],N,fn,F
