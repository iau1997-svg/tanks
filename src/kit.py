"""Piece collector shared by every vehicle."""
from geo import *
MATS=['paint','nonskid','rubber','steel','gunmetal','glass','black','canvas','canvas_od','redlens','lens','primer','brass','jug','hotmetal','green']
M_={n:i for i,n in enumerate(MATS)}
class Piece:
    __slots__='name mesh mat node ang det uvs tint keep'.split()
class Build:
    """L: -1 = high-detail bake source, 0..3 = exported level"""
    def __init__(s,L): s.L=L; s.P=[]; s.node='hull'; s.names=set()
    def n(s,k,lo=6):
        if s.L<0: return max(24,int(k*2))
        return max([lo,min(lo,8),6,5][s.L],int(round(k*[1,.62,.4,.28][s.L])))
    def add(s,name,mesh,mat='paint',keep=1,ang=38,uvs=1.,node=None,tint=None):
        """keep = last level that still has this piece; -1 = exists only in the bake source (shows up as texture)"""
        if s.L>keep: return
        assert name not in s.names,name; s.names.add(name)
        p=Piece(); p.name=name;p.mesh=mesh;p.mat=M_[mat];p.node=node or s.node;p.ang=ang;p.det=keep;p.uvs=uvs;p.tint=tint; s.P.append(p)
    def both(s,name,mesh,*a,**k):
        s.add(name+'_L',mesh,*a,**k); s.add(name+'_R',mesh.mirror(),*a,**k)
    def det(s,name,mesh,mat='paint',**k): 
        if s.L<0: s.add(name,mesh,mat,keep=-1,**k)
    def bdet(s,name,mesh,mat='paint',**k):
        if s.L<0: s.both(name,mesh,mat,keep=-1,**k)
    def bolts(s,name,pts,n,r=.012,h=.010,mat='paint',both=False,washer=True):
        if s.L>=0: return
        ms=[]
        for p in pts:
            p=np.asarray(p,float); u=unit(n)
            if washer: ms.append(cyl(p-u*.004,p+u*h*.25,r*1.45,20,b=.0012))
            ms.append(cyl(p-u*.004,p+u*h,r,6,b=r*.12))
        (s.bdet if both else s.det)(name,join(ms),mat,ang=25)
    def weld(s,name,path,r=.008,both=False,mat='paint'):
        if s.L>=0: return
        # lumpy bead
        P=[np.asarray(p,float) for p in path]; Q=[]
        for a,b in zip(P[:-1],P[1:]):
            k=max(2,int(np.linalg.norm(b-a)/.006)); Q+=[a+(b-a)*t for t in np.arange(k)/k]
        Q.append(P[-1]); rr=[r*(1+.07*math.sin(i*1.9)+.08*math.sin(i*.37+1)) for i in range(len(Q))]
        (s.bdet if both else s.det)(name,tube(Q,rr,8,round_=0),mat,ang=60)
def row(a,b,n): 
    a,b=np.asarray(a,float),np.asarray(b,float); return [a+(b-a)*t for t in (np.linspace(0,1,n) if n>1 else [.5])]
def lerp(a,b,t): return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
