/* Two superfluids that do not mix. Fluid 1 fills space and touches a warm bath streaming along z (wind W).
 * Fluid 2 (the drop) obeys the same law. Its warm cloud has its own chemical potential m2, so atoms can condense onto the
 * drop or evaporate from it (gamma2 = 0: no exchange, the amount is conserved, as in 20261222-filled-rings).
 *   F1 = -1/2 lap p + (|p|^2 + G|q|^2 - 1) p      p_t = -i F1 - gamma (F1 + i W d_z p)
 *   F2 = -1/2 lap q + (|q|^2 + G|p|^2 - 1) q      q_t = -i F2 - gamma2 (F2 + (1 - m2) q + i W2 d_z q)     (the -1 in -i F2 only sets the zero of phase)
 * G > 1: they repel each other more than themselves, so they separate.
 * Nothing refers to rings, sizes, counts or division. Net flow is held at zero by a pressure gradient A: closed=1 on fluid 1 only,
 * closed=2 on both (same mass, same density, so the same force per atom; zero is then the flow of both together).
 * usage: solver init.bin(p then q) out nx ny nz dt gamma W toff ramp T every closed G keep_every h gamma2 m2 W2 toff_feed
 * after toff_feed the cloud of fluid 2 has m2 = 1 (flat-surface balance: neither feeds nor starves a flat wall).
 */
#include <complex.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef double complex C;
static int nx, ny, nz; static long N;
#define ID(i,j,k) (((long)(i)*ny+(j))*nz+(k))
static double gam, Wz, G, h = 1; /* h: grid spacing */ static C hop = 1.0, hop2 = 1.0; static double g2 = 0, m2 = 1, Wz2 = 0;

static void rhs(const C *restrict p, C *restrict out) {
  C hp = conj(hop), hm = hop; C hq = conj(hop2), hr = hop2; const C *Q = p + N; double wh2 = 0.5 * Wz2 / h, wh = 0.5 * Wz / h, ih = 0.5 / (h * h);
#pragma omp parallel for schedule(static)
  for (int i = 0; i < nx; i++) {
    long ip = i + 1 == nx ? 0 : i + 1, im = i ? i - 1 : nx - 1;
    for (int j = 0; j < ny; j++) {
      long c = ID(i, j, 0), a = ID(ip, j, 0), b = ID(im, j, 0), d = ID(i, j + 1 == ny ? 0 : j + 1, 0), e = ID(i, j ? j - 1 : ny - 1, 0);
      for (int k = 0; k < nz; k++) {
        long K = k + 1 == nz ? 0 : k + 1, M = k ? k - 1 : nz - 1;
        C u = p[c + K] * hp, v = p[c + M] * hm, x = p[c + k], y = Q[c + k];
        double r1 = creal(x) * creal(x) + cimag(x) * cimag(x), r2 = creal(y) * creal(y) + cimag(y) * cimag(y);
        C F = -ih * (p[a + k] + p[b + k] + p[d + k] + p[e + k] + u + v - 6 * x) + (r1 + G * r2 - 1) * x;
        C D = F + I * wh * (u - v);
        out[c + k] = (cimag(F) - I * creal(F)) - gam * D;
        C H = -ih * (Q[a + k] + Q[b + k] + Q[d + k] + Q[e + k] + Q[c + K] * hq + Q[c + M] * hr - 6 * y) + (r2 + G * r1 - 1) * y;
        out[N + c + k] = (cimag(H) - I * creal(H)) - g2 * (H + (1 - m2) * y + I * wh2 * (Q[c + K] * hq - Q[c + M] * hr));
      }
    }
  }
}
static double ang(C a, C b) { return carg(b * conj(a)); }
static void energy(const C *p, double *E, double *n1, double *n2) {
  double e = 0, m = 0, w = 0; C hp = conj(hop);
#pragma omp parallel for reduction(+ : e, w, m)
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {
    double r[2];
    for (int s = 0; s < 2; s++) { const C *P = p + s * N; C q = P[ID(i, j, k)], a = P[ID((i + 1) % nx, j, k)], d = P[ID(i, (j + 1) % ny, k)], u = P[ID(i, j, (k + 1) % nz)] * (s ? conj(hop2) : hp);
      r[s] = creal(q * conj(q)); e += 0.5 / (h * h) * (creal((a - q) * conj(a - q)) + creal((d - q) * conj(d - q)) + creal((u - q) * conj(u - q))); }
    e += 0.5 * (r[0] - 1) * (r[0] - 1) + 0.5 * r[1] * r[1] + G * r[0] * r[1]; m += r[0]; w += r[1];
  }
  *E = e * h * h * h; *n1 = m / N; *n2 = w * h * h * h;
}
/* ---- vortex lines: face f=3*cell+dir pierced along +dir by w. line goes cell(c-dir)->cell(c) */
static signed char *wf; static long *nxt; static char *seen;
static long wrapid(int i, int j, int k) { return ID((i + nx) % nx, (j + ny) % ny, (k + nz) % nz); }
static void lines(const C *p, FILE *fl, double t) {
#pragma omp parallel for
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {
    C q = p[ID(i, j, k)], x = p[ID((i + 1) % nx, j, k)], y = p[ID(i, (j + 1) % ny, k)], z = p[ID(i, j, (k + 1) % nz)];
    C xy = p[ID((i + 1) % nx, (j + 1) % ny, k)], yz = p[ID(i, (j + 1) % ny, (k + 1) % nz)], zx = p[ID((i + 1) % nx, j, (k + 1) % nz)];
    double s = 2 * M_PI; long c = ID(i, j, k);
    wf[3 * c + 0] = (signed char)lrint((ang(q, y) + ang(y, yz) + ang(yz, z) + ang(z, q)) / s);
    wf[3 * c + 1] = (signed char)lrint((ang(q, z) + ang(z, zx) + ang(zx, x) + ang(x, q)) / s);
    wf[3 * c + 2] = (signed char)lrint((ang(q, x) + ang(x, xy) + ang(xy, y) + ang(y, q)) / s);
  }
  /* face with normal x at site c (square y,z) separates dual cells (i-1) and (i). */
  long amb = 0;
  for (long f = 0; f < 3 * N; f++) { nxt[f] = -1; seen[f] = 0; }
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {
    long c = ID(i, j, k), hi[3] = {wrapid(i + 1, j, k), wrapid(i, j + 1, k), wrapid(i, j, k + 1)};
    long in[6], ou[6]; int ni = 0, no = 0, din[6], dou[6];
    for (int d = 0; d < 3; d++) {
      int a = wf[3 * c + d], b = wf[3 * hi[d] + d];
      if (a > 0) { in[ni] = 3 * c + d; din[ni++] = d; } else if (a < 0) { ou[no] = 3 * c + d; dou[no++] = d; }
      if (b > 0) { ou[no] = 3 * hi[d] + d; dou[no++] = d + 3; } else if (b < 0) { in[ni] = 3 * hi[d] + d; din[ni++] = d + 3; }
    }
    if (ni > 1) amb++;
    for (int a = 0; a < ni; a++) { /* two lines in one cell: straightest continuation first; fixed rule */
      int best = -1; for (int b = 0; b < no; b++) if (ou[b] >= 0 && (best < 0 || (din[a] % 3 == dou[b] % 3))) best = b;
      if (best >= 0) { nxt[in[a]] = ou[best]; ou[best] = -1; }
    }
  }
  static float *pt = 0; if (!pt) pt = malloc(sizeof(float) * 3 * 3 * N);
  int nl = 0; long pos0 = ftell(fl); int hdr[2] = {0, (int)amb}; float tf = (float)t;
  fwrite(&tf, 4, 1, fl); fwrite(hdr, 4, 2, fl);
  for (long f0 = 0; f0 < 3 * N; f0++) {
    if (!wf[f0] || seen[f0]) continue;
    long f = f0; int n = 0; double X[3], first[3], prev[3]; int closed = 0;
    while (f >= 0 && !seen[f]) {
      seen[f] = 1; long c = f / 3; int d = f % 3; int k = c % nz, j = (c / nz) % ny, i = c / nz / ny;
      double q[3] = {i + (d != 0) * .5, j + (d != 1) * .5, k + (d != 2) * .5}; int L[3] = {nx, ny, nz};
      for (int a = 0; a < 3; a++) { X[a] = n ? prev[a] + remainder(q[a] - prev[a], L[a]) : q[a]; if (!n) first[a] = X[a]; prev[a] = X[a]; pt[3 * n + a] = X[a]; }
      n++; f = nxt[f]; if (f == f0) { closed = 1; break; }
    }
    /* wrap vector: end -> start displacement in the unfolded space */
    int L[3] = {nx, ny, nz}, wr[3]; 
    for (int a = 0; a < 3; a++) { double e = prev[a] + remainder(first[a] - prev[a], L[a]); wr[a] = (int)lrint((e - first[a]) / L[a]); }
    int h[5] = {n, closed, wr[0], wr[1], wr[2]}; fwrite(h, 4, 5, fl); fwrite(pt, 4, 3 * n, fl); nl++;
  }
  long end = ftell(fl); fseek(fl, pos0 + 4, SEEK_SET); fwrite(&nl, 4, 1, fl); fseek(fl, end, SEEK_SET); fflush(fl);
}
int main(int c, char **v) {
  if (c != 21) { fprintf(stderr, "args\n"); return 2; }
  nx = atoi(v[3]); ny = atoi(v[4]); nz = atoi(v[5]); N = (long)nx * ny * nz;
  double dt = atof(v[6]); gam = atof(v[7]); double W = atof(v[8]), toff = atof(v[9]), ramp = atof(v[10]), T = atof(v[11]), every = atof(v[12]); int closed = atoi(v[13]); G = atof(v[14]); double kev = atof(v[15]); h = atof(v[16]); g2 = atof(v[17]); double mf = atof(v[18]), W2 = atof(v[19]), tf2 = atof(v[20]);
  C *p = malloc(2 * N * sizeof(C)), *k1 = malloc(2 * N * sizeof(C)), *s = malloc(2 * N * sizeof(C)), *acc = malloc(2 * N * sizeof(C));
  wf = malloc(3 * N); nxt = malloc(3 * N * sizeof(long)); seen = malloc(3 * N);
  FILE *f = fopen(v[1], "rb"); if (!f || fread(p, sizeof(C), 2 * N, f) != (size_t)(2 * N)) return 3; fclose(f);
  char nm[600]; snprintf(nm, 600, "%s.lines", v[2]); FILE *fl = fopen(nm, "wb"); snprintf(nm, 600, "%s.csv", v[2]); FILE *fc = fopen(nm, "w");
  fprintf(fc, "t,E,n1,N2,A,W\n"); long ns = lrint(T / dt), ev = lrint(every / dt); double A = 0; FILE *fr = 0;
  for (long n = 0; n <= ns; n++) {
    double t = n * dt, x = 1; if (t < ramp) x = t / ramp; if (t > toff) x = fmax(0, 1 - (t - toff) / ramp); Wz = W * x; Wz2 = W2 * x; m2 = t > tf2 ? 1 : mf;
    if (closed) { double sr = 0, si = 0;
#pragma omp parallel for reduction(+ : sr, si)
      for (long l = 0; l < (closed == 2 ? 2 : 1) * N; l++) { C q = conj(p[l]) * p[l % nz == nz - 1 ? l - nz + 1 : l + 1]; sr += creal(q); si += cimag(q); }
      double a = atan2(si, sr); A = a; hop = cexp(I * A); if (closed == 2) hop2 = hop; }
    if (n % ev == 0) { double E, P, d; energy(p, &E, &P, &d); if (!isfinite(E)) { fprintf(stderr, "nonfinite\n"); return 4; } fprintf(fc, "%g,%.8g,%.8g,%.8g,%.6g,%g\n", t, E, P, d, A, Wz); fflush(fc); lines(p, fl, t); }
    if (kev > 0 && n % lrint(kev / dt) == 0) { /* both densities, for the shape measurements */
      static float *o = 0; if (!o) { o = malloc(8 * N); snprintf(nm, 600, "%s.rho", v[2]); fr = fopen(nm, "wb"); }
      for (long l = 0; l < 2 * N; l++) o[l] = creal(p[l]) * creal(p[l]) + cimag(p[l]) * cimag(p[l]);
      fwrite(o, 4, 2 * N, fr); fflush(fr); }
    if (n == ns) break;
    const double cs[4] = {0, .5, .5, 1}, w[4] = {1, 2, 2, 1};
    for (int r = 0; r < 4; r++) {
      if (r == 0) rhs(p, k1);
      else {
#pragma omp parallel for
        for (long l = 0; l < 2 * N; l++) s[l] = p[l] + dt * cs[r] * k1[l];
        /* k1 is reused as the current slope */
        rhs(s, k1);
      }
#pragma omp parallel for
      for (long l = 0; l < 2 * N; l++) acc[l] = (r ? acc[l] : 0) + w[r] * k1[l];
    }
#pragma omp parallel for
    for (long l = 0; l < 2 * N; l++) p[l] += dt / 6 * acc[l];
  }
  snprintf(nm, 600, "%s.final", v[2]); f = fopen(nm, "wb"); fwrite(p, sizeof(C), 2 * N, f); fclose(f); fclose(fl); fclose(fc); return 0;
}
