/* Many whites: each law starts from "nothing chosen" (field ~ 0 + tiny noise) and is left alone. No ring, vortex, twist, wind,
 * food or intervention is written anywhere. Periodic N^3 box (N^2 with FLAT=1 in the environment), nearest-neighbour (local) laws, double precision.
 * usage: whites LAW out N h dt T every seed noise p0 p1 p2 ...
 * out.core: every `every` time units one uint8 field (200 = 1.0): how strongly a cell belongs to the defect / to the material.
 * out.csv : t, energy, extra1, extra2       out.final: raw state (double)
 *
 * gp    superfluid + second superfluid.  p: gamma1 G mu2 gamma2 K Lam n2       (gamma2 < 0: no second fluid; Lam: friction that conserves q)
 *         i p_t = (1 - i gamma) [ -lap/2 + |p|^2 + G|q|^2 - 1 ] p ,  same for q with mu2
 * arrow three-component arrow, inertia.   p: c4 lambda damp            c4: Skyrme term 1/2 c4 |d_i f x d_j f|^2 (0 = left out)
 *         f_tt = lap f - lambda (|f|^2-1) f - dE4/df - damp f_t
 * two   two charged fields a, b (relativistic).  p: la lb eb2 beta damp charge start   (superconducting-string law)
 *         V = la/4 (|a|^2-1)^2 + lb/4 (|b|^2-eb2)^2 + beta |a|^2|b|^2 ; damping acts on a only, so the charge of b is conserved
 * light phase + light (lattice Abelian Higgs).   p: e lambda damp
 * cgl   oscillating medium  A_t = A + (1+ib) lap A - (1+ic)|A|^2 A.    p: b c
 * nem   tensor order (3D liquid crystal, Landau-de Gennes, one elastic constant).  p: a B C L q0   (q0: molecules prefer a twist)
 * mag   magnet with competing neighbours, Landau-Lifshitz-Gilbert.     p: J1 J2 K alpha
 *         E = 1/2[-J1 |dn|^2 + J2 (lap n)^2 + K (1-nz^2)]
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n, n0; static long N; static double h, P[12]; static int *up, *dn, *U0, *D0;
#define ID(i,j,k) (((long)(i)*n+(j))*n+(k))
#define EACH for (int i = 0; i < n0; i++) for (int j = 0; j < n; j++) for (int k = 0; k < n; k++)
#define NB long c = ID(i,j,k), X = ID(U0[i],j,k), x = ID(D0[i],j,k), Y = ID(i,up[j],k), y = ID(i,dn[j],k), Z = ID(i,j,up[k]), z = ID(i,j,dn[k]); (void)c;(void)X;(void)x;(void)Y;(void)y;(void)Z;(void)z
#define LAP(f) (((f)[X]+(f)[x]+(f)[Y]+(f)[y]+(f)[Z]+(f)[z]-6*(f)[c])*ih2)
static uint64_t S[2]; static uint64_t rn(void) { uint64_t a = S[0], b = S[1]; S[0] = b; a ^= a << 23; S[1] = a ^ b ^ (a >> 17) ^ (b >> 26); return S[1] + b; }
static double U(void) { return (rn() >> 11) * 0x1.0p-53; }
static double gauss(void) { return sqrt(-2 * log(1 - U())) * cos(2 * M_PI * U()); }
typedef void (*Rhs)(const double *, double *);
static int nc;                                   /* components */

static void gp(const double *s, double *o) {
  double ih2 = 1 / (h * h), g1 = P[0], G = P[1], m2 = P[2], g2 = P[3]; const double *a = s, *b = s + N, *u = s + 2 * N, *v = s + 3 * N; int two = nc == 4;
  EACH { NB; double r1 = a[c]*a[c]+b[c]*b[c], r2 = two ? u[c]*u[c]+v[c]*v[c] : 0;
    double V = r1 + G * r2 - 1, Fa = -.5 * LAP(a) + V * a[c], Fb = -.5 * LAP(b) + V * b[c];
    o[c] = Fb - g1 * Fa; o[N + c] = -Fa - g1 * Fb;
    if (two) { V = r2 + G * r1 - m2; Fa = -.5 * LAP(u) + V * u[c]; Fb = -.5 * LAP(v) + V * v[c];
      if (P[5] > 0) { double w = P[5] * 2 * (u[c]*Fb - v[c]*Fa); Fa += w * u[c]; Fb += w * v[c]; }  /* potential Lam*d|q|^2/dt: takes energy out, keeps the amount of q in every place's account */
      o[2*N+c] = Fb - g2 * Fa; o[3*N+c] = -Fa - g2 * Fb; } }
}
static void cgl(const double *s, double *o) {
  double ih2 = 1 / (h * h), B = P[0], C = P[1]; const double *a = s, *b = s + N;
  EACH { NB; double r = a[c]*a[c]+b[c]*b[c], la = LAP(a), lb = LAP(b); o[c] = a[c] + la - B * lb - r * (a[c] - C * b[c]); o[N+c] = b[c] + lb + B * la - r * (b[c] + C * a[c]); }
}
static double E4;
static void arrow_force(const double *s, double *F) {
  double ih2 = 1 / (h * h), c4 = P[0], lam = P[1]; double e4 = 0;
  EACH { NB; double r = 0; for (int m = 0; m < 3; m++) r += s[m*N+c]*s[m*N+c]; for (int m = 0; m < 3; m++) { const double *f = s + m * N; F[m*N+c] = LAP(f) - lam * (r - 1) * f[c]; } }
  if (c4 > 0) { double w = c4 * ih2 * ih2;      /* E4 = 1/2 c4 sum_{plaquettes} |A|^2|B|^2-(A.B)^2, A,B: mean edge differences */
    EACH { long c = ID(i,j,k); for (int d = 0; d < 3; d++) {
      long p1 = d == 0 ? ID(U0[i],j,k) : d == 1 ? ID(i,up[j],k) : ID(i,j,up[k]), p2 = d == 0 ? ID(i,up[j],k) : d == 1 ? ID(i,j,up[k]) : ID(U0[i],j,k), p3 = d == 0 ? ID(U0[i],up[j],k) : d == 1 ? ID(i,up[j],up[k]) : ID(U0[i],j,up[k]);
      double A[3], B[3], AA = 0, BB = 0, AB = 0; for (int m = 0; m < 3; m++) { const double *f = s + m * N; double q0 = f[c], q1 = f[p1], q2 = f[p2], q3 = f[p3]; A[m] = .5*(q1-q0+q3-q2); B[m] = .5*(q2-q0+q3-q1); AA += A[m]*A[m]; BB += B[m]*B[m]; AB += A[m]*B[m]; }
      e4 += .5 * w * (AA*BB-AB*AB); for (int m = 0; m < 3; m++) { double da = .5*w*(A[m]*BB-B[m]*AB), db = .5*w*(B[m]*AA-A[m]*AB); double *g = F + m * N; g[c] += da+db; g[p1] += -da+db; g[p2] += da-db; g[p3] += -da-db; } } } }
  E4 = e4 * h * h * h;
}
static void two_force(const double *s, double *F) {
  double ih2 = 1 / (h * h), la = P[0], lb = P[1], eb = P[2], be = P[3]; const double *a = s, *b = s + N, *u = s + 2 * N, *v = s + 3 * N;
  EACH { NB; double r1 = a[c]*a[c]+b[c]*b[c], r2 = u[c]*u[c]+v[c]*v[c], V = .5*la*(r1-1)+be*r2, W = .5*lb*(r2-eb)+be*r1;
    F[c] = LAP(a)-V*a[c]; F[N+c] = LAP(b)-V*b[c]; F[2*N+c] = LAP(u)-W*u[c]; F[3*N+c] = LAP(v)-W*v[c]; }
}
static void light_force(const double *s, double *F) {   /* a,b, link angles t0..t2 (theta = e h A) */
  double ih2 = 1 / (h * h), e = P[0], lam = P[1]; const double *a = s, *b = s + N; memset(F, 0, 5 * N * sizeof(double));
  EACH { long c = ID(i,j,k); double r = a[c]*a[c]+b[c]*b[c]; F[c] -= lam*(r-1)*a[c]; F[N+c] -= lam*(r-1)*b[c];
    long q[3] = {ID(U0[i],j,k), ID(i,up[j],k), ID(i,j,up[k])};
    for (int d = 0; d < 3; d++) { double t = s[(2+d)*N+c], C = cos(t), D = sin(t); long g = q[d]; double A = C*a[g]+D*b[g], B = C*b[g]-D*a[g];  /* e^{-i theta} phi(x+d) */
      F[c] += (A-a[c])*ih2; F[N+c] += (B-b[c])*ih2; F[g] += (C*a[c]-D*b[c]-a[g])*ih2; F[N+g] += (C*b[c]+D*a[c]-b[g])*ih2;
      F[(2+d)*N+c] += e*e*(a[c]*B-b[c]*A);
      int f = (d+1)%3; long gd = q[d], gf = q[f]; double w = s[(2+d)*N+c]+s[(2+f)*N+gd]-s[(2+d)*N+gf]-s[(2+f)*N+c]; w *= ih2;
      F[(2+d)*N+c] -= w; F[(2+f)*N+gd] -= w; F[(2+d)*N+gf] += w; F[(2+f)*N+c] += w; } }
}
static void nem(const double *s, double *o) {             /* Q: xx xy xz yy yz */
  double ih2 = 1/(h*h), a = P[0], B = P[1], C = P[2], L = P[3], q0 = P[4], i2 = .5/h; const int M[3][3] = {{0,1,2},{1,3,4},{2,4,5}};
  EACH { NB; double q[6], l[6], g[3][6]; for (int m = 0; m < 5; m++) { const double *f = s+m*N; q[m] = f[c]; l[m] = LAP(f); g[0][m] = (f[X]-f[x])*i2; g[1][m] = (f[Y]-f[y])*i2; g[2][m] = (f[Z]-f[z])*i2; }
    q[5] = -q[0]-q[3]; for (int d = 0; d < 3; d++) g[d][5] = -g[d][0]-g[d][3];
    double t = q[0]*q[0]+q[3]*q[3]+q[5]*q[5]+2*(q[1]*q[1]+q[2]*q[2]+q[4]*q[4]), curl[3][3];
    for (int u = 0; u < 3; u++) for (int v = 0; v < 3; v++) { int e1 = (u+1)%3, e2 = (u+2)%3; curl[u][v] = g[e1][M[e2][v]]-g[e2][M[e1][v]]; }
    double tr = curl[0][0]+curl[1][1]+curl[2][2]; const int R[5] = {0,0,0,1,1}, K[5] = {0,1,2,1,2};
    for (int m = 0; m < 5; m++) { int u = R[m], v = K[m]; double qq = 0; for (int w = 0; w < 3; w++) qq += q[M[u][w]]*q[M[w][v]];
      o[m*N+c] = -(a+C*t)*q[m] + B*(qq-(u==v)*t/3) + L*l[m] - 2*L*q0*(curl[u][v]+curl[v][u]-(u==v)*2*tr/3); } }
}
static double *tmp;
static void mag(const double *s, double *o) {
  double ih2 = 1/(h*h), J1 = P[0], J2 = P[1], K = P[2], al = P[3];
  for (int m = 0; m < 3; m++) { const double *f = s+m*N; double *l = tmp+m*N; EACH { NB; l[c] = LAP(f); } }
  EACH { NB; double H[3], v[3]; for (int m = 0; m < 3; m++) { const double *l = tmp+m*N; v[m] = s[m*N+c]; H[m] = -J1*l[c]-J2*LAP(l); } H[2] += K*v[2];
    double w[3] = {v[1]*H[2]-v[2]*H[1], v[2]*H[0]-v[0]*H[2], v[0]*H[1]-v[1]*H[0]}, d = v[0]*H[0]+v[1]*H[1]+v[2]*H[2], r = v[0]*v[0]+v[1]*v[1]+v[2]*v[2];
    for (int m = 0; m < 3; m++) o[m*N+c] = -w[m] + al*(H[m]*r - d*v[m]); }
}
int main(int ac, char **av) {
  const char *law = av[1]; n = atoi(av[3]); h = atof(av[4]); double dt = atof(av[5]), T = atof(av[6]), ev = atof(av[7]); long seed = atol(av[8]); double am = atof(av[9]);
  for (int i = 10; i < ac; i++) P[i-10] = atof(av[i]);
  n0 = getenv("FLAT") ? 1 : n; N = (long)n0*n*n; up = malloc(4*n); dn = malloc(4*n); U0 = malloc(4*n); D0 = malloc(4*n);   /* FLAT: 2D, one layer */
  for (int i = 0; i < n; i++) { up[i] = (i+1)%n; dn[i] = (i+n-1)%n; U0[i] = (i+1)%n0; D0[i] = (i+n0-1)%n0; }
  S[0] = seed*0x9E3779B97F4A7C15ull+1; S[1] = seed^0xD1B54A32D192ED03ull; for (int i = 0; i < 20; i++) rn();
  int kind = 0; Rhs f = 0; double damp = 0;      /* kind 0: first order (RK4), 1: second order (leapfrog) */
  if (!strcmp(law,"gp")) { nc = P[3] < 0 ? 2 : 4; f = gp; } else if (!strcmp(law,"cgl")) { nc = 2; f = cgl; } else if (!strcmp(law,"nem")) { nc = 5; f = nem; } else if (!strcmp(law,"mag")) { nc = 3; f = mag; }
  else if (!strcmp(law,"arrow")) { nc = 3; f = arrow_force; kind = 1; damp = P[2]; } else if (!strcmp(law,"two")) { nc = 4; f = two_force; kind = 1; damp = P[4]; } else if (!strcmp(law,"light")) { nc = 5; f = light_force; kind = 1; damp = P[2]; } else return 2;
  long M = nc*N; double *s = calloc(M,8), *v = calloc(M,8), *k1 = calloc(M,8), *t2 = calloc(M,8), *ac2 = calloc(M,8); tmp = calloc(3*N,8);
  for (long l = 0; l < M; l++) s[l] = am*gauss();
  if (!strcmp(law,"light")) memset(s+2*N, 0, 3*N*8);
  if (!strcmp(law,"mag")) for (long c = 0; c < N; c++) { double r = 0; for (int m = 0; m < 3; m++) r += s[m*N+c]*s[m*N+c]; r = 1/sqrt(r); for (int m = 0; m < 3; m++) s[m*N+c] *= r; }
  if (!strcmp(law,"two") && P[6] > 0) {           /* hot start: b fluctuates with rms P[6] on long waves, and turns (excess charge) at rate P[5] */
    memset(s+2*N, 0, 2*N*8); for (int w = 0; w < 200; w++) { int K[3]; do for (int d = 0; d < 3; d++) K[d] = (int)floor(U()*13)-6; while (K[0]*K[0]+K[1]*K[1]+K[2]*K[2] > 36); double A = gauss()*P[6]/sqrt(200), B = gauss()*P[6]/sqrt(200);
      EACH { double q = 2*M_PI*(K[0]*i+K[1]*j+K[2]*k)/n, C = cos(q), D = sin(q); s[2*N+ID(i,j,k)] += A*C-B*D; s[3*N+ID(i,j,k)] += A*D+B*C; } }
    for (long c = 0; c < N; c++) { v[2*N+c] = -P[5]*s[3*N+c]; v[3*N+c] = P[5]*s[2*N+c]; } }
  if (!strcmp(law,"gp") && P[4] > 0) {            /* closed start: long random waves (|K| <= P[4]) of mean density 1, no direction or phase preferred */
    memset(s,0,2*N*8); int L = (int)P[4]; double q = 0;
    for (int K0 = -L; K0 <= L; K0++) for (int K1 = -L; K1 <= L; K1++) for (int K2 = -L; K2 <= L; K2++) { if (K0*K0+K1*K1+K2*K2 > L*L) continue; double A = gauss(), B = gauss();
      EACH { double w = 2*M_PI*(K0*i+K1*j+K2*k)/n, C = cos(w), D = sin(w); s[ID(i,j,k)] += A*C-B*D; s[N+ID(i,j,k)] += A*D+B*C; } }
    for (long c = 0; c < N; c++) q += s[c]*s[c]+s[N+c]*s[N+c]; q = sqrt(N/q); for (long l = 0; l < 2*N; l++) s[l] *= q; }
  if (!strcmp(law,"gp") && nc == 4 && P[6] > 0) { double q = 0; for (long l = 2*N; l < 4*N; l++) q += s[l]*s[l]; q = sqrt(P[6]*N/q); for (long l = 2*N; l < 4*N; l++) s[l] *= q; }  /* second fluid: given mean amount, pure noise */
  if (getenv("INIT")) { FILE *fi = fopen(getenv("INIT"),"rb"); if (!fi || fread(s,8,M,fi) != (size_t)M) return 3; if (kind && fread(v,8,M,fi) != (size_t)M) memset(v,0,M*8); fclose(fi); } /* only for instrument checks, continuing and poking */
  char nm[600]; snprintf(nm,600,"%s.core",av[2]); FILE *fc = fopen(nm,"wb"); snprintf(nm,600,"%s.csv",av[2]); FILE *fe = fopen(nm,"w"); fprintf(fe,"t,norm,x1,x2\n");
  uint8_t *o = malloc(N); long ns = lrint(T/dt), e1 = lrint(ev/dt);
  for (long st = 0; st <= ns; st++) {
    if (st % e1 == 0) { double nr = 0, x1 = 0, x2 = 0, mean[3] = {0,0,0}; if (nc == 3) { for (int m = 0; m < 3; m++) for (long c = 0; c < N; c++) mean[m] += s[m*N+c]; double r = sqrt(mean[0]*mean[0]+mean[1]*mean[1]+mean[2]*mean[2]); x1 = r/N; for (int m = 0; m < 3; m++) mean[m] /= r+1e-30; }
      for (long c = 0; c < N; c++) { double g = 0, r;
        if (nc == 3) { r = 0; for (int m = 0; m < 3; m++) { r += s[m*N+c]*s[m*N+c]; g += mean[m]*s[m*N+c]; } g = .5*(1-g); nr += r; }
        else if (f == nem) { double a = s[c], b = s[N+c], d = s[2*N+c], e = s[3*N+c], w = s[4*N+c]; r = a*a+e*e+(a+e)*(a+e)+2*(b*b+d*d+w*w); nr += r; double q = (P[1]/sqrt(6)+sqrt(P[1]*P[1]/6-4*P[0]*P[2]))/(2*P[2]); g = 1-r/(q*q); }
        else { r = s[c]*s[c]+s[N+c]*s[N+c]; g = 1-r; nr += r; if (nc == 4) { x1 += s[2*N+c]*s[2*N+c]+s[3*N+c]*s[3*N+c]; x2 += s[2*N+c]*v[3*N+c]-s[3*N+c]*v[2*N+c]; } }
        o[c] = (uint8_t)fmin(255,fmax(0,200*g)); }
      if (!isfinite(nr)) { fprintf(stderr,"nonfinite t=%g\n",st*dt); return 4; }
      if (nc == 4) { x1 /= N; x2 /= N; } if (f == arrow_force) x2 = E4;
      fprintf(fe,"%g,%.8g,%.8g,%.8g\n",st*dt,nr/N,x1,x2); fflush(fe); fwrite(o,1,N,fc); fflush(fc); }
    if (st == ns) break;
    if (kind) { f(s,k1); for (long l = 0; l < M; l++) { double g = (f == two_force && l >= 2*N) ? 0 : damp; v[l] = (v[l]*(1-.5*g*dt)+dt*k1[l])/(1+.5*g*dt); s[l] += dt*v[l]; } }
    else { const double a[4] = {0,.5,.5,1}, w[4] = {1,2,2,1};
      for (int r = 0; r < 4; r++) { if (!r) f(s,k1); else { for (long l = 0; l < M; l++) t2[l] = s[l]+dt*a[r]*k1[l]; f(t2,k1); } for (long l = 0; l < M; l++) ac2[l] = (r ? ac2[l] : 0)+w[r]*k1[l]; }
      for (long l = 0; l < M; l++) s[l] += dt/6*ac2[l];
      if (f == mag) for (long c = 0; c < N; c++) { double r = 0; for (int m = 0; m < 3; m++) r += s[m*N+c]*s[m*N+c]; r = 1/sqrt(r); for (int m = 0; m < 3; m++) s[m*N+c] *= r; } }
  }
  snprintf(nm,600,"%s.final",av[2]); FILE *ff = fopen(nm,"wb"); fwrite(s,8,M,ff); if (kind) fwrite(v,8,M,ff); fclose(ff); fclose(fc); fclose(fe); return 0;
}
