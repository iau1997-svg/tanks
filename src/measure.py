"""Measure the finished GLB (not the source numbers) against the published figures, and check its structure."""
import sys,json,struct,numpy as np,os
p=sys.argv[1]; b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
assert struct.unpack('<I',b[8:12])[0]==len(b)
CT={5126:('f4',4),5125:('u4',4),5123:('u2',2)}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=CT[a['componentType']][0]; k=NC[a['type']]; return np.frombuffer(B,t,a['count']*k,v['byteOffset']).reshape(-1,k)
def Q(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
W={}; chk=[]
def walk(i,M):
    nd=j['nodes'][i]; L=np.eye(4); L[:3,:3]=Q(nd.get('rotation',[0,0,0,1])); L[:3,3]=nd.get('translation',[0,0,0]); M=M@L
    if 'mesh' in nd:
        for pr in j['meshes'][nd['mesh']]['primitives']:
            V=acc(pr['attributes']['POSITION']); W.setdefault(nd['name'],[]).append(V@M[:3,:3].T+M[:3,3]); N=acc(pr['attributes']['NORMAL']); T=acc(pr['attributes']['TANGENT']); F=acc(pr['indices']).reshape(-1,3); uv=acc(pr['attributes']['TEXCOORD_0'])
            fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); chk.append((nd['name'],np.isfinite(V).all() and np.isfinite(N).all() and np.isfinite(T).all(),abs(np.linalg.norm(N,axis=1)-1).max(),abs(np.linalg.norm(T[:,:3],axis=1)-1).max(),((fn*N[F].sum(1)).sum(1)<0).mean(),uv.min(),uv.max(),F.max()<len(V)))
    for c in nd.get('children',[]): walk(c,M)
roots=j['scenes'][0]['nodes']; walk(roots[0],np.eye(4)); W={k:np.concatenate(v) for k,v in W.items()}
S='_LOD0'; A=lambda *k:np.concatenate([v for n_,v in W.items() if any(n_.startswith(q) for q in k)])
h=W['hull'+S]; al=np.concatenate(list(W.values())); g=W['gun'+S]; tr=W['track_L'+S]; r=[]
def row(nm,got,ref,unit='m'): r.append((nm,got,ref,got-ref,100*(got-ref)/ref))
bare=np.concatenate([v for k,v in W.items() if not k.startswith(('turret','gun','stow','hatch','mg','citv'))])
row('Hull length, without gun',np.ptp(bare[:,2]),7.917); row('Overall length, gun forward',al[:,2].max()-bare[:,2].min(),7.917+1.91); row('Gun overhang past the hull',g[:,2].max()-bare[:,2].max(),1.91)
pr=j['meshes'][[m['name'] for m in j['meshes']].index('hull'+S)]['primitives'][0]; V=acc(pr['attributes']['POSITION']); N=acc(pr['attributes']['NORMAL']); q=V[(N[:,0]>.99)&(V[:,1]<.75)&(V[:,0]>1.7)][:,0]; row('Width over skirt plates',2*np.median(q),3.658); row('  including hinges',np.ptp(h[:,0]),3.658)
pr=j['meshes'][[m['name'] for m in j['meshes']].index('turret'+S)]['primitives'][0]; V=acc(pr['attributes']['POSITION'])+[0,1.555,0]; t=V[acc(pr['indices']).reshape(-1,3)]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(c,axis=1); y=t[:,:,1].mean(1); q=(c[:,1]/np.maximum(ar,1e-12)>.999)&(y>2.3)&(y<2.45)&(np.ptp(t[:,:,1],axis=1)<.002)&(abs(t[:,:,0]).max(1)<1.3)&(ar>.3); row('Height to turret roof plate',y[q].min(),2.375); row('  highest lid or handle on the roof',W['turret'+S][(W['turret'+S][:,2]<-1.4)&(W['turret'+S][:,2]>-2.4)][:,1].max(),2.375)
mg=W['mg_commander'+S]; row('Height over .50 cal',mg[:,1].max(),2.885)
row('Fire height (bore axis)',(lambda m:(m[:,1].max()+m[:,1].min())/2)(g[g[:,2]>5.4]),1.89)
ty=W['wheel_1_L_mesh'+S]; row('Road wheel diameter',np.ptp(ty[:,1]),.635)
row('Track width',np.ptp(tr[:,0]),.635); tR=W['track_R'+S]; row('Tread, track centre to centre',(tr[:,0].max()+tr[:,0].min()-tR[:,0].max()-tR[:,0].min())/2,2.845)
w1,w7=[(W[f'wheel_{i}_L_mesh'+S][:,2].max()+W[f'wheel_{i}_L_mesh'+S][:,2].min())/2 for i in(1,7)]; row('Track on the ground (wheel 1 to 7)',w1-w7,4.575)
bl=h[abs(h[:,0])<1.051]; bl=bl[bl[:,2]>-4.0]; row('Ground clearance',bl[:,1].min(),.432)
print(f'{"":38}{"model":>8}{"real":>8}{"diff":>8}{"%":>7}')
for q in r: print(f'{q[0]:38}{q[1]:8.3f}{q[2]:8.3f}{q[3]:+8.3f}{q[4]:+7.1f}')
print('lowest point of the tracks y=%.3f'%tr[:,1].min())
bad=[c for c in chk if not c[1] or c[2]>.01 or c[3]>.01 or c[5]<0 or c[6]>1 or not c[7]]; print('meshes',len(chk),'bad',bad,'worst share of faces against their normals %.4f'%max(c[4] for c in chk))
for k in [n_['name'] for n_ in j['nodes'] if n_['name'].endswith(S)][:22]: pass
