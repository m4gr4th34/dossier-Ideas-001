/* solids1231.c: polished solid things for the film of 31 Dec 2026 (a padlock, a master key, a telescope), each drawn as a lit
   solid straight onto a sheet of light. Rays are marched to the surface of a shape given as a distance. */
#include <math.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static inline V mk(float x, float y, float z) { V a = {x, y, z}; return a; }
static inline V ad(V a, V b) { return mk(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V su(V a, V b) { return mk(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V sc(V a, float k) { return mk(a.x * k, a.y * k, a.z * k); }
static inline float dt(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V nz(V a) { float l = sqrtf(dt(a, a)) + 1e-12f; return sc(a, 1 / l); }
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float mx(float a, float b) { return a > b ? a : b; }
static inline float mn(float a, float b) { return a < b ? a : b; }
static float rbox(float x, float y, float z, float a, float b, float c, float r) { x = fabsf(x) - a + r; y = fabsf(y) - b + r; z = fabsf(z) - c + r; float o = sqrtf(mx(x, 0) * mx(x, 0) + mx(y, 0) * mx(y, 0) + mx(z, 0) * mx(z, 0)); return o + mn(mx(x, mx(y, z)), 0) - r; }
static float cyly(float x, float y, float z, float r, float h, float e) { float d = sqrtf(x * x + z * z) - r + e, v = fabsf(y) - h + e; return mn(mx(d, v), 0) + sqrtf(mx(d, 0) * mx(d, 0) + mx(v, 0) * mx(v, 0)) - e; }
static inline float smin(float a, float b, float k) { float h = cl(0.5f + 0.5f * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h); }
/* m: 0 enamel body, 1 bright steel, 2 dark recess, 3 brass */
static float padlock(V p, const float* q, int* m) {
  float w = 0.50f, h = 0.40f, d = 0.185f, lift = q[1]; float b = rbox(p.x, p.y, p.z, w, h, d, 0.085f); int mm = 0;
  float fr = rbox(p.x, p.y, p.z, w + 0.012f, h + 0.012f, d - 0.075f, 0.075f); if (fr < b) { b = fr; mm = 1; }            /* a steel band round the edge */
  if (q[0] < 0.5f) { float r = sqrtf(p.x * p.x + (p.y + 0.03f) * (p.y + 0.03f)), es = fabsf(p.z) - d;                      /* the keyhole and its plate */
    float pl = mx(r - 0.165f, es - 0.016f); pl = mx(pl, -p.z * 0 + (p.z > 0 ? 1.0f : -1.0f)); if (pl < b) { b = pl; mm = 3; }
    float kh = mn(sqrtf(p.x * p.x + (p.y + 0.0f) * (p.y + 0.0f)) - 0.050f, mx(fabsf(p.x) - 0.022f - 0.10f * cl(-(p.y + 0.0f), 0, 0.12f), mx(p.y, -p.y - 0.125f))); kh = mx(kh, p.z + d - 0.10f); if (-kh > b) { b = -kh; mm = 2; } }
  float y0 = 0.30f, y1 = 0.62f + lift, R = 0.285f, r = 0.066f, sh;
  if (p.y > y1) { float a = sqrtf(p.x * p.x + (p.y - y1) * (p.y - y1)) - R; sh = sqrtf(a * a + p.z * p.z) - r; }
  else { float a = fabsf(p.x) - R, v = p.y < y0 ? y0 - p.y : 0; sh = sqrtf(a * a + p.z * p.z + v * v) - r; }
  if (sh < b) { b = sh; mm = 1; }
  float co = cyly(fabsf(p.x) - R, p.y - 0.415f, p.z, 0.098f, 0.022f, 0.012f); if (co < b) { b = co; mm = 1; }
  *m = mm; return b; }
/* a key lying in x-y: bow at the top (y = +0.62), blade down to y = -0.95 */
static float key_(V p, const float* q, int* m) {
  float y = p.y - 0.62f, a = sqrtf(p.x * p.x + y * y) - 0.27f, b; float bz = fabsf(p.z) - 0.045f; float ring = mx(fabsf(a) - 0.095f, bz); b = ring - 0.018f; *m = 1;
  b = smin(b, cyly(p.x, p.y - 0.24f, p.z, 0.105f, 0.05f, 0.02f), 0.03f); b = smin(b, cyly(p.x, p.y + 0.35f, p.z, 0.080f, 0.60f, 0.02f), 0.02f);
  float t = rbox(p.x - 0.17f, p.y + 0.80f, p.z, 0.16f, 0.060f, 0.035f, 0.012f); t = mn(t, rbox(p.x - 0.12f, p.y + 0.63f, p.z, 0.10f, 0.045f, 0.035f, 0.012f)); t = mn(t, rbox(p.x - 0.165f, p.y + 0.47f, p.z, 0.150f, 0.050f, 0.035f, 0.012f)); return mn(b, t); }
/* a telescope whose barrel lies along +z (it looks that way) */
static float scope(V p, const float* q, int* m) {
  V a = mk(p.x, p.z, p.y); float b; *m = 0; b = cyly(a.x, a.y - 0.30f, a.z, 0.170f, 0.62f, 0.015f); float c = cyly(a.x, a.y - 0.90f, a.z, 0.200f, 0.13f, 0.02f), h = cyly(a.x, a.y - 1.04f, a.z, 0.165f, 0.06f, 0.01f); if (c < b) { b = c; *m = 3; } if (-h > b) { b = -h; *m = 2; }
  c = cyly(a.x, a.y + 0.44f, a.z, 0.115f, 0.20f, 0.01f); if (c < b) { b = c; *m = 1; } c = cyly(a.x, a.y + 0.68f, a.z, 0.072f, 0.12f, 0.015f); if (c < b) { b = c; *m = 3; }
  c = cyly(a.x, a.y - 0.02f, a.z, 0.186f, 0.035f, 0.01f); if (c < b) { b = c; *m = 3; } c = cyly(a.x - 0.0f, a.y - 0.20f, a.z - 0.24f, 0.034f, 0.26f, 0.01f); if (c < b) { b = c; *m = 1; } return b; }
static float map_(int ty, V p, const float* q, int* m) { return ty == 0 ? padlock(p, q, m) : ty == 1 ? key_(p, q, m) : scope(p, q, m); }
static V envl(V d, float ro, const float* L) {               /* the dark room the metal mirrors: a cool window high on the left, a strip on the right, a faint floor */
  float up = 0.5f + 0.5f * d.y; V c = mk(0.012f + 0.050f * up * up, 0.024f + 0.085f * up * up, 0.036f + 0.120f * up * up); float s = 0.05f + 0.35f * ro;
  float a = ss(0.42f + s, 0.42f - s, fabsf(d.x + 0.55f)) * ss(0.36f + s, 0.36f - s, fabsf(d.y - 0.62f)) * ss(0.4f + s, -0.1f - s, d.z); float g = L[0] / (1 + 2.2f * ro); c = ad(c, mk(0.80f * a * g, 1.02f * a * g, 1.20f * a * g));
  float b = ss(0.10f + s, 0.10f - s, fabsf(d.x - 0.80f)) * ss(0.75f + s, 0.75f - s, fabsf(d.y - 0.05f)); g = L[1] / (1 + 2.2f * ro); c = ad(c, mk(L[2] * b * g, L[3] * b * g, L[4] * b * g));
  float h = expf(-(d.y * d.y) / (0.010f + 0.12f * ro)) * 0.10f * L[0]; return ad(c, mk(0.5f * h, 0.8f * h, 1.0f * h)); }
/* cam: eye 3, right 3, up 3, forward 3, focal, cx, cy. ob: place 3, turn 9 (columns = the thing's own axes in the world), size. L: window, strip, strip colour 3, point light place 3, colour 3, ambient.
   mt: enamel colour 3, brass colour 3, glow colour 3, keyhole colour 3, steel tint 3 */
void solid(float* C, int W, int H, int x0, int y0, int x1, int y1, const float* cam, const float* ob, int ty, const float* q, const float* L, const float* mt, const float* tex, int tw, float gain, float alpha, const float* fogc) {
  V E = mk(cam[0], cam[1], cam[2]), R = mk(cam[3], cam[4], cam[5]), U = mk(cam[6], cam[7], cam[8]), F = mk(cam[9], cam[10], cam[11]); float f = cam[12], cx = cam[13], cy = cam[14]; V O = mk(ob[0], ob[1], ob[2]), X = mk(ob[3], ob[4], ob[5]), Y = mk(ob[6], ob[7], ob[8]), Z = mk(ob[9], ob[10], ob[11]); float s = ob[12];
  V rel = su(E, O); V eo = sc(mk(dt(rel, X), dt(rel, Y), dt(rel, Z)), 1 / s); float BR = ty == 0 ? 1.18f : 1.22f; V bc = ty == 0 ? mk(0, 0.27f, 0) : ty == 1 ? mk(0, 0, 0) : mk(0, 0, 0.15f); int w = x1 - x0;
  #pragma omp parallel for schedule(dynamic, 4)
  for (int j = y0; j < y1; j++) for (int i = x0; i < x1; i++) {
    float cr = 0, cg = 0, cb = 0, ca = 0; int ns = 1; 
    for (int pass = 0; pass < 5; pass++) { if (pass >= ns) break; float jx = pass == 0 ? 0.5f : (pass & 1 ? 0.25f : 0.75f), jy = pass == 0 ? 0.5f : (pass > 2 ? 0.75f : 0.25f);
      V d = ad(ad(sc(R, (i + jx - cx) / f), sc(U, -(j + jy - cy) / f)), F); d = nz(d); V dd = mk(dt(d, X), dt(d, Y), dt(d, Z)); float pix = 1.0f / f / s;
      V oc = su(eo, bc); float b = dt(oc, dd), c = dt(oc, oc) - BR * BR, h = b * b - c; if (h < 0) continue; h = sqrtf(h); float t = mx(-b - h, 0.0f), te = -b + h; int m = 0, hit = 0; float mind = 1e9f; V p = eo;
      for (int k = 0; k < 90; k++) { p = ad(eo, sc(dd, t)); float v = map_(ty, p, q, &m); float px_ = pix * mx(t, 0.1f) * s; if (v < mind) mind = v / 1.0f; if (v < 0.0006f) { hit = 1; break; } t += v * 0.92f; if (t > te) break; (void)px_; }
      if (pass == 0) { float w_ = pix * t * s; if ((!hit && mind < 1.2f * w_) ) ns = 5; }
      if (!hit) continue; float e = 0.0012f; int m2; V n = nz(ad(ad(sc(mk(1, -1, -1), map_(ty, ad(p, mk(e, -e, -e)), q, &m2)), sc(mk(-1, -1, 1), map_(ty, ad(p, mk(-e, -e, e)), q, &m2))), ad(sc(mk(-1, 1, -1), map_(ty, ad(p, mk(-e, e, -e)), q, &m2)), sc(mk(1, 1, 1), map_(ty, ad(p, mk(e, e, e)), q, &m2)))));
      float gl = 0, gr = 0; if (tex && m == 0 && ty == 0 && n.z < -0.7f) { float u = (p.x / 0.90f + 0.5f) * tw, v = (0.5f - p.y / 0.90f) * tw; int a = (int)u, bb = (int)v; if (a > 1 && bb > 1 && a < tw - 3 && bb < tw - 3) { float fx = u - a, fy = v - bb; 
        #define TX(I, J) ((tex[(J) * tw + (I)] * (1 - fx) + tex[(J) * tw + (I) + 1] * fx) * (1 - fy) + (tex[((J) + 1) * tw + (I)] * (1 - fx) + tex[((J) + 1) * tw + (I) + 1] * fx) * fy)
        gl = TX(a, bb); float gx = TX(a + 1, bb) - TX(a - 1, bb), gy = TX(a, bb + 1) - TX(a, bb - 1); gr = 1; n = nz(ad(n, mk(gx * 1.1f, -gy * 1.1f, 0))); } }
      if (ty == 0 && (m == 0 || m == 3) && n.z < -0.7f) n = nz(ad(n, mk(p.x * 0.55f, p.y * 0.55f, 0))); if (ty == 1 && fabsf(n.z) > 0.7f) n = nz(ad(n, mk(p.x * 1.3f, (p.y > 0.24f ? (p.y - 0.62f) * 1.3f : 0.25f), 0)));      /* flat faces are given a slight swell, so light rolls over them */
      float ao = 0, k_ = 1; for (int k = 1; k <= 4; k++) { float hh = 0.035f * k; ao += (hh - map_(ty, ad(p, sc(n, hh)), q, &m2)) * k_; k_ *= 0.7f; } ao = cl(1 - 3.4f * ao, 0.12f, 1);
      V N = ad(ad(sc(X, n.x), sc(Y, n.y)), sc(Z, n.z)); float nv = mx(-dt(d, N), 0); V r = su(d, sc(N, 2 * dt(d, N))); V kd, f0; float ro;
      if (m == 0) { kd = mk(mt[0], mt[1], mt[2]); f0 = mk(0.05f, 0.06f, 0.07f); ro = 0.10f; } else if (m == 1 && ty == 1) { kd = mk(mt[12] * 0.30f, mt[13] * 0.30f, mt[14] * 0.30f); f0 = mk(mt[12] * 0.7f, mt[13] * 0.7f, mt[14] * 0.7f); ro = 0.3f; } else if (m == 1) { kd = mk(0.010f, 0.014f, 0.018f); f0 = mk(mt[12], mt[13], mt[14]); ro = 0.16f; } else if (m == 3) { kd = mk(mt[3] * 0.08f, mt[4] * 0.08f, mt[5] * 0.08f); f0 = mk(mt[3], mt[4], mt[5]); ro = 0.24f; } else { kd = mk(0.004f, 0.006f, 0.008f); f0 = mk(0.01f, 0.01f, 0.01f); ro = 0.5f; }
      float fr = powf(1 - nv, 5) * (1 - 0.6f * ro); V ev = envl(r, ro, L); V kl = nz(mk(-0.55f, 0.75f, -0.60f)); float nl = mx(dt(N, kl), 0); float am = L[11] * (0.45f + 0.55f * N.y);
      V o = mk(kd.x * (am * 0.8f + nl * L[0] * 1.35f), kd.y * (am + nl * L[0] * 1.45f), kd.z * (am * 1.2f + nl * L[0] * 1.55f)); o = ad(o, mk(ev.x * (f0.x + (1 - f0.x) * fr), ev.y * (f0.y + (1 - f0.y) * fr), ev.z * (f0.z + (1 - f0.z) * fr)));
      V wp = ad(E, sc(d, t * s)), pl = su(mk(L[5], L[6], L[7]), wp); float r2 = dt(pl, pl); pl = nz(pl); float pd = mx(dt(N, pl), 0), at = 1 / (1 + r2); float ps = powf(mx(dt(r, pl), 0), 24) * 2.2f; o = ad(o, mk(L[8] * at * (pd * (kd.x + f0.x * 0.16f) * 2.0f + ps * f0.x), L[9] * at * (pd * (kd.y + f0.y * 0.16f) * 2.0f + ps * f0.y), L[10] * at * (pd * (kd.z + f0.z * 0.16f) * 2.0f + ps * f0.z)));
      o = sc(o, ao); if (gr) { o = sc(o, 1 - 0.55f * cl(gl, 0, 1)); o = ad(o, sc(mk(mt[6], mt[7], mt[8]), gl)); } if (m == 2) o = ad(o, sc(mk(mt[9], mt[10], mt[11]), 0.35f + 0.65f * ss(0.0f, 0.10f, fabsf(p.z))));
      cr += o.x; cg += o.y; cb += o.z; ca += 1; }
    if (ca > 0) { float n_ = ns == 5 ? 5 : 1; float a = ca / n_ * alpha; float* c = C + 3 * (j * W + i); c[0] = c[0] * (1 - a) + (cr / ca * gain + fogc[0]) * a; c[1] = c[1] * (1 - a) + (cg / ca * gain + fogc[1]) * a; c[2] = c[2] * (1 - a) + (cb / ca * gain + fogc[2]) * a; } } (void)w; }
