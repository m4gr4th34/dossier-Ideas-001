/* paper91.c: real things on a real table, for the film of idea 91. Triangles, one shadowed key light with leaf shadows moving in it, a soft sky with
   contact shade read from a height map, four visibility samples a pixel, lens blur, and a film-like finish. Everything is opaque: near things hide far things. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define NV 12            /* x y z  nx ny nz  u v  r g b  mark */
#define NM 12            /* tex, r g b, spec, rough, metal, through, emit, castless, - , - */
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float mx(float a, float b) { return a > b ? a : b; }
static inline float mn(float a, float b) { return a < b ? a : b; }
typedef struct { const unsigned char* d; int w, h; } Mip;
typedef struct { Mip m[13]; int n; } Tex;
static Tex TX[64];
void settex(int i, int level, const unsigned char* d, int w, int h, int n) { TX[i].m[level].d = d; TX[i].m[level].w = w; TX[i].m[level].h = h; TX[i].n = n; }
static inline void bil(const Mip* m, float u, float v, float* o) {
  float x = u * m->w - 0.5f, y = v * m->h - 0.5f; float fx0 = floorf(x), fy0 = floorf(y); int ix = (int)fx0, iy = (int)fy0; float fx = x - fx0, fy = y - fy0;
  int x0 = ix % m->w, y0 = iy % m->h; if (x0 < 0) x0 += m->w; if (y0 < 0) y0 += m->h; int x1 = x0 + 1 == m->w ? 0 : x0 + 1, y1 = y0 + 1 == m->h ? 0 : y0 + 1;
  const unsigned char *a = m->d + 4 * (y0 * m->w + x0), *b = m->d + 4 * (y0 * m->w + x1), *c = m->d + 4 * (y1 * m->w + x0), *d = m->d + 4 * (y1 * m->w + x1);
  float w0 = (1 - fx) * (1 - fy), w1 = fx * (1 - fy), w2 = (1 - fx) * fy, w3 = fx * fy; for (int k = 0; k < 4; k++) o[k] = (a[k] * w0 + b[k] * w1 + c[k] * w2 + d[k] * w3) * (1 / 255.0f); }
static void tex(int i, float u, float v, float lod, float* o) { Tex* t = &TX[i]; lod = cl(lod, 0, t->n - 1.001f); int l = (int)lod; float f = lod - l, a[4], b[4]; bil(&t->m[l], u, v, a); if (f > 0.02f) { bil(&t->m[l + 1], u, v, b); for (int k = 0; k < 4; k++) a[k] += (b[k] - a[k]) * f; } for (int k = 0; k < 3; k++) o[k] = a[k] * a[k]; o[3] = a[3]; }
/* a map seen from a light (q = 1/distance) or from above (q = height): keeps the largest q. fr: origin 3, axes 9 (right, up, forward), focal (0 = flat), scale, shift of q */
static void mapxy(const float* p, const float* fr, int N, float* X, float* Y, float* q) {
  float d0 = p[0] - fr[0], d1 = p[1] - fr[1], d2 = p[2] - fr[2]; float a = d0 * fr[3] + d1 * fr[4] + d2 * fr[5], b = d0 * fr[6] + d1 * fr[7] + d2 * fr[8], c = d0 * fr[9] + d1 * fr[10] + d2 * fr[11];
  if (fr[12] > 0) { c = mx(c, 0.05f); *q = 1 / c; *X = (0.5f + 0.5f * fr[12] * a / c) * N; *Y = (0.5f - 0.5f * fr[12] * b / c) * N; } else { *q = c; *X = (0.5f + a / fr[13]) * N; *Y = (0.5f - b / fr[13]) * N; } }
void depthmap(const float* V, int nv, const int* T, int nt, const float* M, const float* fr, int N, float* out, float bg) {
  float* S = malloc(sizeof(float) * 3 * nv);
  #pragma omp parallel for
  for (int i = 0; i < nv; i++) mapxy(V + NV * i, fr, N, S + 3 * i, S + 3 * i + 1, S + 3 * i + 2);
  #pragma omp parallel for schedule(static, 1)
  for (int b = 0; b < 32; b++) { int r0 = b * N / 32, r1 = (b + 1) * N / 32; for (int i = r0 * N; i < r1 * N; i++) out[i] = bg;
    for (int k = 0; k < nt; k++) { if (M[NM * T[4 * k + 3] + 9] > 0.5f) continue; const float *A = S + 3 * T[4 * k], *B = S + 3 * T[4 * k + 1], *C = S + 3 * T[4 * k + 2]; if (fr[12] > 0 && (A[2] > 19.9f || B[2] > 19.9f || C[2] > 19.9f)) continue;      /* behind the lamp */ float y0 = mn(A[1], mn(B[1], C[1])), y1 = mx(A[1], mx(B[1], C[1])); int ya = (int)ceilf(y0 - 0.5f), yb = (int)floorf(y1 - 0.5f); if (ya < r0) ya = r0; if (yb >= r1) yb = r1 - 1; if (ya > yb) continue;
      float ar = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1]); if (fabsf(ar) < 1e-9f) continue; float ia = 1 / ar; float gx = ((B[2] - A[2]) * (C[1] - A[1]) - (C[2] - A[2]) * (B[1] - A[1])) * ia, gy = ((C[2] - A[2]) * (B[0] - A[0]) - (B[2] - A[2]) * (C[0] - A[0])) * ia;
      const float* P[3] = {A, B, C}; for (int y = ya; y <= yb; y++) { float yy = y + 0.5f, xl = 1e9f, xr = -1e9f; for (int e = 0; e < 3; e++) { const float *p = P[e], *q = P[(e + 1) % 3]; if ((p[1] <= yy) != (q[1] <= yy)) { float x = p[0] + (q[0] - p[0]) * (yy - p[1]) / (q[1] - p[1]); xl = mn(xl, x); xr = mx(xr, x); } }
        int xa = (int)ceilf(xl - 0.5f), xb = (int)floorf(xr - 0.5f); if (xa < 0) xa = 0; if (xb >= N) xb = N - 1; float z = A[2] + gx * (0.5f - A[0]) + gy * (yy - A[1]); float* o = out + y * N; for (int x = xa; x <= xb; x++) { float v = z + gx * x; o[x] = v > o[x] ? v : o[x]; } } } }
  free(S); }
typedef struct { float X[3], Y[3], W[3], ia, gx, gy, c; float y0, y1; float a[3][NV]; int mat; } Tri;
static float VG[64][2]; static int vg = 0;
typedef struct { const float *V, *M, *cam, *L; const float *sm, *hm; int SN, HN; const float* gob; int GN; } Sc;
/* L: key frame 0..13 (see mapxy), 14 key colour 3, 17 cone inner, 18 cone outer, 19 light radius, 20 sky colour 3, 23 bounce colour 3, 26 gobo strength, 27 gobo scale, 28 29 gobo shift, 30.. height frame 14, 44 contact radius, 45 contact strength, 46 mark colour 3, 49 mark glow, 50 window gloss, 51 gobo turn, 52 pool centre 3, 55 pool inner, 56 pool outer, 57 pool floor */
static float gobo(const Sc* S, float u, float v) { const float* L = S->L; float c = cosf(L[51]), s = sinf(L[51]); float x = (u * c - v * s) * L[27] + L[28], y = (u * s + v * c) * L[27] + L[29]; x = (x - floorf(x)) * S->GN; y = (y - floorf(y)) * S->GN; int x0 = (int)x, y0 = (int)y; float fx = x - x0, fy = y - y0; x0 %= S->GN; y0 %= S->GN; int x1 = (x0 + 1) % S->GN, y1 = (y0 + 1) % S->GN; const float* g = S->gob; int N = S->GN; return (g[y0 * N + x0] * (1 - fx) + g[y0 * N + x1] * fx) * (1 - fy) + (g[y1 * N + x0] * (1 - fx) + g[y1 * N + x1] * fx) * fy; }
static float shadow(const Sc* S, float X, float Y, float q, float slope) {
  const float* L = S->L; int N = S->SN; const float* m = S->sm; float bias = q * (1 + 0.004f + 0.010f * slope); float R = L[19] * N * 0.5f * L[12]; /* light size in map units at distance 1 */
  float sr = cl(R * q * 0.55f, 2, 46), sum = 0; int nb = 0; for (int k = 0; k < 20; k++) { int x = (int)(X + VG[k * 2][0] * sr), y = (int)(Y + VG[k * 2][1] * sr); if (x < 0 || y < 0 || x >= N || y >= N) continue; float d = m[y * N + x]; if (d > bias) { sum += d; nb++; } }
  if (!nb) return 1; float db = sum / nb; float pen = cl(R * (db - q) / 1.0f, 1.2f, 46); if (nb == 20 && pen < sr * 0.5f) return 0; float lit = 0; int n = pen < 4 ? 14 : 30; float st = pen < 4 ? 1 : 1;
  for (int k = 0; k < n; k++) { int kk = pen < 4 ? k * 2 : k; float x = X + VG[kk][0] * pen * st - 0.5f, y = Y + VG[kk][1] * pen * st - 0.5f; int x0 = (int)x, y0 = (int)y; if (x < 0 || y < 0 || x0 >= N - 1 || y0 >= N - 1) { lit += 1; continue; } float fx = x - x0, fy = y - y0; const float* p = m + y0 * N + x0; lit += ((p[0] <= bias) * (1 - fx) + (p[1] <= bias) * fx) * (1 - fy) + ((p[N] <= bias) * (1 - fx) + (p[N + 1] <= bias) * fx) * fy; }
  return lit / n; }
typedef struct { int id; float vis, tv, occ; } Lc;      /* shadow and contact shade, shared by the four pixels of a small square */
static void shade(const Sc* S, const Tri* t, float sx, float sy, float* out, Lc* lc) {
  const float* L = S->L; float w[3]; float dx = sx - t->X[0], dy = sy - t->Y[0]; float l1 = (dx * (t->Y[2] - t->Y[0]) - dy * (t->X[2] - t->X[0])) * t->ia, l2 = (dy * (t->X[1] - t->X[0]) - dx * (t->Y[1] - t->Y[0])) * t->ia, l0 = 1 - l1 - l2; 
  float iw = l0 * t->W[0] + l1 * t->W[1] + l2 * t->W[2]; float q = 1 / iw; w[0] = l0 * t->W[0] * q; w[1] = l1 * t->W[1] * q; w[2] = l2 * t->W[2] * q; float a[NV]; for (int k = 0; k < NV; k++) a[k] = w[0] * t->a[0][k] + w[1] * t->a[1][k] + w[2] * t->a[2][k];
  const float* M = S->M + NM * t->mat; float inkf = 1; float kd[3] = {M[1] * a[8], M[2] * a[9], M[3] * a[10]}, mark = 0;
  if (M[8] > 0) { for (int k = 0; k < 3; k++) out[k] = kd[k] * M[8]; out[3] = iw; return; }
  float al1x = (t->Y[2] - t->Y[0]) * t->ia, al2x = -(t->Y[1] - t->Y[0]) * t->ia, al1y = -(t->X[2] - t->X[0]) * t->ia, al2y = (t->X[1] - t->X[0]) * t->ia;
  if (M[0] >= 0) { int ti = (int)M[0]; float d[4]; for (int c = 0; c < 2; c++) { float A = (c ? al1y : al1x) * t->W[1], B = (c ? al2y : al2x) * t->W[2], C = -((c ? al1y : al1x) + (c ? al2y : al2x)) * t->W[0], g = A + B + C; for (int k = 0; k < 2; k++) d[c * 2 + k] = (C * (t->a[0][6 + k] - a[6 + k]) + A * (t->a[1][6 + k] - a[6 + k]) + B * (t->a[2][6 + k] - a[6 + k])) * q; (void)g; }
    float W_ = TX[ti].m[0].w, H_ = TX[ti].m[0].h; float e1 = sqrtf(d[0] * d[0] * W_ * W_ + d[1] * d[1] * H_ * H_), e2 = sqrtf(d[2] * d[2] * W_ * W_ + d[3] * d[3] * H_ * H_), lo = mn(e1, e2), hi = mx(e1, e2); float lod = log2f(mx(0.6f * powf(lo, 0.45f) * powf(hi, 0.55f) + 0.15f * hi, 1e-4f)); float o[4]; 
    if (hi > 1.8f * lo && hi > 1) { float o2[4]; float* ax = e1 > e2 ? d : d + 2; tex(ti, a[6] - ax[0] * 0.25f, a[7] - ax[1] * 0.25f, lod - 0.5f, o); tex(ti, a[6] + ax[0] * 0.25f, a[7] + ax[1] * 0.25f, lod - 0.5f, o2); for (int k = 0; k < 4; k++) o[k] = 0.5f * (o[k] + o2[k]); } else tex(ti, a[6], a[7], lod, o);
    for (int k = 0; k < 3; k++) kd[k] *= o[k]; mark = o[3] * a[11]; } else mark = a[11];
  if (mark > 0) { inkf = 0.06f + 0.94f * mn(1, kd[1] * 1.6f); float m1 = mn(mark, 1); for (int k = 0; k < 3; k++) kd[k] += (L[46 + k] * 0.50f * inkf - kd[k]) * m1; }
  float nx = a[3], ny = a[4], nz = a[5], il = 1 / sqrtf(nx * nx + ny * ny + nz * nz + 1e-12f); nx *= il; ny *= il; nz *= il; float vx = S->cam[0] - a[0], vy = S->cam[1] - a[1], vz = S->cam[2] - a[2]; il = 1 / sqrtf(vx * vx + vy * vy + vz * vz); vx *= il; vy *= il; vz *= il;
  float nv = nx * vx + ny * vy + nz * vz; if (nv < 0) { nx = -nx; ny = -ny; nz = -nz; nv = -nv; }
  float lx = L[0] - a[0], ly = L[1] - a[1], lz = L[2] - a[2]; float d2 = lx * lx + ly * ly + lz * lz; il = 1 / sqrtf(d2); lx *= il; ly *= il; lz *= il; float nl = nx * lx + ny * ly + nz * lz; float X, Y, qq; mapxy(a, L, S->SN, &X, &Y, &qq);
  float ca = -(lx * L[9] + ly * L[10] + lz * L[11]); float cone = ss(L[18], L[17], ca); if (L[58] > 0) { float wx = fabsf(X / S->SN * 2 - 1), wy = fabsf(Y / S->SN * 2 - 1), e = L[59]; float p = ss(0.86f + e, 0.86f - e, wx) * ss(0.86f + e, 0.86f - e, wy); float mu = L[60]; p *= 1 - 0.85f * ss(mu + e, mu * 0.3f, wx); p *= 1 - 0.85f * ss(mu + e, mu * 0.3f, fabsf(wy - 0.30f)); cone = cone > 0 || p > 0 ? p : 0; } float key = 0, tr = 0; float gg = 1; int part = 0;
  if (lc->vis < 0) { float sh = 0; if (cone > 0.002f) { sh = shadow(S, X, Y, qq, sqrtf(mx(0, 1 - nl * nl)) / mx(0.15f, fabsf(nl))); if (L[26] > 0 && (sh > 0 || M[7] > 0)) gg = 1 - L[26] * (1 - gobo(S, X / S->SN, Y / S->SN)); } lc->vis = cone * gg * sh; lc->tv = cone * gg * (0.35f + 0.65f * sh); part = sh > 0.01f && sh < 0.99f; }
  key = lc->vis * mx(nl, 0); tr = M[7] * lc->tv * mx(-nl, 0);
  /* contact shade and sky from the height map */
  float hx, hy, hz; const float* H = L + 30; mapxy(a, H, S->HN, &hx, &hy, &hz); float up = nx * H[9] + ny * H[10] + nz * H[11]; float nu = (nx * H[3] + ny * H[4] + nz * H[5]), nw = -(nx * H[6] + ny * H[7] + nz * H[8]); float R = L[44], px = S->HN / H[13], occ = 0, wt = 0;
  if (lc->occ < 0) { for (int k = 0; k < 18; k++) { float ux = VG[k + 34][0], uy = VG[k + 34][1], r = sqrtf(ux * ux + uy * uy); float s_ = nu * ux + nw * uy; float ww = 1 - up * up; float wgt = 1 + 1.6f * ww * s_ / (r + 1e-3f); if (wgt < 0) wgt = 0; float x = hx + ux * R * px + nu * 1.5f, y = hy + uy * R * px + nw * 1.5f; int ix = (int)x, iy = (int)y; float h; if (ix < 0 || iy < 0 || ix >= S->HN - 1 || iy >= S->HN - 1) h = hz; else { float fx = x - ix, fy = y - iy; const float* p = S->hm + iy * S->HN + ix; h = (p[0] * (1 - fx) + p[1] * fx) * (1 - fy) + (p[S->HN] * (1 - fx) + p[S->HN + 1] * fx) * fy; }
    float e = (h - hz) / (r * R + 0.02f * R); occ += wgt * cl(e * 0.9f - 0.05f, 0, 1); wt += wgt; }
    lc->occ = occ / mx(wt, 1e-3f); }
  float ao = 1 - L[45] * lc->occ; ao = mx(ao, 0.04f); float sky = (0.5f + 0.5f * up) * ao, bn = (0.5f - 0.5f * up * 0.8f) * (0.35f + 0.65f * ao);
  float pool = 1; if (L[56] > 0) { float e0 = a[0] - L[52], e1 = a[1] - L[53], e2 = a[2] - L[54]; pool = L[57] + (1 - L[57]) * ss(L[56], L[55], sqrtf(e0 * e0 + e1 * e1 + e2 * e2)); }
  float hxv = lx + vx, hyv = ly + vy, hzv = lz + vz; il = 1 / sqrtf(hxv * hxv + hyv * hyv + hzv * hzv); float nh = mx(0, (nx * hxv + ny * hyv + nz * hzv) * il), ro = M[5], a2 = ro * ro * ro * ro; float dd = nh * nh * (a2 - 1) + 1; float D = a2 / (3.1416f * dd * dd) * 0.25f; float fr = powf(1 - nv, 5); float sp = M[4] + (1 - M[4]) * fr * (M[4] > 0 ? 0.7f * (1 - ro) : 0);
  float vsh = nl > 0 ? key / mx(nl, 0.05f) * ss(0, 0.15f, nl) : 0; if (part) lc->vis = -1;      /* at the edge of a shadow every pixel looks for itself */
  float rx = 2 * nv * nx - vx, ry = 2 * nv * ny - vy, rz = 2 * nv * nz - vz; float ru = rx * H[9] + ry * H[10] + rz * H[11], rl = -(rx * L[9] + ry * L[10] + rz * L[11]); float env = 0.10f + 0.55f * ss(-0.2f, 1.0f, ru) + L[50] * ss(0.80f - 0.5f * ro, 0.97f, rl) ; 
  for (int k = 0; k < 3; k++) { float lk = L[14 + k]; float df = kd[k] * (lk * (key + tr * (k == 0 ? 1.0f : k == 1 ? 0.78f : 0.52f)) + L[20 + k] * sky + L[23 + k] * bn); float sc = M[6] > 0.5f ? kd[k] : 1; float s_ = sc * (sp * vsh * lk * mn(D, 12) + (M[6] > 0.5f ? 0.85f : sp) * env * (L[20 + k] * 1.6f + lk * 0.10f) * (0.25f + 0.75f * ao)); if (M[6] > 0.5f) df *= 0.25f; out[k] = (df + s_) * pool; if (mark > 0) out[k] += L[46 + k] * L[49] * mark * inkf * (0.35f + 0.65f * ao); }
  out[3] = iw; }
void render(const float* V, int nv, const int* T, int nt, const float* M, const float* cam, const float* L, const float* sm, int SN, const float* hm, int HN, const float* gob, int GN, int W, int H, int x0, int y0, int x1, int y1, float* out, const float* bgc) {
  if (!vg) { for (int k = 0; k < 34; k++) { float r = sqrtf((k + 0.5f) / 34), a = k * 2.39996f; VG[k][0] = r * cosf(a); VG[k][1] = r * sinf(a); } for (int k = 0; k < 30; k++) { float r = (k + 0.7f) / 18, a = k * 2.39996f + 0.4f; VG[34 + k][0] = r * cosf(a); VG[34 + k][1] = r * sinf(a); } vg = 1; }
  Sc S = {V, M, cam, L, sm, hm, SN, HN, gob, GN}; float* Q = malloc(sizeof(float) * 3 * nv); const float *R = cam + 3, *U = cam + 6, *F = cam + 9; float f = cam[12], cx = cam[13], cy = cam[14], zn = 0.06f;
  #pragma omp parallel for
  for (int i = 0; i < nv; i++) { const float* p = V + NV * i; float a = p[0] - cam[0], b = p[1] - cam[1], c = p[2] - cam[2]; Q[3 * i] = a * R[0] + b * R[1] + c * R[2]; Q[3 * i + 1] = a * U[0] + b * U[1] + c * U[2]; Q[3 * i + 2] = a * F[0] + b * F[1] + c * F[2]; }
  Tri* TT = malloc(sizeof(Tri) * (2 * nt + 4)); int n = 0;
  for (int k = 0; k < nt; k++) { int id[3] = {T[4 * k], T[4 * k + 1], T[4 * k + 2]}; float z[3]; int in = 0; for (int e = 0; e < 3; e++) { z[e] = Q[3 * id[e] + 2]; in += z[e] > zn; } if (!in) continue;
    float P[4][3], A[4][NV]; int m = 0; if (in == 3) { for (int e = 0; e < 3; e++) { memcpy(P[e], Q + 3 * id[e], 12); memcpy(A[e], V + NV * id[e], 4 * NV); } m = 3; }
    else for (int e = 0; e < 3; e++) { int g = (e + 1) % 3; if (z[e] > zn) { memcpy(P[m], Q + 3 * id[e], 12); memcpy(A[m], V + NV * id[e], 4 * NV); m++; } if ((z[e] > zn) != (z[g] > zn)) { float h = (zn - z[e]) / (z[g] - z[e]); for (int c = 0; c < 3; c++) P[m][c] = Q[3 * id[e] + c] + (Q[3 * id[g] + c] - Q[3 * id[e] + c]) * h; for (int c = 0; c < NV; c++) A[m][c] = V[NV * id[e] + c] + (V[NV * id[g] + c] - V[NV * id[e] + c]) * h; m++; } }
    for (int j = 0; j + 2 < m; j++) { Tri* t = &TT[n]; int o[3] = {0, j + 1, j + 2}; for (int e = 0; e < 3; e++) { const float* p = P[o[e]]; t->W[e] = 1 / p[2]; t->X[e] = cx + f * p[0] * t->W[e]; t->Y[e] = cy - f * p[1] * t->W[e]; memcpy(t->a[e], A[o[e]], 4 * NV); }
      float ar = (t->X[1] - t->X[0]) * (t->Y[2] - t->Y[0]) - (t->X[2] - t->X[0]) * (t->Y[1] - t->Y[0]); if (fabsf(ar) < 1e-6f) continue; t->ia = 1 / ar; t->gx = ((t->W[1] - t->W[0]) * (t->Y[2] - t->Y[0]) - (t->W[2] - t->W[0]) * (t->Y[1] - t->Y[0])) * t->ia; t->gy = ((t->W[2] - t->W[0]) * (t->X[1] - t->X[0]) - (t->W[1] - t->W[0]) * (t->X[2] - t->X[0])) * t->ia; t->c = t->W[0] - t->gx * t->X[0] - t->gy * t->Y[0];
      t->y0 = mn(t->Y[0], mn(t->Y[1], t->Y[2])); t->y1 = mx(t->Y[0], mx(t->Y[1], t->Y[2])); float xa = mn(t->X[0], mn(t->X[1], t->X[2])), xb = mx(t->X[0], mx(t->X[1], t->X[2])); if (t->y1 < y0 || t->y0 > y1 || xb < x0 || xa > x1) continue; t->mat = T[4 * k + 3]; n++; } }
  static const float SO[4][2] = {{0.375f, 0.125f}, {0.875f, 0.375f}, {0.125f, 0.625f}, {0.625f, 0.875f}}; int BH = 8, nb = (y1 - y0 + BH - 1) / BH;
  #pragma omp parallel
  { float* zb = malloc(sizeof(float) * 4 * BH * W); int* ib = malloc(sizeof(int) * 4 * BH * W);
    #pragma omp for schedule(dynamic, 2)
    for (int b = 0; b < nb; b++) { int r0 = y0 + b * BH, r1 = r0 + BH < y1 ? r0 + BH : y1; for (int i = 0; i < 4 * BH * W; i++) { zb[i] = 1e-6f; ib[i] = -1; }
      for (int k = 0; k < n; k++) { const Tri* t = &TT[k]; if (t->y1 < r0 || t->y0 > r1) continue; for (int s = 0; s < 4; s++) { float oy = SO[s][1], ox = SO[s][0]; int ya = (int)ceilf(t->y0 - oy), yb = (int)floorf(t->y1 - oy); if (ya < r0) ya = r0; if (yb >= r1) yb = r1 - 1;
          for (int y = ya; y <= yb; y++) { float yy = y + oy, xl = 1e9f, xr = -1e9f; for (int e = 0; e < 3; e++) { int g = (e + 1) % 3; if ((t->Y[e] <= yy) != (t->Y[g] <= yy)) { float x = t->X[e] + (t->X[g] - t->X[e]) * (yy - t->Y[e]) / (t->Y[g] - t->Y[e]); xl = mn(xl, x); xr = mx(xr, x); } } xl = mx(xl, x0 - 2.0f); xr = mn(xr, x1 + 2.0f); if (xl > xr) continue;
            int xa = (int)ceilf(xl - ox), xb = (int)ceilf(xr - ox) - 1; if (xa < x0) xa = x0; if (xb >= x1) xb = x1 - 1; float c = t->c + t->gy * yy + t->gx * ox, gx = t->gx; float* z = zb + (s * BH + y - r0) * W; int* d = ib + (s * BH + y - r0) * W; for (int x = xa; x <= xb; x++) { float v = c + gx * x; int h = v > z[x]; z[x] = h ? v : z[x]; d[x] = h ? k : d[x]; } } } }
      for (int by = r0; by < r1; by += 2) for (int bx = x0; bx < x1; bx += 2) { Lc cc[16]; int nc = 0; for (int y = by; y < by + 2 && y < r1; y++) for (int x = bx; x < bx + 2 && x < x1; x++) { float o[4] = {0, 0, 0, 0}; int id[4]; for (int s = 0; s < 4; s++) id[s] = ib[(s * BH + y - r0) * W + x];
        for (int s = 0; s < 4; s++) { if (id[s] == -2) continue; if (id[s] == -1) { o[0] += bgc[0]; o[1] += bgc[1]; o[2] += bgc[2]; o[3] += 0.01f; continue; } float px = SO[s][0], py = SO[s][1]; int c = 1; for (int g = s + 1; g < 4; g++) if (id[g] == id[s]) { px += SO[g][0]; py += SO[g][1]; id[g] = -2; c++; } float r[4]; int q = 0; while (q < nc && cc[q].id != id[s]) q++; if (q == nc) { nc++; cc[q].id = id[s]; cc[q].vis = cc[q].occ = -1; } shade(&S, &TT[id[s]], x + px / c, y + py / c, r, &cc[q]); for (int k = 0; k < 3; k++) o[k] += c * mn(r[k], 6); o[3] += c * r[3]; }
        float* p = out + 4 * (y * W + x); for (int k = 0; k < 4; k++) p[k] = o[k] * 0.25f; } } }
    free(zb); free(ib); } free(Q); free(TT); }
/* lens blur at half size, glow, film curve, and laying over the film's ground. in: W x H x 4 (light, 1/distance). K: strength, 1/focus distance, largest blur, glow amount, exposure, saturation */
static float GT[4096]; static int gt = 0;
void finish(const float* in, int W, int H, int x0, int y0, int x1, int y1, const float* K, const float* mask, const unsigned char* base, unsigned char* out, float* tmp, float* glow, int pass) {
  int w = W / 2, h = H / 2; if (!gt) { for (int i = 0; i < 4096; i++) GT[i] = powf(i / 4095.0f, 0.4545f) * 255; gt = 1; }
  if (pass == 0) { float* half = tmp; float* bl = tmp + 4 * w * h;
    #pragma omp parallel for
    for (int y = y0 / 2; y < y1 / 2; y++) for (int x = x0 / 2; x < x1 / 2; x++) { const float *a = in + 4 * (2 * y * W + 2 * x), *b = a + 4, *c = a + 4 * W, *d = c + 4; float* o = half + 4 * (y * w + x); for (int k = 0; k < 4; k++) o[k] = 0.25f * (a[k] + b[k] + c[k] + d[k]); }
    #pragma omp parallel for schedule(dynamic, 8)
    for (int y = y0 / 2; y < y1 / 2; y++) for (int x = x0 / 2; x < x1 / 2; x++) { const float* p = half + 4 * (y * w + x); float* o = bl + 4 * (y * w + x); float c0 = mn(K[2], K[0] * fabsf(p[3] - K[1])) * 0.5f; float R = mx(c0, 0.0f), big = K[2] * 0.5f; 
        /* a near, blurred thing spills over what is sharp behind it */
        float spill = 0; for (int k = 0; k < 8; k++) { int xx = x + (int)(VG[k * 4][0] * big), yy = y + (int)(VG[k * 4][1] * big); if (xx < x0 / 2 || yy < y0 / 2 || xx >= x1 / 2 || yy >= y1 / 2) continue; const float* q = half + 4 * (yy * w + xx); if (q[3] > p[3] * 1.05f && q[3] > K[1]) { float c = mn(K[2], K[0] * (q[3] - K[1])) * 0.5f; if (c > spill) spill = c; } } R = mx(R, spill);
        if (R < 0.35f) { for (int k = 0; k < 3; k++) o[k] = p[k]; o[3] = 0; continue; } float s[3] = {p[0], p[1], p[2]}, wt = 1, al = 0; for (int k = 0; k < 34; k++) { float ux = VG[k][0] * R, uy = VG[k][1] * R, r = sqrtf(ux * ux + uy * uy); int xx = x + (int)floorf(ux + 0.5f), yy = y + (int)floorf(uy + 0.5f); if (xx < x0 / 2 || yy < y0 / 2 || xx >= x1 / 2 || yy >= y1 / 2) continue; const float* q = half + 4 * (yy * w + xx); float c = mn(K[2], K[0] * fabsf(q[3] - K[1])) * 0.5f; float g = q[3] < p[3] * 0.97f ? mn(1, c0 / mx(r, 0.5f)) : cl(c - r + 1, 0, 1); g += 1e-3f; s[0] += q[0] * g; s[1] += q[1] * g; s[2] += q[2] * g; wt += g; if (q[3] > p[3] * 1.05f) al += cl(c - r + 1, 0, 1) / 34; } for (int k = 0; k < 3; k++) o[k] = s[k] / wt; o[3] = mx(ss(0.35f, 1.1f, c0), mn(1, al * 1.6f)); }
    return; }
  const float* bl = tmp + 4 * w * h;
  #pragma omp parallel for
  for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) { float m = mask[y * W + x]; unsigned char* o = out + 3 * (y * W + x); if (m < 0.002f) continue; const float* p = in + 4 * (y * W + x); float c[3] = {p[0], p[1], p[2]};
      float X = mx(x0 / 2, mn(x1 / 2 - 1.01f, x * 0.5f - 0.25f)), Y = mx(y0 / 2, mn(y1 / 2 - 1.01f, y * 0.5f - 0.25f)); int ix = (int)X, iy = (int)Y; float fx = X - ix, fy = Y - iy; const float *a = bl + 4 * (iy * w + ix), *b = a + 4, *d = a + 4 * w, *e = d + 4; float q[4]; for (int k = 0; k < 4; k++) q[k] = (a[k] * (1 - fx) + b[k] * fx) * (1 - fy) + (d[k] * (1 - fx) + e[k] * fx) * fy; for (int k = 0; k < 3; k++) c[k] += (q[k] - c[k]) * q[3];
      int gx = x / 4, gy = y / 4; float gfx = (x & 3) / 4.0f, gfy = (y & 3) / 4.0f; int gx1 = gx + 1 < W / 4 ? gx + 1 : gx, gy1 = gy + 1 < H / 4 ? gy + 1 : gy; for (int k = 0; k < 3; k++) { float g = (glow[3 * (gy * (W / 4) + gx) + k] * (1 - gfx) + glow[3 * (gy * (W / 4) + gx1) + k] * gfx) * (1 - gfy) + (glow[3 * (gy1 * (W / 4) + gx) + k] * (1 - gfx) + glow[3 * (gy1 * (W / 4) + gx1) + k] * gfx) * gfy; c[k] = (c[k] + K[3] * g) * K[4]; }
      float mc = mx(c[0], mx(c[1], mx(c[2], 1e-4f))), hs = (mc * (2.35f * mc + 0.06f)) / (mc * (2.25f * mc + 0.62f) + 0.12f) / mc;      /* part of the curve keeps the hue, so amber in strong light stays amber */ float lu = 0.25f * c[0] + 0.65f * c[1] + 0.10f * c[2]; for (int k = 0; k < 3; k++) { float v = mx(0, lu + (c[k] - lu) * K[5]); v = (v * (2.35f * v + 0.06f)) / (v * (2.25f * v + 0.62f) + 0.12f); v = v * 0.55f + 0.45f * mx(0, lu + (c[k] - lu) * K[5]) * hs; v = GT[(int)(cl(v, 0, 1) * 4095)]; v = base[3 * (y * W + x) + k] * (1 - m) + v * m; o[k] = (unsigned char)cl(v + 0.5f * (((x * 7 + y * 13) & 3) / 3.0f), 0, 255); } } }
