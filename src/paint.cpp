// Procedural painter: turns the baked buffers into base colour, normal and ORM maps.
// Everything is evaluated in 3D on the vehicle, so there are no seams between UV islands.
#include "simd_compat.h"
#include <vector>
#include <thread>
#include <atomic>
#include <string>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
using namespace std; typedef simd_float3 v3; static inline v3 V(float a,float b,float c){return simd_make_float3(a,b,c);}
static vector<uint8_t> rd(string p){FILE*f=fopen(p.c_str(),"rb");if(!f){perror(p.c_str());exit(1);}fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);vector<uint8_t>b(n);fread(b.data(),1,n,f);fclose(f);return b;}
static inline uint32_t H(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float gr(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14?x:z);return((h&1)?-u:u)+((h&2)?-v:v);}
static float N(v3 p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z;auto f=[](float t){return t*t*t*(t*(t*6-15)+10);};float u=f(x),v=f(y),w=f(z);auto L=[](float a,float b,float t){return a+(b-a)*t;};
 return L(L(L(gr(H(X,Y,Z),x,y,z),gr(H(X+1,Y,Z),x-1,y,z),u),L(gr(H(X,Y+1,Z),x,y-1,z),gr(H(X+1,Y+1,Z),x-1,y-1,z),u),v),L(L(gr(H(X,Y,Z+1),x,y,z-1),gr(H(X+1,Y,Z+1),x-1,y,z-1),u),L(gr(H(X,Y+1,Z+1),x,y-1,z-1),gr(H(X+1,Y+1,Z+1),x-1,y-1,z-1),u),v),w);}
static float F(v3 p,int o){float s=0,a=.5,n=0;for(int i=0;i<o;i++){s+=a*N(p);n+=a;a*=.5;p=p*2.03f+V(7.1,3.3,9.7);}return s/n;}
// cellular spots: distance to nearest jittered point, with per-cell random
static float cell(v3 p,float&rnd){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float b=9;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){uint32_t h=H(X+i,Y+j,Z+k);v3 q=V(X+i+(h&1023)/1023.f,Y+j+((h>>10)&1023)/1023.f,Z+k+((h>>20)&1023)/1023.f);float d=simd_length(q-p);if(d<b){b=d;rnd=(H(h,i*0+7,3)&1023)/1023.f;}}return b;}
static float S(float a,float b,float x){float t=min(1.f,max(0.f,(x-a)/(b-a)));return t*t*(3-2*t);}
static float mix(float a,float b,float t){return a+(b-a)*t;} static float cl(float x){return min(1.f,max(0.f,x));} static v3 mx(v3 a,v3 b,float t){return a+(b-a)*t;}
enum{paint_,nonskid,rubber,steel,gunmetal,glass,black,canvas,canvas_od,redlens,lens,primer,brass,jug,hotmetal,green};
struct PI{float ox,oy,oz;int cls;float rnd;int flags;}; // cls 0 hull 1 turret 2 wheel 3 sprocket 4 link 5 roller
struct Decal{float o[3],u[3],v[3],hu,hv,dep;int cls,w,h,off;float r,g,b,a;};
int main(int c,char**v){string pre=v[1];int W=atoi(v[2]);string lo=v[3],tab=v[4],dec=v[5],out=v[6];int scheme=atoi(v[7]);float seed=atof(v[8]);
 auto bp=rd(pre+".pos"),bn=rd(pre+".nrm"),bm=rd(pre+".msk"),bo=rd(pre+".own"),bi=rd(pre+".pid"),bl=rd(lo),bt=rd(tab),bd=rd(dec);
 float*P=(float*)bp.data(),*Nn=(float*)bn.data();uint8_t*M=bm.data();int*O=(int*)bo.data();uint16_t*I=(uint16_t*)bi.data();PI*T=(PI*)bt.data();int np=bt.size()/sizeof(PI);
 int ln=*(int*)bl.data();float*lp=(float*)(bl.data()+8),*lnr=lp+ln*9,*luv=lnr+ln*9;float*lU=(float*)(luv+ln*6)+2*ln; // U vector per tri appended after pid,mat
 int nd=*(int*)bd.data();Decal*D=(Decal*)(bd.data()+4);uint8_t*DI=bd.data()+4+nd*sizeof(Decal);
 size_t n=(size_t)W*W;vector<uint8_t>C(n*3,0),NM(n*3,0),OR(n*3,0);vector<uint8_t>fill(n,0);
 v3 tanC=V(.455,.318,.158),od=V(.052,.062,.034),brn=V(.105,.060,.034),blk=V(.022,.022,.021),mudC=V(.215,.142,.078);
 atomic<int>row(0);vector<thread>th;for(int q=0;q<6;q++)th.emplace_back([&]{int y;while((y=row++)<W)for(int x=0;x<W;x++){size_t k=(size_t)y*W+x;int i=O[k];if(i<0)continue;fill[k]=1;
  const float*u=luv+6*i,*q=lnr+9*i;float ax=u[0]*W,ay=u[1]*W,ar=(u[2]*W-ax)*(u[5]*W-ay)-(u[3]*W-ay)*(u[4]*W-ax),px=x+.5f,py=y+.5f;float w1=((px-ax)*(u[5]*W-ay)-(py-ay)*(u[4]*W-ax))/ar,w2=((u[2]*W-ax)*(py-ay)-(u[3]*W-ay)*(px-ax))/ar;w1=cl(w1);w2=min(1-w1,cl(w2));float w0=1-w1-w2;
  v3 ln_=simd_normalize(V(q[0],q[1],q[2])*w0+V(q[3],q[4],q[5])*w1+V(q[6],q[7],q[8])*w2);
  const float*g=lp+9*i;v3 e1=V(g[3]-g[0],g[4]-g[1],g[5]-g[2]),e2=V(g[6]-g[0],g[7]-g[1],g[8]-g[2]);float tx=sqrtf(simd_length(simd_cross(e1,e2))/max(1e-6f,fabsf(ar))); // metres per texel
  v3 U=V(lU[3*i],lU[3*i+1],lU[3*i+2]);int pid=I[k];PI t=pid<np?T[pid]:PI{0,0,0,0,.5,0};
  v3 p=V(P[3*k]-t.ox,P[3*k+1]-t.oy,P[3*k+2]-t.oz),nn=V(Nn[3*k],Nn[3*k+1],Nn[3*k+2]);uint8_t*m=M+6*k;float ao=m[0]/255.f,fine=m[1]/255.f,cav=m[2]/255.f,cvx=m[3]/255.f;int mat=m[4];int cls=t.cls;
  v3 s=p+V(seed*3.1f,seed*1.7f,seed*5.3f)+(cls>1?V(t.rnd*9,0,0):V(0,0,0));bool tank=cls<2;
  float up=tank?nn.z:0,side=1-fabsf(nn.z),z=p.z,rad=cls>1?sqrtf(p.x*p.x+p.z*p.z):0;
  float n1=F(s*.9f,3),n3=F(s*3.1f,4),n9=F(s*9.f,4),n30=F(s*31.f,3),n90=F(s*95.f,2);
  float bumpA=0; v3 col;float ro=.85,me=0;float chip=0;bool painted=mat==paint_||mat==nonskid||mat==jug||mat==hotmetal||mat==green;
  v3 dustC=V(.47,.345,.200);bool grip=mat==nonskid&&up>.80f;
  if(painted){
   col=tanC; if(mat==green)col=od*1.15f; if(mat==jug)col=V(.34,.265,.155); 
   if(scheme==1&&mat!=green){float a=F(s*V(.62,.62,.8)+V(3,1,2),2)+.10f*n9,b=F(s*V(.75,.75,.9)+V(13,5,8),2)+.10f*n9;col=od*1.25f;if(a>.10f)col=brn*1.2f;if(b>.17f||a<-.30f)col=blk*1.3f;dustC=V(.34,.27,.18);}
   col*=1+.10f*n1+.07f*n3+.05f*(t.rnd-.5f)*2; col*=V(1+.02f*n3,1,1-.05f*n3);
   col=mx(col,V(1,1,1)*simd_dot(col,V(.3,.55,.15))*1.06f,.10f+.10f*S(.2,.9,up)); // sun fading on top
   if(grip){float rn;float d=cell(s*230.f,rn);col*=.86f+.16f*rn-.10f*S(.2,.6,d);ro=.95f;}
   else col*=1+.05f*n90;
   // rain streaks on upright plates
   float st=F(V(s.x*34,s.y*34,s.z*1.3f),3)+.35f*F(V(s.x*110,s.y*110,s.z*3.f),2);float sk=mat==green||mat==jug?.15f:1;col=mx(col,col*V(.74,.69,.60),S(.06,.42,st)*S(.45,.9,side)*.55f*sk);
   col=mx(col,dustC*1.05f,S(.10,.50,-st)*S(.45,.9,side)*.30f*sk);
   // stains, oil and boot scuffs on the top surfaces
   if(tank){float sc=S(.12,.40,F(s*V(5,5,2)+V(4,9,1),4));col=mx(col,col*V(.62,.57,.50),sc*S(.6,.9,up)*.55f);}
   // grime in corners and round fittings
   float gm=cl((1-ao)*1.15f*(.75f+n9)+cav*1.0f+fine*.5f);col=mx(col,col*V(.40,.34,.27),cl(gm)*.80f);
   // dust lying on ledges and in corners facing up
   float du=S(.35,.95,up)*(.28f+.45f*cl(n3*1.6f+.35f))+cl(cav*1.4f)*.30f*S(-.2,.6,up);col=mx(col,dustC*(1+.12f*n30),cl(du)*.55f);
   // worn edges: rubbed paint first, then chips down to primer and steel
   float e=cvx*(.78f+1.15f*n30+.75f*n9)*(tx>.012f?.55f:1.f);col=mx(col,simd_min(col*1.28f+.012f,V(1,1,1)),S(.22,.55,e)*.55f);
   chip=S(.50,.60,e)+ (1-S(.05,.07,fabsf(n30+.9f*n90-.02f)))*0; float rn;float sp=cell(s*15.f+V(n30,n90,-n30)*.55f,rn);if(rn>.955f)chip=max(chip,S(.17,.12,sp+.30f*n90)*.75f);
   chip=cl(chip)*(mat==jug?0:1);v3 pr=V(.085,.066,.048);col=mx(col,pr*(1+.5f*n90),chip*.9f);float deep=chip*S(.02,.22,n30+.4f*cvx);col=mx(col,V(.20,.185,.17),deep*.6f);me=deep*.55f;ro=.84f+.06f*n9-(grip?0:.05f)-chip*.22f+ (grip?.1f:0);
   if(mat==hotmetal){float hh=cl(.62f+.7f*n9);col=mx(col,V(.075,.045,.028)*(1+.4f*n30),hh*.85f);ro=.8f;}
   if(cls==0){ // exhaust soot and heat round the rear grilles
    float so=S(-4.16,-4.26,p.x)*S(.55,1.0,z)*S(1.75,1.35,z)*S(1.25,.2,fabsf(p.y+.45f));col=mx(col,V(.050,.036,.026),cl(so*(.50f+.6f*n3))*.80f);}
   if(cls==1&&pid<np&&(t.flags&1)){float so=S(5.0,5.42,p.x);col=mx(col,V(.045,.040,.035),so*(.45f+.5f*n9));}
  }else if(mat==rubber){col=V(.030,.029,.028)*(1+.35f*n9+.25f*n90);ro=.88f;col=mx(col,V(.075,.068,.058),S(.25,.7,cvx+.5f*n30)*.45f);}
  else if(mat==steel){col=V(.078,.066,.055)*(1+.5f*n9);me=.45f;ro=.62f+.15f*n9;float ru=S(-.05,.30,n9+.4f*n30);col=mx(col,V(.135,.070,.036)*(1+.5f*n30),ru*.5f);me*=1-ru*.8f;float w=S(.30,.75,cvx*(1+.8f*n30));col=mx(col,V(.34,.32,.295),w*.6f);me=max(me,w*.85f);ro-=w*.26f;}
  else if(mat==gunmetal){col=V(.040,.041,.044)*(1+.3f*n9);me=.55f;ro=.46f+.12f*n9;float w=S(.35,.8,cvx*(1+n30));col=mx(col,V(.30,.30,.31),w*.6f);me=max(me,w*.9f);ro-=w*.1f;col=mx(col,dustC*.55f,cl(cav*.8f+.10f+.3f*n3)*.30f);}
  else if(mat==glass){col=V(.014,.008,.016)+V(.018,.002,.012)*cl(n3+.5f);ro=.07f+.10f*cl(n9+.2f);col=mx(col,dustC*.7f,S(.25,.7,cav+.35f*n9)*.5f);ro+=S(.25,.7,cav+.35f*n9)*.4f;}
  else if(mat==black){col=V(.012,.011,.010)*(1+.4f*n9);ro=.9f;col=mx(col,dustC*.25f,cl(.2f+n9)*.3f);}
  else if(mat==canvas||mat==canvas_od){col=mat==canvas?V(.285,.222,.132):V(.085,.088,.047);col*=1+.18f*n3+.12f*n30+.10f*n90;ro=.95f;col=mx(col,col*1.5f,S(.15,.6,cvx)*.35f);col=mx(col,col*.35f,cl((1-ao)*1.1f+cav)*.8f);col=mx(col,dustC,S(.2,.9,up)*(.25f+.4f*cl(n3+.3f)));}
  else if(mat==redlens){col=V(.24,.008,.006);ro=.15f;} else if(mat==lens){col=V(.42,.42,.40);ro=.08f;me=.5f;}
  else if(mat==primer){col=V(.105,.066,.042)*(1+.6f*n30);ro=.75f;me=.15f;col=mx(col,tanC,S(-.1,.2,n9)*.75f);float w=S(.4,.8,cvx*(1+n30));col=mx(col,V(.33,.31,.28),w*.6f);me=max(me,w*.7f);ro-=w*.2f;}
  else{col=V(.56,.36,.13);me=.9f;ro=.32f+.15f*n30;}
  // mud and dust from the road
  float wet=0;
  if(tank&&mat!=glass){float h=S(1.55,.55,z)*(cls==0);float lowd=h*(.45f+.85f*cl(n3+.35f));col=mx(col,mx(dustC,mudC,.45f)*(1+.2f*n30),cl(lowd)*.62f);ro=mix(ro,.95f,cl(lowd)*.5f);
    float rn;v3 wp=V(n30,n9*.8f,-n30)*.5f;float d=cell(s*V(30,30,25)+wp,rn);float dens=S(1.25,.55,z+.22f*n3)*(cls==0)*S(-.22,.28,F(s*2.1f+V(5,2,9),3));float d2r;float d2=cell(s*V(80,80,66)+wp*1.6f,d2r);float spl=max((rn<dens*.40f)?S(.34f*rn/max(.05f,dens)+.16f,.05f,d+.25f*n90):0.f,(d2r<dens*.6f)?S(.42,.25,d2):0.f);
    float cake=S(.10,.34,n9+.6f*n3+.55f*(S(.95,.48,z)-.35f)-.12f)*(z<1.05f&&cls==0);float mm=cl(max(spl*.62f,cake*.85f));col=mx(col,mudC*(1+.35f*n30+.2f*n90),mm);ro=mix(ro,.97f,mm);me*=1-mm;wet=mm;}
  if(cls==2){ // road wheel: dirt ring in the dish, dust film
    float ring=S(.10,.24,rad)*(mat!=rubber);float dd=cl(.22f+.55f*ring*(.6f+n9)+.8f*cav+.4f*n3);col=mx(col,mx(dustC,mudC,.50f)*(1+.3f*n30),dd*.72f);if(mat==rubber){col=mx(V(.030,.029,.028),mx(dustC,mudC,.6f)*.55f,cl(.42f+.6f*n9+.3f*n3)*S(.3178,.300,rad));}ro=mix(ro,.95f,dd*.6f);me*=1-dd;wet=dd*.6f;}
  if(cls==3||cls==5){float dd=cl(.30f+.9f*n9+1.0f*cav+.3f*(1-ao));col=mx(col,mx(dustC,mudC,.65f)*(1+.3f*n30),dd*.75f);me*=1-dd;ro=mix(ro,.95f,dd*.7f);}
  if(cls==4){float deepd=cl((1-ao)*1.0f+cav*.9f+.20f+.75f*n9);float top=S(.055,.068,p.z);float dd=mat==rubber?deepd*(.75f-.30f*top):deepd*.85f;col=mx(col,mx(dustC,mudC,.62f)*.85f*(1+.35f*n30),cl(dd)*.72f);me*=1-cl(dd);ro=mix(ro,.96f,cl(dd)*.8f);wet=dd*.5f;}
  // markings
  for(int d=0;d<nd;d++){Decal&e=D[d];if(e.cls!=cls||!painted)continue;v3 q=p-V(e.o[0],e.o[1],e.o[2]),eu=V(e.u[0],e.u[1],e.u[2]),ev=V(e.v[0],e.v[1],e.v[2]),en=simd_cross(eu,ev);float a=simd_dot(q,eu)/e.hu,b=simd_dot(q,ev)/e.hv;if(fabsf(a)>=1||fabsf(b)>=1||fabsf(simd_dot(q,en))>e.dep||simd_dot(nn,en)<.35f)continue;
   float fx=(a*.5f+.5f)*e.w-.5f,fy=(.5f-b*.5f)*e.h-.5f;int ix=floorf(fx),iy=floorf(fy);fx-=ix;fy-=iy;auto sm=[&](int X,int Y){return X<0||Y<0||X>=e.w||Y>=e.h?0.f:DI[e.off+Y*e.w+X]/255.f;};float al=(sm(ix,iy)*(1-fx)+sm(ix+1,iy)*fx)*(1-fy)+(sm(ix,iy+1)*(1-fx)+sm(ix+1,iy+1)*fx)*fy;
   al*=e.a*(1-wet*.9f)*(1-chip)*cl(.93f+.5f*n90+.4f*n30);col=mx(col,V(e.r,e.g,e.b)*(1+.2f*n9),al);}
  // relief
  auto hf=[&](v3 a){float h=0;v3 b=a+(s-p);if(painted){h+=.00009f*N(b*210.f)*(tx<.006f);if(!grip)h+=.0011f*F(b*V(2.6,2.6,2.6),2)*(mat==paint_||mat==nonskid)*tank;if(grip){float rn;float d=cell(b*230.f,rn);h+=.00085f*S(.55,.12,d)*(.5f+rn);}}
    if(mat==rubber)h+=.0009f*F(b*60.f,3);if(mat==steel||mat==primer)h+=.0005f*F(b*90.f,3);if(mat==canvas||mat==canvas_od)h+=.0052f*F(b*V(17,17,17),3)+.0012f*F(b*70.f,2);
    if(wet>.25f)h+=.0016f*wet*F(b*75.f,3);if(chip>.01f)h-=.0003f*chip;return h;};
  float ep=max(.0012f,tx*.9f);float h0=hf(p);v3 gd=V(hf(p+V(ep,0,0))-h0,hf(p+V(0,ep,0))-h0,hf(p+V(0,0,ep))-h0)/ep;gd-=nn*simd_dot(gd,nn);float gl=simd_length(gd);if(gl>.6f)gd*=.6f/gl;nn=simd_normalize(nn-gd);
  v3 TT=simd_normalize(U-ln_*simd_dot(U,ln_)),B=simd_cross(ln_,TT);v3 o=V(simd_dot(nn,TT),simd_dot(nn,B),simd_dot(nn,ln_));if(o.z<.15f){o.z=.15f;o=simd_normalize(o);}
  auto sr=[](float f){f=cl(f);return f<.0031308f?12.92f*f:1.055f*powf(f,1/2.4f)-.055f;};for(int j=0;j<3;j++){C[3*k+j]=(uint8_t)(sr(col[j])*255+.5f);NM[3*k+j]=(uint8_t)(cl(o[j]*.5f+.5f)*255+.5f);}
  OR[3*k]=(uint8_t)(cl(powf(ao,1.1f)*(1-.35f*cav))*255+.5f);OR[3*k+1]=(uint8_t)(cl(max(.05f,ro))*255+.5f);OR[3*k+2]=(uint8_t)(cl(me)*255+.5f);}});for(auto&a:th)a.join();
 // grow islands outwards so mip-maps do not pick up background
 for(int it=0;it<max(6,W/256);it++){vector<uint8_t>f2=fill;for(int y=0;y<W;y++)for(int x=0;x<W;x++){size_t k=(size_t)y*W+x;if(fill[k])continue;int s=0;int a[9]={0};for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=W||Y>=W)continue;size_t q=(size_t)Y*W+X;if(!fill[q])continue;s++;for(int c=0;c<3;c++){a[c]+=C[3*q+c];a[3+c]+=NM[3*q+c];a[6+c]+=OR[3*q+c];}}if(s){for(int c=0;c<3;c++){C[3*k+c]=a[c]/s;NM[3*k+c]=a[3+c]/s;OR[3*k+c]=a[6+c]/s;}f2[k]=1;}}fill=f2;}
 for(size_t k=0;k<n;k++)if(!fill[k]){C[3*k]=170;C[3*k+1]=150;C[3*k+2]=115;NM[3*k]=NM[3*k+1]=128;NM[3*k+2]=255;OR[3*k]=255;OR[3*k+1]=220;OR[3*k+2]=0;}
 auto w=[&](const char*e,vector<uint8_t>&d){FILE*f=fopen((out+e).c_str(),"wb");fwrite(d.data(),1,d.size(),f);fclose(f);};w(".col",C);w(".nor",NM);w(".orm",OR);}
