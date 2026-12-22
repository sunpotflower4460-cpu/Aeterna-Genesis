/* Superfluid (Gross-Pitaevskii) with a thermal bath that moves at speed W along z ("wind").
 *
 *   i-part:    psi_t = -i F psi                    F = -1/2 lap + |psi|^2 - 1   (g = mu = 1)
 *   bath part:       - gamma (F psi + i W d_z psi)  (relaxation in the frame of the moving bath)
 *
 * Nearest-neighbour stencil, RK4, periodic. Nothing refers to vortices, rings, sizes or counts.
 * closed=1: a channel with closed ends, net mass flux zero. The pressure that does this appears as a
 * uniform phase A(t) on z-bonds: A = arg sum conj(psi_z) psi_{z+1}. closed=0: A = 0.
 * Wind schedule: W on [0, toff), 0 afterwards (linear ramps of length `ramp`).
 *
 * Measurement only (never fed back): plaquette phase windings -> oriented vortex lines -> closed curves.
 * usage: solver init.bin out nx ny nz dt gamma W toff ramp T every closed jet h
 * jet = 0: the same wind everywhere; jet > 0: wind only through a central channel, W exp(-r^2/2 jet^2).
 */
#include <complex.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef double complex C;
static int nx, ny, nz; static long N;
#define ID(i,j,k) (((long)(i)*ny+(j))*nz+(k))
static double gam, Wz, h = 1; /* h: grid spacing */ static double *prof; /* wind profile over (x,y), max 1 */ static C hop = 1.0;

static void rhs(const C *restrict p, C *restrict out) {
  C hp = conj(hop), hm = hop; /* bond z->z+1 carries exp(-iA) */
#pragma omp parallel for schedule(static)
  for (int i = 0; i < nx; i++) {
    int ip = i + 1 == nx ? 0 : i + 1, im = i ? i - 1 : nx - 1;
    for (int j = 0; j < ny; j++) {
      const C *c = p + ID(i, j, 0), *a = p + ID(ip, j, 0), *b = p + ID(im, j, 0);
      const C *d = p + ID(i, j + 1 == ny ? 0 : j + 1, 0), *e = p + ID(i, j ? j - 1 : ny - 1, 0);
      C *o = out + ID(i, j, 0); double wh = 0.5 / h * Wz * prof[(long)i * ny + j];
      for (int k = 0; k < nz; k++) {
        C u = c[k + 1 == nz ? 0 : k + 1] * hp, v = c[k ? k - 1 : nz - 1] * hm, q = c[k];
        double r = creal(q) * creal(q) + cimag(q) * cimag(q);
        C F = -0.5 / (h * h) * (a[k] + b[k] + d[k] + e[k] + u + v - 6 * q) + (r - 1) * q;
        C D = F + I * wh * (u - v);
        o[k] = (cimag(F) - I * creal(F)) - gam * D;
      }
    }
  }
}
static double ang(C a, C b) { return carg(b * conj(a)); }
/* energy, bath input power, mean density */
static void energy(const C *p, double *E, double *Pin, double *dens) {
  double e = 0, w = 0, m = 0; C hp = conj(hop), hm = hop;
#pragma omp parallel for reduction(+ : e, w, m)
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {
    C q = p[ID(i, j, k)], a = p[ID((i + 1) % nx, j, k)], d = p[ID(i, (j + 1) % ny, k)];
    C b = p[ID((i + nx - 1) % nx, j, k)], f = p[ID(i, (j + ny - 1) % ny, k)];
    C u = p[ID(i, j, (k + 1) % nz)] * hp, v = p[ID(i, j, (k + nz - 1) % nz)] * hm;
    double r = creal(q * conj(q)); m += r;
    e += 0.5 / (h * h) * (creal((a - q) * conj(a - q)) + creal((d - q) * conj(d - q)) + creal((u - q) * conj(u - q))) + 0.5 * (r - 1) * (r - 1);
    C F = -0.5 / (h * h) * (a + b + d + f + u + v - 6 * q) + (r - 1) * q;
    w += -2 * gam * creal(conj(F) * (I * 0.5 / h * Wz * prof[(long)i * ny + j] * (u - v)));
  }
  *E = e * h * h * h; *Pin = w * h * h * h; *dens = m / N;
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
  if (c != 16) { fprintf(stderr, "args\n"); return 2; }
  nx = atoi(v[3]); ny = atoi(v[4]); nz = atoi(v[5]); N = (long)nx * ny * nz;
  double dt = atof(v[6]); gam = atof(v[7]); double W = atof(v[8]), toff = atof(v[9]), ramp = atof(v[10]), T = atof(v[11]), every = atof(v[12]); int closed = atoi(v[13]); double jet = atof(v[14]); h = atof(v[15]);
  prof = malloc(sizeof(double) * nx * ny);
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { double a = i - nx / 2, b = j - ny / 2; prof[(long)i * ny + j] = jet > 0 ? exp(-(a * a + b * b) / (2 * jet * jet) * h * h) : 1; }
  C *p = malloc(N * sizeof(C)), *k1 = malloc(N * sizeof(C)), *s = malloc(N * sizeof(C)), *acc = malloc(N * sizeof(C));
  wf = malloc(3 * N); nxt = malloc(3 * N * sizeof(long)); seen = malloc(3 * N);
  FILE *f = fopen(v[1], "rb"); if (!f || fread(p, sizeof(C), N, f) != (size_t)N) return 3; fclose(f);
  char nm[600]; snprintf(nm, 600, "%s.lines", v[2]); FILE *fl = fopen(nm, "wb"); snprintf(nm, 600, "%s.csv", v[2]); FILE *fc = fopen(nm, "w");
  fprintf(fc, "t,E,Pin,dens,A,W\n"); long ns = lrint(T / dt), ev = lrint(every / dt); double A = 0;
  for (long n = 0; n <= ns; n++) {
    double t = n * dt, x = 1; if (t < ramp) x = t / ramp; if (t > toff) x = fmax(0, 1 - (t - toff) / ramp); Wz = W * x;
    if (closed) { double sr = 0, si = 0;
#pragma omp parallel for reduction(+ : sr, si)
      for (long l = 0; l < N; l++) { C q = conj(p[l]) * p[l % nz == nz - 1 ? l - nz + 1 : l + 1]; sr += creal(q); si += cimag(q); }
      double a = atan2(si, sr); A = a; hop = cexp(I * A); }
    if (n % ev == 0) { double E, P, d; energy(p, &E, &P, &d); if (!isfinite(E)) { fprintf(stderr, "nonfinite\n"); return 4; } fprintf(fc, "%g,%.8g,%.8g,%.8g,%.6g,%g\n", t, E, P, d, A, Wz); fflush(fc); lines(p, fl, t); }
    if (n == ns) break;
    const double cs[4] = {0, .5, .5, 1}, w[4] = {1, 2, 2, 1};
    for (int r = 0; r < 4; r++) {
      if (r == 0) rhs(p, k1);
      else {
#pragma omp parallel for
        for (long l = 0; l < N; l++) s[l] = p[l] + dt * cs[r] * k1[l];
        /* k1 is reused as the current slope */
        rhs(s, k1);
      }
#pragma omp parallel for
      for (long l = 0; l < N; l++) acc[l] = (r ? acc[l] : 0) + w[r] * k1[l];
    }
#pragma omp parallel for
    for (long l = 0; l < N; l++) p[l] += dt / 6 * acc[l];
  }
  snprintf(nm, 600, "%s.final", v[2]); f = fopen(nm, "wb"); fwrite(p, sizeof(C), N, f); fclose(f); fclose(fl); fclose(fc); return 0;
}
