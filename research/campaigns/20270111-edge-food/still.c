// still.c : X, Y, A, B of the law on a given soap u that is held still (scouting). plain finite differences, periodic box.
// where[i] = 1 : food may come back in this cell (rate r*(1-th)), towards a, b
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MX(q) ((q)>0?(q):0)
void run(int n,double h,double dt,long steps,int every,const double*u,const double*t,const double*wh,double r,double a,double b,double tau,double D,double Dy,double DF,double chi,double*X,double*Y,double*A,double*B,float*rec){
 long N=(long)n*n*n; double*Z=malloc(4*N*sizeof(double)); double c=dt/h/h; int k=0;
 for(long s=0;s<=steps;s++){
  if(s%every==0){for(long i=0;i<N;i++)rec[k*N+i]=X[i];k++;}
  for(int x=0;x<n;x++)for(int y=0;y<n;y++)for(int z=0;z<n;z++){
   long i=((long)x*n+y)*n+z; long q[6]={((long)((x+1)%n)*n+y)*n+z,((long)((x+n-1)%n)*n+y)*n+z,((long)x*n+(y+1)%n)*n+z,((long)x*n+(y+n-1)%n)*n+z,((long)x*n+y)*n+(z+1)%n,((long)x*n+y)*n+(z+n-1)%n};
   double lx=0,ly=0,la=0,lb=0; for(int j=0;j<6;j++){long p=q[j]; lx+=X[p]-X[i]-chi*.5*(X[p]+X[i])*(u[p]-u[i]); ly+=Y[p]-Y[i]; la+=A[p]-A[i]; lb+=B[p]-B[i];}
   double w=dt*tau*t[i],v=X[i]*X[i]*Y[i],R=dt*r*wh[i]*MX(1-t[i]);
   Z[i]=MX(X[i]+w*(A[i]-B[i]*X[i]+v-X[i])+D*c*lx); Z[N+i]=MX(Y[i]+w*(B[i]*X[i]-v)+Dy*c*ly);
   Z[2*N+i]=MX((A[i]-w*A[i]+DF*c*la+R*a)/(1+R)); Z[3*N+i]=MX((B[i]-w*B[i]*X[i]+DF*c*lb+R*b)/(1+R));}
  memcpy(X,Z,N*8);memcpy(Y,Z+N,N*8);memcpy(A,Z+2*N,N*8);memcpy(B,Z+3*N,N*8);
 } free(Z);}
