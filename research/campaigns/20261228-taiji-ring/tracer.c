/* the line finder of 20261222-vortex-lineage/solver.c, unchanged, called on one field: trace(field, n, path, t) writes one frame */
#define main solver_main
#include "../20261222-vortex-lineage/solver.c"
int trace(const double *a, int n, const char *path, double t) {
  if (nx != n) { free(wf); free(nxt); free(seen); nx = ny = nz = n; N = (long)n * n * n; wf = malloc(3 * N); nxt = malloc(3 * N * sizeof(long)); seen = malloc(3 * N); }
  FILE *f = fopen(path, "wb"); if (!f) return 1; lines((const C *)a, f, t); fclose(f); return 0; }
