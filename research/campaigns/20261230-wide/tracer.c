/* the line finder of 20261222-vortex-lineage/solver.c; only the winding of each plaquette is counted in a faster way (one angle per site). test_tracer.py compares the files it writes, byte for byte */
#include <complex.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef double complex C;
static int nx, ny, nz; static long N;
#define ID(i,j,k) (((long)(i)*ny+(j))*nz+(k))
static signed char *wf; static long *nxt; static char *seen;
static long wrapid(int i, int j, int k) { return ID((i + nx) % nx, (j + ny) % ny, (k + nz) % nz); }
static void lines(const C *p, FILE *fl, double t) {
  static double *ph = 0; static long pn = 0; if (pn != N) { free(ph); ph = malloc(sizeof(double) * N); pn = N; }
#pragma omp parallel for
  for (long l = 0; l < N; l++) ph[l] = atan2(cimag(p[l]), creal(p[l]));
#pragma omp parallel for
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {
    int i1 = i + 1 == nx ? 0 : i + 1, j1 = j + 1 == ny ? 0 : j + 1, k1 = k + 1 == nz ? 0 : k + 1; long c = ID(i, j, k);
    double q = ph[c], x = ph[ID(i1, j, k)], y = ph[ID(i, j1, k)], z = ph[ID(i, j, k1)], xy = ph[ID(i1, j1, k)], yz = ph[ID(i, j1, k1)], zx = ph[ID(i1, j, k1)];
    /* the four phase steps, each brought into (-pi, pi], sum to 2 pi w; the raw steps sum to 0, so w = -(number of turns taken off) */
#define TU(a, b) ((b) - (a) > M_PI ? 1 : (b) - (a) < -M_PI ? -1 : 0)
    wf[3 * c + 0] = (signed char)-(TU(q, y) + TU(y, yz) + TU(yz, z) + TU(z, q));
    wf[3 * c + 1] = (signed char)-(TU(q, z) + TU(z, zx) + TU(zx, x) + TU(x, q));
    wf[3 * c + 2] = (signed char)-(TU(q, x) + TU(x, xy) + TU(xy, y) + TU(y, q));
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
int trace(const double *a, int n, const char *path, double t) {
  if (nx != n) { free(wf); free(nxt); free(seen); nx = ny = nz = n; N = (long)n * n * n; wf = malloc(3 * N); nxt = malloc(3 * N * sizeof(long)); seen = malloc(3 * N); }
  FILE *f = fopen(path, "wb"); if (!f) return 1; lines((const C *)a, f, t); fclose(f); return 0; }
