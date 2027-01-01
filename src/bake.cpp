// Ray-cast texture baker: transfers detail geometry, rounded edges, occlusion and edge/cavity masks to an atlas.
#include "simd_compat.h"
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <cstring>
using namespace std; typedef simd_float3 v3; typedef simd_float2 v2;
static inline v3 V(float a,float b,float c){return simd_make_float3(a,b,c);}
struct Tri{v3 a,e1,e2;}; struct TA{v3 n[3]; int pid,mat; bool det;};
struct Node{v3 lo,hi;int l,n;};
struct Scene{vector<Tri>t;vector<TA>at;vector<int>id;vector<Node>nd;
 void build(){int n=t.size();id.resize(n);vector<v3>c(n),lo(n),hi(n);for(int i=0;i<n;i++){id[i]=i;v3 b=t[i].a+t[i].e1,d=t[i].a+t[i].e2;lo[i]=simd_min(t[i].a,simd_min(b,d));hi[i]=simd_max(t[i].a,simd_max(b,d));c[i]=(lo[i]+hi[i])*.5f;}
  nd.reserve(2*n+2);nd.push_back({});vector<array<int,3>>st;st.push_back({0,0,n});
  while(!st.empty()){auto[k,s,e]=st.back();st.pop_back();v3 L=V(1e9,1e9,1e9),H=-L,cl=L,ch=H;for(int i=s;i<e;i++){int j=id[i];L=simd_min(L,lo[j]);H=simd_max(H,hi[j]);cl=simd_min(cl,c[j]);ch=simd_max(ch,c[j]);}
   nd[k].lo=L;nd[k].hi=H;if(e-s<=4){nd[k].l=s;nd[k].n=e-s;continue;}
   float best=1e30;int ba=-1,bb=0;for(int a=0;a<3;a++){float w=ch[a]-cl[a];if(w<1e-7)continue;const int B=16;v3 bl[B],bh[B];int bn[B]={0};for(int b=0;b<B;b++){bl[b]=V(1e9,1e9,1e9);bh[b]=-bl[b];}
    for(int i=s;i<e;i++){int j=id[i];int b=min(B-1,(int)((c[j][a]-cl[a])/w*B));bn[b]++;bl[b]=simd_min(bl[b],lo[j]);bh[b]=simd_max(bh[b],hi[j]);}
    auto ar=[](v3 l,v3 h){v3 d=h-l;return d.x*d.y+d.y*d.z+d.z*d.x;};float ra[B];v3 l=V(1e9,1e9,1e9),h=-l;int m=0;for(int b=B-1;b>0;b--){l=simd_min(l,bl[b]);h=simd_max(h,bh[b]);m+=bn[b];ra[b]=m?m*ar(l,h):0;}
    l=V(1e9,1e9,1e9);h=-l;m=0;for(int b=0;b<B-1;b++){l=simd_min(l,bl[b]);h=simd_max(h,bh[b]);m+=bn[b];if(!m||m==e-s)continue;float q=m*ar(l,h)+ra[b+1];if(q<best){best=q;ba=a;bb=b;}}}
   int mid;if(ba<0)mid=(s+e)/2;else{float w=ch[ba]-cl[ba];mid=partition(id.begin()+s,id.begin()+e,[&](int j){return min(15,(int)((c[j][ba]-cl[ba])/w*16))<=bb;})-id.begin();if(mid==s||mid==e)mid=(s+e)/2;}
   int q=nd.size();nd.push_back({});nd.push_back({});nd[k].l=q;nd[k].n=0;st.push_back({q,s,mid});st.push_back({q+1,mid,e});}
 }
 // returns tri or -1. filter(tri)->bool
 template<class F> int hit(v3 o,v3 d,float tm,float&T,v2&uv,F f,bool any=false)const{v3 inv=1.f/(d+V(1.1e-9f,1.3e-9f,1.7e-9f));int st[64],sp=0;st[sp++]=0;int r=-1;T=tm;while(sp){const Node&n=nd[st[--sp]];v3 a=(n.lo-o)*inv,b=(n.hi-o)*inv;v3 mn=simd_min(a,b),mx=simd_max(a,b);float t0=max(simd_reduce_max(mn),0.f),t1=min(simd_reduce_min(mx),T);if(!(t0<=t1))continue;
   if(n.n){for(int i=n.l;i<n.l+n.n;i++){int j=id[i];const Tri&q=t[j];v3 p=simd_cross(d,q.e2);float D=simd_dot(q.e1,p);if(fabsf(D)<1e-14f)continue;D=1/D;v3 s=o-q.a;float u=simd_dot(s,p)*D;if(u<-1e-6f||u>1.000001f)continue;v3 w=simd_cross(s,q.e1);float v=simd_dot(d,w)*D;if(v<-1e-6f||u+v>1.000001f)continue;float tt=simd_dot(q.e2,w)*D;if(tt<1e-6f||tt>=T)continue;if(!f(j))continue;T=tt;uv=simd_make_float2(u,v);r=j;if(any)return r;}}
   else{st[sp++]=n.l;st[sp++]=n.l+1;}}return r;}
};
static vector<uint8_t> rd(const char*p){FILE*f=fopen(p,"rb");if(!f){perror(p);exit(1);}fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);vector<uint8_t>b(n);fread(b.data(),1,n,f);fclose(f);return b;}
struct Rng{uint32_t s;float f(){s=s*747796405u+2891336453u;uint32_t w=((s>>((s>>28)+4))^s)*277803737u;return ((w>>22)^w)*2.3283064e-10f;}};
static void basis(v3 n,v3&x,v3&y){float s=n.z<0?-1:1,a=-1/(s+n.z),b=n.x*n.y*a;x=V(1+s*n.x*n.x*a,s*b,-s*n.x);y=V(b,s+n.y*n.y*a,-n.y);}
struct Mesh{int n;const float*p,*nr,*uv;const int*pid,*mat;};
// mesh file: int n, int hasuv, then n*9 pos, n*9 nrm, [n*6 uv], n pid, n mat(+256 for detail)
static Mesh load(vector<uint8_t>&b){Mesh m;int*h=(int*)b.data();m.n=h[0];float*f=(float*)(h+2);m.p=f;f+=m.n*9;m.nr=f;f+=m.n*9;m.uv=0;if(h[1]){m.uv=f;f+=m.n*6;}m.pid=(int*)f;m.mat=m.pid+m.n;return m;}
static void scene(Scene&S,const Mesh&m){S.t.resize(m.n);S.at.resize(m.n);for(int i=0;i<m.n;i++){const float*p=m.p+9*i,*q=m.nr+9*i;v3 a=V(p[0],p[1],p[2]);S.t[i]={a,V(p[3],p[4],p[5])-a,V(p[6],p[7],p[8])-a};S.at[i]={{V(q[0],q[1],q[2]),V(q[3],q[4],q[5]),V(q[6],q[7],q[8])},m.pid[i],m.mat[i]&255,(m.mat[i]&256)!=0};}S.build();}
template<class F> static void par(int n,F f){atomic<int>k(0);vector<thread>T;int nt=6;for(int t=0;t<nt;t++)T.emplace_back([&]{int i;while((i=k++)<n)f(i);});for(auto&t:T)t.join();}
int main(int c,char**v){string md=v[1];
 if(md=="cull"){ // cull mesh out : one byte per tri, seen from outside?
  auto b=rd(v[2]);Mesh m=load(b);Scene S;scene(S,m);vector<uint8_t>o(m.n);par((m.n+63)/64,[&](int B){for(int i=B*64;i<min(m.n,B*64+64);i++){Rng r{(uint32_t)i*7919u+13};Tri&t=S.t[i];v3 n=simd_cross(t.e1,t.e2);float A=simd_length(n)*.5f;n=simd_normalize(n);v3 x,y;basis(n,x,y);int ok=0,K=min(700,max(24,(int)(A*2500)));
   for(int k=0;k<K;k++){float a=r.f(),q=r.f();if(a+q>1){a=1-a;q=1-q;}a=.02f+a*.94f;q=.02f+q*.94f;v3 p=t.a+t.e1*a+t.e2*q+n*4e-4f;for(int j=0;j<16;j++){float z=r.f()*.98f+.02f,ph=6.2831853f*r.f(),s=sqrtf(max(0.f,1-z*z));v3 d=x*(s*cosf(ph))+y*(s*sinf(ph))+n*z;float T;v2 uv;int pid=m.pid[i];if(S.hit(p,d,2.2f,T,uv,[&](int h){return true;},true)<0)ok++;}}
   o[i]=ok<2?0:max(1,(int)(255.f*ok/(K*16)));}});FILE*f=fopen(v[3],"wb");fwrite(o.data(),1,m.n,f);fclose(f);return 0;}
 // bake hi lo W dout aoDist outprefix nodetailpid
 auto hb=rd(v[2]),lb=rd(v[3]);Mesh H=load(hb),L=load(lb);int W=atoi(v[4]);float dout=atof(v[5]),aoD=atof(v[6]);string out=v[7];float rb=atof(v[8]);Scene S;scene(S,H);
 vector<int>own(W*W,-1);vector<float>ba(W*W*2);
 for(int pass=0;pass<2;pass++)for(int i=0;i<L.n;i++){const float*u=L.uv+6*i;v2 a=simd_make_float2(u[0]*W,u[1]*W),b=simd_make_float2(u[2]*W,u[3]*W),d=simd_make_float2(u[4]*W,u[5]*W);float ar=(b.x-a.x)*(d.y-a.y)-(b.y-a.y)*(d.x-a.x);if(fabsf(ar)<1e-9f)continue;float e=pass?1.1f:0;int x0=max(0,(int)floorf(min({a.x,b.x,d.x})-e)),x1=min(W-1,(int)ceilf(max({a.x,b.x,d.x})+e)),y0=max(0,(int)floorf(min({a.y,b.y,d.y})-e)),y1=min(W-1,(int)ceilf(max({a.y,b.y,d.y})+e));
  float la=simd_length(d-b),lb_=simd_length(a-d),lc=simd_length(b-a),aa=fabsf(ar);float ta=-e*la/aa,tb=-e*lb_/aa,tc=-e*lc/aa;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int k=y*W+x;if(own[k]>=0)continue;float px=x+.5f,py=y+.5f;float w1=((px-a.x)*(d.y-a.y)-(py-a.y)*(d.x-a.x))/ar,w2=((b.x-a.x)*(py-a.y)-(b.y-a.y)*(px-a.x))/ar,w0=1-w1-w2;if(w0<ta-1e-5f||w1<tb-1e-5f||w2<tc-1e-5f)continue;own[k]=i;ba[2*k]=w1;ba[2*k+1]=w2;}}
 size_t N=(size_t)W*W;vector<float>gp(N*3),gn(N*3);vector<uint8_t>gm(N*6);vector<uint16_t>gi(N,65535);
 int maxp=0;for(int i=0;i<H.n;i++)maxp=max(maxp,H.pid[i]);vector<uint8_t>known(maxp+2,0);for(int i=0;i<H.n;i++)known[H.pid[i]]=1;
 const int SS=4;
 par(W,[&](int y){for(int x=0;x<W;x++){size_t k=(size_t)y*W+x;int i=own[k];if(i<0)continue;Rng r{(uint32_t)k*2654435761u+17};const float*p=L.p+9*i,*q=L.nr+9*i,*u=L.uv+6*i;
  v3 A=V(p[0],p[1],p[2]),B=V(p[3],p[4],p[5]),D=V(p[6],p[7],p[8]),na=V(q[0],q[1],q[2]),nb=V(q[3],q[4],q[5]),nd=V(q[6],q[7],q[8]);v3 fn=simd_normalize(simd_cross(B-A,D-A));
  float ar=((u[2]-u[0])*(u[5]-u[1])-(u[3]-u[1])*(u[4]-u[0]))*W*W;float dw1x=(u[5]-u[1])*W/ar,dw1y=-(u[4]-u[0])*W/ar,dw2x=-(u[3]-u[1])*W/ar,dw2y=(u[2]-u[0])*W/ar;
  int pid=L.pid[i];bool any=pid<0||pid>maxp||!known[pid];v3 sn=V(0,0,0),P0=V(0,0,0);float ao=0,cx=0,cv=0,fx=0;int mat=L.mat[i]&255,hp=pid;int na_=0;
  for(int s=0;s<SS;s++){float jx=((s&1)+.5f)/2-.5f,jy=((s>>1)+.5f)/2-.5f;float w1=ba[2*k]+jx*dw1x+jy*dw1y,w2=ba[2*k+1]+jx*dw2x+jy*dw2y;w1=min(1.f,max(0.f,w1));w2=min(1-w1,max(0.f,w2));v3 P=A+(B-A)*w1+(D-A)*w2;v3 n=simd_normalize(na*(1-w1-w2)+nb*w1+nd*w2);if(simd_dot(n,fn)<.2f)n=fn;
   float T;v2 uv;auto flt=[&](int h){const TA&a=S.at[h];if(!any&&!a.det&&a.pid!=pid)return false;v3 g=simd_cross(S.t[h].e1,S.t[h].e2);return simd_dot(g,n)>0;};
   int h=S.hit(P+n*dout,-n,dout*1.7f+.004f,T,uv,flt);v3 HP=P,HN=n;int m2=mat,p2=pid;
   if(h>=0){HP=P+n*(dout-T);const TA&a=S.at[h];HN=simd_normalize(a.n[0]*(1-uv.x-uv.y)+a.n[1]*uv.x+a.n[2]*uv.y);m2=a.mat;p2=a.pid;}
   if(s==0){mat=m2;hp=p2;P0=HP;}
   // rounded edges: average the normal over a small disc, looking round convex corners
   v3 X,Y;basis(HN,X,Y);auto f2=[&](int h){const TA&a=S.at[h];return any||a.det||a.pid==pid;};
   auto disc=[&](float R,int K,v3&acc,float&conv,float&conc){float ph0=r.f()*6.28f;for(int j=0;j<K;j++){float rr=R*sqrtf((j+.5f)/K),ph=ph0+j*2.3999632f;v3 o=X*(cosf(ph)*rr)+Y*(sinf(ph)*rr);float T;v2 uv;v3 Q=HP+o+HN*R;int h=S.hit(Q,-HN,2*R,T,uv,f2);
     if(h>=0){const TA&a=S.at[h];v3 m=simd_normalize(a.n[0]*(1-uv.x-uv.y)+a.n[1]*uv.x+a.n[2]*uv.y);if(simd_dot(m,HN)<-.05f)m=HN;acc+=m;float dz=R-T;if(dz>R*.12f)conc+=min(1.f,dz/R*1.4f);else if(dz<-R*.12f)conv+=min(1.f,-dz/R*1.2f);}
     else{v3 dir=simd_normalize(-o);h=S.hit(HP+o*1.6f-HN*R*.45f,dir,R*3,T,uv,f2);if(h>=0){const TA&a=S.at[h];v3 m=simd_normalize(a.n[0]*(1-uv.x-uv.y)+a.n[1]*uv.x+a.n[2]*uv.y);if(simd_dot(m,dir)<0)acc+=m;}conv+=1;}}};
   v3 acc=HN*1.5f;float cc=0,vv=0;disc(rb,7,acc,cc,vv);sn+=simd_normalize(acc);fx+=cc/7;v3 dm=V(0,0,0);cc=vv=0;disc(rb*4.5f,7,dm,cc,vv);cx+=cc/7;cv+=vv/7;
   for(int j=0;j<12;j++){float z=sqrtf(r.f()),ph=6.2831853f*r.f(),sq=sqrtf(max(0.f,1-z*z));v3 d=X*(sq*cosf(ph))+Y*(sq*sinf(ph))+HN*z;float T;v2 uv;int h=S.hit(HP+HN*8e-4f,d,aoD,T,uv,[](int){return true;});ao+=h<0?1:powf(T/aoD,.8f)*.9f;}
   na_+=12;}
  sn=simd_normalize(sn);for(int j=0;j<3;j++){gp[3*k+j]=P0[j];gn[3*k+j]=sn[j];}auto B8=[](float f){return (uint8_t)min(255.f,max(0.f,f*255+.5f));};gm[6*k]=B8(ao/na_);gm[6*k+1]=B8(fx/SS);gm[6*k+2]=B8(cx/SS);gm[6*k+3]=B8(cv/SS);gm[6*k+4]=mat;gm[6*k+5]=1;gi[k]=hp<0?65534:hp;}});
 auto w=[&](const char*e,const void*d,size_t n){FILE*f=fopen((out+e).c_str(),"wb");fwrite(d,1,n,f);fclose(f);};w(".pos",gp.data(),N*12);w(".nrm",gn.data(),N*12);w(".msk",gm.data(),N*6);w(".own",own.data(),N*4);w(".pid",gi.data(),N*2);
 size_t used=0;for(int o:own)used+=o>=0;printf("atlas %d filled %.1f%%\n",W,100.*used/N);}
