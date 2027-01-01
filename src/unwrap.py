"""Chart finding, planar projection and skyline packing."""
import numpy as np, math, heapq
from geo import *
def charts(Fw,fn,A,thr=.69):
    """greedy region growing over shared edges"""
    n=len(Fw); E={}
    for i,f in enumerate(Fw):
        for k in range(3):
            a,b=f[k],f[(k+1)%3]; E.setdefault((min(a,b),max(a,b)),[]).append(i)
    adj=[[] for _ in range(n)]
    for l in E.values():
        for i in l:
            for j in l:
                if i!=j: adj[i].append(j)
    lab=-np.ones(n,int); order=np.argsort(-A); c=0
    for s in order:
        if lab[s]>=0: continue
        lab[s]=c; m=fn[s]*A[s]; u=fn[s]; q=[(-1.,s)]
        while q:
            _,i=heapq.heappop(q)
            for j in adj[i]:
                if lab[j]>=0: continue
                d=fn[j]@u
                if d>thr and fn[j]@fn[s]>thr-.02: lab[j]=c; m=m+fn[j]*A[j]; u=unit(m) if d<.999 else u; heapq.heappush(q,(-d,j))
        c+=1
    return lab,c
def project(P,fn,A):
    """P (k,3,3) corners of one chart -> axes U,V and 2D coords with the tightest box"""
    w=unit((fn*A[:,None]).sum(0)); R=frame(w); q=P.reshape(-1,3)@R[:,:2]
    best=None
    for a in np.linspace(0,math.pi/2,31)[:-1]:
        c,s=math.cos(a),math.sin(a); x=q[:,0]*c+q[:,1]*s; y=-q[:,0]*s+q[:,1]*c; ar=np.ptp(x)*np.ptp(y)
        if best is None or ar<best[0]*.999: best=(ar,a)
    c,s=math.cos(best[1]),math.sin(best[1]); U=R[:,0]*c+R[:,1]*s; V=-R[:,0]*s+R[:,1]*c
    if np.ptp(P.reshape(-1,3)@U)<np.ptp(P.reshape(-1,3)@V): U,V=V,-U
    q=np.stack([P@U,P@V],-1); return U,V,q-q.reshape(-1,2).min(0),np.ptp(q.reshape(-1,2),axis=0)
def pack(sz,W):
    """skyline bottom-left; returns positions or None"""
    order=np.lexsort((-sz[:,0],-sz[:,1])); sky=[(0,0,W)]; pos=np.zeros_like(sz)
    for i in order:
        w,h=sz[i]; best=None
        for k in range(len(sky)):
            x=sky[k][0]
            if x+w>W: break
            y=0;j=k;rem=w;waste=0
            while rem>0: y=max(y,sky[j][1]); rem-=sky[j][2]; j+=1
            if y+h<=W:
                rem=w;j=k
                while rem>0: waste+=(y-sky[j][1])*min(rem,sky[j][2]); rem-=sky[j][2]; j+=1
                key=(y+h+waste/w*.5,x)
                if best is None or key<best[0]: best=(key,k,x,y)
        if best is None: return None
        _,k,x,y=best; pos[i]=(x,y); new=[]
        for (a,b,c) in sky:
            if a+c<=x or a>=x+w: new.append((a,b,c)); continue
            if a<x: new.append((a,b,x-a))
            if a+c>x+w: new.append((x+w,b,a+c-x-w))
        new.append((x,y+h,w)); new.sort(); sky=[]
        for t in new:
            if sky and sky[-1][1]==t[1]: sky[-1]=(sky[-1][0],t[1],sky[-1][2]+t[2])
            else: sky.append(t)
    return pos
def fit(sizes,W,pad):
    """largest pixels-per-metre that fits"""
    lo,hi=10.,4000.; best=None
    for _ in range(15):
        m=math.sqrt(lo*hi); p=pack(np.ceil(sizes*m).astype(int)+2*pad,W)
        if p is None: hi=m
        else: lo=m; best=(m,p)
    return best
