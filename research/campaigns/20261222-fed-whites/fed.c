// Whites that are FED evenly everywhere, all the time. Periodic N^3 (N^2 with FLAT=1). Nothing placed; no beat is given.
// usage: fed LAW out N h dt T every seed noise p...
// boil   a fluid that can be liquid or vapour (van der Waals), with flow, pressure and temperature all computed.
//          Every bit of matter is heated at the same rate Q; heat leaves everywhere to a bath at Tb.   p: n0 Tb Q leak K nu kappa
// fuel   oil in water, where fuel turns water-stuff into oil-stuff and it falls back (rate k, balance c0).   p: k c0
// pump   light-matter condensate, pumped evenly from a reservoir and leaking.   p: P R loss resloss g gr
// clock  Belousov-Zhabotinsky chemistry (Tyson's two-variable Oregonator), kept fresh evenly.   p: eps f q Dv
// out.core: 200 = fully vapour/liquid minority side left to the reader (boil: liquid), oil, empty condensate, winding line of the beat.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef double R; typedef long L;
static int n, n0; static L N; static int *up,*dn,*U0,*D0;
#define EACH for (int i=0;i<n0;i++) for (int j=0;j<n;j++) for (int k=0;k<n;k++)
#define AT(i,j,k) (((L)(i)*n+(j))*n+(k))
#define NEAR L x=AT(i,j,k), e[3]={AT(U0[i],j,k),AT(i,up[j],k),AT(i,j,up[k])}, w[3]={AT(D0[i],j,k),AT(i,dn[j],k),AT(i,j,dn[k])}; (void)x;(void)e;(void)w;
static unsigned long long sd; static R uni(void){ sd+=0x9E3779B97F4A7C15ULL; unsigned long long z=sd; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return ((z^(z>>31))>>11)*0x1p-53; }
static R gau(void){ return sqrt(-2*log(uni()+1e-300))*cos(2*M_PI*uni()); }
static R *A(int m){ R*p=calloc(m*N,sizeof(R)); if(!p) exit(3); return p; }
static inline R lap(const R*f,L x,const L*e,const L*w){ return f[e[0]]+f[w[0]]+f[e[1]]+f[w[1]]+f[e[2]]+f[w[2]]-6*f[x]; }
int main(int c,char**v){
  if(c<11) return 2; const char*law=v[1]; n=atoi(v[3]); R h=atof(v[4]),dt=atof(v[5]),T=atof(v[6]),every=atof(v[7]); sd=atoll(v[8]); R am=atof(v[9]),p[8]={0}; for(int i=10;i<c&&i<18;i++) p[i-10]=atof(v[i]);
  n0=getenv("FLAT")?1:n; N=(L)n0*n*n; up=malloc(4*n);dn=malloc(4*n);U0=malloc(4*n);D0=malloc(4*n); for(int i=0;i<n;i++){up[i]=(i+1)%n;dn[i]=(i+n-1)%n;U0[i]=(i+1)%n0;D0[i]=(i+n0-1)%n0;}
  char b[600]; sprintf(b,"%s.core",v[2]); FILE*fc=fopen(b,"wb"); sprintf(b,"%s.csv",v[2]); FILE*fv=fopen(b,"w"); fprintf(fv,"t,norm,x1,x2,x3,energy\n");
  unsigned char*o=malloc(N); L ns=lround(T/dt),ev=lround(every/dt); R ih=1/h,ih2=1/h/h; int flat=n0==1; 
  int B=!strcmp(law,"boil"),F=!strcmp(law,"fuel"),P=!strcmp(law,"pump"),K=!strcmp(law,"clock"); if(!(B||F||P||K)) return 2;
  R *a=A(1),*q=A(1),*r=A(1),*s=A(1),*u=A(3),*g=A(3),*mu=A(1),*s2=A(1),*r2=A(1),*q2=A(1); R us=0;
  if(K){ R f=p[1],Q=p[2]; us=.5*(1-f-Q+sqrt((1-f-Q)*(1-f-Q)+4*Q*(1+f))); }
  R m=0; for(L x=0;x<N;x++){ a[x]=am*gau(); m+=a[x]; } m/=N;
  for(L x=0;x<N;x++){
    if(B){ a[x]=p[0]+a[x]-m; q[x]=p[1]+p[2]*p[0]/p[3]; }
    if(F) a[x]+=p[1]-m;
    if(P){ q[x]=am*gau(); r[x]=p[0]/p[3]; }
    if(K){ a[x]=us*(1+a[x]*1); q[x]=us*(1+am*gau()); if(a[x]<p[2]) a[x]=p[2]; } }
  if(K&&p[4]>0) for(int w0=0;w0<2;w0++){ // clock with p4 > 0: every place starts at an unrelated moment of the beat (patches of p4 smoothing steps)
    R*f=w0?q:a; for(L x=0;x<N;x++) f[x]=gau(); for(int l=0;l<(int)p[4];l++){ EACH{ NEAR; s2[x]=f[x]+.15*lap(f,x,e,w); } memcpy(f,s2,N*sizeof(R)); }
    R z=0; for(L x=0;x<N;x++) z+=f[x]*f[x]; z=sqrt(z/N); for(L x=0;x<N;x++){ R y=.5+.5*tanh(f[x]/z); f[x]=w0? .02+.3*y : p[2]+.8*y*y; } }
  for(L t=0;t<=ns;t++){
    if(B){ EACH{ NEAR; mu[x]=lap(a,x,e,w)*ih2; } }
    if(t%ev==0){ R x0=0,x1=0,x2=0,x3=0,En=0;
      if(K){ memset(o,0,N); EACH{ NEAR; static const int pr[3][2]={{0,1},{0,2},{1,2}};
          for(int d=0;d<3;d++){ int d1=pr[d][0],d2=pr[d][1]; if(flat&&d<2) continue; int y[3]={i,j,k}; y[d1]=d1?up[y[d1]]:U0[y[d1]]; y[d2]=d2?up[y[d2]]:U0[y[d2]];
            L z[4]={x,e[d1],AT(y[0],y[1],y[2]),e[d2]}; R W=0; for(int l=0;l<4;l++){ L A1=z[l],B1=z[(l+1)&3]; R U1=a[A1]-.35,V1=2.5*(q[A1]-.14),U2=a[B1]-.35,V2=2.5*(q[B1]-.14); W+=atan2(U1*V2-V1*U2,U1*U2+V1*V2); }
            if(fabs(W)>3) for(int l=0;l<4;l++) o[z[l]]=200; } } }
      for(L x=0;x<N;x++){ R f=0; if(B){ f=(a[x]-.1066)/.4954; R pr=a[x]*q[x]/(1-a[x])-a[x]*a[x]; x0+=a[x];x1+=q[x];x2+=pr;x3+=u[x]*u[x]+u[x+N]*u[x+N]+u[x+2*N]*u[x+2*N]; }
        if(F){ f=(a[x]+1)/2; x0+=a[x]*a[x]; x1+=a[x]; } if(P){ R z=a[x]*a[x]+q[x]*q[x]; f=1-z/((p[0]/p[2])-p[3]/p[1]); x0+=z; x1+=r[x]; } if(K){ x0+=a[x]; x1+=q[x]; }
        if(!K){ f*=200; o[x]=f<0?0:f>255?255:(unsigned char)f; } }
      if(B) EACH{ NEAR; for(int d=0;d<3;d++){ R G=(a[e[d]]-a[x])*ih; En+=.5*p[4]*G*G+.25*(a[x]+a[e[d]])*u[x+d*N]*u[x+d*N]; } En+=1.5*a[x]*q[x]-a[x]*a[x]; }
      if(!isfinite(x0+x1+x2+x3)){ fprintf(stderr,"nonfinite t=%g\n",t*dt); return 4; }
      fwrite(o,1,N,fc); fflush(fc); fprintf(fv,"%g,%.8g,%.8g,%.8g,%.8g,%.10g\n",t*dt,x0/N,x1/N,x2/N,sqrt(x3/N),En/N); fflush(fv); }
    if(B){ // staggered velocity u[d] on the face between x and e[d]
      R kap=p[6],nu=p[5],KK=p[4],Q=p[2],le=p[3];
      EACH{ NEAR; s[x]=(u[x]-u[w[0]]+u[x+N]-u[w[1]+N]+u[x+2*N]-u[w[2]+2*N])*ih; r[x]=a[x]*q[x]/(1-a[x])-a[x]*a[x]; }
      EACH{ NEAR; for(int d=0;d<3;d++){ if(flat&&d==0) continue; L y=x+d*N; R *U=u+d*N, nb=.5*(a[x]+a[e[d]]),ad=0;
          for(int l=0;l<3;l++){ if(flat&&l==0) continue; R V= l==d? U[x] : .25*(u[x+l*N]+u[w[l]+l*N]+u[e[d]+l*N]+u[ (l==0? AT(D0[i],d==1?up[j]:j,d==2?up[k]:k) : l==1? AT(d==0?U0[i]:i,dn[j],d==2?up[k]:k) : AT(d==0?U0[i]:i,d==1?up[j]:j,dn[k])) +l*N]);
            ad+=V*(U[e[l]]-U[w[l]])*.5*ih; }
          g[y]=-ad-(r[e[d]]-r[x])*ih/nb+KK*(mu[e[d]]-mu[x])*ih+nu*(lap(U,x,e,w)*ih2+(s[e[d]]-s[x])*ih/3); } }
      EACH{ NEAR; R hv=0,ga=0; for(int d=0;d<3;d++){ if(flat&&d==0) continue; R G=(u[x+d*N]-u[w[d]+d*N])*ih; hv+=2*G*G; for(int l=0;l<d;l++){ if(flat&&l==0) continue; R H=.5*ih*(u[e[l]+d*N]-u[w[l]+d*N]+u[e[d]+l*N]-u[w[d]+l*N]); hv+=H*H; }
            ga+=.5*(u[x+d*N]*(q[e[d]]-q[x])+u[w[d]+d*N]*(q[x]-q[w[d]]))*ih; } hv-=2./3*s[x]*s[x];
        s2[x]=q[x]+dt*(-ga+(-a[x]*q[x]/(1-a[x])*s[x]+a[x]*nu*hv+kap*lap(q,x,e,w)*ih2+Q*a[x]-le*(q[x]-p[1]))/(1.5*a[x])); }
      for(L x=0;x<3*N;x++) u[x]+=dt*g[x];
      EACH{ NEAR; R fl=0; for(int d=0;d<3;d++) fl+=u[x+d*N]*.5*(a[x]+a[e[d]])-u[w[d]+d*N]*.5*(a[x]+a[w[d]]); q2[x]=a[x]-dt*ih*fl; }
      R*z=a;a=q2;q2=z; z=q;q=s2;s2=z; }
    if(F){ EACH{ NEAR; mu[x]=a[x]*a[x]*a[x]-a[x]-lap(a,x,e,w)*ih2; } EACH{ NEAR; s2[x]=a[x]+dt*(lap(mu,x,e,w)*ih2-p[0]*(a[x]-p[1])); } R*z=a;a=s2;s2=z; }
    if(P){ // Heun-free split: exact local part, then RK2-stable leapfrogged kinetic part (real/imag staggered)
      for(L x=0;x<N;x++){ R z=a[x]*a[x]+q[x]*q[x],G=.5*(p[1]*r[x]-p[2])*dt,w1=(p[4]*z+p[5]*r[x])*dt,E=exp(G),cs=cos(w1),sn=sin(w1),A1=a[x]; a[x]=E*(A1*cs+q[x]*sn); q[x]=E*(q[x]*cs-A1*sn); r[x]+=dt*(p[0]-(p[3]+p[1]*z)*r[x]); }
      EACH{ NEAR; s2[x]=a[x]-.25*dt*ih2*lap(q,x,e,w); } EACH{ NEAR; q2[x]=q[x]+.5*dt*ih2*lap(s2,x,e,w); } EACH{ NEAR; r2[x]=s2[x]-.25*dt*ih2*lap(q2,x,e,w); }
      R*z=a;a=r2;r2=z; z=q;q=q2;q2=z; }
    if(K){ EACH{ NEAR; R z=p[1]*q[x]/(a[x]+p[2]),dp=dt/p[0]; s2[x]=(a[x]+dp*(a[x]+z*p[2])+dt*lap(a,x,e,w)*ih2)/(1+dp*(a[x]+z));   /* losses implicit: never negative */ q2[x]=q[x]+dt*(a[x]-q[x]+p[3]*lap(q,x,e,w)*ih2); } R*z=a;a=s2;s2=z; z=q;q=q2;q2=z; }
  }
  return 0; }
