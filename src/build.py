"""python3 src/build.py m1a2 m1a2-abrams [--paint] [--levels 0,1,2,3] [--scheme 0]
Full pipeline: geometry -> cull -> unwrap -> bake -> paint -> GLB. --paint reuses the last bake."""
import sys,os,time,io,struct,subprocess,importlib,json,zlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ROOT=os.path.dirname(HERE)
from export import *; import unwrap
from PIL import Image,ImageDraw,ImageFont
SIZE=[4096,2048,1024,512]; WEB=[2048,1024,1024,512]; DOUT=[.03,.05,.09,.14]
M=importlib.import_module(sys.argv[1]); DIR=f'{ROOT}/vehicles/{sys.argv[2]}'; BD=f'{ROOT}/build/{sys.argv[1]}'; os.makedirs(BD,exist_ok=True); os.makedirs(DIR,exist_ok=True)
arg=lambda k,d:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
ONLY='--paint' in sys.argv; LV=[int(x) for x in arg('--levels','0,1,2,3').split(',')]; SCH=int(arg('--scheme','0')); TAG=arg('--tag','')
t0=time.time(); log=lambda *a:print(f'[{time.time()-t0:6.1f}s]',*a,flush=True)
NODES=list(M.NODES); OFF={k:np.zeros(3) for k in NODES}; CLS={k:0 for k in NODES}
for k in NODES:
    if k not in('hull','hatch_driver') and k not in M.PROTO: OFF[k]=np.array([0,0,20.]); CLS[k]=1
for i,k in enumerate(k for k in NODES if k.startswith('hatch')): OFF[k]=np.array([0,0,50.+15*i]) # baked open
for i,k in enumerate(M.PROTO): OFF[k]=np.array([0,20.+10*i,0]); CLS[k]={'roadwheel':2,'sprocket':3,'link':4,'roller':5}[k]
def write(path,P,N,pid,mat,uv=None,U=None):
    with open(path,'wb') as f:
        f.write(struct.pack('ii',len(P),uv is not None)); f.write(P.astype('f4').tobytes()); f.write(N.astype('f4').tobytes())
        if uv is not None: f.write(uv.astype('f4').tobytes())
        f.write(pid.astype('i4').tobytes()); f.write(mat.astype('i4').tobytes())
        if U is not None: f.write(U.astype('f4').tobytes())
def soup(B):
    out=[]
    for p in B.P:
        P,N,fn,Fw=vnormals(p.mesh,p.ang); out.append((p,P,N,fn,Fw))
    return out
HI=M.build(-1); names=[p.name for p in HI.P]; PID={n:i for i,n in enumerate(names)}
if not ONLY:
    hs=soup(HI); hP=np.concatenate([P+OFF[p.node] for p,P,*_ in hs]); hN=np.concatenate([N for _,_,N,*_ in hs]); hpid=np.concatenate([np.full(len(P),PID[p.name]) for p,P,*_ in hs]); hmat=np.concatenate([np.full(len(P),p.mat) for p,P,*_ in hs]); hkeep=np.concatenate([np.full(len(P),p.det) for p,P,*_ in hs])
    log('bake source',len(hP),'triangles')
# per-piece table for the painter
rnd=lambda n:(zlib.crc32(n.encode())%1000)/999
tab=b''.join(struct.pack('fffifi',*OFF[p.node],CLS[p.node],rnd(p.name),1 if p.name in('muzzle','muz_c','sleeve_f') else 0) for p in HI.P); open(f'{BD}/tab.bin','wb').write(tab)
# markings
FONTS=['/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
def text(s,h=160):
    have=[q for q in FONTS if os.path.exists(q)]
    if not have: raise SystemExit('no stencil font found: install fonts-dejavu or add one to FONTS')
    f=ImageFont.truetype(have[0],h); x0,y0,x1,y1=f.getbbox(s); sp=h*.06; w=int(sum(f.getlength(c)+sp for c in s))+8; im=Image.new('L',(w,y1-y0+8)); d=ImageDraw.Draw(im); x=4
    for c in s:
        d.text((x,4-y0),c,255,font=f); L=f.getlength(c)
        if c in 'ABDOPQR04689': d.rectangle((x+L*.46,0,x+L*.46+h*.03,im.height),fill=0)
        x+=L+sp
    return im
def shape(kind):
    im=Image.new('L',(256,256)); d=ImageDraw.Draw(im)
    if kind=='chevron': d.line([(10,20),(128,236),(246,20)],255,46)
    if kind=='triangle': d.polygon([(128,20),(240,230),(16,230)],outline=255,width=26)
    return im
dec=[];img=b''
for m in M.markings():
    im=shape(m['shape']) if 'shape' in m else text(m['text']); hv=m['h']/2; hu=hv*im.width/im.height*m.get('stretch',1); a=np.asarray(im.rotate(0))
    dec.append(struct.pack('fff fff fff fff iiii ffff',*m['o'],*unit(m['u']),*unit(m['v']),hu,hv,m.get('dep',.06),m['cls'],im.width,im.height,len(img),*m.get('rgb',(.018,.018,.017)),m.get('a',.92))); img+=a.tobytes()
open(f'{BD}/dec.bin','wb').write(struct.pack('i',len(dec))+b''.join(dec)+img)
path=track_path(M); log('track: idler moved to x=%.3f, loop %.3f m, %d shoes on sprocket'%(path['idler_x'],path['len'],path['nengaged']))
def level(L):
    W=SIZE[L]; pre=f'{BD}/L{L}'; np_=pre+'.npz'
    if not ONLY:
        B=M.build(L); so=soup(B)
        P=np.concatenate([P for _,P,*_ in so]); N=np.concatenate([N for _,_,N,*_ in so]); pi=np.concatenate([np.full(len(s[1]),i) for i,s in enumerate(so)])
        # drop triangles that can never be seen; each moving part is tested alone
        sh=np.array([NODES.index(s[0].node)*40. for s in so]); write(pre+'.c',P+np.stack([0*sh,0*sh,sh],1)[pi][:,None],N,pi,0*pi); subprocess.check_call([f'{ROOT}/build/bake','cull',pre+'.c',pre+'.v']); fr=np.fromfile(pre+'.v',np.uint8); vis=fr>0
        n0=len(P); SZ=[];CH=[];st=0
        for i,(p,pP,pN,fn,Fw) in enumerate(so):
            k=vis[st:st+len(pP)]; fq=fr[st:st+len(pP)]/255; st+=len(pP)
            if not k.any(): continue
            pP,pN,fn,Fw,fq=pP[k],pN[k],fn[k],Fw[k],fq[k]; dens=p.uvs*M.DENSITY.get(p.node,1); A=np.linalg.norm(np.cross(pP[:,1]-pP[:,0],pP[:,2]-pP[:,0]),axis=1)/2
            lab,c=unwrap.charts(Fw,fn,A)
            for q in range(c):
                j=lab==q; U,V_,uv,s=unwrap.project(pP[j],fn[j],A[j]); w_=(fn[j]*A[j][:,None]).sum(0); w_/=np.linalg.norm(w_); see=(fq[j]*A[j]).sum()/A[j].sum(); d_=dens*(float(np.interp(see,[.02,.12,.35],[.40,.62,1])) if A[j].sum()>.004 else 1)
                if w_[2]<-.6 and p.node not in M.PROTO and A[j].sum()>.004: d_*=.5
                CH.append((i,pP[j],pN[j],uv*d_,U)); SZ.append(s*d_)
        m,pos=unwrap.fit(np.array(SZ),W,[5,4,3,2][L]); pad=[5,4,3,2][L]
        o=dict(P=[],N=[],uv=[],U=[],i=[])
        for (i,p_,n_,uv,U),xy in zip(CH,pos):
            q=(uv*m+xy+pad)/W; q[...,1]=1-q[...,1]; o['P'].append(p_);o['N'].append(n_);o['uv'].append(q);o['U'].append(np.tile(U,(len(p_),1)));o['i'].append(np.full(len(p_),i))
        o={k:np.concatenate(v) for k,v in o.items()}; nd=np.array([NODES.index(s[0].node) for s in so])[o['i']]; off=np.stack([OFF[k] for k in NODES])[nd]
        pid=np.array([PID.get(s[0].name,-1) for s in so])[o['i']]; mat=np.array([s[0].mat for s in so])[o['i']]
        log(f'LOD{L}: {n0} -> {len(pid)} unique triangles, {len(CH)} islands, {m:.0f} px/m')
        write(pre+'.lo',o['P']+off[:,None],o['N'],pid,mat,o['uv'],o['U']); have={s[0].name for s in so}; gone=np.array([n not in have for n in names]); write(pre+'.hi',hP,hN,hpid,hmat+256*gone[hpid])
        log(subprocess.check_output([f'{ROOT}/build/bake','bake',pre+'.hi',pre+'.lo',str(W),str(DOUT[L]),'1.1',pre,str([.005,.008,.014,.025][L])]).decode().strip())
        np.savez(np_,P=o['P'],N=o['N'],uv=o['uv'],U=o['U'],nd=nd,ppm=m)
    d=np.load(np_); subprocess.check_call([f'{ROOT}/build/paint',pre,str(W),pre+'.lo',f'{BD}/tab.bin',f'{BD}/dec.bin',pre+TAG,str(SCH),str(M.SEED)])
    log(f'LOD{L} painted'); return d
def meshes(g,d,L,mat):
    P,N,uv,U,nd=d['P'],d['N'],d['uv'],d['U'],d['nd']; T=U[:,None]-N*(U[:,None]*N).sum(-1,keepdims=True); T/=np.maximum(np.linalg.norm(T,axis=-1,keepdims=True),1e-9); T=np.concatenate([T,np.ones_like(T[...,:1])],-1)
    me={}; tm=None
    for k in NODES:
        j=nd==NODES.index(k)
        if not j.any(): continue
        a=np.concatenate([(P[j]-np.array(M.NODES[k][1],float)).reshape(-1,3),N[j].reshape(-1,3),uv[j].reshape(-1,2),T[j].reshape(-1,4)],1); _,ix,inv=np.unique(np.round(a,5),axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
        # keep first-use order so the vertex cache is happy
        r=np.argsort(np.argsort(ix)); ix=np.sort(ix); F=r[inv].reshape(-1,3); a=a[ix]; V,Nn,UV,TT=a[:,:3],a[:,3:6],a[:,6:8],a[:,8:]
        if k=='link':
            t=track_arrays(M,path['J'],V,Nn,UV,TT,step=2 if L==3 else 1); F=np.concatenate([F+i*len(V) for i in range(t['n'])]); tt=t['T']
            pr=g.prim(TOG(t['V']),TOG(t['N']),F,mat,t['uv'],np.c_[TOG(tt[:,:3]),tt[:,3]],[(TOG(t['dV']),TOG(t['dN']))]); tm=g.mesh(f'track_LOD{L}',[pr],[0],['advance'])
        else: me[k]=g.mesh(f'{k}_LOD{L}',[g.prim(TOG(V),TOG(Nn),F,mat,UV,np.c_[TOG(TT[:,:3]),TT[:,3]])])
    return me,tm
def tris(g,root):
    n=c=v=0; st=[root]
    while st:
        q=g.j['nodes'][st.pop()]; st+=q.get('children',[])
        if 'mesh' in q:
            for p in g.j['meshes'][q['mesh']]['primitives']: n+=g.j['accessors'][p['indices']]['count']//3; c+=1
    return n,c
def textures(g,L,px,pre):
    W=SIZE[L]; r=[]
    for e,nm,q in(('.col','baseColor',90),('.nor','normal',91),('.orm','occlusionRoughnessMetallic',86)):
        a=np.fromfile(pre+e,np.uint8).reshape(W,W,3); im=Image.fromarray(a)
        if px<W:
            k=W//px; f=a.reshape(px,k,px,k,3).astype(np.float32)
            if e=='.nor': f=f/127.5-1; f=f.mean((1,3)); f/=np.maximum(np.linalg.norm(f,axis=-1,keepdims=True),1e-6); f=(f+1)*127.5
            elif e=='.col': f=((f/255)**2.2).mean((1,3))**(1/2.2)*255
            else: f=f.mean((1,3))
            im=Image.fromarray(np.clip(f+.5,0,255).astype(np.uint8))
        b=io.BytesIO(); im.save(b,'JPEG',quality=q,subsampling=0 if e=='.nor' else 2,optimize=True); r.append(g.image(b.getvalue(),f'{M.NAME}_LOD{L}_{nm}'))
    g.j['materials'].append(dict(name=f'{M.NAME}_LOD{L}',pbrMetallicRoughness=dict(baseColorTexture=dict(index=r[0]),metallicRoughnessTexture=dict(index=r[2])),normalTexture=dict(index=r[1]),occlusionTexture=dict(index=r[2]))); return len(g.j['materials'])-1
D={L:level(L) for L in LV}; stats={}
def out(file,sizes,lv):
    g=Glb(); 
    for L in lv:
        mi=textures(g,L,sizes[L],f'{BD}/L{L}{TAG}'); me,tm=meshes(g,D[L],L,mi); r=assemble(g,M,L,me,tm,path,suffix=f'_LOD{L}' ); ex=g.j['nodes'][r]['extras']
        if L==lv[0]: ex.update(vehicle=M.NAME,trackPitch=M.PITCH,sprocketTeeth=M.SPROCKET_T,wheelRadius=.3175,rollerRadius=M.ROLLER_R,hatches=M.HATCHES,lodTrackStep=[1,1,1,2],units='metres',forward='+Z',up='+Y')
        n,c=tris(g,r); stats[L]=dict(triangles=n,drawCalls=c,texture=SIZE[L],webTexture=WEB[L],pxPerMetre=float(D[L]['ppm']))
    b=g.save(file); log(os.path.relpath(file,ROOT),f'{b/1e6:.1f} MB'); return b
if len(LV)==4 or '--force' in sys.argv:
    a=out(f'{DIR}/{M.NAME}{TAG}.glb',SIZE,LV); b=out(f'{DIR}/{M.NAME}{TAG}_web.glb',WEB,LV)
    if not TAG:
        os.makedirs(f'{DIR}/lods',exist_ok=True)
        for L in LV: out(f'{DIR}/lods/{M.NAME}_LOD{L}.glb',SIZE,[L])
        # collision: closed convex boxes-and-wedges, same pivots
        g=Glb(); g.j['materials'].append(dict(name='collision',pbrMetallicRoughness=dict(baseColorFactor=[.2,.8,.4,1]))); ids={}; nt=0
        for k in M.NODES:
            C=M.collision().get(k)
            if C is None: continue
            par,pv=M.NODES[k]; ids[k]=g.node(k+'_COL',ids.get(par),TOG(np.array(pv)-(np.array(M.NODES[par][1]) if par else 0)))
            for i,m in enumerate(C):
                V,N,_,F=vnormals(m,1); nt+=len(V); v=TOG(V.reshape(-1,3)-np.array(pv)); g.node(f'{k}_COL{i}',ids[k],mesh=g.mesh(f'{k}_COL{i}',[g.prim(v,TOG(N.reshape(-1,3)),np.arange(len(v)),0)]))
        g.save(f'{DIR}/{M.NAME}_collision.glb'); stats['collision']=dict(triangles=nt,pieces=sum(len(c) for c in M.collision().values()))
        stats['files']={f'{M.NAME}.glb':a,f'{M.NAME}_web.glb':b}; json.dump(stats,open(f'{DIR}/stats.json','w'),indent=1)
    log(json.dumps(stats))
