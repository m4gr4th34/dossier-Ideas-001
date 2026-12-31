# viz3.py: the "particles" look. One cloud of about 27,000 glowing points that reshapes itself from scene to scene
# (a lit Moon in a star field, a turning globe with its observers and a satellite). Points are added as light, with
# a soft glow, so the picture is made the way a photograph of lights is made. The hot loop is a small C routine.
import numpy as np, math, ctypes, os, subprocess, cv2
from PIL import Image, ImageDraw
W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
C_SRC = r'''
#include <math.h>
void splat(float* buf, int W, int H, int n, const float* x, const float* y, const float* s, const float* c) {
  for (int i = 0; i < n; i++) { float r = c[3*i], g = c[3*i+1], b = c[3*i+2]; if (r + g + b < 1e-4f) continue;
    float sg = s[i] < 0.7f ? 0.7f : s[i]; int R = (int)(sg * 2.6f) + 1; float inv = 1.0f / (2 * sg * sg), amp = 1.0f / (6.2832f * sg * sg);
    int x0 = (int)floorf(x[i]), y0 = (int)floorf(y[i]); if (x0 + R < 0 || x0 - R >= W || y0 + R < 0 || y0 - R >= H) continue;
    for (int yy = y0 - R; yy <= y0 + R; yy++) { if (yy < 0 || yy >= H) continue; float dy = yy - y[i];
      for (int xx = x0 - R; xx <= x0 + R; xx++) { if (xx < 0 || xx >= W) continue; float dx = xx - x[i];
        float w = amp * expf(-(dx*dx + dy*dy) * inv); float* p = buf + 3 * (yy * W + xx); p[0] += r*w; p[1] += g*w; p[2] += b*w; } } } }
void tone(const float* buf, const float* glow, const unsigned char* base, unsigned char* out, int n, float gw) {
  for (int i = 0; i < n; i++) { float v = 255.0f * (1.0f - expf(-(buf[i] + gw * glow[i]))) + base[i]; out[i] = v > 255.0f ? 255 : (unsigned char)v; } }
'''
SO = os.path.join(HERE, 'splat.so')
if not os.path.exists(SO):
    open(os.path.join(HERE, 'splat.c'), 'w').write(C_SRC)
    subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', os.path.join(HERE, 'splat.c'), '-o', SO, '-lm'])
LIB = ctypes.CDLL(SO); FP = ctypes.POINTER(ctypes.c_float); UP = ctypes.POINTER(ctypes.c_ubyte)
def fp(a): return a.ctypes.data_as(FP)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rot_y(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], 'float32')
def rot_x(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], 'float32')
def rot_z(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], 'float32')
# the Moon test's own four steps (idea 52, prediction 2): share of the Moon lit, and magnitudes of faint stars lost
STEPS = [(0, 25, 0.14), (25, 50, 0.29), (50, 75, 0.49), (75, 100, 0.78)]
def loss(pct): return float(np.interp(pct, [0, 12.5, 37.5, 62.5, 87.5, 100], [0, 0.14, 0.294, 0.485, 0.784, 0.784]))

class Viz:
    NB, NS, NT, NG = 20000, 200, 5140, 1500                      # body, satellite trail, stars that become observers, far stars
    def __init__(s, cfgs, durs, acc, mono, icons=None, serif=None):
        s.cfgs, s.durs, s.acc, s.mono, s.icons, s.serif, s.txt = cfgs, durs, np.array(acc, 'float32') / 255, mono, icons or {}, serif, {}; rng = np.random.default_rng(7); NB, NS, NT, NG = s.NB, s.NS, s.NT, s.NG
        g = rng.normal(0, 1, (NB, 3)); s.P = (g / np.linalg.norm(g, axis=1)[:, None]).astype('float32'); x, y, z = s.P.T      # random points on a sphere: no spiral pattern
        s.alb = np.clip(0.74 + 0.26 * np.sin(3.1 * x + 1.0) * np.sin(4.2 * y + 2.0 * z) + 0.13 * np.sin(9 * x + 5 * z) * np.sin(7 * y), 0.35, 1.1)
        s.land = (np.sin(3.3 * x + 0.4) + np.sin(2.9 * y + 1.1) * np.cos(3.6 * z) + 0.8 * np.sin(4.4 * (x + z) + 2.0) + 0.5 * np.sin(6 * y + 3 * x)) > 0.55
        cand = s.P[s.land & (np.abs(y) < 0.85)]; O = cand[rng.integers(0, len(cand), NT)] + rng.normal(0, 0.014, (NT, 3)); s.O = (O / np.linalg.norm(O, axis=1)[:, None] * 1.012).astype('float32')
        s.order = rng.permutation(NT) / NT; n = NS + NT + NG
        s.sx = rng.uniform(-100, W + 100, n); s.sy = rng.uniform(0, H, n); s.m = np.clip(6.3 + np.log10(rng.uniform(0.001, 1, n)) / 0.5, 0.5, 6.3)
        s.par = rng.uniform(0.35, 1.0, n); s.tw_w = rng.uniform(1.5, 5.0, n); s.tw_p = rng.uniform(0, 6.28, n)
        tint = rng.uniform(0, 1, n)[:, None]; s.scol = (np.array([0.75, 0.85, 1.0]) * (1 - tint) + np.array([1.0, 0.9, 0.78]) * tint).astype('float32')
        s.delay = rng.uniform(0, 0.45, NB + n).astype('float32'); a = rng.uniform(0, 6.28, NB + n); s.sw = np.stack([np.cos(a), np.sin(a)], 1).astype('float32') * rng.uniform(20, 90, NB + n)[:, None].astype('float32')
        s.dust = dict(x=rng.uniform(900, W + 60, 14), y=rng.uniform(0, H, 14), r=rng.uniform(14, 34, 14), v=rng.uniform(4, 14, 14), p=rng.uniform(0, 6.28, 14))
        s.start = (rng.uniform(-200, W + 200, NB + n).astype('float32'), rng.uniform(-200, H + 200, NB + n).astype('float32'))
        s.g = rng.uniform(0, 1, NB); s.loose = rng.uniform(0, 1, NB) < 0.3; s.jit = (rng.normal(0, 1, (NB, 2)) * np.where(s.loose, 4.5, 1.0)[:, None]).astype('float32'); s.zj = rng.normal(0, 0.05, NB).astype('float32'); s.rs = rng.uniform(0, 0.7, NB).astype('float32')
        nf = NS + NT; s.fr = (0.75 + 1.25 * rng.uniform(0, 1, nf) ** 0.7); s.fth = rng.uniform(0, 6.28, nf); s.fom = rng.uniform(0.04, 0.2, nf) * rng.choice([-1, 1], nf); s.fw = rng.uniform(0.5, 1.6, nf); s.fp = rng.uniform(0, 6.28, nf)
        s.fcol = np.where(rng.uniform(0, 1, nf)[:, None] < 0.5, np.array([1.0, 0.72, 0.42]), np.array([0.55, 1.0, 0.85])).astype('float32')
        s.N = N = NB + NS + NT + NG; s.rnd = rng.uniform(0, 1, (N, 5)).astype('float32'); s.gau = rng.normal(0, 1, (N, 3)).astype('float32'); s.gn = s.gau / np.linalg.norm(s.gau, axis=1)[:, None]
        xn = rng.normal(0, 1, N)
        for _ in range(8): bad = np.abs(xn) > 2; xn[bad] = rng.normal(0, 1, bad.sum())
        s.bxn = np.clip(xn, -2, 2).astype('float32'); s.bxt = (rng.choice([-1, 1], N) * np.minimum(2.02 + rng.exponential(0.6, N), 4.4)).astype('float32')
        s.perm = {k: rng.permutation(k) for k in (9, 12, 20, 25, 54, 81)}; d_ = rng.normal(0, 1, (12, 3)); s.sdir = (d_ / np.linalg.norm(d_, axis=1)[:, None]).astype('float32')
        s.nw = rng.uniform(0.5, 1.5, 25); s.nph = rng.uniform(0, 6.28, 25); s.hgt = rng.uniform(0.12, 0.5, 54); s.linelen = rng.uniform(0.22, 0.42, 81)
        s.ends = {}; s.mends = {}; s.buf = np.zeros((H, W, 3), 'float32'); s.out = np.zeros((H, W, 3), 'uint8')
    def kf(s, cfg, key, u, default):
        a, b = cfg.get(key, default); u0, u1 = cfg.get('at', [0.15, 0.85]); return a + (b - a) * float(ease((u - u0) / max(1e-6, u1 - u0)))
    def stars(s, t, sl, limit, hole, dim=1.0):
        X = (s.sx[sl] - 5 * t * s.par[sl] + 100) % (W + 200) - 100; Y = s.sy[sl]; m = s.m[sl]; v = np.clip((limit - m) / 0.2, 0, 1)
        tw = 0.82 + 0.18 * np.sin(t * s.tw_w[sl] + s.tw_p[sl]); left = 0.25 + 0.75 * np.clip((X - 640) / 420, 0, 1)
        out = np.hypot(X - hole[0], Y - hole[1]) > hole[2] * 1.04; q = (6.3 - m) / 5.8
        b = v * tw * left * out * (2.4 + 14.0 * q * q) * dim; return X, Y, 0.85 + 1.5 * q, b[:, None] * s.scol[sl]
    def text_pts(s, txt, sz):
        key = (txt, round(sz, 1))
        if key not in s.txt:
            k = 8; im = Image.new('L', (int(sz * k * 1.2 * len(txt)) + 8, int(sz * k * 1.5) + 8), 0); f = s.serif(sz * k / 2) if s.serif else None; d = ImageDraw.Draw(im); w = d.textlength(txt, font=f); d.text((4, 2), txt, font=f, fill=255)
            ys, xs = np.nonzero(np.asarray(im) > 120); s.txt[key] = (np.stack([(xs - 4 - w / 2) / k, (ys - 2) / k - sz * 0.62], 1).astype('float32') if len(xs) else np.zeros((1, 2), 'float32'))
        return s.txt[key]
    def draw(s, cfg, tau, t):
        """Any line drawing from the renderer's library, made of grains: each grain keeps its place along the strokes, so the drawing's own movement carries the grains with it."""
        items = s.icons[cfg['name']]((tau / 3.6) % 1.0); A, B, J, K = [], [], [], []; texts = []
        for it in items:
            if it[0] in 'as':
                p = np.asarray(it[1], 'float32'); A.append(p[:-1]); B.append(p[1:]); J.append(np.full(len(p) - 1, 0.55 if it[0] == 'a' else 0.4, 'float32')); K.append(np.full(len(p) - 1, 0 if it[0] == 'a' else 1, 'int8'))
            elif it[0] == 'd':
                x, y, r = it[1]; r = max(0.3, r); a = np.linspace(0, 2 * np.pi, 13); p = np.stack([x + 0.5 * r * np.cos(a), y + 0.5 * r * np.sin(a)], 1).astype('float32')
                for rep_ in range(3): A.append(p[:-1]); B.append(p[1:]); J.append(np.full(12, 0.42 * r, 'float32')); K.append(np.full(12, 2, 'int8'))
            elif it[0] == 't': texts.append(it[1])
        A = np.concatenate(A); B = np.concatenate(B); J = np.concatenate(J); K = np.concatenate(K); L = np.hypot(*(B - A).T) + 1e-4; cum = np.cumsum(L); tot = cum[-1]
        share = 0.07 * len(texts); g = s.g; body = g >= share; pos = np.zeros((s.NB, 2), 'float32'); cls = np.zeros(s.NB, 'int8')
        gg = (g[body] - share) / (1 - share) * tot; ix = np.minimum(np.searchsorted(cum, gg), len(L) - 1); f = (gg - (cum[ix] - L[ix])) / L[ix]
        pos[body] = A[ix] + (B[ix] - A[ix]) * f[:, None] + s.jit[body] * J[ix][:, None]; cls[body] = K[ix]
        for n_, (x, y, txt, sz, ck) in enumerate(texts):
            m = (g >= 0.07 * n_) & (g < 0.07 * (n_ + 1)); pts = s.text_pts(txt, sz); pick = (np.nonzero(m)[0] * 7919) % len(pts); pos[m] = pts[pick] + np.array([x, y], 'float32') + s.jit[m] * 0.12; cls[m] = 0 if ck == 'a' else 3
        return pos, cls
    # ---- built scenes: each returns every grain's place in a small 3-D world, its colour and size, and the camera's turn and tilt ----
    def base(s): n = s.N; return n, s.rnd, s.gau, np.zeros((n, 3), 'float32'), np.zeros((n, 3), 'float32'), np.full(n, 1.1, 'float32')
    CORAL = np.array([1.0, 0.55, 0.38], 'float32'); WARM = np.array([1.0, 0.9, 0.74], 'float32'); BLUE = np.array([0.45, 0.7, 1.0], 'float32')
    def k_mirror(s, cfg, u, tau, t):
        """Quantum systems as glowing spheres joined by threads of shared information. 'only': 3 shows three of them. 'spares' lights small spare copies,
        'mirror' brings up the mirror image of the whole state, 'glue' lights the threads that join spares to their images."""
        n, r, g, P, C, S = s.base(); mir = s.kf(cfg, 'mirror', u, [0, 0]); glue = s.kf(cfg, 'glue', u, [0, 0]); spv = s.kf(cfg, 'spares', u, [0, 0]); only = cfg.get('only', 4); glue = max(0.0, glue * 1.8 - 0.8)
        main = np.array([[-0.85, 0.42, -0.1], [-0.40, 0.55, 0.15], [-0.80, -0.20, 0.12], [-0.38, -0.32, -0.12]], 'float32')
        spare = np.array([[-0.20, 0.12, 0.22], [-0.20, -0.10, 0.22], [-0.18, -0.55, -0.2], [-0.18, -0.77, -0.2]], 'float32'); flip = np.array([-1, 1, 1], 'float32')
        if only == 3: main = main + np.array([0.62, -0.15, 0], 'float32')
        ice = np.array([0.7, 0.85, 1.0], 'float32')
        a = slice(0, 12000); k = np.arange(12000) // 1500; side = k // 4; j = k % 4; cen = main[j] * np.where(side[:, None] == 1, flip, 1)
        P[a] = cen + s.gn[a] * (0.15 * (1 + 0.06 * np.sin(t * 1.1 + j * 1.7)))[:, None]; vis = (j < only) * np.where(side == 1, mir, 1.0)
        C[a] = np.where(side[:, None] == 1, ice * 0.8, s.acc * 0.9) * vis[:, None]; S[a] = 1.1
        a = slice(12000, 16000); k = np.arange(4000) // 500; side = k // 4; j = k % 4; P[a] = spare[j] * np.where(side[:, None] == 1, flip, 1) + s.gn[a] * 0.07
        C[a] = s.WARM[None, :] * (1.2 * spv * np.where(side == 1, mir, 1.0))[:, None]; S[a] = 1.0
        prs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]; A = np.array([q[0] for q in prs]); B = np.array([q[1] for q in prs])
        a = slice(16000, 20800); k = np.arange(4800) // 400; side = k // 6; pj = k % 6; f = r[a, 0]; pos = main[A[pj]] + f[:, None] * (main[B[pj]] - main[A[pj]]) + g[a] * 0.006
        P[a] = pos * np.where(side[:, None] == 1, flip, 1); ok = (A[pj] < only) & (B[pj] < only); pul = 0.5 + 0.5 * np.sin(6.2832 * (f * 2 - t * 0.4) + pj)
        C[a] = s.acc[None, :] * (0.4 * ok * np.where(side == 1, mir, 1.0) * (0.5 + 0.9 * pul))[:, None]; S[a] = 0.9
        a = slice(20800, 24800); k = np.arange(4000) // 1000; f = r[a, 0]; pos = spare[k] + f[:, None] * (spare[k] * flip - spare[k]); pos[:, 2] += 0.10 * np.sin(np.pi * f); P[a] = pos + g[a] * 0.008
        pul = np.exp(-((((f - (t * 0.5 + k * 0.25)) % 1) - 0.5) / 0.12) ** 2); C[a] = s.CORAL[None, :] * (glue * (0.9 + 3 * pul))[:, None]; S[a] = 1.1 + 0.6 * pul
        a = slice(24800, n); P[a, 0] = g[a, 0] * 0.004; P[a, 1] = (r[a, 0] * 2 - 1) * 0.95; P[a, 2] = (r[a, 1] * 2 - 1) * 0.6
        C[a] = ice[None, :] * (0.45 * mir * (0.5 + 0.5 * np.sin(t * 1.3 + r[a, 2] * 6.2832)))[:, None]; S[a] = 0.8
        return P, C, S, 0.35 * math.sin(0.3 * t) + cfg.get('yaw', 0.0), 0.18
    def _box(s, P, r, a, cx, w, h, y0):
        per = r[a, 0] * 4; sd = per.astype(int); f = per - sd; one = np.ones_like(f)
        P[a, 0] = cx + np.select([sd == 0, sd == 1, sd == 2], [-w + 2 * w * f, w * one, w - 2 * w * f], -w * one)
        P[a, 2] = np.select([sd == 0, sd == 1, sd == 2], [-w * one, -w + 2 * w * f, w * one], w - 2 * w * f); P[a, 1] = y0 + r[a, 1] * h
        return (np.minimum(f, 1 - f) < 0.04) | (r[a, 1] > 0.985) | (r[a, 1] < 0.012)
    def k_pillar(s, cfg, u, tau, t):
        """One tall monolith standing alone on rings of light: a law. 'second' raises a smaller one beside it."""
        n, r, g, P, C, S = s.base(); sec = s.kf(cfg, 'second', u, [0, 0])
        a = slice(0, 10000); e = s._box(P, r, a, 0.0 if cfg.get('solo') else -0.28, 0.13, 1.45, -0.7); C[a] = s.acc[None, :] * (np.where(e, 3.4, 1.3) * (0.75 + 0.25 * np.sin(t * 0.8 + r[a, 1] * 9)))[:, None]; S[a] = np.where(e, 1.3, 1.0)
        a = slice(10000, 17000); e = s._box(P, r, a, 0.34, 0.10, max(0.95 * sec, 1e-3), -0.7); C[a] = s.CORAL[None, :] * (np.where(e, 2.6, 1.0) * min(1.0, sec * 4))[:, None]; S[a] = np.where(e, 1.3, 1.0)
        a = slice(17000, 23000); k = (r[a, 2] * 6).astype(int); rad = 0.3 + 0.16 * k + g[a, 0] * 0.004; th = r[a, 0] * 6.2832
        P[a, 0] = rad * np.cos(th); P[a, 2] = rad * np.sin(th); P[a, 1] = -0.7; C[a] = s.acc[None, :] * (0.24 * (0.6 + 0.4 * np.sin(t * 0.6 - k * 0.9)))[:, None]; S[a] = 0.8
        a = slice(23000, n); P[a, 0] = (r[a, 0] * 2 - 1) * 0.9; P[a, 2] = (r[a, 1] * 2 - 1) * 0.6; P[a, 1] = -0.7 + ((t * 0.05 * (0.5 + r[a, 3]) + r[a, 2]) % 1) * 1.6; C[a] = s.WARM * 0.35; S[a] = 0.8
        return P, C, S, 0.45 + 0.25 * math.sin(0.22 * t), 0.2
    def k_cone(s, cfg, u, tau, t):
        """A cone of light: every combination the old law allows. 'cut' peels a sliver off the front and shows the flat face left behind."""
        n, r, g, P, C, S = s.base(); cut = s.kf(cfg, 'cut', u, [0, 0]); half = 0.42; apex = -0.8; Hh = 1.5; Rr = 0.78
        a = slice(0, 13000); h = np.sqrt(r[a, 0]); th = r[a, 1] * 6.2832 - np.pi; sl = np.abs(((th + np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) < half
        rad = Rr * h * (1 + np.where(sl, cut * 0.55, 0.0)); P[a, 0] = rad * np.cos(th); P[a, 2] = rad * np.sin(th); P[a, 1] = apex + Hh * h + np.where(sl, cut * 0.12, 0.0)
        w = min(1.0, cut * 3); csl = (s.acc * 0.8 * (1 - w) + s.CORAL * 2.4 * w) * (1 - 0.35 * cut)
        C[a] = np.where(sl[:, None], csl[None, :], (s.acc * 1.0)[None, :]) * np.where(h > 0.985, 3.0, 1.0)[:, None]; S[a] = 1.0
        a = slice(13000, 19000); h = np.sqrt(r[a, 0]); f = r[a, 1]; t1 = -np.pi / 2 - half; t2 = -np.pi / 2 + half
        P[a, 0] = Rr * h * (math.cos(t1) + (math.cos(t2) - math.cos(t1)) * f); P[a, 2] = Rr * h * (math.sin(t1) + (math.sin(t2) - math.sin(t1)) * f); P[a, 1] = apex + Hh * h; C[a] = s.WARM * (1.5 * cut); S[a] = 1.0
        a = slice(19000, 25000); h = r[a, 0] ** (1 / 3); rr = np.sqrt(r[a, 1]) * Rr * h * 0.93; th = r[a, 2] * 6.2832; P[a, 0] = rr * np.cos(th); P[a, 2] = rr * np.sin(th) * 0.8 + 0.12 * h; P[a, 1] = apex + Hh * h
        C[a] = s.acc[None, :] * (0.35 * (0.5 + 0.5 * np.sin(t * 1.7 + r[a, 3] * 6.2832)))[:, None]; S[a] = 0.8
        a = slice(25000, n); P[a] = g[a] * 0.03; P[a, 1] += apex; C[a] = s.WARM * 1.5; S[a] = 1.0
        return P, C, S, 0.35 * math.sin(0.25 * t), 0.32
    def k_podium(s, cfg, u, tau, t):
        """Three columns of light rising from the floor; the winner ('win') burns warm and throws sparks. 'h' are their heights, 'grow' raises them."""
        n, r, g, P, C, S = s.base(); grow = s.kf(cfg, 'grow', u, [1, 1]); hs = cfg.get('h', [0.55, 1.0, 0.7]); win = cfg.get('win', 1); xs = [-0.6, 0.0, 0.6]
        for j in range(3):
            a = slice(j * 6500, (j + 1) * 6500); hh = 1.2 * hs[j] * grow; top = r[a, 3] < 0.18; th = r[a, 0] * 6.2832; rad = np.where(top, 0.2 * np.sqrt(r[a, 1]), 0.2)
            P[a, 0] = xs[j] + rad * np.cos(th); P[a, 2] = rad * np.sin(th); P[a, 1] = -0.7 + np.where(top, hh, r[a, 1] * hh)
            C[a] = (s.CORAL * 2.0 if j == win else s.acc * 0.7)[None, :] * np.where(top, 1.6, 0.8 + 0.3 * np.sin(t * 0.9 + r[a, 1] * 8))[:, None]; S[a] = 1.05
        a = slice(19500, 23500); fr = (t * 0.25 * (0.5 + r[a, 3]) + r[a, 2]) % 1; P[a, 0] = xs[win] + g[a, 0] * 0.12; P[a, 2] = g[a, 2] * 0.12; P[a, 1] = -0.7 + 1.2 * hs[win] * grow + fr * 0.7
        C[a] = s.WARM[None, :] * (1.6 * (1 - fr) * grow)[:, None]; S[a] = 1.0
        a = slice(23500, n); th = r[a, 0] * 6.2832; rad = 1.0 + g[a, 0] * 0.004; P[a, 0] = rad * np.cos(th); P[a, 2] = rad * np.sin(th) * 0.6; P[a, 1] = -0.7; C[a] = s.acc * 0.3; S[a] = 0.8
        return P, C, S, 0.3 * math.sin(0.25 * t), 0.22
    def k_tiles(s, cfg, u, tau, t):
        """A wall of small tiles, one per item counted ('n', in 'cols' columns). 'on' lights that share of them; 'hot' turns that share warm and lifts them off the wall."""
        n, r, g, P, C, S = s.base(); N = cfg.get('n', 223); cols = cfg.get('cols', 19); rws = -(-N // cols); per = n // N; on = s.kf(cfg, 'on', u, [0, 0]); hot = s.kf(cfg, 'hot', u, [0, 0])
        k = np.minimum(np.arange(n) // per, N - 1); rank = np.random.default_rng(7).permutation(N)[k]; lit = rank < on * N; h = rank < hot * N
        P[:, 0] = (k % cols - (cols - 1) / 2) * 0.1 + (r[:, 0] - 0.5) * 0.07; P[:, 1] = ((rws - 1) / 2 - k // cols) * 0.1 + (r[:, 1] - 0.5) * 0.07; P[:, 2] = (r[:, 2] - 0.5) * 0.01 - 0.09 * h
        tw = 0.8 + 0.2 * np.sin(t * 1.4 + rank * 1.3); C[:] = np.where(h[:, None], s.CORAL[None, :] * 2.2, np.where(lit[:, None], s.acc[None, :] * 1.7, s.acc[None, :] * 0.13)) * tw[:, None]; S[:] = np.where(h, 1.15, 0.95)
        return P, C, S, 0.14 * math.sin(0.3 * t) + cfg.get('yaw', 0.0), 0.1
    def k_skyline(s, cfg, u, tau, t):
        """A skyline of columns, one per value in 'vals' (the test's own numbers), rising left to right with 'grow'; column 'hi' burns warm."""
        n, r, g, P, C, S = s.base(); vals = np.array(cfg['vals'], 'float32'); m = len(vals); grow = s.kf(cfg, 'grow', u, [1, 1]); hi = cfg.get('hi', m - 1); vmax = cfg.get('max', float(vals.max())); nb = n - 3000
        a = slice(0, nb); per = nb // m; k = np.minimum(np.arange(nb) // per, m - 1); rev = np.clip(grow * (m + 2) - k, 0, 1); hgt = 1.35 * vals[k] / vmax * rev; w = 0.62 / m
        q = r[a, 0] * 4; sd = q.astype(int); f = q - sd; one = np.ones_like(f)
        P[a, 0] = (k - (m - 1) / 2) * (1.8 / m) + w * np.select([sd == 0, sd == 1, sd == 2], [-1 + 2 * f, one, 1 - 2 * f], -one)
        P[a, 2] = w * np.select([sd == 0, sd == 1, sd == 2], [-one, -1 + 2 * f, one], 1 - 2 * f); P[a, 1] = -0.65 + r[a, 1] * hgt
        col = np.where(((k == hi) | (k >= cfg.get('warm_from', 10 ** 9)))[:, None], s.CORAL[None, :] * 2.2, s.acc[None, :] * (0.55 + 0.6 * k / m)[:, None]); C[a] = col * (np.where(r[a, 1] > 0.965, 2.0, 0.9) * (rev > 0))[:, None]; S[a] = 1.0
        a = slice(nb, n); P[a, 0] = (r[a, 0] * 2 - 1) * 0.98; P[a, 1] = -0.65; P[a, 2] = (r[a, 1] - 0.5) * 0.3; C[a] = s.acc * 0.22; S[a] = 0.8
        return P, C, S, 0.22 * math.sin(0.25 * t) + 0.18, 0.2
    def k_diamond(s, cfg, u, tau, t):
        """A cut diamond drawn by its edges, turning slowly, with one glowing flaw at its heart: the qubit. 'glow' sets how bright the flaw is."""
        n, r, g, P, C, S = s.base(); glow = s.kf(cfg, 'glow', u, [1, 1]); ice = np.array([0.72, 0.86, 1.0], 'float32')
        tb = [(0.42 * math.cos(i * math.pi / 4), 0.5, 0.42 * math.sin(i * math.pi / 4)) for i in range(8)]; gd = [(0.8 * math.cos(i * math.pi / 8), 0.22, 0.8 * math.sin(i * math.pi / 8)) for i in range(16)]; cu = (0.0, -0.78, 0.0)
        ed = [(tb[i], tb[(i + 1) % 8]) for i in range(8)] + [(tb[i], gd[(2 * i + d) % 16]) for i in range(8) for d in (-1, 0, 1)] + [(gd[i], gd[(i + 1) % 16]) for i in range(16)] + [(gd[i], cu) for i in range(16)]
        A = np.array([e[0] for e in ed], 'float32'); B = np.array([e[1] for e in ed], 'float32'); ne = len(ed); m = 16000; a = slice(0, m); k = np.arange(m) * ne // m; f = r[a, 0]
        P[a] = A[k] + f[:, None] * (B[k] - A[k]) + g[a] * 0.004; C[a] = (s.acc * 0.9 + ice * 0.5)[None, :] * (0.7 + 0.6 * np.sin(6.2832 * f - t * 1.5 + k))[:, None]; S[a] = 1.0
        a = slice(m, m + 3000); P[a] = g[a] * (0.05 * (1 + 0.2 * math.sin(3 * t))); C[a] = s.CORAL * (3.0 * glow); S[a] = 1.2
        a = slice(m + 3000, n); j = (r[a, 0] * 16).astype(int); G = np.array(gd, 'float32'); cuv = np.array(cu, 'float32'); s1 = np.sqrt(r[a, 1])[:, None]; s2 = r[a, 2][:, None]
        P[a] = cuv + s1 * (G[j] + s2 * (G[(j + 1) % 16] - G[j]) - cuv); C[a] = ice * 0.16; S[a] = 0.9
        return P, C, S, 0.3 * t, 0.32
    def k_link(s, cfg, u, tau, t):
        """Two qubits on a chip, each on its own track for light. Pulses run down the tracks to one detector; 'ent' raises the arc that joins the two qubits."""
        n, r, g, P, C, S = s.base(); ent = s.kf(cfg, 'ent', u, [0, 0]); ph = s.kf(cfg, 'photons', u, [1, 1]); y0 = -0.3
        a = slice(0, 5000); along = r[a, 2] < 0.5; zi = (np.floor(r[a, 0] * 9) / 8 - 0.5) * 1.3; xi = (np.floor(r[a, 0] * 13) / 12 - 0.5) * 2.0
        P[a, 0] = np.where(along, (r[a, 1] * 2 - 1), xi); P[a, 2] = np.where(along, zi, (r[a, 1] - 0.5) * 1.3); P[a, 1] = y0 - 0.02; C[a] = s.acc * 0.17; S[a] = 0.8
        for q, sg in ((0, 1.0), (1, -1.0)):
            a = slice(5000 + q * 3000, 8000 + q * 3000); f = r[a, 0]; x = -0.65 + 1.45 * f; w = np.clip(1 - f / 0.83, 0, 1); w = w * w * (3 - 2 * w)
            P[a, 0] = x; P[a, 2] = sg * 0.34 * w + g[a, 2] * 0.004; P[a, 1] = y0 + g[a, 1] * 0.004
            pul = np.exp(-((((f - t * 0.55 - q * 0.0) % 1) - 0.5) / 0.05) ** 2); C[a] = s.acc[None, :] * 0.8 + s.CORAL[None, :] * (2.6 * ph * pul)[:, None]; S[a] = 1.0 + 0.5 * pul
            a = slice(11000 + q * 2500, 13500 + q * 2500); P[a] = s.gn[a] * 0.075 + np.array([-0.65, y0 + 0.07, sg * 0.34], 'float32'); C[a] = s.CORAL * (1.8 + 0.6 * math.sin(2.2 * t + q)); S[a] = 1.1
        a = slice(16000, 17500); P[a] = s.gn[a] * 0.06 + np.array([0.82, y0 + 0.05, 0.0], 'float32'); C[a] = s.WARM * (0.7 + 3.0 * ent * math.exp(-((t * 0.55) % 1) / 0.12)); S[a] = 1.1
        a = slice(17500, 23500); f = r[a, 0]; P[a, 0] = -0.65 + g[a, 0] * 0.01; P[a, 2] = 0.34 - 0.68 * f; P[a, 1] = y0 + 0.14 + 0.5 * np.sin(np.pi * f) + g[a, 1] * 0.01
        pul = 0.5 + 0.5 * np.sin(6.2832 * (f * 2 - t * 0.8)); C[a] = s.CORAL[None, :] * (ent * (1.0 + 2.2 * pul))[:, None]; S[a] = 1.1
        a = slice(23500, n); P[a, 0] = (r[a, 0] * 2 - 1) * 0.95; P[a, 2] = (r[a, 1] - 0.5) * 1.2; P[a, 1] = y0 + ((t * 0.04 * (0.5 + r[a, 3]) + r[a, 2]) % 1) * 0.9; C[a] = s.acc * 0.2; S[a] = 0.8
        return P, C, S, 0.35 + 0.2 * math.sin(0.25 * t), 0.5
    def k_waveguides(s, cfg, u, tau, t):
        """A hundred tracks for light side by side on a chip, each with its qubit. 'on' lights them one after another; 'bad' of them stay dark."""
        n, r, g, P, C, S = s.base(); on = s.kf(cfg, 'on', u, [1, 1]); N = 100; bad = cfg.get('bad', 1); nl = 21000; a = slice(0, nl); k = np.arange(nl) * N // nl
        rank = np.random.default_rng(11).permutation(N); dead = rank[k] < bad; lit = (rank[k] < on * N) & ~dead; f = r[a, 0]
        P[a, 0] = (f * 2 - 1) * 0.95; P[a, 2] = (k / (N - 1) - 0.5) * 1.7; P[a, 1] = -0.2 + g[a, 1] * 0.003
        pul = np.exp(-((((f - t * 0.35 - rank[k] * 0.13) % 1) - 0.5) / 0.06) ** 2); C[a] = np.where(lit[:, None], s.acc[None, :] * 0.75 + s.CORAL[None, :] * (1.6 * pul)[:, None], s.acc[None, :] * 0.1); S[a] = 0.95
        a = slice(nl, n); m = n - nl; k2 = np.arange(m) * N // m; qx = (np.random.default_rng(12).random(N) * 1.4 - 0.7)[k2]; d2 = rank[k2] < bad; l2 = (rank[k2] < on * N) & ~d2
        P[a] = s.gn[a] * 0.02; P[a, 0] += qx; P[a, 2] += (k2 / (N - 1) - 0.5) * 1.7; P[a, 1] += -0.18; C[a] = np.where(l2[:, None], s.CORAL[None, :] * 2.2, np.where(d2[:, None], np.array([0.5, 0.08, 0.08], 'float32')[None, :], s.acc[None, :] * 0.12)); S[a] = 1.0
        return P, C, S, 0.25 * math.sin(0.2 * t) + 0.3, 0.75
    def k_stacks(s, cfg, u, tau, t):
        """Two stacks of discs, one disc per fifty points: what a ledger claims ('a' discs, warm, swaying) beside what was measured ('b' discs). 'grow' drops the first stack into place, 'show' the second."""
        n, r, g, P, C, S = s.base(); A = int(cfg.get('a', 58)); B = int(cfg.get('b', 17)); grow = s.kf(cfg, 'grow', u, [1, 1]); show = float(ease((u - cfg.get('show_at', [0, 0])[0]) / max(1e-6, cfg.get('show_at', [0, 0])[1] - cfg.get('show_at', [0, 0])[0]))) if 'show_at' in cfg else cfg.get('show', 1.0)
        nb = n - 2500; nd = A + B; per = nb // nd; a = slice(0, nb); k = np.minimum(np.arange(nb) // per, nd - 1); left = k < A; j = np.where(left, k, k - A).astype('float32'); dy = 1.5 / max(A, B)
        up = np.clip(np.where(left, A * grow, B * show) - j, 0, 1); rim = r[a, 3] < 0.5; th = r[a, 0] * 6.2832; rad = np.where(rim, 0.25, 0.25 * np.sqrt(r[a, 1]))
        lean = np.where(left, 0.0016 * j * math.sin(0.7 * t) + 0.0006 * j * np.sin(j * 0.33), 0.0)                 # the tall stack is not quite straight, and sways
        P[a, 0] = np.where(left, -0.48, 0.48) + lean + rad * np.cos(th); P[a, 2] = rad * np.sin(th)
        P[a, 1] = -0.72 + j * dy + np.where(rim, (r[a, 2] - 0.5) * dy * 0.6, dy * 0.3) + (1 - up) ** 2 * 1.1
        C[a] = np.where(left[:, None], s.CORAL[None, :] * 2.0, s.acc[None, :] * 2.1) * (np.where(rim, 0.95, 0.4) * up)[:, None]; S[a] = 1.0
        b = slice(nb, n); th = r[b, 0] * 6.2832; P[b, 0] = 1.05 * np.cos(th); P[b, 2] = 0.62 * np.sin(th); P[b, 1] = -0.745; C[b] = s.acc * 0.26; S[b] = 0.8
        return P, C, S, 0.22 * math.sin(0.22 * t) + cfg.get('yaw', 0.12), cfg.get('pitch', 0.2)
    OPERA = 'e2e4 e7e5 g1f3 d7d6 d2d4 c8g4 d4e5 g4f3 d1f3 d6e5 f1c4 g8f6 f3b3 d8e7 b1c3 c7c6 c1g5 b7b5 c3b5 c6b5 c4b5 b8d7 e1c1+a1d1 a8d8 d1d7 d8d7 h1d1 e7e6 b5d7 f6d7 b3b8 d7b8 d1d8'.split()      # a real game of 1858, seventeen moves, ending in mate: the moves are facts, free to use
    def chess(s, m=560):
        """Built once: the six piece shapes as clouds of points, and where every piece stands at every moment of the game."""
        if hasattr(s, '_chess'): return s._chess
        rng = np.random.default_rng(11); R = 0.085
        def cloud(parts):                                             # points on the surfaces of simple solids: f = a band of a turned shape, e = an egg, b = a bar, k = a ring of small balls, c = a band with gaps (battlements)
            w = np.array([q[-1] for q in parts], 'float64'); cnt = np.floor(w / w.sum() * m).astype(int); cnt[0] += m - cnt.sum(); out = []
            for q, c_ in zip(parts, cnt):
                h = rng.uniform(0, 1, c_); an = rng.uniform(0, 6.2832, c_); d = rng.normal(0, 1, (c_, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
                if q[0] in 'fc':
                    _, y0, y1, r0, r1, _w = q; an = (np.floor(an / 1.5708) + rng.uniform(0.0, 0.58, c_)) * 1.5708 if q[0] == 'c' else an; rad = r0 + (r1 - r0) * h; o = np.stack([rad * np.cos(an), y0 + (y1 - y0) * h, rad * np.sin(an)], 1)
                elif q[0] == 'e': _, cx, cy, cz, rx, ry, rz, tilt, _w = q; o = d * np.array([rx, ry, rz]); ct, st = math.cos(tilt), math.sin(tilt); o = np.stack([o[:, 0], o[:, 1] * ct - o[:, 2] * st, o[:, 1] * st + o[:, 2] * ct], 1) + np.array([cx, cy, cz])
                elif q[0] == 'b': _, cx, cy, cz, hx, hy, hz, _w = q; o = rng.uniform(-1, 1, (c_, 3)) * np.array([hx, hy, hz]) + np.array([cx, cy, cz])
                else: _, y, rr, br, nb, _w = q; kk = rng.integers(0, nb, c_) * 6.2832 / nb; o = d * br + np.stack([rr * np.cos(kk), np.full(c_, y), rr * np.sin(kk)], 1)
                out.append(o)
            return (np.concatenate(out) * 0.86).astype('float32')
        base = [('f', 0, 0.028, R, R, 2.0), ('f', 0.028, 0.042, R, 0.058, 0.9)]
        T = dict(
            p=cloud(base + [('f', 0.042, 0.15, 0.054, 0.028, 2.2), ('f', 0.15, 0.163, 0.048, 0.048, 0.9), ('e', 0, 0.208, 0, 0.047, 0.047, 0.047, 0, 3.2)]),
            r=cloud(base + [('f', 0.042, 0.225, 0.058, 0.05, 3.0), ('f', 0.225, 0.24, 0.05, 0.074, 0.9), ('f', 0.24, 0.30, 0.074, 0.074, 2.2), ('c', 0.30, 0.34, 0.074, 0.074, 1.6), ('c', 0.30, 0.34, 0.058, 0.058, 0.8)]),
            n=cloud(base + [('f', 0.042, 0.11, 0.058, 0.046, 1.4), ('e', 0, 0.19, -0.012, 0.04, 0.095, 0.048, -0.22, 2.6), ('e', 0, 0.285, 0.03, 0.034, 0.046, 0.082, 0.5, 3.0), ('e', 0, 0.345, -0.02, 0.012, 0.034, 0.016, -0.2, 0.7)]),
            b=cloud(base + [('f', 0.042, 0.2, 0.055, 0.028, 2.5), ('f', 0.2, 0.214, 0.05, 0.05, 0.9), ('e', 0, 0.288, 0, 0.042, 0.068, 0.042, 0, 3.0), ('e', 0, 0.366, 0, 0.014, 0.014, 0.014, 0, 0.6)]),
            q=cloud(base + [('f', 0.042, 0.27, 0.062, 0.03, 2.8), ('f', 0.27, 0.284, 0.055, 0.055, 0.9), ('f', 0.284, 0.375, 0.034, 0.068, 2.2), ('k', 0.392, 0.064, 0.014, 7, 1.8), ('e', 0, 0.412, 0, 0.02, 0.02, 0.02, 0, 0.6)]),
            k=cloud(base + [('f', 0.042, 0.29, 0.066, 0.034, 2.8), ('f', 0.29, 0.305, 0.06, 0.06, 0.9), ('f', 0.305, 0.385, 0.04, 0.066, 2.0), ('b', 0, 0.452, 0, 0.011, 0.066, 0.011, 1.4), ('b', 0, 0.468, 0, 0.044, 0.011, 0.011, 1.1)]))
        sq = lambda q: (ord(q[0]) - 97, int(q[1]) - 1); pcs = []; at = {}
        for rank, col, row in ((0, 0, 'rnbqkbnr'), (1, 0, 'pppppppp'), (6, 1, 'pppppppp'), (7, 1, 'rnbqkbnr')):
            for f_, ty in enumerate(row): at[(f_, rank)] = len(pcs); pcs.append(dict(ty=ty, col=col, home=(f_, rank), mv=[], cap=None))
        for k_, mvs in enumerate(s.OPERA):
            for j_, mv in enumerate(mvs.split('+')):
                a_, b_ = sq(mv[:2]), sq(mv[2:4]); i_ = at.pop(a_)
                if b_ in at and j_ == 0: pcs[at[b_]]['cap'] = k_
                at[b_] = i_; pcs[i_]['mv'].append((k_, a_, b_))
        s._chess = (T, pcs, m); return s._chess
    def k_board(s, cfg, u, tau, t):
        """A chessboard with a real game played on it, move by move: six kinds of piece told apart by their outline, a different piece each move, taken pieces lifting off the board. 'plies': [from, to] sets which stretch of the game this scene plays, so each scene shows a later position; 'turn' is how far the camera swings during the scene."""
        n, r, g, P, C, S = s.base(); T, pcs, m = s.chess(); nb = 7000; a = slice(0, nb); x = r[a, 0] * 2 - 1; z = r[a, 1] * 2 - 1; fx = np.floor((x + 1) * 4); fz = np.floor((z + 1) * 4); par = (fx + fz) % 2
        pl = cfg.get('plies'); ply = (pl[0] + (pl[1] - pl[0]) * min(1.0, max(0.0, (u - 0.05) / 0.88))) if pl else min(len(s.OPERA) + 1.0, t / 1.7); k0 = int(ply); fr_ = ply - k0; mate = float(ease((ply - len(s.OPERA)) / 0.6)) if ply >= len(s.OPERA) else 0.0
        lit = np.zeros(nb, 'float32'); P[a, 0] = x; P[a, 1] = -0.45; P[a, 2] = z; ctr = lambda q: (-1 + (q[0] + 0.5) / 4, -1 + (q[1] + 0.5) / 4)
        for i_, pc in enumerate(pcs):
            b = slice(nb + m * i_, nb + m * (i_ + 1)); px, pz = ctr(pc['home']); oy = 0.0; glow = 1.0
            for (k_, a_, b_) in pc['mv']:
                if ply >= k_ + 1: px, pz = ctr(b_); glow = 1.0 + 0.45 * max(0.0, 1 - (ply - k_ - 1) / 1.5)          # the piece that just moved stays a little brighter
                elif ply > k_:
                    f_ = float(ease((ply - k_) / 0.62)); (x0, z0), (x1, z1) = ctr(a_), ctr(b_); px, pz = x0 + (x1 - x0) * f_, z0 + (z1 - z0) * f_; oy = math.sin(math.pi * f_) * (0.34 if pc['ty'] == 'n' else 0.07 + 0.05 * math.hypot(x1 - x0, z1 - z0)); glow = 1.7
                    lit += ((fx == b_[0]) & (fz == b_[1])) * (0.4 + 0.6 * f_)                                         # the square it is going to lights up
            gone = 0.0 if pc['cap'] is None else min(1.0, max(0.0, (ply - pc['cap'] - 0.42) / 0.5)); L = T[pc['ty']]; dz = 1.0 if pc['col'] == 0 else -1.0
            P[b, 0] = px + L[:, 0] + s.gn[b, 0] * 0.22 * gone ** 2; P[b, 2] = pz + L[:, 2] * dz + s.gn[b, 2] * 0.22 * gone ** 2; P[b, 1] = -0.45 + oy + L[:, 1] + (0.55 * gone + 0.3 * r[b, 2] * gone) * gone
            col = s.WARM * 1.55 if pc['col'] == 0 else s.BLUE * 1.5
            if mate > 0 and pc['ty'] == 'k' and pc['col'] == 1: col = col * (1 - mate) + s.CORAL * (2.4 + 0.9 * math.sin(5 * t)) * mate                        # the king that is mated turns coral
            C[b] = col * glow * (1 - gone) ** 1.5; S[b] = 1.25
        edge = np.minimum(np.abs((x + 1) * 4 - np.round((x + 1) * 4)), np.abs((z + 1) * 4 - np.round((z + 1) * 4))) < 0.035                                                   # the lines between squares, so the board reads as a board from any angle
        C[a] = s.acc * (np.where(par, 2.3, 0.22) + np.where(edge, 1.3, 0.0) + 1.8 * np.minimum(lit, 1.0))[:, None]; S[a] = 1.2
        vals = cfg.get('cols'); c0 = nb + m * 32
        if vals:                                                 # columns of grains beside the board, in proportion to the numbers given
            mm = (n - c0) // len(vals); grow = s.kf(cfg, 'grow', u, [0, 1])
            for k, v in enumerate(vals):
                b = slice(c0 + mm * k, c0 + mm * (k + 1)); P[b, 0] = 1.28 + g[b, 0] * 0.035; P[b, 2] = -0.35 + 0.7 * k + g[b, 2] * 0.035; P[b, 1] = -0.45 + r[b, 2] * 1.5 * v / max(vals) * grow; C[b] = (s.CORAL * 2.6 if k == 0 else s.acc * 2.2); S[b] = 1.6
        return P, C, S, cfg.get('yaw', 0.6) + cfg.get('turn', 0.3) * (u - 0.5), cfg.get('pitch', 0.58)
    def fig(s, P, b, x, y, z, h=0.34):
        """A standing figure in grains: a round head on a tapering body."""
        r = s.rnd; head = r[b, 3] < 0.32; hh = r[b, 2]; ang = r[b, 4] * 6.2832; rad = h * (0.2 - 0.12 * hh) * np.sqrt(r[b, 0])
        P[b, 0] = x + np.where(head, s.gn[b, 0] * h * 0.16, rad * np.cos(ang)); P[b, 2] = z + np.where(head, s.gn[b, 2] * h * 0.16, rad * np.sin(ang)); P[b, 1] = y + np.where(head, h * 0.86 + s.gn[b, 1] * h * 0.16, h * 0.68 * hh)
    def k_bubbles(s, cfg, u, tau, t):
        """Three hundred chat bubbles falling into two piles: the three in ten about work (blue, left) and the seven in ten about the rest of life (warm, right). 'fill' is how many have landed."""
        n, r, g, P, C, S = s.base(); fill = s.kf(cfg, 'fill', u, [0, 1]); N = 300; per = n // N; k = np.minimum(np.arange(n) // per, N - 1)
        j = np.arange(N); work = j < 90; col = np.where(work, j % 6, (j - 90) % 14); row = np.where(work, j // 6, (j - 90) // 14); sx = np.where(work, -0.98 + col * 0.085, -0.25 + col * 0.085); sy = -0.72 + row * 0.085
        order = s.rnd[:N, 1] * 0.7 + 0.3 * row / 15.0; a = np.clip((fill * 1.3 - order) / 0.3, 0, 1); a = 1 - (1 - a) ** 3; y = sy + (1 - a) * (1.9 + order); wob = 0.02 * np.sin(3 * t + j) * (1 - a)
        P[:, 0] = (sx + wob)[k] + s.gn[:, 0] * 0.034; P[:, 1] = y[k] + s.gn[:, 1] * 0.026; P[:, 2] = s.gn[:, 2] * 0.012
        tl = r[:, 3] < 0.13; P[:, 0] = np.where(tl, (sx + wob)[k] - 0.016 - r[:, 4] * 0.016, P[:, 0]); P[:, 1] = np.where(tl, y[k] - 0.02 - r[:, 4] * 0.022 + (r[:, 2] - 0.5) * 0.012 * (1 - r[:, 4]), P[:, 1])      # each bubble's little tail, so it reads as speech
        C[:] = (np.where(work[:, None], s.BLUE[None, :] * 1.5, s.WARM[None, :] * 1.4) * (0.2 + 0.8 * a)[:, None])[k]; S[:] = 1.05
        if u >= cfg.get('intro', 0.0): la_ = float(min(1.0, max(0.0, (fill - 0.15) / 0.3))); s.lab += [(-0.76, -0.80, 0, 'WORK  ·  3 IN 10', s.BLUE, la_), (0.30, -0.80, 0, 'NOT WORK  ·  7 IN 10', s.WARM, la_)]
        if u < cfg.get('intro', 0.0):                                # before the count: a search box being typed into, then one question, one answer, and both gone
            U = u / cfg['intro']; cl = lambda v: float(min(1.0, max(0.0, v))); ab = cl((0.50 - U) / 0.06); typed = 1.05 * cl(U / 0.42); aq = cl((U - 0.50) / 0.05) * cl((0.97 - U) / 0.07); aa = cl((U - 0.68) / 0.05) * cl((0.97 - U) / 0.07)
            ib = slice(0, 4400); q = r[ib, 0]; W_, H_ = 0.66, 0.1; f4 = np.where(q < 0.43, q / 0.43, np.where(q < 0.5, (q - 0.43) / 0.07, np.where(q < 0.93, (q - 0.5) / 0.43, (q - 0.93) / 0.07)))
            P[ib, 0] = np.where(q < 0.43, -W_ + 2 * W_ * f4, np.where(q < 0.5, W_, np.where(q < 0.93, W_ - 2 * W_ * f4, -W_))) + g[ib, 0] * 0.004; P[ib, 1] = 0.1 + np.where(q < 0.43, H_, np.where(q < 0.5, H_ - 2 * H_ * f4, np.where(q < 0.93, -H_, -H_ + 2 * H_ * f4))) + g[ib, 1] * 0.004; P[ib, 2] = 0; C[ib] = s.acc * (1.5 * ab)
            it = slice(4400, 6400); P[it, 0] = -0.58 + r[it, 0] * typed; P[it, 1] = 0.1 + g[it, 1] * 0.014 * (np.sin(r[it, 0] * 60) > -0.3); P[it, 2] = 0; C[it] = s.WARM * (1.3 * ab); cr = slice(6400, 6800); P[cr, 0] = -0.58 + typed + 0.02; P[cr, 1] = 0.1 + (r[cr, 0] - 0.5) * 0.13; P[cr, 2] = 0; C[cr] = np.array([1, 1, 1], 'float32') * (2.0 * ab * (math.sin(7 * t) > -0.2))
            for sl, cx_, cy_, rx_, ry_, sg, col_, al in ((slice(6800, 11600), -0.32, 0.22, 0.30, 0.17, -1.0, s.BLUE * 1.9, aq), (slice(11600, 16400), 0.30, -0.2, 0.38, 0.21, 1.0, s.WARM * 1.7, aa)):
                th = r[sl, 0] * 6.2832; txt = r[sl, 1] < 0.3; tail = (r[sl, 1] >= 0.3) & (r[sl, 1] < 0.4); pop = 0.85 + 0.15 * cl(al * 3)
                P[sl, 0] = cx_ + np.where(txt, (r[sl, 2] * 2 - 1) * rx_ * 0.62 * (0.6 + 0.4 * (np.floor(r[sl, 3] * 3) != 2)), np.where(tail, sg * (rx_ * 0.55 + r[sl, 2] * 0.07), rx_ * np.cos(th))) * pop
                P[sl, 1] = cy_ + np.where(txt, (np.floor(r[sl, 3] * 3) - 1) * ry_ * 0.36 + g[sl, 1] * 0.006, np.where(tail, -ry_ * 0.8 - r[sl, 2] * 0.09 + (r[sl, 4] - 0.5) * 0.05 * (1 - r[sl, 2]), ry_ * np.sin(th))) * pop; P[sl, 2] = g[sl, 2] * 0.004; C[sl] = col_[None, :] * (al * np.where(txt, 0.75, 1.0))[:, None]
            C[16400:] *= 0.0
        return P, C, S, 0.10 * math.sin(0.25 * t), 0.06
    def k_orbit(s, cfg, u, tau, t):
        """One person with a bright companion close by, inside a ring of other people. As 'use' rises the companion grows brighter and the others drift outward and dim."""
        n, r, g, P, C, S = s.base(); use = s.kf(cfg, 'use', u, [0, 1]); m = 1500; s.fig(P, slice(0, 2600), 0.0, -0.5, 0.0, 0.5); C[0:2600] = s.WARM * 1.5
        b = slice(2600, 6600); pul = 1 + 0.12 * math.sin(2.2 * t); P[b] = s.gn[b] * (0.09 + 0.08 * use) * pul * r[b, 0:1] ** 0.33 + np.array([0.27, -0.1, 0.14], 'float32'); C[b] = s.acc * (1.2 + 2.8 * use); S[b] = 1.2
        R = 0.6 + 0.8 * use; s.lab += [(0.27, 0.2 + 0.08 * use, 0.14, 'THE CHATBOT', s.acc * 1.3, 1.0), (-0.06, -0.56, -0.02, 'YOU', s.WARM, 1.0), (0.0, -0.52, -(R + 0.16), 'OTHER PEOPLE', s.BLUE, (1.0 - 0.75 * use) * float(min(1.0, max(0.0, (0.45 - use) / 0.15))))]
        for j in range(12):
            b = slice(6600 + m * j, 6600 + m * (j + 1)); an = 6.2832 * j / 12 + 0.05 * t; s.fig(P, b, R * math.cos(an), -0.5, R * math.sin(an), 0.36); C[b] = s.BLUE * (1.4 * (1 - 0.88 * use))
        b = slice(6600 + m * 12, n); th = r[b, 0] * 6.2832; rr = 0.2 + 1.3 * r[b, 1]; P[b, 0] = rr * np.cos(th); P[b, 2] = rr * np.sin(th); P[b, 1] = -0.5; C[b] = s.acc * 0.12; S[b] = 0.8
        return P, C, S, 0.5 + 0.2 * (u - 0.5), 0.42
    def k_stairs(s, cfg, u, tau, t):
        """A staircase and two learners. One is lifted to the top on a disc of light (help in the moment); when the light goes it comes to rest on the same step as the other, who climbed alone. 'ph' runs 0 to 1 for the lift and 1 to 2 for the return."""
        n, r, g, P, C, S = s.base(); ph = s.kf(cfg, 'ph', u, [0, 2]); ns = 8; m = 1800; sx = lambda q: -0.95 + 0.24 * q; sy = lambda q: -0.75 + 0.16 * q
        for q in range(ns):
            b = slice(m * q, m * (q + 1)); top = r[b, 3] < 0.6; P[b, 0] = sx(q) + r[b, 0] * 0.24; P[b, 2] = (r[b, 1] - 0.5) * 0.7; P[b, 1] = sy(q) - np.where(top, 0.0, r[b, 2] * 0.16); P[b, 0] = np.where(top, P[b, 0], sx(q)); C[b] = s.acc[None, :] * np.where(top, 0.95, 0.42)[:, None]; S[b] = 1.0
        lift = float(ease(min(ph, 1.0))); back = float(ease(max(ph - 1.0, 0.0)) ); q1 = 1 + 6 * lift - 4 * back; q2 = 1 + 2 * min(ph / 2.0, 1.0); qi = int(q2); fr = float(ease(q2 - qi)); o = m * ns
        s.fig(P, slice(o, o + 2400), sx(q1) + 0.12, sy(q1) + 0.03, 0.17, 0.36); C[o:o + 2400] = s.WARM * 1.7; s.lab += [(sx(q1) + 0.12, sy(q1) + 0.62, 0.17, 'WITH THE TUTOR', s.WARM, 1.0), (sx(qi) + 0.12 + 0.24 * fr, sy(qi) + 0.16 * fr - 0.1, -0.5, 'ON ITS OWN', s.BLUE, 1.0)]
        s.fig(P, slice(o + 2400, o + 4800), sx(qi) + 0.12 + 0.24 * fr, sy(qi) + 0.16 * fr + 0.07 * math.sin(math.pi * fr), -0.17, 0.36); C[o + 2400:o + 4800] = s.BLUE * 1.5
        b = slice(o + 4800, n); glow = (1 - back) * (0.25 + 0.75 * lift); beam = r[b, 3] < 0.45; th = r[b, 0] * 6.2832; rr = 0.17 * np.sqrt(r[b, 1]) * np.where(beam, 0.5, 1.0)
        P[b, 0] = sx(q1) + 0.12 + rr * np.cos(th); P[b, 2] = 0.17 + rr * np.sin(th); P[b, 1] = sy(q1) + 0.02 - np.where(beam, r[b, 2] * 0.7, 0.0); C[b] = s.CORAL[None, :] * (2.6 * glow * np.where(beam, 0.5 * (1 - r[b, 2]), 1.0))[:, None]; S[b] = 1.1
        return P, C, S, 0.32 + 0.14 * (u - 0.5), 0.22
    def k_triad(s, cfg, u, tau, t):
        """Three lights at the corners of a triangle, joined by threads and lit one after another ('on' runs 0 to 3), each with its own sign inside: crossed strokes for the opponent (coral), a ring for the mirror (blue), ruled lines for the witness (warm)."""
        n, r, g, P, C, S = s.base(); on = s.kf(cfg, 'on', u, [0, 3]); V = np.array([[-0.9, -0.3, 0], [0.0, 0.5, 0], [0.9, -0.3, 0]], 'float32'); cols = [s.CORAL * 2.2, s.BLUE * 2.0, s.WARM * 2.0]; m = 6000
        for j in range(3):
            b = slice(m * j, m * (j + 1)); lit = float(ease(on - j)); sign = r[b, 1] < 0.42; v = r[b, 2] * 2 - 1; w_ = np.where(r[b, 3] < 0.5, 1.0, -1.0); th = r[b, 2] * 6.2832
            ex = [v * 0.13, 0.13 * np.cos(th), v * 0.14][j]; ey = [v * 0.13 * w_, 0.13 * np.sin(th), (np.floor(r[b, 3] * 3) - 1) * 0.07][j]
            up = -1.0 if j == 0 else 1.0; hd = r[b, 3] < 0.4; ax_ = np.where(hd, (r[b, 2] * 2 - 1) * 0.09, 0.0); ay_ = np.where(hd, up * (0.16 - np.abs(r[b, 2] * 2 - 1) * 0.1), (r[b, 2] * 2 - 1) * 0.16); mo = float(ease(on / 0.55))      # before the lights: three arrows, for what the longest users do (fewer personal chats, harder tasks, more success); they turn into the three signs
            ex = ax_ * (1 - mo) + ex * mo; ey = ay_ * (1 - mo) + ey * mo; sh = s.gn[b] * (0.24 + 0.02 * math.sin(1.6 * t + j)); P[b, 0] = V[j, 0] + np.where(sign, ex + g[b, 0] * 0.006, sh[:, 0]); P[b, 1] = V[j, 1] + np.where(sign, ey + g[b, 1] * 0.006, sh[:, 1]); P[b, 2] = np.where(sign, g[b, 2] * 0.006, sh[:, 2])
            C[b] = (cols[j][None, :] * (0.1 + 0.9 * lit) * mo + s.acc[None, :] * 1.9 * (1 - mo)) * np.where(sign, 1.5, 0.45 * mo)[:, None]; S[b] = 1.15; s.lab.append((float(V[j, 0]), float(V[j, 1]) - 0.3, 0.0, ['FEWER PERSONAL CHATS', 'HARDER TASKS', 'MORE SUCCESS'][j], s.acc * 1.3, 1 - mo)); s.lab.append((float(V[j, 0]), float(V[j, 1]) - 0.3, 0.0, ['OPPONENT', 'MIRROR', 'WITNESS'][j], cols[j] / 2.0, lit))
            e = slice(18000 + 2600 * j, 18000 + 2600 * (j + 1)); A, B = V[j], V[(j + 1) % 3]; f = r[e, 0]; P[e] = A[None, :] + (B - A)[None, :] * f[:, None] + g[e] * 0.006; pulse = np.exp(-((f - (0.35 * t + j / 3.0) % 1) ** 2) / 0.004); C[e] = s.acc[None, :] * ((0.2 + 1.5 * pulse) * min(1.0, on / 3 + 0.12))[:, None]; S[e] = 0.9
        b = slice(25800, n); P[b] = g[b] * 0.02 + np.array([0, -0.03, 0], 'float32'); C[b] = s.acc * 1.0
        return P, C, S, 0.22 * math.sin(0.3 * t), 0.05
    def k_clash(s, cfg, u, tau, t):
        """Two streams meeting head on: your plan from the left (warm) and the case against it from the right (coral). Sparks fly where they meet. As 'push' rises the opposing stream grows, the meeting point gives way and recovers, and the plan's stream draws into a tighter, brighter beam."""
        n, r, g, P, C, S = s.base(); push = s.kf(cfg, 'push', u, [0, 1]); h = 11000; xm = 0.05 - 0.3 * math.sin(push * math.pi) * (1 - 0.3 * push)
        a = slice(0, h); f = (r[a, 0] + 0.2 * t * (0.6 + 0.8 * r[a, 1])) % 1; w = 0.36 * (1 - 0.7 * push) * (0.35 + 0.65 * (1 - f)); P[a, 0] = -1.2 + (xm + 1.2) * f; P[a, 1] = g[a, 1] * w * 0.5; P[a, 2] = g[a, 2] * w * 0.5; C[a] = s.WARM[None, :] * ((0.45 + 1.7 * push) * (0.3 + 0.7 * f))[:, None]; S[a] = 1.0
        b = slice(h, 2 * h); f = (r[b, 0] + 0.2 * t * (0.6 + 0.8 * r[b, 1])) % 1; on = r[b, 2] < 0.2 + 0.8 * math.sin(min(1.0, push * 1.4) * math.pi / 2); P[b, 0] = 1.2 - (1.2 - xm) * f; P[b, 1] = g[b, 1] * 0.09 + 0.3 * np.sin(5 * f + r[b, 3] * 6.28) * (1 - f); P[b, 2] = g[b, 2] * 0.12; C[b] = s.CORAL[None, :] * (2.0 * on * (0.3 + 0.7 * f))[:, None]; S[b] = 1.0
        s.lab += [(-0.75, 0.34, 0, 'YOUR PLAN', s.WARM, 1.0), (0.72, 0.42, 0, 'THE CASE AGAINST IT', s.CORAL, 1.0)]
        c = slice(2 * h, n); f = (r[c, 0] + 0.5 * t * (0.5 + r[c, 1])) % 1; th = r[c, 2] * 6.2832; sp = 0.2 + 0.5 * math.sin(push * math.pi); P[c, 0] = xm + sp * f * np.cos(th) * 0.45; P[c, 1] = sp * f * np.sin(th) + 0.2 * f * f; P[c, 2] = sp * f * (r[c, 3] - 0.5); C[c] = np.array([1.0, 0.95, 0.85], 'float32')[None, :] * (2.8 * (1 - f) ** 2 * (0.25 + 0.75 * math.sin(push * math.pi)))[:, None]; S[c] = 1.1
        return P, C, S, 0.16 * math.sin(0.2 * t) + 0.12, 0.1
    def k_rings(s, cfg, u, tau, t):
        """The cut face of a tree trunk putting on a ring a year ('years'): each ring a year's answers. The newest ring glows; a line of small upright marks from the heart to the bark is the same question, asked every year."""
        n, r, g, P, C, S = s.base(); yrs = s.kf(cfg, 'years', u, [1, 20]); K = 20; m = 1150; dr = 0.046
        for k in range(K):
            b = slice(m * k, m * (k + 1)); th = r[b, 0] * 6.2832; grow = float(np.clip(yrs - k, 0, 1)); wob = 1 + 0.035 * np.sin(3 * th + 1.7 * k) + 0.02 * np.sin(7 * th + 0.6 * k)
            rad = dr * (k + grow) * wob + g[b, 0] * 0.004 * (1 + (r[b, 1] < 0.3) * 2.0); P[b, 0] = rad * np.cos(th); P[b, 2] = rad * np.sin(th); P[b, 1] = -0.2 + g[b, 1] * 0.004
            new = float(np.clip(1 - abs(yrs - k - 0.5) / 1.2, 0, 1)); C[b] = (s.WARM * (0.55 + 0.4 * (k % 2)) * (1 - new) + s.acc * 2.8 * new) * grow; S[b] = 1.0
        o = m * K; b = slice(o, o + 2400); kk = np.arange(2400) * K // 2400; P[b, 0] = dr * (kk + 0.5); P[b, 2] = g[b, 2] * 0.01; P[b, 1] = -0.19 + r[b, 1] * 0.09 * (1 + 0.7 * np.sin(kk * 1.3)); C[b] = s.CORAL[None, :] * (2.2 * (kk < yrs))[:, None]; S[b] = 1.1
        b = slice(o + 2400, n); th = r[b, 0] * 6.2832; rad = dr * (min(yrs, K) + 0.25) * (1 + 0.035 * np.sin(3 * th)) + np.abs(g[b, 0]) * 0.012; P[b, 0] = rad * np.cos(th); P[b, 2] = rad * np.sin(th); P[b, 1] = -0.2 - r[b, 1] * 0.3; C[b] = s.WARM * 0.32; S[b] = 0.9
        s.lab.append((dr * (min(yrs, K) + 3.2), -0.12, 0.0, 'YEAR %d' % int(min(yrs, K)), s.CORAL, 1.0))
        return P, C, S, 0.4 + 0.3 * (u - 0.5), 0.74
    def k_calib(s, cfg, u, tau, t):
        """Twenty predictions dropping into a tall glass one by one ('n'). The ones that came true stack up bright; the ones that did not turn coral and fall aside. A warm ring marks how sure you said you were (sixteen of twenty); the stack ends at eleven."""
        n, r, g, P, C, S = s.base(); N = s.kf(cfg, 'n', u, [0, 20]); hits = [1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0]; m = 1000; dy = 0.075; stack = 0; miss = 0
        for j in range(20):
            b = slice(m * j, m * (j + 1)); a = float(np.clip(N - j, 0, 1)); e = 1 - (1 - a) ** 3; th = r[b, 0] * 6.2832; rad = 0.17 * np.sqrt(r[b, 1])
            if hits[j]: tx, ty, col, sc = -0.15, -0.72 + dy * stack, s.acc * 2.0, 1.0; stack += 1
            else: tx, ty, col, sc = 0.45 + 0.13 * (miss % 3), -0.72 + 0.06 * (miss // 3), s.CORAL * 1.7, 0.6; miss += 1
            x = -0.15 + (tx + 0.15) * e; y = ty + (1 - e) * 1.7; P[b, 0] = x + rad * np.cos(th) * sc; P[b, 2] = rad * np.sin(th) * sc; P[b, 1] = y + (r[b, 2] - 0.5) * dy * 0.55; C[b] = col * (0.4 + 0.6 * e) * (1.0 if a > 0 else 0.0); S[b] = 1.1
        o = 20000; b = slice(o, o + 4200); th = r[b, 0] * 6.2832; P[b, 0] = -0.15 + 0.2 * np.cos(th); P[b, 2] = 0.2 * np.sin(th); P[b, 1] = -0.76 + r[b, 1] * 20 * dy; C[b] = np.array([0.8, 0.9, 1.0], 'float32') * 0.2; S[b] = 0.8
        b = slice(o + 4200, n); th = r[b, 0] * 6.2832; P[b, 0] = -0.15 + 0.235 * np.cos(th); P[b, 2] = 0.235 * np.sin(th); P[b, 1] = -0.76 + 16 * dy + g[b, 1] * 0.004; C[b] = s.WARM * 2.4; S[b] = 1.1
        dn = int(N); s.lab += [(0.66, -0.76 + 16 * dy + 0.035, 0.0, 'YOU SAID: 80% SURE', s.WARM, 1.0), (-0.72, -0.72 + dy * max(1, sum(hits[:dn])) + 0.03, 0.0, 'CAME TRUE: %d OF %d' % (sum(hits[:dn]), dn), s.acc * 1.3, 1.0 if dn > 0 else 0.0), (0.6, -0.84, 0.0, 'DID NOT', s.CORAL, 1.0 if dn - sum(hits[:dn]) > 0 else 0.0)]
        return P, C, S, 0.35 + 0.25 * (u - 0.5), 0.2
    def k_thread(s, cfg, u, tau, t):
        """Single sparks that flare and die (one question, one answer, gone) are drawn together ('join') into one long thread winding upward: a conversation kept for years."""
        n, r, g, P, C, S = s.base(); join = s.kf(cfg, 'join', u, [0, 1]); f = np.arange(n) / n; th = f * 6.2832 * 7; rad = 0.8 * (1 - 0.55 * f); hx = rad * np.cos(th); hz = rad * np.sin(th); hy = -0.75 + 1.5 * f
        K = 150; k = (f * K).astype(int); cx = (s.rnd[:K, 0] * 2 - 1)[k]; cy = (s.rnd[:K, 1] * 2 - 1)[k] * 0.75; cz = (s.rnd[:K, 2] * 2 - 1)[k] * 0.6; ph = (t * 0.4 + s.rnd[:K, 3][k]) % 1; flare = 0.10 + np.exp(-((ph - 0.2) ** 2) / 0.02)
        w = np.clip(float(ease(join)) * 1.35 - 0.35 * f, 0, 1); w = w * w * (3 - 2 * w)
        P[:, 0] = (cx + g[:, 0] * 0.045) * (1 - w) + (hx + g[:, 0] * 0.007) * w; P[:, 1] = (cy + g[:, 1] * 0.045) * (1 - w) + (hy + g[:, 1] * 0.007) * w; P[:, 2] = (cz + g[:, 2] * 0.03) * (1 - w) + (hz + g[:, 2] * 0.007) * w
        run = np.exp(-((f - (0.12 * t) % 1.2) ** 2) / 0.002); C[:] = s.WARM[None, :] * ((1 - w) * 2.6 * flare + w * (0.8 + 2.2 * run))[:, None]; S[:] = 1.0
        return P, C, S, 0.2 + 0.07 * t, 0.28
    def kv(s, cfg, key, u, default, at=None):
        a, b = cfg.get(key, default); u0, u1 = cfg.get(key + '_at', at or cfg.get('at', [0.15, 0.85])); return a + (b - a) * float(ease((u - u0) / max(1e-6, u1 - u0)))
    def k_sheet(s, cfg, u, tau, t):
        """Gravity as a sheet dented by a weight. 'split': the sheet itself comes apart into two faint copies, dented in two different places (a field in two states at once). 'noise': one sheet that shivers. 'tie': two marked spots that shiver in step, joined by an arc."""
        n, r, g, P, C, S = s.base(); split = s.kv(cfg, 'split', u, [0, 0]); noise = s.kv(cfg, 'noise', u, [0, 0]); tie = s.kv(cfg, 'tie', u, [0, 0]); ns = 16000; TEAL = np.array([0.4, 1.0, 0.85], 'float32')
        b = slice(0, ns); cp = np.where(r[b, 4] < 0.5, -1.0, 1.0); ax = r[b, 3] < 0.5
        x = np.where(ax, r[b, 0] * 2.3 - 1.15, np.round((r[b, 0] * 2.3 - 1.15) / 0.115) * 0.115); z = np.where(ax, np.round((r[b, 1] * 1.7 - 0.85) / 0.115) * 0.115, r[b, 1] * 1.7 - 0.85)
        xc = cp * 0.45 * split; d2 = (x - xc) ** 2 + z ** 2; shiver = noise * 0.03 * (np.sin(7 * x + 2.6 * t) * np.sin(6 * z - 2.1 * t) + 0.6 * np.sin(11 * x - 3.3 * t + 2 * z))
        P[b, 0] = x; P[b, 2] = z; P[b, 1] = -0.2 - 0.42 * np.exp(-d2 / 0.085) + shiver + cp * 0.13 * split
        col = np.where((cp < 0)[:, None], (s.BLUE * (1 - split) + TEAL * split)[None, :], (s.BLUE * (1 - split) + s.WARM * split)[None, :]); flick = 1 - 0.3 * split * (0.5 + 0.5 * np.sin(2.4 * t + cp * 1.57))
        C[b] = col * ((0.5 + 1.0 * np.exp(-d2 / 0.2) + 0.9 * noise * np.abs(np.sin(7 * x + 2.6 * t) * np.sin(6 * z - 2.1 * t))) * flick * (1 + 0.9 * split))[:, None]; S[b] = 0.95
        m = slice(ns, ns + 4000); cm = np.where(r[m, 4] < 0.5, -1.0, 1.0); P[m] = s.gn[m] * 0.085 * r[m, 0:1] ** 0.33; P[m, 0] += cm * 0.45 * split; P[m, 1] += -0.2 - 0.42 + 0.08 + cm * 0.13 * split + noise * 0.012 * math.sin(4.2 * t)
        C[m] = s.acc[None, :] * ((2.6 - 1.1 * split) * (1 - 0.4 * split * (0.5 + 0.5 * np.sin(2.4 * t + cm * 1.57))) * cfg.get('mass', 1.0))[:, None]; S[m] = 1.15
        o = ns + 4000; pul = 0.5 + 0.5 * math.sin(4.2 * t)
        for j, sx_ in enumerate((-0.7, 0.7)):
            q = slice(o + 1400 * j, o + 1400 * (j + 1)); th = r[q, 0] * 6.2832; rad = 0.1 * (1 + 0.3 * pul) + g[q, 0] * 0.006; P[q, 0] = sx_ + rad * np.cos(th); P[q, 2] = rad * np.sin(th); P[q, 1] = -0.2 - 0.42 * math.exp(-(sx_ ** 2) / 0.085) + 0.02 + 0.06 * tie * (pul - 0.5); C[q] = s.CORAL * (tie * (0.8 + 2.4 * pul)); S[q] = 1.1
        a_ = slice(o + 2800, o + 4400); f = r[a_, 0] * 2 - 1; P[a_, 0] = f * 0.7; P[a_, 1] = -0.16 + 0.5 * (1 - f * f) + g[a_, 1] * 0.005; P[a_, 2] = g[a_, 2] * 0.005; C[a_] = s.CORAL * (tie * (0.7 + 1.9 * pul)); S[a_] = 1.0
        rest = slice(o + 4400, n); P[rest, 0] = r[rest, 0] * 2.6 - 1.3; P[rest, 1] = r[rest, 1] * 1.3 - 0.4; P[rest, 2] = r[rest, 2] * 2 - 1; C[rest] = s.acc * 0.05; S[rest] = 0.8
        if split > 0.02: s.lab.append((0.0, 0.34, 0.0, cfg.get('q', 'THE FIELD ITSELF, IN TWO STATES AT ONCE?'), s.WARM, split))
        if tie > 0.02: s.lab += [(-0.7, 0.1, 0.0, 'A JITTER HERE', s.CORAL, tie), (0.7, 0.1, 0.0, 'THE SAME JITTER THERE', s.CORAL, tie)]
        if cfg.get('name'): s.lab.append((0.0, 0.56, 0.0, cfg['name'], s.BLUE * 1.3, float(min(1.0, max(0.0, (u - 0.05) / 0.1))) * (1 - split)))
        return P, C, S, 0.18 * math.sin(0.22 * t) + 0.1, 0.5
    def k_pair(s, cfg, u, tau, t):
        """The tabletop test. Two small weights; each is put in two places at once ('sup'); gravity pulls between every pairing, hardest where they are closest ('pull'); a braid then ties the two ('knot')."""
        n, r, g, P, C, S = s.base(); sup = s.kv(cfg, 'sup', u, [0, 1], [0.12, 0.35]); pull = s.kv(cfg, 'pull', u, [0, 1], [0.42, 0.6]); knot = s.kv(cfg, 'knot', u, [0, 1], [0.7, 0.92]); m = 4200; cen = (-0.55, 0.55); cols = (s.WARM, s.BLUE); dx = 0.2
        for j in range(2):
            b = slice(m * j, m * (j + 1)); side = np.where(r[b, 4] < 0.5, -1.0, 1.0); P[b] = s.gn[b] * 0.11 * r[b, 0:1] ** 0.33; P[b, 0] += cen[j] + side * dx * sup; P[b, 1] += 0.02 * math.sin(1.3 * t + j)
            C[b] = cols[j][None, :] * (2.1 * (1 - 0.5 * sup * (0.5 + 0.5 * np.sin(3.0 * t + side * 1.57 + j))))[:, None]; S[b] = 1.15
            s.lab.append((cen[j], 0.36, 0.0, 'WEIGHT ' + 'AB'[j], cols[j], 1.0))
        o = 2 * m; k = 2600
        for q, (sa, sb) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
            b = slice(o + k * q, o + k * (q + 1)); xa = cen[0] + sa * dx; xb = cen[1] + sb * dx; d = xb - xa; f = (r[b, 0] + 0.12 * t * (0.6 + r[b, 1])) % 1; st = (0.7 / d) ** 2; bow = (q - 1.5) * 0.15
            P[b, 0] = xa + d * f; P[b, 1] = bow * np.sin(np.pi * f) + g[b, 1] * 0.012; P[b, 2] = g[b, 2] * 0.012; C[b] = s.acc[None, :] * (pull * min(2.6, 2.0 * st) * (0.3 + 0.7 * np.sin(np.pi * f)))[:, None]; S[b] = 0.9
        b = slice(o + 4 * k, n); f = r[b, 0]; ph = np.where(r[b, 1] < 0.5, 0.0, np.pi); grow = np.clip(knot * 1.25 - np.abs(f - 0.5) * 0.5, 0, 1); w_ = f * 6.2832 * 6 + ph + 1.5 * t
        P[b, 0] = -0.55 + 1.1 * f; P[b, 1] = -0.42 - 0.12 * np.sin(np.pi * f) + 0.05 * np.sin(w_); P[b, 2] = 0.05 * np.cos(w_); C[b] = np.array([1.0, 0.93, 0.7], 'float32')[None, :] * (2.6 * grow)[:, None]; S[b] = 1.0
        s.lab.append((0.0, -0.72, 0.0, 'ENTANGLED', np.array([1.0, 0.93, 0.7], 'float32'), knot))
        if sup > 0.02 and knot < 0.5: s.lab.append((0.0, 0.58, 0.0, 'EACH ONE IN TWO PLACES AT ONCE', s.acc * 1.2, sup * (1 - 2 * knot)))
        return P, C, S, 0.12 * math.sin(0.25 * t), 0.08
    def k_plates(s, cfg, u, tau, t):
        """Two thin plates, each in two places at once, slid between each other like the fingers of two hands ('mesh'): plate A warm, plate B blue, in the order A B A B. Motes between them flicker in step (the linked jitter). A braid then ties the plates ('knot')."""
        n, r, g, P, C, S = s.base(); mesh = s.kv(cfg, 'mesh', u, [0, 1], [0.1, 0.4]); knot = s.kv(cfg, 'knot', u, [0, 1], [0.6, 0.85]); jit = s.kv(cfg, 'jit', u, [0, 1], [0.84, 0.92]); m = 3800; xs = [-0.6, -0.2, 0.2, 0.6]; who = [0, 1, 0, 1]; cols = (s.WARM, s.BLUE); GOLD = np.array([1.0, 0.93, 0.7], 'float32')
        for j in range(4):
            b = slice(m * j, m * (j + 1)); w = who[j]; off = (1.05 if w == 0 else -1.05) * (1 - mesh); edge = r[b, 3] < 0.32; yy = r[b, 0] * 1.0 - 0.5; zz = r[b, 1] * 0.6 - 0.3
            yy = np.where(edge & (r[b, 2] < 0.5), np.where(r[b, 4] < 0.5, -0.5, 0.5), yy); zz = np.where(edge & (r[b, 2] >= 0.5), np.where(r[b, 4] < 0.5, -0.3, 0.3), zz)
            P[b, 0] = xs[j] + g[b, 0] * 0.006; P[b, 1] = yy + off; P[b, 2] = zz; sh = 0.5 + 0.5 * math.sin(2.6 * t + (0 if j < 2 else math.pi) + w * 0.8)
            C[b] = cols[w][None, :] * ((0.7 + 0.9 * sh) * np.where(edge, 1.7, 0.6))[:, None]; S[b] = 1.0
        o = 4 * m; q = slice(o, o + 6000); pul = 0.5 + 0.5 * math.sin(5.0 * t); P[q, 0] = r[q, 0] * 1.5 - 0.75 + 0.012 * math.sin(5.0 * t); P[q, 1] = r[q, 1] * 1.0 - 0.5 + 0.012 * math.cos(5.0 * t); P[q, 2] = r[q, 2] * 0.6 - 0.3; C[q] = s.CORAL * (mesh * (0.15 + 1.25 * pul) * (1 + 2.2 * jit)); S[q] = 0.9 + 0.25 * jit
        b = slice(o + 6000, n); f = r[b, 0]; ph = np.where(r[b, 1] < 0.5, 0.0, np.pi); grow = np.clip(knot * 1.25 - np.abs(f - 0.5) * 0.5, 0, 1); w_ = f * 6.2832 * 5 + ph + 1.5 * t
        P[b, 0] = -0.6 + 1.2 * f; P[b, 1] = 0.66 + 0.05 * np.sin(w_); P[b, 2] = 0.05 * np.cos(w_); C[b] = GOLD[None, :] * (2.6 * grow)[:, None]; S[b] = 1.0
        s.lab += [(0.0, 0.84, 0.0, 'ENTANGLED', GOLD, knot), (-1.14, 0.2, 0.0, 'PLATE A', s.WARM, mesh), (1.0, -0.2, 0.0, 'PLATE B', s.BLUE * 1.3, mesh), (0.0, -0.8, 0.0, 'EACH ONE IN TWO PLACES AT ONCE', s.acc * 1.2, mesh * (1 - knot)), (0.0, -0.8, 0.0, 'THE LINKED JITTER: NOT LOCAL', s.CORAL, jit)]
        return P, C, S, 0.36 + 0.1 * math.sin(0.3 * t), 0.14
    def k_dial(s, cfg, u, tau, t):
        """A gauge of how fast entanglement builds. The warm needle climbs ('v') and stops at a coral block: root two minus one, 41 percent of the quantum-gravity rate, the ceiling for classical gravity. A pale needle at 100 percent is quantum gravity ('q')."""
        n, r, g, P, C, S = s.base(); v = s.kv(cfg, 'v', u, [0, 1], [0.1, 0.45]); q = s.kv(cfg, 'q', u, [0, 1], [0.02, 0.12]); cap = math.sqrt(2) - 1; R_ = 0.85; cy = -0.5; push = s.kv(cfg, 'push', u, [0, 1], [0.55, 0.95]); back = abs(math.sin(push * math.pi * 3)) * (1 - 0.4 * push) if 0 < push < 1 else 0.0; v = v * (1 - 0.1 * back); TEAL = np.array([0.4, 1.0, 0.85], 'float32')
        a = slice(0, 9000); p = r[a, 0]; tick = r[a, 1] < 0.35; pt = np.round(p * 10) / 10; pp = np.where(tick, pt, p); th = np.pi * (1 - pp); rad = np.where(tick, R_ - 0.02 - r[a, 2] * 0.09, R_ + g[a, 0] * 0.008)
        P[a, 0] = rad * np.cos(th); P[a, 1] = cy + rad * np.sin(th); P[a, 2] = g[a, 2] * 0.005; lit = pp <= cap * v + 1e-3; C[a] = np.where(lit[:, None], s.acc[None, :] * 2.4, s.BLUE[None, :] * 0.55); S[a] = 1.0
        nd = slice(9000, 14000); f = r[nd, 0]; tn = math.pi * (1 - cap * v); wid = (1 - f) * 0.022; P[nd, 0] = f * (R_ - 0.06) * math.cos(tn) + g[nd, 0] * wid; P[nd, 1] = cy + f * (R_ - 0.06) * math.sin(tn) + g[nd, 1] * wid; P[nd, 2] = 0.01; C[nd] = s.WARM * 2.7; S[nd] = 1.1
        qn = slice(14000, 17000); f = r[qn, 0]; P[qn, 0] = f * (R_ - 0.06) + g[qn, 0] * 0.004; P[qn, 1] = cy + g[qn, 1] * (1 - f) * 0.02; P[qn, 2] = -0.01; C[qn] = TEAL * (1.5 * q); S[qn] = 1.0
        sb = slice(17000, 20000); f = r[sb, 0]; ts = math.pi * (1 - cap) - 0.022; hit = float(min(1.0, max(0.0, (v - 0.9) / 0.1))) * (1.0 if not (0 < push < 1) else 0.35 + 0.65 * math.exp(-back * back / 0.03)); rr = R_ + 0.02 + f * 0.2; P[sb, 0] = rr * math.cos(ts) + g[sb, 0] * 0.008; P[sb, 1] = cy + rr * math.sin(ts) + g[sb, 1] * 0.008; P[sb, 2] = 0; C[sb] = s.CORAL * (1.0 + 2.2 * hit * (0.7 + 0.3 * math.sin(6 * t))); S[sb] = 1.1
        hb = slice(20000, 22000); P[hb] = s.gn[hb] * 0.05 * r[hb, 0:1] ** 0.33; P[hb, 1] += cy; C[hb] = s.WARM * 2.0
        rest = slice(22000, n); P[rest, 0] = r[rest, 0] * 2.6 - 1.3; P[rest, 1] = r[rest, 1] * 1.6 - 0.8; P[rest, 2] = r[rest, 2] - 0.5; C[rest] = s.acc * 0.05; S[rest] = 0.8
        s.lab += [(-R_ - 0.1, cy, 0.0, '0', s.BLUE * 1.3, 1.0), (R_ - 0.12, cy - 0.11, 0.0, 'QUANTUM GRAVITY: 100%', TEAL, q), (1.2 * math.cos(ts), cy + 1.2 * math.sin(ts), 0.0, 'CLASSICAL CEILING: 41%', s.CORAL, float(min(1.0, v * 1.5))), (0.34, cy + 0.2, 0.0, '\u221a2 \u2212 1 = 0.414', s.WARM, float(min(1.0, v * 1.5)))]
        return P, C, S, 0.06 * math.sin(0.3 * t), 0.0
    def k_suspects(s, cfg, u, tau, t):
        """One clue, two suspects. A knot of entanglement below; a thread to a doubled orb (quantum gravity) lights first ('one'); a second thread, to a single shivering orb (classical gravity with jitter), lights with 'both'."""
        n, r, g, P, C, S = s.base(); one = s.kv(cfg, 'one', u, [0, 1], [0.05, 0.3]); both = s.kv(cfg, 'both', u, [0, 1], [0.45, 0.7]); much = s.kv(cfg, 'much', u, [0, 1], [0.74, 0.9]); GOLD = np.array([1.0, 0.93, 0.7], 'float32'); TEAL = np.array([0.4, 1.0, 0.85], 'float32')
        k = slice(0, 5000); th = r[k, 0] * 6.2832; sc = 0.06 * (1 + 0.06 * math.sin(2 * t)); P[k, 0] = sc * (np.sin(th) + 2 * np.sin(2 * th)); P[k, 1] = -0.5 + sc * (np.cos(th) - 2 * np.cos(2 * th)); P[k, 2] = -sc * np.sin(3 * th); P[k] += g[k] * 0.006; C[k] = GOLD * 2.5; S[k] = 1.05
        a = slice(5000, 10000); sd = np.where(r[a, 4] < 0.5, -1.0, 1.0); P[a] = s.gn[a] * 0.17; P[a, 0] += -0.72 + sd * 0.06; P[a, 1] += 0.38 + sd * 0.03; C[a] = np.where((sd < 0)[:, None], TEAL[None, :], s.WARM[None, :]) * ((0.25 + 1.3 * one) * (1 - 0.4 * (0.5 + 0.5 * np.sin(2.4 * t + sd * 1.57))))[:, None]
        b = slice(10000, 15000); wob = 1 + 0.07 * np.sin(9 * s.gn[b, 0] + 5 * t) * np.sin(8 * s.gn[b, 1] - 4 * t); P[b] = s.gn[b] * (0.19 * wob)[:, None]; P[b, 0] += 0.72; P[b, 1] += 0.38; C[b] = s.BLUE * (0.25 + 1.5 * both)
        for sl, T, lv, wd, br in ((slice(15000, 20500), np.array([-0.72, 0.38, 0], 'float32'), one, 0.007 + 0.02 * much, 1 + 0.5 * much), (slice(20500, 26000), np.array([0.72, 0.38, 0], 'float32'), both, 0.007 - 0.003 * much, 1 - 0.5 * much)):
            f = r[sl, 0]; K0 = np.array([0, -0.5, 0], 'float32'); P[sl] = K0[None, :] + (T - K0)[None, :] * f[:, None] + g[sl] * wd; P[sl, 0] += np.sign(T[0]) * 0.12 * np.sin(np.pi * f); run = np.exp(-((f - (0.3 * t) % 1.15) ** 2) / 0.004)
            C[sl] = GOLD[None, :] * (lv * br * (0.5 + 1.8 * run) * (f < lv * 1.2))[:, None]; S[sl] = 0.95
        rest = slice(26000, n); P[rest] = g[rest] * 0.02 + np.array([0, -0.5, 0], 'float32'); C[rest] = GOLD * 1.0
        s.lab += [(0.0, -0.78, 0.0, 'ENTANGLEMENT IS SEEN', GOLD, 1.0), (-0.72, 0.68, 0.0, 'QUANTUM GRAVITY', TEAL, one), (0.72, 0.68, 0.0, 'CLASSICAL, BUT JITTERY', s.BLUE * 1.4, both), (-0.72, 0.08, 0.0, 'THE FULL RATE', TEAL, much), (0.78, 0.08, 0.0, 'AT MOST 41% OF IT', s.BLUE * 1.4, much)]
        return P, C, S, 0.1 * math.sin(0.25 * t), 0.05
    def k_balance(s, cfg, u, tau, t):
        """A balance. A small amber weight (the pull of gravity between the plates) against a large coral one (the Casimir force, which takes over when plates sit very close). 'tip' lets the beam fall to the heavy side."""
        n, r, g, P, C, S = s.base(); grow = s.kv(cfg, 'grow', u, [0, 1], [0.55, 0.8]); tip = grow; th = -0.3 * tip * (1 + 0.1 * math.sin(9 * max(0.0, u - 0.8)) * math.exp(-6 * max(0.0, u - 0.8))) + 0.012 * math.sin(1.7 * t); L = 0.8; py = 0.4
        po = slice(0, 2600); P[po, 0] = g[po, 0] * 0.008; P[po, 1] = -0.72 + r[po, 0] * (py + 0.72); P[po, 2] = g[po, 2] * 0.008; C[po] = s.BLUE * 1.0
        ba = slice(2600, 4600); P[ba, 0] = (r[ba, 0] - 0.5) * 0.6; P[ba, 1] = -0.72 + g[ba, 1] * 0.006; P[ba, 2] = (r[ba, 1] - 0.5) * 0.3; C[ba] = s.BLUE * 0.8
        be = slice(4600, 8600); f = r[be, 0] * 2 - 1; P[be, 0] = f * L * math.cos(th); P[be, 1] = py + f * L * math.sin(th) + g[be, 1] * 0.006; P[be, 2] = g[be, 2] * 0.006; C[be] = s.WARM * 1.4
        for j, (sg, rad, col, cnt, o) in enumerate(((-1, 0.07, s.acc * 2.8, 3000, 8600), (1, 0.07 + 0.2 * grow, s.CORAL * (0.5 + 1.4 * grow), 11000, 11600))):
            ex = sg * L * math.cos(th); ey = py + sg * L * math.sin(th); hang = 0.44; st = slice(o, o + 800); f = r[st, 0]; P[st, 0] = ex + g[st, 0] * 0.004; P[st, 1] = ey - f * (hang - rad); P[st, 2] = 0; C[st] = s.WARM * 0.9
            ob = slice(o + 800, o + cnt); P[ob] = s.gn[ob] * rad * r[ob, 0:1] ** 0.33; P[ob, 0] += ex; P[ob, 1] += ey - hang; C[ob] = col; S[ob] = 1.1
            s.lab.append((ex, ey - hang - rad - 0.09, 0.0, ['GRAVITY', 'THE CASIMIR FORCE'][j], [s.acc * 1.3, s.CORAL][j], [1.0, grow][j]))
            if j == 1 and grow < 0.98: s.lab.append((ex, ey - hang - rad - 0.09, 0.0, 'OTHER FORCES', s.CORAL, 1 - grow))
        rest = slice(22600, n); P[rest, 0] = r[rest, 0] * 2.6 - 1.3; P[rest, 1] = r[rest, 1] * 1.6 - 0.8; P[rest, 2] = r[rest, 2] - 0.5; C[rest] = s.acc * 0.05; S[rest] = 0.8
        return P, C, S, 0.14 * math.sin(0.25 * t) + 0.1, 0.06
    def k_tug(s, cfg, u, tau, t):
        """A rope pulled from both ends: 'it can' on the left, 'it cannot, by local means' on the right. The bright knot in the middle drifts one way, then the other, across a faint centre line: nobody has won."""
        n, r, g, P, C, S = s.base(); GOLD = np.array([1.0, 0.93, 0.7], 'float32'); sway = 0.2 * math.sin(0.9 * t) * (0.3 + 0.7 * min(1.0, u * 4))
        ro = slice(0, 9000); f = r[ro, 0] * 2 - 1; ph = np.where(r[ro, 1] < 0.5, 0.0, np.pi); P[ro, 0] = f * 0.95 + sway * (1 - np.abs(f)); P[ro, 1] = 0.016 * np.sin(46 * f + ph) + 0.01 * np.sin(9 * f + 5 * t) * (1 - np.abs(f)); P[ro, 2] = 0.016 * np.cos(46 * f + ph); C[ro] = GOLD * 1.2; S[ro] = 0.95
        kn = slice(9000, 12500); P[kn] = s.gn[kn] * 0.065 * r[kn, 0:1] ** 0.33; P[kn, 0] += sway; C[kn] = GOLD * 2.8; S[kn] = 1.15
        for sl, sg, col, win in ((slice(12500, 19000), -1.0, s.WARM, max(0.0, -math.sin(0.9 * t))), (slice(19000, 25500), 1.0, s.BLUE * 1.3, max(0.0, math.sin(0.9 * t)))):
            f = (r[sl, 0] + 0.35 * t * (0.5 + r[sl, 1])) % 1; an = (r[sl, 2] - 0.5) * 1.1; P[sl, 0] = sg * (0.95 + 0.34 * f * np.cos(an)); P[sl, 1] = 0.34 * f * np.sin(an); P[sl, 2] = (r[sl, 3] - 0.5) * 0.2 * f; C[sl] = col[None, :] * ((1 - f) * (1.1 + 1.6 * win))[:, None]; S[sl] = 1.0
        ce = slice(25500, n); P[ce, 0] = g[ce, 0] * 0.004; P[ce, 1] = (np.round(r[ce, 0] * 14) / 14 - 0.5) * 0.7; P[ce, 2] = 0; C[ce] = s.acc * 0.9; S[ce] = 0.9
        s.lab += [(-0.86, 0.42, 0.0, 'IT CAN', s.WARM, 1.0), (0.66, 0.42, 0.0, 'IT CANNOT, BY LOCAL MEANS', s.BLUE * 1.3, 1.0), (0.0, -0.46, 0.0, 'NOT SETTLED', GOLD, 1.0)]
        return P, C, S, 0.1 * math.sin(0.25 * t), 0.06
    def k_proof(s, cfg, u, tau, t):
        """A page of proof: lines written one after another ('n'), some in the authors' hand (warm), some in the machine's (teal), each ticked once it is checked. At the foot the authors sign ('sign'): they answer for all of it."""
        n, r, g, P, C, S = s.base(); N = s.kv(cfg, 'n', u, [0, 9], [0.04, 0.5]); sign = s.kv(cfg, 'sign', u, [0, 1], [0.5, 0.66]); TEAL = np.array([0.4, 1.0, 0.85], 'float32'); GOLD = np.array([1.0, 0.93, 0.7], 'float32'); m = 2300; ai = [0, 1, 0, 1, 1, 0, 1, 0, 1]
        for j in range(9):
            b = slice(m * j, m * (j + 1)); a = float(np.clip(N - j, 0, 1)); ln = 0.9 + 0.5 * float(s.rnd[j, 0]); f = r[b, 0]; y0 = 0.6 - 0.13 * j; tick = r[b, 3] < 0.14; tf = r[b, 1]
            x = -0.8 + ln * f; y = y0 + 0.02 * np.sin(f * ln * 38 + j) * (np.sin(f * ln * 9 + 2 * j) > -0.5) + g[b, 1] * 0.004
            tx = np.where(tf < 0.35, 0.80 + tf / 0.35 * 0.03, 0.83 + (tf - 0.35) / 0.65 * 0.07); ty = y0 + np.where(tf < 0.35, -tf / 0.35 * 0.03, -0.03 + (tf - 0.35) / 0.65 * 0.09)
            vis = np.where(tick, float(np.clip((N - j - 0.8) / 0.2, 0, 1)), (f < a).astype('float32')); P[b, 0] = np.where(tick, tx + g[b, 0] * 0.004, x); P[b, 1] = np.where(tick, ty + g[b, 1] * 0.004, y); P[b, 2] = 0
            col = TEAL if ai[j] else s.WARM; band = 0.7 - ((0.22 * t) % 1.0) * 1.5; sweep = 1 + 0.9 * sign * math.exp(-((y0 - band) ** 2) / 0.008); C[b] = np.where(tick[:, None], GOLD[None, :] * 2.4, col[None, :] * 1.5) * vis[:, None] * sweep; S[b] = 1.0
        o = 9 * m; sg = slice(o, o + 4000); f = r[sg, 0]; P[sg, 0] = 0.1 + 0.62 * f; P[sg, 1] = -0.7 + 0.075 * np.sin(f * 23) * (1 - f) + 0.05 * f + g[sg, 1] * 0.004; P[sg, 2] = 0; C[sg] = s.WARM[None, :] * (2.4 * (f < sign))[:, None]; S[sg] = 1.05
        fr = slice(o + 4000, n); q = r[fr, 0] * 4; side = np.floor(q); f = q - side; x0, x1, y0_, y1 = -0.98, 1.02, -0.84, 0.74
        P[fr, 0] = np.where(side == 0, x0 + (x1 - x0) * f, np.where(side == 1, x1, np.where(side == 2, x1 - (x1 - x0) * f, x0))); P[fr, 1] = np.where(side == 0, y1, np.where(side == 1, y1 - (y1 - y0_) * f, np.where(side == 2, y0_, y0_ + (y1 - y0_) * f))); P[fr, 2] = 0; C[fr] = s.BLUE * 0.6; S[fr] = 0.9
        s.lab += [(-0.55, 0.86, 0.0, 'THE AUTHORS', s.WARM, 1.0), (0.4, 0.86, 0.0, 'AN AI SYSTEM', TEAL, 1.0), (0.42, -0.95, 0.0, 'SIGNED: THE AUTHORS', s.WARM, sign)]
        return P, C, S, 0.1 * math.sin(0.25 * t), 0.04
    def k_bylines(s, cfg, u, tau, t):
        """A paper's front page: a title, a row of six author chips, lines of text. The chips go out one by one ('left' runs 6 to 1) until one name is left, glowing. 'ghost' brings the others back as faint outlines: helpers a byline does not show."""
        n, r, g, P, C, S = s.base(); left = s.kv(cfg, 'left', u, [6, 1], [0.2, 0.75]); ghost = s.kv(cfg, 'ghost', u, [0, 0], [0.3, 0.7]); GOLD = np.array([1.0, 0.93, 0.7], 'float32')
        fr = slice(0, 4000); q = r[fr, 0] * 4; sd = np.floor(q); f = q - sd; x0, x1, y0, y1 = -0.72, 0.72, -0.82, 0.8
        P[fr, 0] = np.where(sd == 0, x0 + (x1 - x0) * f, np.where(sd == 1, x1, np.where(sd == 2, x1 - (x1 - x0) * f, x0))); P[fr, 1] = np.where(sd == 0, y1, np.where(sd == 1, y1 - (y1 - y0) * f, np.where(sd == 2, y0, y0 + (y1 - y0) * f))); C[fr] = s.BLUE * 0.8; S[fr] = 0.9
        ti = slice(4000, 7000); row = (r[ti, 1] < 0.6); P[ti, 0] = np.where(row, -0.58 + r[ti, 0] * 1.16, -0.4 + r[ti, 0] * 0.8); P[ti, 1] = np.where(row, 0.62, 0.5) + g[ti, 1] * 0.012; C[ti] = s.WARM * 1.5; S[ti] = 1.05
        m = 1700
        for j in range(6):
            b = slice(7000 + m * j, 7000 + m * (j + 1)); cx = -0.5 + 0.2 * j; on = float(np.clip(left - j, 0, 1)); edge = r[b, 3] < 0.45; th = r[b, 0] * 6.2832
            P[b, 0] = cx + np.where(edge, 0.075 * np.cos(th), (r[b, 1] - 0.5) * 0.13); P[b, 1] = 0.26 + np.where(edge, 0.04 * np.sin(th), (r[b, 2] - 0.5) * 0.05)
            solo = 1.0 if j == 0 else 0.0; glow = solo * float(np.clip((2.2 - left) / 1.0, 0, 1)); C[b] = (s.WARM * 1.3 * (1 - glow) + GOLD * 3.0 * glow) * on + (s.BLUE[None, :] * 0.9 * max(ghost, cfg.get('trace', 0.0)) * (1 - on)) * edge[:, None]; S[b] = 1.0 + 0.2 * glow
        o = 7000 + 6 * m; bd = slice(o, n); ln = np.floor(r[bd, 1] * 9); P[bd, 0] = -0.58 + r[bd, 0] * (1.16 - 0.3 * (ln % 3 == 2)); P[bd, 1] = 0.02 - 0.085 * ln + 0.012 * np.sin(r[bd, 0] * 50 + ln); C[bd] = s.BLUE * 0.55; S[bd] = 0.9
        s.lab += [(-0.5, 0.38, 0.0, 'ONE NAME', GOLD, float(np.clip((2.0 - left) / 0.8, 0, 1)) * (1 - ghost)), (0.2, 0.38, 0.0, 'WHO ELSE HELPED?', s.BLUE * 1.4, ghost)]
        return P, C, S, 0.1 * math.sin(0.25 * t) + 0.08, 0.05
    def k_seats(s, cfg, u, tau, t):
        """A small team of five figures in a row. Four of them fade ('swap') while a bright orb, the tools, grows beside the one who stays."""
        n, r, g, P, C, S = s.base(); swap = s.kv(cfg, 'swap', u, [0, 1], [0.25, 0.6]); m = 3000
        for j in range(5):
            b = slice(m * j, m * (j + 1)); s.fig(P, b, -0.8 + 0.4 * j, -0.6, 0.0, 0.9); stay = j == 0; C[b] = (s.WARM * 1.7) if stay else s.BLUE * (1.5 * (1 - swap)); S[b] = 1.0
            if not stay: P[b, 1] += 0.5 * swap * r[b, 0]; P[b, 0] += (-(0.4 * j) + 0.42) * swap * r[b, 1] * 0.6
        b = slice(5 * m, 5 * m + 6000); pul = 1 + 0.1 * math.sin(2.2 * t); P[b] = s.gn[b] * (0.03 + 0.13 * swap) * pul * r[b, 0:1] ** 0.33 + np.array([-0.4, -0.05, 0.1], 'float32'); C[b] = s.acc * (0.3 + 2.8 * swap); S[b] = 1.15
        fl = slice(5 * m + 6000, n); P[fl, 0] = r[fl, 0] * 2.2 - 1.1; P[fl, 2] = r[fl, 1] * 0.8 - 0.4; P[fl, 1] = -0.5; C[fl] = s.acc * 0.12; S[fl] = 0.8
        s.lab += [(0.0, 0.5, 0.0, 'A SMALL TEAM', s.BLUE * 1.4, 1 - swap), (-0.5, 0.5, 0.0, 'ONE PERSON, AND THE TOOLS', s.acc * 1.3, swap)]
        return P, C, S, 0.12 * math.sin(0.25 * t) + 0.1, 0.12
    def k_lanterns(s, cfg, u, tau, t):
        """Eight Octobers as lanterns on a thread, each hung at the height of that year's share of single-author papers. They light left to right ('grow'). The last one flares. 'mark' picks out the last two: the jump of one year."""
        n, r, g, P, C, S = s.base(); grow = s.kv(cfg, 'grow', u, [0, 8], [0.05, 0.7]); mark = s.kv(cfg, 'mark', u, [0, 0], [0.5, 0.8]); V = cfg.get('vals', [14.30, 15.18, 12.70, 12.14, 10.22, 10.85, 11.29, 15.83]); m = 1500
        X = [-1.0 + 0.285 * i for i in range(8)]; Y = [(v - 9.0) / 9.0 * 1.25 - 0.55 for v in V]; base = -0.72
        for i in range(8):
            a = float(np.clip(grow - i, 0, 1)); last = i == 7; pick = 1.0 if i >= 6 else 1.0 - 0.6 * mark; b = slice(m * i, m * (i + 1)); rad = 0.055 * (1 + (0.5 + 0.12 * math.sin(3 * t)) * last)
            P[b] = s.gn[b] * rad * r[b, 0:1] ** 0.33; P[b, 0] += X[i]; P[b, 1] += base + (Y[i] - base) * (1 - (1 - a) ** 3); C[b] = (s.CORAL * 2.6 if last else s.acc * 2.0) * a * pick; S[b] = 1.15
            d = slice(12000 + 400 * i, 12000 + 400 * (i + 1)); P[d, 0] = X[i] + g[d, 0] * 0.003; P[d, 1] = base + (Y[i] - base) * r[d, 0] * a; C[d] = s.BLUE * (0.5 * a * pick); S[d] = 0.85
            s.lab += [(X[i], base - 0.1, 0.0, str(2019 + i), s.BLUE * 1.4, a * pick), (X[i], Y[i] + 0.15 + 0.05 * last, 0.0, '%.1f%%' % V[i], s.CORAL if last else s.WARM, a * pick)]
            if i < 7:
                e = slice(15200 + 900 * i, 15200 + 900 * (i + 1)); f = r[e, 0]; a2 = float(np.clip(grow - i - 1, 0, 1)); P[e, 0] = X[i] + (X[i + 1] - X[i]) * f; P[e, 1] = Y[i] + (Y[i + 1] - Y[i]) * f + g[e, 1] * 0.004; C[e] = s.WARM[None, :] * (0.9 * a2 * (f < a2 + 0.001) * (1.0 if i >= 6 else 1.0 - 0.6 * mark))[:, None]; S[e] = 0.9
        bl = slice(21500, 24500); P[bl, 0] = -1.1 + r[bl, 0] * 2.2; P[bl, 1] = base + g[bl, 1] * 0.003; C[bl] = s.BLUE * 0.6; S[bl] = 0.85
        rest = slice(24500, n); P[rest, 0] = r[rest, 0] * 2.6 - 1.3; P[rest, 1] = r[rest, 1] * 1.6 - 0.8; P[rest, 2] = r[rest, 2] - 0.5; C[rest] = s.acc * 0.05; S[rest] = 0.8
        if cfg.get('note'): s.lab.append((X[6] + 0.14, Y[7] + 0.34, 0.0, cfg['note'], s.CORAL, mark))
        return P, C, S, 0.05 * math.sin(0.3 * t), 0.0
    def k_halls(s, cfg, u, tau, t):
        """Two fields of dots, one dot for every four papers: papers whose home is quantum physics (left) and visitors cross-listed from other fields (right). Single-author papers glow coral, gathered at the foot of each field. 'yr' moves both from October 2024 (0) to October 2026 (1): more dots, and a taller coral band."""
        n, r, g, P, C, S = s.base(); yr = s.kv(cfg, 'yr', u, [0, 1], [0.15, 0.6]); per = 46; k = np.minimum(np.arange(n) // per, 562); HN, VN = 438, 125
        home = k < HN; j = np.where(home, k, k - HN); cols = np.where(home, 22, 10); cx = j % cols; cy = j // cols; x0 = np.where(home, -1.05, 0.42); xx = x0 + cx * 0.055; yy = -0.62 + cy * 0.055
        cnt = np.where(home, 241 + (438 - 241) * yr, 84 + (125 - 84) * yr); solo = np.where(home, 25 + (69 - 25) * yr, 10 + (20 - 10) * yr); vis = np.clip(cnt - j, 0, 1) * (np.arange(n) < 563 * per); isolo = np.clip(solo - j, 0, 1)
        P[:, 0] = xx + s.gn[:, 0] * 0.012; P[:, 1] = yy + s.gn[:, 1] * 0.012; P[:, 2] = s.gn[:, 2] * 0.006
        basec = np.where(home[:, None], s.WARM[None, :] * 0.9, s.BLUE[None, :] * 1.1); C[:] = (basec * (1 - isolo)[:, None] + s.CORAL[None, :] * 2.6 * isolo[:, None]) * vis[:, None]; S[:] = 1.0
        late = yr >= 0.5; hs = 15.76 if late else 10.37; vs = 16.06 if late else 12.20; yrtxt = 'OCTOBER 2026' if late else 'OCTOBER 2024'; fade = float(min(1.0, abs(yr - 0.5) / 0.25)); S[:] = 1.0 + 0.3 * isolo
        s.lab += [(-0.47, 0.62, 0.0, 'HOME: QUANTUM PHYSICS', s.WARM, 1.0), (0.69, 0.62, 0.0, 'VISITORS', s.BLUE * 1.4, 1.0), (-0.47, -0.76, 0.0, 'ONE AUTHOR: %.1f%%' % hs, s.CORAL, fade), (0.69, -0.76, 0.0, 'ONE AUTHOR: %.1f%%' % vs, s.CORAL, fade), (0.0, 0.8, 0.0, yrtxt, s.acc * 1.3, fade)]
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.0
    def k_fountains(s, cfg, u, tau, t):
        """Four jets on one line, each as tall as the reported rise of single-author papers in a year: mathematics and condensed matter (about 70 percent, a preprint's figures), quantum physics (this count, more than double), and experimental particle physics (no rise: a flicker). They start one after another ('on' runs 0 to 4)."""
        n, r, g, P, C, S = s.base(); on = s.kv(cfg, 'on', u, [0, 4], [0.08, 0.6]); X = [-0.9, -0.3, 0.3, 0.9]; Hh = [0.62, 0.62, 0.03, 1.0]; cols = [s.BLUE * 1.6, s.BLUE * 1.6, s.BLUE * 1.2, s.CORAL * 2.2]; names = ['MATHEMATICS', 'CONDENSED MATTER', 'PARTICLE EXPERIMENTS', 'QUANTUM, THIS COUNT']; nums = ['+70%', '+70%', 'NO RISE', '+112%']; m = 6000
        for j in range(4):
            b = slice(m * j, m * (j + 1)); a = float(np.clip(on - j, 0, 1)); f = (r[b, 0] + 0.35 * t * (0.5 + r[b, 1])) % 1; h = Hh[j] * a; sp = (r[b, 2] - 0.5) * (0.05 + 0.22 * f * f)
            P[b, 0] = X[j] + sp; P[b, 1] = -0.6 + h * (1.25 * f - 0.25 * f * f * 2.0) * 1.0 if False else -0.6 + h * np.sin(np.minimum(f * 1.25, 1.0) * np.pi / 2) - 0.25 * h * np.clip(f - 0.8, 0, 1) * 5 * np.abs(sp) * 6; P[b, 2] = (r[b, 3] - 0.5) * 0.1 * f
            C[b] = cols[j][None, :] * (a * (0.4 + 0.9 * (1 - f)))[:, None]; S[b] = 1.0
            s.lab += [(X[j], -0.74 - 0.11 * (j % 2), 0.0, names[j], s.WARM, a), (X[j], -0.6 + Hh[j] + 0.1, 0.0, nums[j], s.CORAL if j == 3 else s.BLUE * 1.5, a)]
        bl = slice(4 * m, 4 * m + 1000); P[bl, 0] = -1.15 + r[bl, 0] * 2.3; P[bl, 1] = -0.62 + g[bl, 1] * 0.003; C[bl] = s.BLUE * 0.6; S[bl] = 0.85
        it = cfg.get('intro', 0.0); ia = float(np.clip(u / 0.06, 0, 1) * np.clip((it - u) / 0.05, 0, 1)) if it > 0 else 0.0
        for q, (xq, vq, cq, tq) in enumerate(((-0.35, 11.1, s.BLUE * 1.5, 'SUMMER 2025: 11.1%'), (0.35, 17.0, s.CORAL * 2.2, 'SUMMER 2026: 17.0%'))):
            cb = slice(4 * m + 1000 + 900 * q, 4 * m + 1000 + 900 * (q + 1)); hq = vq / 17.0 * 0.95 * float(np.clip(u / 0.12, 0, 1)); P[cb, 0] = xq + (r[cb, 0] - 0.5) * 0.22; P[cb, 1] = -0.6 + r[cb, 1] * hq; P[cb, 2] = 0; C[cb] = cq * ia; S[cb] = 1.0; s.lab.append((xq, -0.6 + vq / 17.0 * 0.95 + 0.1, 0.0, tq, cq / float(np.max(cq)) * 1.2, ia))
        s.lab.append((0.0, 0.62, 0.0, 'ALL OF ARXIV: SHARE OF SINGLE-AUTHOR PAPERS', s.WARM, ia))
        return P, C, S, 0.05 * math.sin(0.3 * t), 0.02
    def k_months(s, cfg, u, tau, t):
        """Month by month: each month a small light at the height of its single-author share ('vals', percent), drawn left to right ('grow'). A faint line marks the highest month of the first year. Months from 'turn' on are coral: the rise that does not come back."""
        n, r, g, P, C, S = s.base(); V = cfg['vals']; N = len(V); grow = s.kv(cfg, 'grow', u, [0, N], [0.05, 0.75]); turn = cfg.get('turn', N); cap = max(V[:12]); m = 520
        X = [-1.1 + 2.2 * i / (N - 1) for i in range(N)]; fy = lambda v: (v - 8.0) / 9.0 * 1.25 - 0.6; Y = [fy(v) for v in V]; base = -0.72
        for i in range(N):
            a = float(np.clip(grow - i, 0, 1)); hot = i >= turn; b = slice(m * i, m * (i + 1)); P[b] = s.gn[b] * (0.03 if hot else 0.024) * r[b, 0:1] ** 0.33; P[b, 0] += X[i]; P[b, 1] += base + (Y[i] - base) * (1 - (1 - a) ** 3); C[b] = (s.CORAL * 2.6 if hot else s.acc * 1.7) * a; S[b] = 1.1
            if i < N - 1:
                e = slice(m * N + 150 * i, m * N + 150 * (i + 1)); f = r[e, 0]; a2 = float(np.clip(grow - i - 1, 0, 1)); P[e, 0] = X[i] + (X[i + 1] - X[i]) * f; P[e, 1] = Y[i] + (Y[i + 1] - Y[i]) * f; C[e] = (s.CORAL if i + 1 >= turn else s.WARM)[None, :] * (0.9 * a2)[None] if False else (s.CORAL if i + 1 >= turn else s.WARM) * (0.9 * a2); S[e] = 0.85
        o = m * N + 150 * N; cl = slice(o, o + 1500); f = r[cl, 0]; P[cl, 0] = -1.1 + 2.2 * f; P[cl, 1] = fy(cap) + g[cl, 1] * 0.002; C[cl] = s.BLUE[None, :] * (0.9 * (np.sin(f * 120) > 0))[:, None]; S[cl] = 0.85
        bl = slice(o + 1500, o + 3000); P[bl, 0] = -1.15 + r[bl, 0] * 2.3; P[bl, 1] = base + g[bl, 1] * 0.003; C[bl] = s.BLUE * 0.6; S[bl] = 0.85
        rest = slice(o + 3000, n); P[rest, 0] = r[rest, 0] * 2.6 - 1.3; P[rest, 1] = r[rest, 1] * 1.6 - 0.8; P[rest, 2] = r[rest, 2] - 0.5; C[rest] = s.acc * 0.05; S[rest] = 0.8
        for i in range(0, N, 12): s.lab.append((X[i] + 0.06, base - 0.1, 0.0, str(cfg.get('y0', 2024) + i // 12), s.BLUE * 1.4, float(np.clip(grow - i, 0, 1))))
        s.lab.append((-0.8, fy(cap) + 0.13, 0.0, '%d HIGH: %.1f%%' % (cfg.get('y0', 2024), cap), s.BLUE * 1.5, float(np.clip(grow / 12 - 0.5, 0, 1))))
        if turn < N: s.lab.append((X[turn] - 0.02, Y[turn] + 0.3, 0.0, cfg.get('turn_label', ''), s.CORAL, float(np.clip(grow - turn, 0, 1))))
        s.lab.append((X[N - 1] - 0.05, Y[N - 1] + 0.14, 0.0, '%.1f%%' % V[N - 1], s.CORAL, float(np.clip(grow - N + 1, 0, 1))))
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.0
    def k_reams(s, cfg, u, tau, t):
        """Piles of sheets, one sheet a page: the typical length of a paper. The piles rise sheet by sheet ('grow'), each to its own page count ('pages'), with its name under it and its count above."""
        n, r, g, P, C, S = s.base(); pg = cfg.get('pages', [15, 21, 18]); names = cfg.get('names', ['', '', '']); K = len(pg); grow = s.kv(cfg, 'grow', u, [0, 1], [0.1, 0.6]); cols = [s.WARM * 1.2, s.CORAL * 2.0, s.BLUE * 1.5]; tot = sum(pg); per = (n - 1500) // tot; o = 0
        X = [(-0.78 + 1.56 * j / max(1, K - 1)) for j in range(K)]; dy = 0.05; base = -0.62; top = max(pg)
        for j in range(K):
            for k in range(pg[j]):
                b = slice(o, o + per); o += per; a = float(np.clip(grow * (top + 3) - k, 0, 1)); q = r[b, 0] * 4; sd = np.floor(q); f = q - sd; hw, hd = 0.22, 0.16; fill = r[b, 3] < 0.35
                px = np.where(sd == 0, -hw + 2 * hw * f, np.where(sd == 1, hw, np.where(sd == 2, hw - 2 * hw * f, -hw))); pz = np.where(sd == 0, hd, np.where(sd == 1, hd - 2 * hd * f, np.where(sd == 2, -hd, -hd + 2 * hd * f)))
                px = np.where(fill, (r[b, 1] * 2 - 1) * hw, px); pz = np.where(fill, (r[b, 2] * 2 - 1) * hd, pz)
                P[b, 0] = X[j] + px; P[b, 2] = pz; P[b, 1] = base + dy * k + (1 - a) * 0.5; C[b] = cols[j % 3][None, :] * (a * np.where(fill, 0.35, 1.0))[:, None]; S[b] = 0.95
            done = float(np.clip(grow * (top + 3) - pg[j] + 1, 0, 1)); s.lab += [(X[j], base - 0.2, 0.2, names[j], s.WARM, 1.0), (X[j], base + dy * pg[j] + 0.1, 0.0, '%d PAGES' % pg[j], cols[j % 3] / float(np.max(cols[j % 3])) * 1.2, done)]
        fl = slice(o, n); P[fl, 0] = r[fl, 0] * 2.4 - 1.2; P[fl, 2] = r[fl, 1] * 0.8 - 0.4; P[fl, 1] = base - 0.01; C[fl] = s.acc * 0.12; S[fl] = 0.8
        return P, C, S, 0.3 + 0.08 * math.sin(0.3 * t), 0.2
    def k_names(s, cfg, u, tau, t):
        """One light for every different author name behind a month's single-author papers ('names'), lit in a sweep ('grow'). A name with two papers is a double light, with three a triple ('doubles', 'triples'), in coral: there are few of them."""
        n, r, g, P, C, S = s.base(); N = cfg.get('names', 259); nd = cfg.get('doubles', 15); nt = cfg.get('triples', 1); grow = s.kv(cfg, 'grow', u, [0, 1], [0.08, 0.6]); cols = 21; per = n // N; k = np.minimum(np.arange(n) // per, N - 1)
        cx = k % cols; cy = k // cols; rows = (N + cols - 1) // cols; order = s.rnd[:N, 1]; a = np.clip((grow * 1.25 - order[k]) / 0.25, 0, 1); mult = np.where(k < nt, 3, np.where(k < nt + nd, 2, 1)); pos = s.perm_names if hasattr(s, 'perm_names') and len(s.perm_names) == N else None
        if pos is None: s.perm_names = pos = np.argsort(s.rnd[:N, 2])
        kk = pos[k]; cx = kk % cols; cy = kk // cols; sub = np.floor(r[:, 3] * mult); off = (sub - (mult - 1) / 2.0) * 0.03
        P[:, 0] = -1.0 + cx * 0.1 + off + s.gn[:, 0] * 0.011; P[:, 1] = 0.55 - cy * 0.095 + s.gn[:, 1] * 0.011; P[:, 2] = s.gn[:, 2] * 0.008
        C[:] = np.where((mult > 1)[:, None], s.CORAL[None, :] * 2.4, s.WARM[None, :] * 1.3) * a[:, None]; S[:] = 1.0
        s.lab += [(0.0, 0.72, 0.0, cfg.get('head', ''), s.WARM, 1.0), (0.0, 0.55 - rows * 0.095 - 0.06, 0.0, cfg.get('foot', ''), s.CORAL, float(np.clip((grow - 0.6) / 0.3, 0, 1)))]
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.0
    def k_ceiling(s, cfg, u, tau, t):
        """A hundred and twenty abstracts as upright bars under a ceiling: arXiv's limit of 1,920 characters. 'yr' moves them from October 2019 (0) to October 2026 (1): the short ones (blue, under 100 words) grow scarce, and more press into the coral band just under the ceiling. The number in each band is the counted share of 120; the other heights are drawn to the measured mean and spread."""
        n, r, g, P, C, S = s.base(); yr = s.kv(cfg, 'yr', u, [0, 1], [0.3, 0.7]); N = 120; per = (n - 3000) // N; k = np.minimum(np.arange(n - 3000) // per, N - 1); q = s.rnd[:N, 1]
        def hts(short, near, mean):
            h = np.empty(N); o = np.argsort(q); ns = int(round(short * N)); nn = int(round(near * N)); mid = N - ns - nn
            h[o[:ns]] = 0.2 + 0.14 * np.linspace(0, 1, max(ns, 1))[:ns]; h[o[ns:ns + mid]] = 0.36 + (0.86 - 0.36) * (np.linspace(0, 1, mid) ** (1.25 - 0.5 * (mean - 144) / 36)); h[o[ns + mid:]] = 0.9 + 0.09 * np.linspace(0, 1, max(nn, 1))[:nn]; return h
        h0 = hts(0.203, 0.0437, 144.4); h1 = hts(0.053, 0.1502, 179.8); h = h0 + (h1 - h0) * yr; base = -0.68; top = 0.62; H = top - base
        b = slice(0, n - 3000); x = -1.05 + 2.1 * (k + 0.5) / N; f = r[b, 0]; P[b, 0] = x + (r[b, 2] - 0.5) * 0.009; P[b, 1] = base + f * h[k] * H; P[b, 2] = 0
        col = np.where((h[k] >= 0.885)[:, None], s.CORAL[None, :] * 2.4, np.where((h[k] < 0.35)[:, None], s.BLUE[None, :] * 1.5, s.WARM[None, :] * 0.95)); C[b] = col * (0.45 + 0.55 * f)[:, None]; S[b] = 0.95
        c = slice(n - 3000, n - 1500); P[c, 0] = -1.12 + r[c, 0] * 2.24; P[c, 1] = top + g[c, 1] * 0.004; C[c] = np.array([1.0, 0.93, 0.7], 'float32') * 1.9; S[c] = 1.0
        z = slice(n - 1500, n); P[z, 0] = -1.12 + r[z, 0] * 2.24; P[z, 1] = base + 0.885 * H + g[z, 1] * 0.002; C[z] = s.CORAL[None, :] * (0.9 * (np.sin(r[z, 0] * 150) > 0))[:, None]; S[z] = 0.85
        late = yr >= 0.5; fade = float(min(1.0, abs(yr - 0.5) / 0.25))
        s.lab += [(0.0, top + 0.1, 0.0, 'THE LIMIT: 1,920 CHARACTERS', np.array([1.0, 0.93, 0.7], 'float32'), 1.0), (0.0, base - 0.1, 0.0, ('OCTOBER 2026' if late else 'OCTOBER 2019'), s.acc * 1.3, fade),
                  (0.72, base + 0.8 * H, 0.0, ('NEAR THE LIMIT: 15.0%' if late else 'NEAR THE LIMIT: 4.4%'), s.CORAL, fade), (-0.78, base + 0.42 * H, 0.0, ('UNDER 100 WORDS: 5.3%' if late else 'UNDER 100 WORDS: 20.3%'), s.BLUE * 1.5, fade)]
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.0
    def k_fill(s, cfg, u, tau, t):
        """The bet as two boxes of the same size. In the left one, lines of text stop when the writer is done. In the right one, the lines keep coming until the box is full ('fill')."""
        n, r, g, P, C, S = s.base(); fill = s.kv(cfg, 'fill', u, [0, 1], [0.15, 0.7]); m = (n - 4000) // 2
        for j, (cx, lv, col, name) in enumerate(((-0.6, 0.55, s.WARM * 1.3, 'A WRITER: STOPS WHEN DONE'), (0.6, 0.97, np.array([0.4, 1.0, 0.85], 'float32') * 1.4, 'A MODEL: FILLS THE BOX'))):
            b = slice(m * j, m * (j + 1)); rows = 16; ln = np.floor(r[b, 1] * rows); done = min(lv, fill * 1.05) * rows; f = r[b, 0]; wid = 0.82 * (1 - 0.35 * ((ln * 7919) % 5 == 4))
            P[b, 0] = cx - 0.41 + f * wid; P[b, 1] = 0.5 - (ln + 0.5) * (1.1 / rows) + 0.008 * np.sin(f * 60 + ln); C[b] = col[None, :] * (np.clip(done - ln, 0, 1) * (f < np.clip(done - ln, 0, 1) + 0.001))[:, None]; S[b] = 0.95
            fr = slice(2 * m + 2000 * j, 2 * m + 2000 * (j + 1)); qq = r[fr, 0] * 4; sd = np.floor(qq); ff = qq - sd; x0, x1, y0, y1 = cx - 0.46, cx + 0.46, -0.62, 0.54
            P[fr, 0] = np.where(sd == 0, x0 + (x1 - x0) * ff, np.where(sd == 1, x1, np.where(sd == 2, x1 - (x1 - x0) * ff, x0))); P[fr, 1] = np.where(sd == 0, y1, np.where(sd == 1, y1 - (y1 - y0) * ff, np.where(sd == 2, y0, y0 + (y1 - y0) * ff))); C[fr] = s.BLUE * 0.9; S[fr] = 0.9
            s.lab.append((cx, -0.76, 0.0, name, col / float(np.max(col)) * 1.2, 1.0))
        return P, C, S, 0.06 * math.sin(0.3 * t), 0.02
    def k_strips(s, cfg, u, tau, t):
        """One strip a year, each a hundred abstracts wide: at the left end the share under 100 words (blue), at the right end the share of 1,700 characters or more (coral), the rest between. The strips appear year by year ('grow'): the blue end shrinks and the coral end grows."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.05, 0.7]); m = n // K
        for i, (yr_, sh, nr) in enumerate(rows):
            b = slice(m * i, m * (i + 1)); a = float(np.clip(grow - i, 0, 1)); f = r[b, 0]; y = 0.58 - i * 0.165; P[b, 0] = -0.85 + 1.9 * f * (1 - (1 - a) ** 2); P[b, 1] = y + (r[b, 1] - 0.5) * 0.085; P[b, 2] = 0
            col = np.where((f < sh / 100.0)[:, None], s.BLUE[None, :] * 1.6, np.where((f > 1 - nr / 100.0)[:, None], s.CORAL[None, :] * 2.3, s.WARM[None, :] * 0.5)); C[b] = col * a; S[b] = 0.95
            s.lab += [(-1.02, y - 0.02, 0.0, str(yr_), s.WARM, a), (-0.85 + 1.9 * sh / 200.0, y - 0.02, 0.0, '%.0f%%' % sh, np.array([0.85, 0.93, 1.0], 'float32'), a if sh >= 8 else 0.0), (1.05 + 0.1, y - 0.02, 0.0, '%.1f%%' % nr, s.CORAL, a)]
        s.lab += [(-0.6, 0.76, 0.0, 'UNDER 100 WORDS', s.BLUE * 1.5, 1.0), (0.78, 0.76, 0.0, 'NEAR THE LIMIT', s.CORAL, 1.0)]
        return P, C, S, 0.03 * math.sin(0.3 * t), 0.0
    def k_slide(s, cfg, u, tau, t):
        """Abstract lengths as a mound of grains on a floor, with a wall at the limit. From 2019 to 2026 ('yr') the mound keeps almost its width and slides toward the wall, piling against it; the thin end of short abstracts empties."""
        n, r, g, P, C, S = s.base(); yr = s.kv(cfg, 'yr', u, [0, 1], [0.2, 0.7]); mean = 144.4 + (179.8 - 144.4) * yr; sd = 52.7 + (50.2 - 52.7) * yr; lim = 290.0
        b = slice(0, n - 4000); w = np.clip(mean + sd * s.bxn[b] * 1.0, 25, None); over = w > lim; w = np.where(over, lim - np.abs(s.gau[b, 1]) * 9, w); x = -1.05 + 2.0 * (w - 25) / (lim - 25)
        dens = np.exp(-0.5 * ((w - mean) / sd) ** 2); P[b, 0] = x; P[b, 1] = -0.6 + r[b, 0] * (0.12 + 0.95 * dens + 0.5 * over); P[b, 2] = (r[b, 1] - 0.5) * 0.12
        C[b] = np.where((w < 100)[:, None], s.BLUE[None, :] * 1.5, np.where((w > 0.885 * lim)[:, None], s.CORAL[None, :] * 2.2, s.WARM[None, :] * 0.9)); S[b] = 0.95
        wl = slice(n - 4000, n - 2000); P[wl, 0] = 0.97 + g[wl, 0] * 0.004; P[wl, 1] = -0.62 + r[wl, 0] * 1.3; C[wl] = np.array([1.0, 0.93, 0.7], 'float32') * 1.9
        fl = slice(n - 2000, n); P[fl, 0] = -1.1 + r[fl, 0] * 2.1; P[fl, 1] = -0.62 + g[fl, 1] * 0.003; C[fl] = s.BLUE * 0.6; S[fl] = 0.85
        late = yr >= 0.5; fade = float(min(1.0, abs(yr - 0.5) / 0.25)); xm = -1.05 + 2.0 * (mean - 25) / (lim - 25)
        s.lab += [(0.97, 0.8, 0.0, 'THE LIMIT', np.array([1.0, 0.93, 0.7], 'float32'), 1.0), (xm, 0.56, 0.0, ('2026: MEAN 180 WORDS' if late else '2019: MEAN 144 WORDS'), s.WARM, fade), (xm, -0.76, 0.0, ('SPREAD: 50 WORDS' if late else 'SPREAD: 53 WORDS'), s.acc * 1.3, fade)]
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.02
    def k_comb(s, cfg, u, tau, t):
        """Thirty-five months as the teeth of a comb, each as tall as that month's share of abstracts near the limit ('vals', percent), rising left to right ('grow'). A dashed line marks the tallest tooth of the first year; teeth from 'turn' on are coral. 'split' (name, percent, warm) adds marks beside the last tooth late in the scene ('show')."""
        n, r, g, P, C, S = s.base(); V = cfg['vals']; N = len(V); grow = s.kv(cfg, 'grow', u, [0, N], [0.05, 0.7]); turn = cfg.get('turn', N); cap = max(V[:12]); top = max(V) * 1.08; m = (n - 3200) // N; base = -0.62
        for i in range(N):
            b = slice(m * i, m * (i + 1)); a = float(np.clip(grow - i, 0, 1)); x = -1.1 + 2.2 * (i + 0.5) / N; hh = V[i] / top * 1.2 * (1 - (1 - a) ** 3); P[b, 0] = x + (r[b, 1] - 0.5) * 0.034; P[b, 1] = base + r[b, 0] * hh; P[b, 2] = 0; C[b] = (s.CORAL * 2.2 if i >= turn else s.acc * 1.4)[None, :] * (a * (0.5 + 0.5 * r[b, 0]))[:, None]; S[b] = 0.95
        o = m * N; cl = slice(o, o + 1600); f = r[cl, 0]; P[cl, 0] = -1.1 + 2.2 * f; P[cl, 1] = base + cap / top * 1.2 + g[cl, 1] * 0.002; C[cl] = s.BLUE[None, :] * (1.0 * (np.sin(f * 120) > 0))[:, None]; S[cl] = 0.85
        bl = slice(o + 1600, n); P[bl, 0] = -1.15 + r[bl, 0] * 2.3; P[bl, 1] = base + g[bl, 1] * 0.003; C[bl] = s.BLUE * 0.6; S[bl] = 0.85
        sp = cfg.get('split')
        if sp:
            a2 = s.kv(cfg, 'show', u, [0, 1], [0.6, 0.72]); h = (n - o - 1600) // 2; q = (n - o - 1600 - h) // len(sp)
            for j, (name, v, warm) in enumerate(sp):
                d = slice(o + 1600 + h + q * j, o + 1600 + h + q * (j + 1)); y = base + v / top * 1.2; col = s.CORAL * 2.2 if warm else s.acc * 1.5; P[d, 0] = 1.04 + r[d, 0] * 0.12; P[d, 1] = y + g[d, 1] * 0.004; P[d, 2] = 0; C[d] = col[None, :] * a2; S[d] = 0.9
                s.lab.append((1.34, y + 0.035, 0.0, '%s %.1f%%' % (name, v), s.CORAL if warm else s.acc * 1.3, a2))
        for i in range(0, N, 12): s.lab.append((-1.1 + 2.2 * (i + 0.5) / N + 0.05, base - 0.1, 0.0, str(cfg.get('y0', 2024) + i // 12), s.BLUE * 1.4, float(np.clip(grow - i, 0, 1))))
        s.lab += [(-0.72, base + cap / top * 1.2 + 0.09, 0.0, '%d HIGH: %.1f%%' % (cfg.get('y0', 2024), cap), s.BLUE * 1.5, float(np.clip(grow / 12 - 0.5, 0, 1))), (-1.1 + 2.2 * (N - 0.5) / N - 0.08, base + V[-1] / top * 1.2 + 0.17, 0.0, '%.1f%%' % V[-1], s.CORAL, float(np.clip(grow - N + 1, 0, 1)))]
        if turn < N: s.lab.append((-1.1 + 2.2 * (turn + 0.5) / N - 0.25, base + V[turn] / top * 1.2 + 0.2, 0.0, cfg.get('turn_label', ''), s.CORAL, float(np.clip(grow - turn, 0, 1))))
        return P, C, S, 0.04 * math.sin(0.3 * t), 0.0
    def k_bands(s, cfg, u, tau, t):
        """Pairs of columns, one pair for each length of paper ('rows': name, share then, share now, in percent): the left column of a pair is the earlier year, the right the later ('rise' raises the earlier ones, then 'grow' the later ones, each with its own timing)."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'rise', u, [0, 1], [0.03, 0.25]) + s.kv(cfg, 'grow', u, [0, 1], [0.45, 0.62]); top = max(max(a, b) for _, a, b in rows) * 1.1; m = (n - 1500) // (2 * K); base = -0.62
        for i, (name, a, b) in enumerate(rows):
            cx = -0.8 + 1.6 * i / max(1, K - 1)
            for j, v in enumerate((a, b)):
                q = slice(m * (2 * i + j), m * (2 * i + j + 1)); e = float(np.clip(grow - j, 0, 1)); e = 1 - (1 - e) ** 3; hh = v / top * 1.25 * e; x = cx + (j - 0.5) * 0.26
                P[q, 0] = x + (r[q, 1] - 0.5) * 0.2; P[q, 1] = base + r[q, 0] * hh; P[q, 2] = (r[q, 2] - 0.5) * 0.08; C[q] = (s.CORAL * 2.1 if j else s.BLUE * 1.3)[None, :] * (e * (0.4 + 0.6 * r[q, 0]))[:, None]; S[q] = 0.95
                s.lab.append((x, base + hh + 0.08, 0.0, '%.1f%%' % v, s.CORAL if j else s.BLUE * 1.5, e))
            s.lab.append((cx, base - 0.1, 0.0, name, s.WARM, 1.0))
        fl = slice(2 * K * m, n); P[fl, 0] = -1.2 + r[fl, 0] * 2.4; P[fl, 1] = base + g[fl, 1] * 0.003; P[fl, 2] = 0; C[fl] = s.BLUE * 0.6; S[fl] = 0.85
        s.lab += [(-0.93, base - 0.21, 0.0, str(cfg.get('then', 2022)), s.BLUE * 1.5, 1.0), (-0.67, base - 0.21, 0.0, str(cfg.get('now', 2026)), s.CORAL, float(np.clip(grow - 1, 0, 1)))]
        return P, C, S, 0.03 * math.sin(0.3 * t), 0.0
    def k_sheaf(s, cfg, u, tau, t):
        """A paper and its abstract growing together ('grow'): on the left a stack of sheets, one for each page of the median paper ('pages': 11, then 18, the added sheets in coral); on the right a page whose lines of writing are the mean abstract ('words': 144, then 180, sixteen words to a line, the added lines in coral)."""
        n, r, g, P, C, S = s.base(); grow = s.kv(cfg, 'grow', u, [0, 1], [0.1, 0.7]); p0, p1 = cfg.get('pages', [11, 18]); w0, w1 = cfg.get('words', [144, 180]); m = n // 2; per = m // p1; base = -0.6; dy = 0.058
        for i in range(p1):
            b = slice(per * i, per * (i + 1)); a = 1.0 if i < p0 else float(np.clip(grow * (p1 - p0) - (i - p0), 0, 1)); P[b, 0] = -0.62 + (r[b, 0] - 0.5) * 0.62; P[b, 2] = (r[b, 1] - 0.5) * 0.1; P[b, 1] = base + i * dy + (1 - a) * 0.5 + g[b, 2] * 0.0015
            C[b] = (s.CORAL * 2.0 if i >= p0 else s.WARM * 0.9)[None, :] * (a * (0.55 + 0.45 * r[b, 2]))[:, None]; S[b] = 0.9
        pages = p0 + (p1 - p0) * grow; words = w0 + (w1 - w0) * grow; pl = 16.0; L1 = int(math.ceil(w1 / pl)); q0 = per * p1; ql = (n - q0 - 1600) // L1; teal = np.array([0.4, 1.0, 0.85], 'float32')
        for j in range(L1):
            b = slice(q0 + ql * j, q0 + ql * (j + 1)); full = float(np.clip(words / pl - j, 0, 1)); f = r[b, 0]; P[b, 0] = 0.3 + f * 0.66 * full; P[b, 1] = 0.42 - j * 0.085 + 0.012 * np.sin(f * 60 + j) + g[b, 1] * 0.002; P[b, 2] = 0
            C[b] = np.where((((j + f * full) * pl) > w0)[:, None], s.CORAL[None, :] * 2.1, teal[None, :] * 1.2) * (1.0 if full > 0 else 0.0); S[b] = 0.85
        fr = slice(n - 1600, n); f4 = r[fr, 0] * 4; sd = f4.astype(int); w = f4 - sd; x0, x1, y0, y1 = 0.24, 1.02, 0.52, 0.42 - L1 * 0.085 - 0.02
        P[fr, 0] = np.select([sd == 0, sd == 1, sd == 2], [x0 + (x1 - x0) * w, x1 + 0 * w, x1 - (x1 - x0) * w], x0 + 0 * w); P[fr, 1] = np.select([sd == 0, sd == 1, sd == 2], [y0 + 0 * w, y0 + (y1 - y0) * w, y1 + 0 * w], y1 - (y1 - y0) * w); P[fr, 2] = 0; C[fr] = s.BLUE * 0.9; S[fr] = 0.8
        e = float(np.clip(grow * 3 - 2, 0, 1)); tp = base + pages * dy
        s.lab += [(-0.62, base - 0.14, 0.0, 'THE PAPER', s.WARM, 1.0), (-0.62, tp + 0.12, 0.0, '%d PAGES' % round(pages), s.CORAL, 1.0), (-0.62, tp + 0.24, 0.0, '+%d%%' % round(100.0 * (p1 - p0) / p0), s.acc * 1.3, e), (0.63, y1 - 0.1, 0.0, 'ITS ABSTRACT', s.WARM, 1.0), (0.63, y0 + 0.1, 0.0, '%d WORDS' % round(words), teal * 1.1, 1.0), (0.63, y0 + 0.22, 0.0, '+%d%%' % round(100.0 * (w1 - w0) / w0), s.acc * 1.3, e)]
        return P, C, S, 0.22 + 0.05 * math.sin(0.3 * t), 0.28
    def k_tally(s, cfg, u, tau, t):
        """One column for each test ('rows': met, written), one cell for each guess written before it: the guesses that came true at the bottom in teal, the rest above in coral. The columns arrive one by one ('grow'); a total appears at the end ('sum')."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); tot = sum(o for m_, o in rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.05, 0.6]); sm = s.kv(cfg, 'sum', u, [0, 1], [0.62, 0.72]); m = n // tot; base = -0.5; k = 0; teal = np.array([0.4, 1.0, 0.85], 'float32')
        for i, (met, of) in enumerate(rows):
            a = float(np.clip(grow - i, 0, 1)); x = -1.1 + 2.2 * (i + 0.5) / K
            for j in range(of):
                b = slice(m * k, m * (k + 1)); k += 1; hit = j < met; P[b, 0] = x + (r[b, 0] - 0.5) * 0.072; P[b, 1] = base + j * 0.105 + (r[b, 1] - 0.5) * 0.08 + (1 - a) * 0.3; P[b, 2] = 0; C[b] = (teal * 1.25 if hit else s.CORAL * 0.95)[None, :] * (a * (0.55 + 0.45 * r[b, 2]))[:, None]; S[b] = 0.9
        s.lab += [(-0.86, 0.62, 0.0, 'CAME TRUE', teal * 1.1, 1.0), (-0.4, 0.62, 0.0, 'DID NOT', s.CORAL, 1.0), (0.0, base - 0.12, 0.0, cfg.get('foot', 'ONE COLUMN FOR EACH TEST'), s.BLUE * 1.4, 1.0), (0.72, 0.62, 0.0, cfg.get('total', ''), s.WARM, sm)]
        return P, C, S, 0.03 * math.sin(0.3 * t), 0.0
    def k_coin(s, cfg, u, tau, t):
        """A coin that spins and settles face-on ('spin'), its face split into the share that came true ('share', teal) and the rest; under it a scale from 0 to 100 percent with the share marked, the band it could lie in ('band') and the 50 mark."""
        n, r, g, P, C, S = s.base(); sh = cfg.get('share', 56.4) / 100.0; lo, hi = cfg.get('band', [41.9, 69.5]); spin = s.kv(cfg, 'spin', u, [1, 0], [0.0, 0.4]); bd = s.kv(cfg, 'show', u, [0, 1], [0.5, 0.65]); teal = np.array([0.4, 1.0, 0.85], 'float32')
        m = int(n * 0.6); b = slice(0, m); rad = np.sqrt(r[b, 0]) * 0.46; th = r[b, 1] * 2 * math.pi; ph = spin * 7 * math.pi; P[b, 0] = rad * np.sin(th) * math.cos(ph); P[b, 1] = 0.3 + rad * np.cos(th); P[b, 2] = rad * np.sin(th) * math.sin(ph)
        C[b] = np.where((r[b, 1] < sh)[:, None], teal[None, :] * 1.15, s.CORAL[None, :] * 0.9) * (0.5 + 0.5 * r[b, 2])[:, None] * (1.5 if False else 1.0); rim = rad > 0.44; C[b][rim] = s.WARM * 1.2; S[b] = 0.9
        X = lambda pc: -1.0 + 2.0 * pc / 100.0; y0 = -0.6
        ln = slice(m, m + int(n * 0.12)); P[ln, 0] = -1.0 + 2.0 * r[ln, 0]; P[ln, 1] = y0 + g[ln, 1] * 0.003; C[ln] = s.BLUE * 0.7; S[ln] = 0.85
        bn = slice(m + int(n * 0.12), m + int(n * 0.32)); P[bn, 0] = X(lo) + (X(hi) - X(lo)) * r[bn, 0]; P[bn, 1] = y0 + (r[bn, 1] - 0.5) * 0.07; C[bn] = teal[None, :] * (0.75 * bd); S[bn] = 0.9
        mk = slice(m + int(n * 0.32), m + int(n * 0.36)); P[mk, 0] = X(100 * sh) + g[mk, 0] * 0.004; P[mk, 1] = y0 + (r[mk, 1] - 0.5) * 0.2; C[mk] = s.WARM * 1.5; S[mk] = 0.9
        fl = slice(m + int(n * 0.36), n); P[fl, 0] = X(50) + g[fl, 0] * 0.003; P[fl, 1] = y0 + (r[fl, 1] - 0.5) * 0.3; C[fl] = s.CORAL[None, :] * (1.3 * (np.sin(r[fl, 1] * 40) > 0))[:, None]; S[fl] = 0.85
        s.lab += [(X(0), y0 - 0.12, 0.0, '0%', s.BLUE * 1.4, 1.0), (X(100), y0 - 0.12, 0.0, '100%', s.BLUE * 1.4, 1.0), (X(50) - 0.02, y0 - 0.24, 0.0, 'A COIN: 50%', s.CORAL, 1.0), (X(100 * sh) + 0.1, y0 + 0.17, 0.0, '%.0f%%' % (100 * sh), s.WARM, 1.0), (X((lo + hi) / 2), y0 + 0.3, 0.0, 'COULD BE %.0f%% TO %.0f%%' % (lo, hi), teal * 1.1, bd)]
        return P, C, S, 0.0, 0.0
    def k_receipts(s, cfg, u, tau, t):
        """A grid of pairs, one for each test: on the left the score written on its card, on the right the verdicts its script printed, joined by a line when a recount agrees ('grow'). The pairs listed in 'bad' cannot be recounted: their line is broken and coral."""
        n, r, g, P, C, S = s.base(); ids = cfg['ids']; bad = set(cfg.get('bad', [])); K = len(ids); cols = cfg.get('cols', 3); rws = (K + cols - 1) // cols; grow = s.kv(cfg, 'grow', u, [0, K], [0.1, 0.7]); m = n // K; teal = np.array([0.4, 1.0, 0.85], 'float32'); done = s.kv(cfg, 'sum', u, [0, 1], [0.72, 0.8])
        for i, idn in enumerate(ids):
            b0 = m * i; cx = -0.78 + 1.56 * (i % cols) / max(1, cols - 1); cy = 0.6 - 1.2 * (i // cols) / max(1, rws - 1); a = float(np.clip(grow - i, 0, 1)); q = m // 4
            for j, dx in enumerate((-0.2, 0.2)):
                b = slice(b0 + q * j, b0 + q * (j + 1)); P[b, 0] = cx + dx + (r[b, 0] - 0.5) * 0.12; P[b, 1] = cy + (r[b, 1] - 0.5) * 0.07; P[b, 2] = 0; C[b] = (s.WARM * 0.8 if j == 0 else s.BLUE * 1.1)[None, :] * (0.5 + 0.5 * r[b, 2])[:, None]; S[b] = 0.85
            b = slice(b0 + 2 * q, b0 + m); f = r[b, 0]; P[b, 0] = cx - 0.13 + 0.26 * f * a; P[b, 1] = cy + g[b, 1] * 0.003; P[b, 2] = 0
            if idn in bad: C[b] = s.CORAL[None, :] * (1.6 * a * ((f < 0.3) | (f > 0.7)))[:, None]; pass
            else: C[b] = teal[None, :] * (1.3 * a)
            S[b] = 0.85
        s.lab += [(-0.98, 0.76, 0.0, 'CARD', s.WARM, 1.0), (-0.58, 0.76, 0.0, 'PRINTED', s.BLUE * 1.5, 1.0), (0.55, 0.78, 0.0, cfg.get('total', ''), teal * 1.1, done), (0.0, -0.76, 0.0, cfg.get('foot', ''), s.CORAL, done)]
        return P, C, S, 0.0, 0.0
    def k_beads(s, cfg, u, tau, t):
        """One bead for each guess that carried a probability ('pts': percent stated, 1 if it came true). The beads start on a line, placed by the percent stated; then those that came true rise and the rest sink ('rise'); then they gather into two groups, under 'cut' percent and at or above it ('split')."""
        n, r, g, P, C, S = s.base(); pts = sorted(cfg['pts']); K = len(pts); cut = cfg.get('cut', 60); rise = s.kv(cfg, 'rise', u, [0, 1], [0.25, 0.5]); split = s.kv(cfg, 'split', u, [0, 0], [0.6, 0.8]); m = (n - 2400) // K; teal = np.array([0.4, 1.0, 0.85], 'float32')
        pmin, pmax = pts[0][0], pts[-1][0]; X = lambda p: -0.95 + 1.9 * (p - pmin) / max(1, pmax - pmin); cnt = {}; grp = {}
        for i, (p, h) in enumerate(pts):
            j = cnt.get((p, h), 0); cnt[(p, h)] = j + 1; side = 0 if p < cut else 1; q = grp.get((side, h), 0); grp[(side, h)] = q + 1; sg = 1 if h else -1
            x0 = X(p) + (j % 2) * 0.0; y0 = sg * (0.16 + j * 0.088) * rise; w = 3 if side == 0 else 5; x1 = (-0.62 if side == 0 else 0.42) + (q % w - (w - 1) / 2.0) * 0.1; y1 = sg * (0.16 + (q // w) * 0.092)
            b = slice(m * i, m * (i + 1)); rad = np.sqrt(r[b, 0]) * 0.036; th = r[b, 1] * 2 * math.pi; P[b, 0] = x0 + (x1 - x0) * split + rad * np.cos(th); P[b, 1] = y0 + (y1 - y0) * split + rad * np.sin(th); P[b, 2] = 0
            col = (teal * 1.25 if h else s.CORAL * 1.5); C[b] = (s.WARM[None, :] * (1 - rise) + col[None, :] * rise) * (0.55 + 0.45 * r[b, 2])[:, None]; S[b] = 0.9
        ln = slice(m * K, n); f = r[ln, 0]; P[ln, 0] = -1.15 + 2.3 * f; P[ln, 1] = g[ln, 1] * 0.003; C[ln] = s.BLUE[None, :] * (0.8 * (np.sin(f * 110) > 0))[:, None]; S[ln] = 0.85
        for p in sorted(set(p for p, h in pts)): s.lab.append((X(p), -0.64, 0.0, '%d%%' % p, s.BLUE * 1.4, 1 - split))
        hs = lambda sd: (sum(1 for p, h in pts if (p >= cut) == sd and h), sum(1 for p, h in pts if (p >= cut) == sd))
        s.lab += [(0.0, -0.75, 0.0, 'HOW SURE IT SAID IT WAS', s.BLUE * 1.4, 1 - split), (-1.0, 0.72, 0.0, 'CAME TRUE', teal * 1.1, rise), (-1.02, -0.42, 0.0, 'DID NOT', s.CORAL, rise * (1 - split)), (0.62, 0.72, 0.0, cfg.get('note', ''), s.WARM, s.kv(cfg, 'nshow', u, [0, 0], [0.7, 0.8]) * (1 - split)), (-0.62, -0.3, 0.0, 'UNDER %d%%: %d OF %d' % ((cut,) + hs(False)), teal * 1.1, split), (0.42, -0.5, 0.0, '%d%% OR MORE: %d OF %d' % ((cut,) + hs(True)), s.CORAL, split)]
        return P, C, S, 0.0, 0.0
    def k_track(s, cfg, u, tau, t):
        """A scoring track, lower (left) is better, from 'lo' to 'hi'. Pins drop onto it one after another ('grow'): 'marks' are name, score, 1 for the one in question (coral), and optionally the pin's height."""
        n, r, g, P, C, S = s.base(); lo, hi = cfg.get('range', [0.17, 0.26]); marks = cfg['marks']; K = len(marks); grow = s.kv(cfg, 'grow', u, [0, K], [0.15, 0.8]); X = lambda v: -1.0 + 2.0 * (v - lo) / (hi - lo); y0 = -0.45; m = (n - 4000) // K; teal = np.array([0.4, 1.0, 0.85], 'float32')
        tr = slice(0, 4000); P[tr, 0] = -1.1 + 2.2 * r[tr, 0]; P[tr, 1] = y0 + g[tr, 1] * 0.004; C[tr] = s.BLUE * 0.7; S[tr] = 0.85
        for i, mk in enumerate(marks):
            name, v, warm = mk[:3]; a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; hgt = mk[3] if len(mk) > 3 else (0.7, 0.28, 0.5, 0.7)[i % 4]; b = slice(4000 + m * i, 4000 + m * (i + 1)); h2 = m // 2; st = slice(b.start, b.start + h2); hd = slice(b.start + h2, b.stop); col = s.CORAL * 1.9 if warm else teal * 1.1
            P[st, 0] = X(v) + g[st, 0] * 0.004; P[st, 1] = y0 + r[st, 1] * hgt * a; C[st] = col[None, :] * (a * 0.8); S[st] = 0.85
            rad = np.sqrt(r[hd, 0]) * 0.045; th = r[hd, 1] * 2 * math.pi; P[hd, 0] = X(v) + rad * np.cos(th); P[hd, 1] = y0 + hgt * a + rad * np.sin(th); C[hd] = col[None, :] * (a * (0.6 + 0.4 * r[hd, 2]))[:, None]; S[hd] = 0.9
            lx = X(v) - (0.17 if warm else 0.0); s.lab += [(lx, y0 + hgt + 0.27, 0.0, name, s.CORAL if warm else teal * 1.1, a), (lx, y0 + hgt + 0.16, 0.0, '%.3f' % v, s.WARM, a)]
        s.lab += [(-0.86, y0 - 0.13, 0.0, 'BETTER', s.BLUE * 1.5, 1.0), (0.88, y0 - 0.13, 0.0, 'WORSE', s.BLUE * 1.5, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_whiskers(s, cfg, u, tau, t):
        """Ranges set against a line at zero: each of 'rows' is name, low, high, middle, units per picture width, 1 if coral, and a verdict. The ranges open from their middle, one after another ('grow')."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.15, 0.75]); m = (n - 3000) // K; teal = np.array([0.4, 1.0, 0.85], 'float32')
        z = slice(0, 3000); P[z, 0] = 0.45 + g[z, 0] * 0.003; P[z, 1] = -0.75 + 1.5 * r[z, 1]; C[z] = s.WARM[None, :] * (1.0 * (np.sin(r[z, 1] * 60) > 0))[:, None]; S[z] = 0.85; s.lab.append((0.45, 0.84, 0.0, 'ZERO', s.WARM, 1.0))
        for i, (name, lo, hi, mid, sc, warm, verdict) in enumerate(rows):
            a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; y = 0.36 - i * 0.72; X = lambda v: 0.45 + v / sc; col = s.CORAL * 1.8 if warm else teal * 1.2; b = slice(3000 + m * i, 3000 + m * (i + 1)); q = int(m * 0.7); bar = slice(b.start, b.start + q); dot = slice(b.start + q, b.stop)
            xl = X(mid) + (X(lo) - X(mid)) * a; xh = X(mid) + (X(hi) - X(mid)) * a; P[bar, 0] = xl + (xh - xl) * r[bar, 0]; P[bar, 1] = y + (r[bar, 1] - 0.5) * 0.05; C[bar] = col[None, :] * (0.45 + 0.4 * r[bar, 2])[:, None]; S[bar] = 0.9
            rad = np.sqrt(r[dot, 0]) * 0.05; th = r[dot, 1] * 2 * math.pi; P[dot, 0] = X(mid) + rad * np.cos(th); P[dot, 1] = y + rad * np.sin(th); C[dot] = s.WARM * 1.5; S[dot] = 0.9
            s.lab += [(-0.45, y + 0.2, 0.0, name, s.WARM, 1.0), (-0.45, y - 0.2, 0.0, verdict, s.CORAL if warm else teal * 1.1, a)]
        if cfg.get('note'): s.lab.append((-0.45, 0.36 - (K - 1) * 0.72 - 0.34, 0.0, cfg['note'], s.WARM, s.kv(cfg, 'nshow', u, [0, 1], [0.66, 0.72])))
        return P, C, S, 0.0, 0.0
    def k_slopes(s, cfg, u, tau, t):
        """Accuracy against how sure the guesser was: one line that climbs ('up': percent at the unsure end, percent at the sure end; drawn dotted, since only its two ends are reported) and one that stays level ('flat': percent). Both draw from left to right ('grow')."""
        n, r, g, P, C, S = s.base(); u0, u1 = cfg.get('up', [5, 80]); fl = cfg.get('flat', 20); grow = s.kv(cfg, 'grow', u, [0, 1], [0.1, 0.55]); Y = lambda pc: -0.6 + 1.25 * pc / 100.0; teal = np.array([0.4, 1.0, 0.85], 'float32'); m = (n - 5000) // 2
        ax = slice(0, 5000); half = r[ax, 2] < 0.5; P[ax, 0] = np.where(half, -0.95 + 1.9 * r[ax, 0], -0.95 + g[ax, 0] * 0.003); P[ax, 1] = np.where(half, Y(0) + g[ax, 1] * 0.003, Y(0) + 1.3 * r[ax, 1]); C[ax] = s.BLUE * 0.6; S[ax] = 0.85
        a = slice(5000, 5000 + m); f = r[a, 0] * grow; P[a, 0] = -0.9 + 1.8 * f; P[a, 1] = Y(u0 + (u1 - u0) * f) + g[a, 1] * 0.006; C[a] = teal[None, :] * (1.5 * (np.sin(f * 70) > -0.2))[:, None]; S[a] = 0.9
        b = slice(5000 + m, n); f = r[b, 0] * grow; P[b, 0] = -0.9 + 1.8 * f; P[b, 1] = Y(fl) + g[b, 1] * 0.006; C[b] = s.CORAL * 1.7; S[b] = 0.9
        e = float(np.clip(grow * 2 - 1, 0, 1))
        s.lab += [(-0.9, Y(u0) - 0.1, 0.0, '%d%%' % u0, teal * 1.1, 1.0), (0.84, Y(u1) + 0.1, 0.0, cfg.get('up_label', 'EXPERTS') + ': %d%%' % u1, teal * 1.1, e), (0.5, Y(fl) + 0.1, 0.0, cfg.get('flat_label', 'MODELS') + ': ABOUT %d%%' % fl, s.CORAL, e), (-0.7, Y(0) - 0.12, 0.0, 'UNSURE', s.BLUE * 1.4, 1.0), (0.78, Y(0) - 0.12, 0.0, 'SURE', s.BLUE * 1.4, 1.0), (-1.1, Y(100) + 0.1, 0.0, 'RIGHT', s.BLUE * 1.4, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_walk(s, cfg, u, tau, t):
        """Every verdict in order ('seq', a string of 1 and 0): one step up for a guess that came true, one step down for one that did not, drawn left to right ('grow'). Steps from index 'mark' on are coral. A dashed line marks level ground."""
        n, r, g, P, C, S = s.base(); seq = cfg['seq']; K = len(seq); mark = cfg.get('mark', K); grow = s.kv(cfg, 'grow', u, [0, K], [0.05, 0.7]); m = (n - 2400) // K; dy = cfg.get('dy', 0.03); y = cfg.get('y0', -0.45); teal = np.array([0.4, 1.0, 0.85], 'float32'); ym = None
        for i, ch in enumerate(seq):
            a = float(np.clip(grow - i, 0, 1)); y2 = y + (dy if ch == '1' else -dy); b = slice(m * i, m * (i + 1)); f = r[b, 0] * a; x0 = -1.1 + 2.2 * i / K; P[b, 0] = x0 + 2.2 / K * f; P[b, 1] = y + (y2 - y) * f + g[b, 1] * 0.004; P[b, 2] = 0; C[b] = (s.CORAL * 1.9 if i >= mark else teal * 1.25)[None, :] * (1.0 if a > 0 else 0.0); S[b] = 0.9
            if i == mark: ym = y
            y = y2
        ln = slice(m * K, n); f = r[ln, 0]; P[ln, 0] = -1.15 + 2.3 * f; P[ln, 1] = cfg.get('y0', -0.45) + g[ln, 1] * 0.003; C[ln] = s.BLUE[None, :] * (0.8 * (np.sin(f * 110) > 0))[:, None]; S[ln] = 0.85
        e = float(np.clip(grow - mark, 0, 1)); xm = -1.1 + 2.2 * mark / K
        s.lab += [(-0.6, cfg.get('y0', -0.45) - 0.12, 0.0, 'LEVEL: AS MANY MISSES AS HITS', s.BLUE * 1.4, 1.0), (xm - 0.35, (ym if ym is not None else 0) + 0.3, 0.0, cfg.get('before', ''), teal * 1.1, float(np.clip(grow / max(1, mark), 0, 1))), (xm + 0.2, y + 0.14, 0.0, cfg.get('after', ''), s.CORAL, e)]
        return P, C, S, 0.0, 0.0
    def k_inrange(s, cfg, u, tau, t):
        """Bars on a track from 0 to 100 percent, one for each of 'rows' (name, percent): how often something landed inside a range stated beforehand. The bars fill one after another ('grow')."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.1, 0.7]); m = n // K; teal = np.array([0.4, 1.0, 0.85], 'float32')
        for i, (name, pc) in enumerate(rows):
            a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; y = 0.42 - i * 0.24; b = slice(m * i, m * (i + 1)); q = m // 3; tr = slice(b.start, b.start + q); bar = slice(b.start + q, b.stop)
            P[tr, 0] = -0.7 + 1.5 * r[tr, 0]; P[tr, 1] = y + (r[tr, 1] - 0.5) * 0.085; C[tr] = s.BLUE * 0.28; S[tr] = 0.85
            P[bar, 0] = -0.7 + 1.5 * pc / 100.0 * a * r[bar, 0]; P[bar, 1] = y + (r[bar, 1] - 0.5) * 0.085; C[bar] = s.CORAL[None, :] * (1.5 * (0.5 + 0.5 * r[bar, 2]))[:, None]; S[bar] = 0.9
            s.lab += [(-0.92, y - 0.02, 0.0, name, s.WARM, 1.0), (-0.7 + 1.5 * pc / 100.0 + 0.12, y - 0.02, 0.0, '%d%%' % pc, s.CORAL, a)]
        s.lab += [(-0.7, -0.72, 0.0, '0%', s.BLUE * 1.4, 1.0), (0.8, -0.72, 0.0, '100%', s.BLUE * 1.4, 1.0), (0.05, 0.62, 0.0, cfg.get('head', ''), teal * 1.1, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_verdicts(s, cfg, u, tau, t):
        """Cards side by side, one for each of 'cards' (how sure, two lines of the guess, the verdict, a detail, 1 if wrong): each card's verdict is stamped inside a ring that closes, one card after another ('grow', or 'show_at' and 'stamp_at', one time for each card)."""
        n, r, g, P, C, S = s.base(); cards = cfg['cards']; K = len(cards); grow = s.kv(cfg, 'grow', u, [0, K], [0.1, 0.8]); m = n // K; teal = np.array([0.4, 1.0, 0.85], 'float32')
        for i, (sure, l1, l2, verdict, detail, warm) in enumerate(cards):
            cx = -0.6 + 1.2 * i / max(1, K - 1); a = float(np.clip(grow - i, 0, 1)); st = float(ease((a - 0.35) / 0.5))
            if 'show_at' in cfg: a = float(ease((u - cfg['show_at'][i]) / 0.05)); st = float(ease((u - cfg['stamp_at'][i]) / 0.05))
            pass; b0 = m * i; q = int(m * 0.55); col = s.CORAL * 1.9 if warm else teal * 1.3
            fr = slice(b0, b0 + q); f4 = r[fr, 0] * 4; sd = f4.astype(int); w = f4 - sd; x0, x1, y0, y1 = cx - 0.5, cx + 0.5, 0.44, -0.5
            P[fr, 0] = np.select([sd == 0, sd == 1, sd == 2], [x0 + (x1 - x0) * w, x1 + 0 * w, x1 - (x1 - x0) * w], x0 + 0 * w) + g[fr, 0] * 0.002; P[fr, 1] = np.select([sd == 0, sd == 1, sd == 2], [y0 + 0 * w, y0 + (y1 - y0) * w, y1 + 0 * w], y1 - (y1 - y0) * w) + g[fr, 1] * 0.002; P[fr, 2] = 0; C[fr] = s.BLUE * (0.5 + 0.5 * min(1.0, a * 3)); S[fr] = 0.85
            rg = slice(b0 + q, b0 + m); th = r[rg, 0] * 2 * math.pi * st; rad = 0.15 + (r[rg, 1] - 0.5) * 0.02; P[rg, 0] = cx + rad * np.sin(th); P[rg, 1] = -0.17 + rad * np.cos(th); P[rg, 2] = 0; C[rg] = col[None, :] * (1.0 if st > 0 else 0.0); S[rg] = 0.9
            s.lab += [(cx, 0.31, 0.0, sure, s.WARM, min(1.0, a * 3)), (cx, 0.17, 0.0, l1, s.BLUE * 1.5, min(1.0, a * 3)), (cx, 0.08, 0.0, l2, s.BLUE * 1.5, min(1.0, a * 3)), (cx, -0.19, 0.0, verdict, s.CORAL if warm else teal * 1.1, st), (cx, -0.41, 0.0, detail, s.WARM, st)]
        return P, C, S, 0.0, 0.0
    def k_mill(s, cfg, u, tau, t):
        """A loop of three stations (propose, test, keep) with tokens going round, and beside it the pile of gains the loop writes down, growing ('grow') to 'total'. With 'truth' the pile is measured from outside: only the share 'real' stays lit."""
        n, r, g, P, C, S = s.base(); grow = s.kv(cfg, 'grow', u, [0, 1], [0.1, 0.9]); truth = s.kv(cfg, 'truth', u, [0, 0], [0.5, 0.7]); real = cfg.get('real', 0.29); teal = np.array([0.4, 1.0, 0.85], 'float32'); cx, cy, R0 = -0.35, 0.05, 0.5
        ring = slice(0, 3000); th = r[ring, 0] * 2 * math.pi; P[ring, 0] = cx + R0 * np.cos(th); P[ring, 1] = cy + R0 * np.sin(th); C[ring] = s.BLUE * 0.45; S[ring] = 0.85
        names = cfg.get('stations', ['PROPOSE', 'TEST', 'KEEP']); ang = [math.pi * 5 / 6, math.pi / 6, -math.pi / 2]
        for i, a in enumerate(ang):
            b = slice(3000 + 800 * i, 3000 + 800 * (i + 1)); rad = np.sqrt(r[b, 0]) * 0.07; ph = r[b, 1] * 2 * math.pi; P[b, 0] = cx + R0 * math.cos(a) + rad * np.cos(ph); P[b, 1] = cy + R0 * math.sin(a) + rad * np.sin(ph); C[b] = s.WARM * 1.1; S[b] = 0.9
            s.lab.append((cx + (R0 + 0.3) * math.cos(a), cy + (R0 + 0.2) * math.sin(a), 0.0, names[i], s.WARM, 1.0))
        K = 36; m = 150
        for k in range(K):
            b = slice(5400 + m * k, 5400 + m * (k + 1)); a = math.pi * 5 / 6 - (t * 0.5 + k * 2 * math.pi / K); rad = np.sqrt(r[b, 0]) * 0.022; ph = r[b, 1] * 2 * math.pi; P[b, 0] = cx + R0 * math.cos(a) + rad * np.cos(ph); P[b, 1] = cy + R0 * math.sin(a) + rad * np.sin(ph); C[b] = teal * 1.2; S[b] = 0.9
        pl = slice(5400 + m * K, n); H = 1.25 * grow; f = r[pl, 0]; P[pl, 0] = 0.72 + (r[pl, 1] - 0.5) * 0.3; P[pl, 1] = -0.6 + f * H; lit = np.where(f < real, 1.0, 1.0 - 0.8 * truth); C[pl] = np.where((f < real)[:, None], (s.CORAL * 1.6 * (1 - truth) + teal * 1.4 * truth)[None, :], s.CORAL[None, :] * 1.6) * (lit * (0.5 + 0.5 * r[pl, 2]) * min(1.0, grow * 25))[:, None]; S[pl] = 0.9
        s.lab += [(0.72, -0.6 + H + 0.1, 0.0, '%s %s' % (cfg.get('pile', 'THE LEDGER:'), format(int(round(cfg.get('total', 2907) * grow)), ',')), s.CORAL, (1.0 - 0.6 * truth) * min(1.0, grow * 25)), (0.72, -0.6 + 1.25 * real + 0.08, 0.0, cfg.get('real_label', ''), teal * 1.1, truth), (0.72, -0.72, 0.0, cfg.get('unit', 'RATING POINTS'), s.BLUE * 1.4, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_diverge(s, cfg, u, tau, t):
        """Running totals drawn left to right ('grow'): 'rows' are x, then one total for each of 'names'; the first series is coral, the rest teal and blue. End values are printed when the lines arrive."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; names = cfg['names']; grow = s.kv(cfg, 'grow', u, [0, 1], [0.08, 0.8]); x0, x1 = rows[0][0], rows[-1][0]; ymax = max(max(q[1:]) for q in rows) * 1.05; teal = np.array([0.4, 1.0, 0.85], 'float32'); cols = [s.CORAL * 1.8, teal * 1.3, s.BLUE * 1.5]
        X = lambda v: -1.0 + 2.0 * (v - x0) / (x1 - x0); Y = lambda v: -0.6 + 1.2 * v / ymax; xs = np.array([q[0] for q in rows]); m = (n - 3000) // len(names)
        ax = slice(0, 3000); P[ax, 0] = -1.05 + 2.1 * r[ax, 0]; P[ax, 1] = -0.6 + g[ax, 1] * 0.003; C[ax] = s.BLUE * 0.6; S[ax] = 0.85
        for j, name in enumerate(names):
            b = slice(3000 + m * j, 3000 + m * (j + 1)); xv = x0 + (x1 - x0) * r[b, 0]; yv = np.interp(xv, xs, np.array([q[1 + j] for q in rows])); P[b, 0] = X(xv); P[b, 1] = Y(yv) + g[b, 1] * 0.005; C[b] = cols[j % 3][None, :] * (1.0 * (r[b, 0] <= grow))[:, None]; S[b] = 0.9
            xe = x0 + (x1 - x0) * grow; ye = float(np.interp(xe, xs, np.array([q[1 + j] for q in rows]))); s.lab.append((X(xe) - (0.0 if j == 0 else 0.25), Y(ye) + (0.09 if j < 2 else -0.11), 0.0, '%s: %s' % (name, format(int(round(ye)), ',')), cols[j % 3] / float(np.max(cols[j % 3])) * 1.1, float(np.clip(grow * 5 - 0.6, 0, 1))))
        s.lab += [(-1.0, -0.72, 0.0, str(int(x0)), s.BLUE * 1.4, 1.0), (1.0, -0.72, 0.0, str(int(x1)), s.BLUE * 1.4, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_sieve(s, cfg, u, tau, t):
        """An illustration of luck in a test, not data: candidates sit at what the test scored them ('show'); a pass mark appears and those under it go dark ('gate'); then each one that passed sinks to what it is really worth ('fall'), leaving a ring where it was recorded."""
        n, r, g, P, C, S = s.base(); K = cfg.get('k', 56); rs = np.random.RandomState(cfg.get('seed', 55)); th = rs.normal(0.3, 0.9, K); ob = th + rs.normal(0, 1.3, K); mark = cfg.get('mark', 1.7); kept = ob >= mark
        show = s.kv(cfg, 'show', u, [0, 1], [0.02, 0.2]); gate = s.kv(cfg, 'gate', u, [0, 1], [0.3, 0.4]); fall = s.kv(cfg, 'fall', u, [0, 1], [0.55, 0.75]); teal = np.array([0.4, 1.0, 0.85], 'float32'); Y = lambda v: -0.28 + max(v, -1.9) * 0.17; m = (n - 3000) // (2 * K)
        for i in range(K):
            x = -1.0 + 2.0 * (i + 0.5) / K; b = slice(2 * m * i, 2 * m * i + m); q = slice(2 * m * i + m, 2 * m * (i + 1)); v = ob[i] + (th[i] - ob[i]) * (fall if kept[i] else 0.0)
            rad = np.sqrt(r[b, 0]) * 0.026; ph = r[b, 1] * 2 * math.pi; P[b, 0] = x + rad * np.cos(ph); P[b, 1] = Y(v) + rad * np.sin(ph) + 0.004 * math.sin(2.0 * t + i); C[b] = (teal * 1.3 if kept[i] else s.WARM * (1.0 - 0.75 * gate))[None, :] * show; S[b] = 0.9
            ph = r[q, 1] * 2 * math.pi; P[q, 0] = x + 0.03 * np.cos(ph); P[q, 1] = Y(ob[i]) + 0.03 * np.sin(ph); C[q] = s.CORAL[None, :] * (1.5 * fall if kept[i] else 0.0); S[q] = 0.85
        ln = slice(2 * m * K, n); f = r[ln, 0]; half = r[ln, 2] < 0.5; P[ln, 0] = -1.1 + 2.2 * f; P[ln, 1] = np.where(half, Y(mark), Y(0)) + g[ln, 1] * 0.003; C[ln] = np.where(half[:, None], s.WARM[None, :] * gate, s.BLUE[None, :] * 0.6) * (np.where(half, np.sin(f * 90) > 0, 1.0))[:, None]; S[ln] = 0.85
        s.lab += [(0.78, Y(mark) + 0.07, 0.0, 'THE PASS MARK', s.WARM, gate), (-0.98, Y(0) - 0.08, 0.0, 'WORTH NOTHING', s.BLUE * 1.4, 1.0), (-0.45, 0.78, 0.0, 'RINGS: WRITTEN DOWN AS +%.1f' % ob[kept].mean(), s.CORAL, fall), (0.5, 0.78, 0.0, 'DOTS: REALLY WORTH +%.1f' % th[kept].mean(), teal * 1.1, fall), (0.0, -0.72, 0.0, cfg.get('foot', 'AN ILLUSTRATION OF THE EFFECT, NOT DATA FROM THE ENGINE'), s.BLUE * 1.4, 1.0), (0.0, 0.69, 0.0, cfg.get('note', ''), s.WARM, s.kv(cfg, 'nshow', u, [0, 1], [0.68, 0.74]))]
        return P, C, S, 0.0, 0.0
    def k_sawtooth(s, cfg, u, tau, t):
        """Readings over time ('pts': year, value), appearing left to right ('grow'): the yardstick climbs after each release and starts again at the next. With 'split' the readings at or under 'cut' turn teal and the rest coral, and the two labels appear."""
        n, r, g, P, C, S = s.base(); pts = cfg['pts']; K = len(pts); grow = s.kv(cfg, 'grow', u, [0, K], [0.05, 0.5]); split = s.kv(cfg, 'split', u, [0, 1], [0.6, 0.7]); cut = cfg.get('cut', 25.5); x0, x1 = pts[0][0], pts[-1][0]; ymax = max(v for _, v in pts) * 1.05; teal = np.array([0.4, 1.0, 0.85], 'float32')
        X = lambda v: -1.05 + 2.1 * (v - x0) / (x1 - x0); Y = lambda v: -0.6 + 1.2 * v / ymax; m = (n - 3000) // K
        for i, (yr_, v) in enumerate(pts):
            b = slice(m * i, m * (i + 1)); a = float(np.clip(grow - i, 0, 1)); rad = np.sqrt(r[b, 0]) * 0.016; ph = r[b, 1] * 2 * math.pi; P[b, 0] = X(yr_) + rad * np.cos(ph); P[b, 1] = Y(v) + rad * np.sin(ph); col = teal * 1.3 if v <= cut else s.CORAL * 1.8; C[b] = (s.WARM[None, :] * (1 - split) + col[None, :] * split) * a; S[b] = 0.9
        ln = slice(m * K, n); f = r[ln, 0]; half = r[ln, 2] < 0.5; P[ln, 0] = -1.1 + 2.2 * f; P[ln, 1] = np.where(half, Y(cut), Y(0)) + g[ln, 1] * 0.003; C[ln] = np.where(half[:, None], s.WARM[None, :] * split, s.BLUE[None, :] * 0.6) * (np.where(half, np.sin(f * 90) > 0, 1.0))[:, None]; S[ln] = 0.85
        s.lab += [(-1.05, -0.72, 0.0, str(int(x0)), s.BLUE * 1.4, 1.0), (1.05, -0.72, 0.0, str(int(x1)), s.BLUE * 1.4, 1.0), (-0.45, 0.76, 0.0, cfg.get('head', ''), s.WARM, 1.0), (0.0, -0.74, 0.0, cfg.get('near', ''), teal * 1.1, split), (0.55, 0.6, 0.0, cfg.get('far', ''), s.CORAL, split)]
        return P, C, S, 0.0, 0.0
    def k_eras(s, cfg, u, tau, t):
        """Blocks on a time line, one for each of 'eras' (start year, end year, value, name, 1 if coral): as wide as the era and as tall as its value, rising one after another ('grow')."""
        n, r, g, P, C, S = s.base(); eras = cfg['eras']; K = len(eras); grow = s.kv(cfg, 'grow', u, [0, K], [0.1, 0.8]); x0, x1 = eras[0][0], eras[-1][1]; top = max(e[2] for e in eras) * 1.05; teal = np.array([0.4, 1.0, 0.85], 'float32'); X = lambda v: -1.05 + 2.1 * (v - x0) / (x1 - x0); m = (n - 2500) // K
        for i, (a0, a1, val, name, warm) in enumerate(eras):
            b = slice(m * i, m * (i + 1)); a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; hh = 1.15 * val / top * a; P[b, 0] = X(a0) + 0.02 + (X(a1) - X(a0) - 0.04) * r[b, 0]; P[b, 1] = -0.55 + r[b, 1] * hh; C[b] = (s.CORAL * 1.7 if warm else teal * 1.15)[None, :] * (0.35 + 0.65 * r[b, 1])[:, None] * min(1.0, a * 4); S[b] = 0.9
            xm = (X(a0) + X(a1)) / 2; s.lab += [(xm, -0.55 + hh + 0.09, 0.0, '%.2f' % val, s.CORAL if warm else teal * 1.1, a), (xm, -0.66, 0.0, name, s.WARM, 1.0), (xm, -0.76, 0.0, cfg.get('subs', [''] * K)[i], s.BLUE * 1.4, 1.0)]
        ln = slice(m * K, n); P[ln, 0] = -1.1 + 2.2 * r[ln, 0]; P[ln, 1] = -0.55 + g[ln, 1] * 0.003; C[ln] = s.BLUE * 0.6; S[ln] = 0.85; s.lab.append((-0.55, 0.74, 0.0, cfg.get('head', ''), s.WARM, 1.0))
        return P, C, S, 0.0, 0.0
    def k_forest(s, cfg, u, tau, t):
        """Every way of counting as a row ('rows': name, low, high, middle, 1 if coral): a range and its middle on a scale that starts at 1, where the two would agree. Rows arrive one after another ('grow')."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.05, 0.8]); hi = cfg.get('max', 8.0); teal = np.array([0.4, 1.0, 0.85], 'float32'); X = lambda v: -0.05 + 1.1 * (v - 1.0) / (hi - 1.0); m = (n - 3000) // K
        z = slice(0, 3000); P[z, 0] = X(1.0) + g[z, 0] * 0.003; P[z, 1] = -0.7 + 1.35 * r[z, 1]; C[z] = s.WARM[None, :] * (1.0 * (np.sin(r[z, 1] * 60) > 0))[:, None]; S[z] = 0.85
        for i, (name, lo, hi_, mid, warm) in enumerate(rows):
            a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; y = 0.5 - i * (1.1 / max(1, K - 1)); col = s.CORAL * 1.8 if warm else teal * 1.2; b = slice(3000 + m * i, 3000 + m * (i + 1)); q = int(m * 0.7); bar = slice(b.start, b.start + q); dot = slice(b.start + q, b.stop)
            xl = X(mid) + (X(lo) - X(mid)) * a; xh = X(mid) + (X(min(hi_, hi)) - X(mid)) * a; P[bar, 0] = xl + (xh - xl) * r[bar, 0]; P[bar, 1] = y + (r[bar, 1] - 0.5) * 0.035; C[bar] = col[None, :] * (0.4 + 0.4 * r[bar, 2])[:, None] * min(1.0, a * 4); S[bar] = 0.9
            rad = np.sqrt(r[dot, 0]) * 0.04; ph = r[dot, 1] * 2 * math.pi; P[dot, 0] = X(mid) + rad * np.cos(ph); P[dot, 1] = y + rad * np.sin(ph); C[dot] = s.WARM * (1.5 * min(1.0, a * 4)); S[dot] = 0.9
            s.lab += [(-0.62, y - 0.02, 0.0, name, s.CORAL if warm else s.WARM, min(1.0, a * 4)), (X(min(hi_, hi)) + 0.13, y - 0.02, 0.0, '%.1f' % mid, s.CORAL if warm else teal * 1.1, a)]
        s.lab += [(X(1.0), 0.72, 0.0, cfg.get('one', 'LEDGER = YARDSTICK'), s.WARM, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_ranges2(s, cfg, u, tau, t):
        """Ranges on a scale that starts at zero ('rows': name, low, high): how far a reported score ran above the true one. The ranges open one after another ('grow')."""
        n, r, g, P, C, S = s.base(); rows = cfg['rows']; K = len(rows); grow = s.kv(cfg, 'grow', u, [0, K], [0.1, 0.7]); top = cfg.get('max', 22.0); teal = np.array([0.4, 1.0, 0.85], 'float32'); X = lambda v: -0.75 + 1.6 * v / top; m = (n - 3000) // K
        z = slice(0, 1500); P[z, 0] = X(0) + g[z, 0] * 0.003; P[z, 1] = -0.55 + 1.1 * r[z, 1]; C[z] = teal[None, :] * (1.0 * (np.sin(r[z, 1] * 60) > 0))[:, None]; S[z] = 0.85
        cu = s.kv(cfg, 'cshow', u, [0, 0], [0.5, 0.6]); d = slice(1500, 3000); rad = np.sqrt(r[d, 0]) * 0.06; ph = r[d, 1] * 2 * math.pi; P[d, 0] = X(0) + (1 - cu) * 0.9 + rad * np.cos(ph); P[d, 1] = -0.62 + rad * np.sin(ph); C[d] = teal[None, :] * (1.5 * cu); S[d] = 0.9; s.lab.append((X(0) + 0.66, -0.64, 0.0, cfg.get('cure', ''), teal * 1.1, cu))
        for i, (name, lo, hi) in enumerate(rows):
            a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; y = 0.25 - i * 0.5; b = slice(3000 + m * i, 3000 + m * (i + 1)); mid = (lo + hi) / 2.0; xl = X(mid) + (X(lo) - X(mid)) * a; xh = X(mid) + (X(hi) - X(mid)) * a
            P[b, 0] = xl + (xh - xl) * r[b, 0]; P[b, 1] = y + (r[b, 1] - 0.5) * 0.12; C[b] = s.CORAL[None, :] * (1.6 * (0.4 + 0.6 * r[b, 2]))[:, None] * min(1.0, a * 4); S[b] = 0.9
            s.lab += [(X(mid), y + 0.16, 0.0, name, s.WARM, min(1.0, a * 4)), (X(mid), y - 0.15, 0.0, '+%d TO +%d POINTS' % (lo, hi), s.CORAL, a)]
        s.lab += [(X(0), 0.66, 0.0, cfg.get('zero', 'THE TRUE SCORE'), teal * 1.1, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_nightlog(s, cfg, u, tau, t):
        """A patch of night sky with a counting triangle: the stars inside light up and are counted ('count'), the faintest one is written down ('note'), and a strip of such notes fills from 1984 to 2011 ('log')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); K = 150; m = 60; rs = np.random.RandomState(52)
        sx = rs.uniform(-1.0, 1.0, K); sy = rs.uniform(-0.25, 0.74, K); mag = np.clip(6.8 + np.log10(rs.uniform(0.004, 1, K)) / 0.5, 2.0, 6.8)
        tri = np.array([[-0.5, -0.05], [0.42, 0.1], [-0.05, 0.66]]); show = s.kv(cfg, 'tri', u, [0, 1], [0.22, 0.3]); count = s.kv(cfg, 'count', u, [0, 1], [0.3, 0.5]); note = s.kv(cfg, 'note', u, [0, 1], [0.5, 0.56]); log = s.kv(cfg, 'log', u, [0, 1], [0.6, 0.95]); eff = s.kv(cfg, 'glow', u, [0, 0], [0.1, 0.3]) * (1 - s.kv(cfg, 'unglow', u, [0, 1], [0.4, 0.45]))
        d = lambda a, b: (sx - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (sy - b[1]); d1, d2, d3 = d(tri[0], tri[1]), d(tri[1], tri[2]), d(tri[2], tri[0])
        ins = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0))); order = np.argsort(np.where(ins, sx, 99)); rank = np.empty(K, int); rank[order] = np.arange(K); got = ins & (rank < count * ins.sum())
        for i in range(K):
            b = slice(m * i, m * (i + 1)); q = (6.9 - mag[i]) / 4.9; rad = np.sqrt(r[b, 0]) * (0.008 + 0.016 * q); ph = r[b, 1] * 2 * math.pi; P[b, 0] = sx[i] + rad * np.cos(ph); P[b, 1] = sy[i] + rad * np.sin(ph)
            C[b] = (s.CORAL * 2.2 if got[i] else s.WARM * (0.35 + 1.3 * q * q)) * (0.85 + 0.15 * math.sin(1.7 * t + i)) * float(np.clip((6.9 - 2.0 * eff - mag[i]) / 0.15, 0, 1)); S[b] = 0.9
        e = slice(m * K, m * K + 3000); k3 = (r[e, 0] * 3).astype(int) % 3; f = r[e, 1]; A = tri[k3]; B = tri[(k3 + 1) % 3]; P[e, 0] = A[:, 0] + (B[:, 0] - A[:, 0]) * f; P[e, 1] = A[:, 1] + (B[:, 1] - A[:, 1]) * f; C[e] = teal[None, :] * (0.9 * show * (np.sin(f * 70) > 0))[:, None]; S[e] = 0.85
        T = 27; q0 = m * K + 3000; mm = (n - q0) // T
        for j in range(T):
            b = slice(q0 + mm * j, q0 + mm * (j + 1)); a = float(np.clip(log * T - j, 0, 1)); x = -1.0 + 2.0 * (j + 0.5) / T; hgt = 0.05 + 0.12 * (0.5 + 0.5 * math.sin(j * 1.9 + 1.0)); P[b, 0] = x + (r[b, 0] - 0.5) * 0.05; P[b, 1] = -0.62 + r[b, 1] * hgt * a; C[b] = teal[None, :] * (0.9 * a * (0.4 + 0.6 * r[b, 2]))[:, None]; S[b] = 0.85
        if eff > 0: hz = slice(q0, n); P[hz, 0] = -1.05 + 2.1 * r[hz, 0]; P[hz, 1] = -0.3 - np.log(np.maximum(r[hz, 1], 1e-4)) * 0.3 * eff; C[hz] = s.CORAL[None, :] * (0.42 * eff * np.sin(math.pi * r[hz, 0]) ** 0.6)[:, None]; S[hz] = 0.85; s.lab.append((0.0, -0.45, 0.0, cfg.get('glow_text', 'NEARLY 10% BRIGHTER A YEAR, BY ONE 2023 STUDY'), s.CORAL, eff))
        s.lab += [(0.0, 0.92, 0.0, 'STARS IN THE TRIANGLE: %d' % int(got.sum()), s.CORAL, show), (0.0, 0.82, 0.0, 'FAINTEST STAR SEEN: %.1f' % cfg.get('faint', 6.2), s.WARM, note), (-1.0, -0.72, 0.0, '1984', s.BLUE * 1.4, min(1.0, log * 20)), (1.0, -0.72, 0.0, '2011', s.BLUE * 1.4, float(np.clip(log * 20 - 19, 0, 1))), (0.0, -0.72, 0.0, cfg.get('foot', '184,580 NOTES'), teal * 1.1, min(1.0, log * 4))]
        return P, C, S, 0.0, 0.0
    def k_eyes(s, cfg, u, tau, t):
        """The same column of stars, brightest at the top, seen by three watchers: each one's line falls ('cut') to the faintest star that watcher reports, and the stars under it go dark for them."""
        n, r, g, P, C, S = s.base(); who = cfg.get('who', [['WATCHER A', 6.5], ['WATCHER B', 6.1], ['WATCHER C', 5.7]]); cut = s.kv(cfg, 'cut', u, [0, 1], [0.2, 0.6]); K = 16; m = 90; Y = lambda mg: 0.6 - (mg - 3.0) / 4.0 * 1.15
        for w, (name, lim) in enumerate(who):
            x0 = -0.82 + 0.82 * w; a = float(np.clip(cut * 3 - w, 0, 1)); a = 1 - (1 - a) ** 3; line = 3.0 + (lim - 3.0) * a
            for i in range(K):
                mg = 3.0 + 4.0 * (i + 0.5) / K; b = slice((w * K + i) * m, (w * K + i + 1) * m); q = (7.2 - mg) / 4.2; rad = np.sqrt(r[b, 0]) * (0.008 + 0.02 * q); ph = r[b, 1] * 2 * math.pi
                P[b, 0] = x0 + 0.16 * math.sin(i * 2.4) + rad * np.cos(ph); P[b, 1] = Y(mg) + rad * np.sin(ph); C[b] = s.WARM * ((0.45 + 1.4 * q * q) * (1.0 if mg <= lim else 1.0 - 0.93 * a)); S[b] = 0.9
            e = slice(3 * K * m + 2500 * w, 3 * K * m + 2500 * (w + 1)); P[e, 0] = x0 + (r[e, 0] - 0.5) * 0.6; P[e, 1] = Y(line) - 0.036 + g[e, 1] * 0.003; C[e] = s.CORAL * (1.6 * min(1.0, a * 5)); S[e] = 0.85
            s.lab += [(x0, 0.74, 0.0, name, s.WARM, 1.0), (x0, Y(line) - 0.11, 0.0, 'FAINTEST: %.1f' % line, s.CORAL, min(1.0, a * 5))]
        s.lab.append((0.0, -0.74, 0.0, cfg.get('foot', 'THE SAME SKY, THREE PAIRS OF EYES'), s.BLUE * 1.4, 1.0))
        return P, C, S, 0.0, 0.0
    def k_lamp(s, cfg, u, tau, t):
        """An illustration, not data: two patches of sky, a dark site and a bright one, and the Moon rising between them ('moon'). A star stays lit while it is brighter than that site's limit: the dark site loses many, the bright site few ('verdict')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); moon = s.kv(cfg, 'moon', u, [0, 1], [0.3, 0.7]); verdict = s.kv(cfg, 'verdict', u, [0, 1], [0.75, 0.82]); K = 130; m = 55; rs = np.random.RandomState(152)
        lims = [(6.6, 1.15), (5.6, 0.3)]; names = cfg.get('names', ['A DARK SITE', 'A BRIGHT SITE']); words = cfg.get('words', ['LOSES MANY', 'LOSES FEW'])
        for w in range(2):
            xc = -0.64 + 1.28 * w; sx = xc + rs.uniform(-0.4, 0.4, K); sy = rs.uniform(-0.36, 0.44, K); mag = 6.6 + np.log10(rs.uniform(0.002, 1, K)) / 0.5; vis = np.clip((lims[w][0] - lims[w][1] * moon - mag) / 0.08, 0, 1)
            for i in range(K):
                b = slice((w * K + i) * m, (w * K + i + 1) * m); q = float(np.clip((6.9 - mag[i]) / 4.5, 0, 1)); rad = np.sqrt(r[b, 0]) * (0.007 + 0.016 * q); ph = r[b, 1] * 2 * math.pi; P[b, 0] = sx[i] + rad * np.cos(ph); P[b, 1] = sy[i] + rad * np.sin(ph); C[b] = s.WARM * ((0.4 + 1.3 * q * q) * vis[i] * (0.85 + 0.15 * math.sin(1.9 * t + i))); S[b] = 0.9
            hz = slice(2 * K * m + 3000 * w, 2 * K * m + 3000 * (w + 1)); half = r[hz, 2] < 0.4; P[hz, 0] = xc + (r[hz, 0] - 0.5) * 0.9; P[hz, 1] = -0.44 + np.where(half, g[hz, 1] * 0.003, -np.log(np.maximum(r[hz, 1], 1e-4)) * 0.07 * w); C[hz] = np.where(half[:, None], s.BLUE[None, :] * 0.7, s.CORAL[None, :] * 0.4 * w); S[hz] = 0.85
            s.lab += [(xc, 0.58, 0.0, names[w], s.WARM, 1.0), (xc, -0.55, 0.0, 'STARS IN VIEW: %d' % int((vis > 0.5).sum()), teal * 1.1, 1.0), (xc, -0.66, 0.0, words[w], s.CORAL, verdict)]
        q0 = 2 * K * m + 6000; peek = s.kv(cfg, 'peek', u, [0, 1], [0.1, 0.2]); my = -0.6 + 0.16 * peek + 0.94 * moon; d = slice(q0, q0 + 5000); rad = np.sqrt(r[d, 0]) * 0.13; ph = r[d, 1] * 2 * math.pi; P[d, 0] = rad * np.cos(ph); P[d, 1] = my + rad * np.sin(ph); C[d] = s.WARM[None, :] * (2.0 * (0.6 + 0.4 * r[d, 2]) * min(1.0, peek * 3 + moon * 10))[:, None]; S[d] = 0.95
        h = slice(q0 + 5000, n); P[h, 0] = g[h, 0] * 0.42; P[h, 1] = my + g[h, 1] * 0.3; C[h] = s.BLUE * (0.22 * max(moon, 0.4 * peek)); S[h] = 0.85
        s.lab.append((0.0, -0.77, 0.0, cfg.get('foot', 'AN ILLUSTRATION OF THE IDEA, NOT DATA'), s.BLUE * 1.4, 1.0))
        return P, C, S, 0.0, 0.0
    def k_steps(s, cfg, u, tau, t):
        """Four Moons from a crescent to nearly full, and under each the magnitudes watchers lost ('vals'), hanging from the Moon-down line and growing one after another ('grow')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); vals = cfg.get('vals', [0.14, 0.29, 0.49, 0.78]); lit = cfg.get('lit', [0.125, 0.375, 0.625, 0.875]); names = cfg.get('names', ['0-25% LIT', '25-50%', '50-75%', '75-100%']); K = 4; grow = s.kv(cfg, 'grow', u, [0, K], [0.15, 0.7]); m = 4500; y0 = 0.24
        for i in range(K):
            x = -0.78 + 0.52 * i; a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; d = slice(m * i, m * i + 2600); rad = np.sqrt(r[d, 0]) * 0.12; ph = r[d, 1] * 2 * math.pi; lx = rad * np.cos(ph); ly = rad * np.sin(ph)
            on = lx > (1 - 2 * lit[i]) * np.sqrt(np.maximum(0.12 ** 2 - ly ** 2, 0)); P[d, 0] = x + lx; P[d, 1] = 0.53 + ly; C[d] = np.where(on[:, None], s.WARM[None, :] * 1.7, s.BLUE[None, :] * 0.25) * (0.7 + 0.3 * r[d, 2])[:, None]; S[d] = 0.9
            b = slice(m * i + 2600, m * (i + 1)); L = 0.95 * vals[i] * a; P[b, 0] = x + (r[b, 0] - 0.5) * 0.16; P[b, 1] = y0 - r[b, 1] * L; C[b] = s.CORAL[None, :] * (1.6 * (0.4 + 0.6 * r[b, 2]) * min(1.0, a * 4))[:, None]; S[b] = 0.9
            s.lab += [(x, y0 - L - 0.08, 0.0, '-%.2f' % (vals[i] * a), s.CORAL, min(1.0, a * 4)), (x, 0.74, 0.0, names[i], s.WARM, 1.0)]
        ln = slice(m * K, m * K + 3000); P[ln, 0] = -1.08 + 2.16 * r[ln, 0]; P[ln, 1] = y0 + g[ln, 1] * 0.003; C[ln] = teal[None, :] * (0.9 * (np.sin(r[ln, 0] * 90) > 0))[:, None]; S[ln] = 0.85
        s.lab += [(0.0, -0.74, 0.0, cfg.get('foot', 'MAGNITUDES LOST WITH THE MOON UP'), s.BLUE * 1.4, 1.0), (-0.6, -0.42, 0.0, cfg.get('n1', 'DARK SITES: 1.25 DARKER'), teal * 1.1, s.kv(cfg, 'n1', u, [0, 1], [0.7, 0.75])), (-0.6, -0.54, 0.0, cfg.get('n2', '5 GUESSES, 5 HELD'), s.WARM, s.kv(cfg, 'n2', u, [0, 1], [0.85, 0.9]))]
        return P, C, S, 0.0, 0.0
    def k_shuffle(s, cfg, u, tau, t):
        """Moon-down notes in time order: every other one is lifted out to sort the sites ('deal') and then thrown away ('drop'); the rest stay to be measured. Two bars then give the gap between dark and bright sites, before and after ('res')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); K = 30; m = 300; deal = s.kv(cfg, 'deal', u, [0, 1], [0.3, 0.5]); drop = s.kv(cfg, 'drop', u, [0, 1], [0.55, 0.65]); res = s.kv(cfg, 'res', u, [0, 1], [0.75, 0.85]); vals = cfg.get('vals', [1.25, 1.15]); bn = cfg.get('bars', ['SORTED ON THE SAME NOTES', 'SORTED ON HELD-OUT NOTES'])
        for i in range(K):
            b = slice(m * i, m * (i + 1)); x = -1.0 + 2.0 * (i + 0.5) / K; odd = i % 2 == 0; a = float(np.clip(deal * 1.6 - 0.6 * i / K, 0, 1)); a = a * a * (3 - 2 * a); rad = np.sqrt(r[b, 0]) * 0.024; ph = r[b, 1] * 2 * math.pi
            scan = 1 + 1.6 * math.exp(-((x - (-1.2 + (0.9 * tau) % 2.6)) / 0.12) ** 2) * (1 - min(1.0, deal * 4)); P[b, 0] = x + rad * np.cos(ph); P[b, 1] = 0.2 + (0.34 * a + 0.3 * drop if odd else 0.0) + rad * np.sin(ph); C[b] = (((s.WARM * (1 - a) + teal * 1.3 * a) * (1 - drop)) if odd else s.WARM * 1.25) * scan; S[b] = 0.9
        for j in range(2):
            b = slice(m * K + 5000 * j, m * K + 5000 * (j + 1)); a = float(np.clip(res * 2 - j, 0, 1)); L = 0.8 * vals[j] * a; yb = -0.3 - 0.2 * j; P[b, 0] = -0.2 + r[b, 0] * L; P[b, 1] = yb + (r[b, 1] - 0.5) * 0.07; C[b] = (s.WARM * 0.8 if j == 0 else teal * 1.3)[None, :] * ((0.4 + 0.6 * r[b, 2]) * min(1.0, a * 4))[:, None]; S[b] = 0.9
            s.lab += [(-0.62, yb - 0.02, 0.0, bn[j], s.WARM if j == 0 else teal * 1.1, min(1.0, a * 4)), (-0.2 + L + 0.12, yb - 0.02, 0.0, '%.2f' % (vals[j] * a), s.WARM if j == 0 else teal * 1.1, min(1.0, a * 4))]
        s.lab += [(0.0, 0.4, 0.0, cfg.get('start', "A WATCHER'S MOON-DOWN NOTES, IN TIME ORDER"), s.WARM, 1 - min(1.0, deal * 4)), (0.0, 0.7, 0.0, cfg.get('up', 'USED ONLY TO SORT THE SITES, THEN THROWN AWAY'), teal * 1.1, min(1.0, deal * 3) * (1 - 0.6 * drop)), (0.0, 0.06, 0.0, cfg.get('down', 'USED TO MEASURE THE FALL'), s.WARM, min(1.0, deal * 3)), (0.0, -0.72, 0.0, cfg.get('foot', 'HOW MUCH DARKER THE DARK SITES COME OUT'), s.BLUE * 1.4, min(1.0, res * 4))]
        return P, C, S, 0.0, 0.0
    def k_twosites(s, cfg, u, tau, t):
        """Each arc is one watcher who observed from two places: a darker site on the left under many stars, a brighter one on the right under few. The arcs draw in ('link'), a bead rides each one, and the result appears ('res')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); K = 22; m = 450; link = s.kv(cfg, 'link', u, [0, 1], [0.25, 0.6]); res = s.kv(cfg, 'res', u, [0, 1], [0.75, 0.82]); rs = np.random.RandomState(252); q0 = 0
        for w, ns in enumerate((70, 12)):
            xs = (-0.65 if w == 0 else 0.65) + rs.uniform(-0.36, 0.36, ns); ys = rs.uniform(0.3, 0.68, ns); mg = rs.uniform(0, 1, ns)
            for i in range(ns):
                b = slice(q0, q0 + 40); q0 += 40; rad = np.sqrt(r[b, 0]) * (0.008 + 0.014 * mg[i]); ph = r[b, 1] * 2 * math.pi; P[b, 0] = xs[i] + rad * np.cos(ph); P[b, 1] = ys[i] + rad * np.sin(ph); C[b] = s.WARM * ((0.4 + 1.2 * mg[i] ** 2) * (0.85 + 0.15 * math.sin(1.8 * t + i))); S[b] = 0.9
        gl = slice(q0, q0 + 2500); q0 += 2500; P[gl, 0] = 0.65 + (r[gl, 0] - 0.5) * 0.8; P[gl, 1] = -0.42 - np.log(np.maximum(r[gl, 1], 1e-4)) * 0.1; C[gl] = s.CORAL * 0.45; S[gl] = 0.85
        gr = slice(q0, q0 + 3000); q0 += 3000; x = -1.05 + 2.1 * r[gr, 0]; P[gr, 0] = x; P[gr, 1] = -0.42 + 0.1 * np.exp(-((x + 0.65) / 0.25) ** 2) + g[gr, 1] * 0.004; C[gr] = s.BLUE * 0.7; S[gr] = 0.85
        for k in range(K):
            xa = -0.65 + rs.uniform(-0.2, 0.2); xb = 0.65 + rs.uniform(-0.2, 0.2); hgt = 0.12 + 0.5 * (k + 0.5) / K; a = float(np.clip(link * K - k, 0, 1)); b = slice(q0, q0 + m - 70); q0 += m - 70; f = r[b, 0]
            P[b, 0] = xa + (xb - xa) * f; P[b, 1] = -0.34 + hgt * 4 * f * (1 - f); C[b] = s.BLUE[None, :] * (0.75 * (f <= a))[:, None]; S[b] = 0.85
            b = slice(q0, q0 + 70); q0 += 70; f0 = 0.5 + 0.5 * math.sin(0.55 * t + 1.7 * k); rad = np.sqrt(r[b, 0]) * 0.018; ph = r[b, 1] * 2 * math.pi; P[b, 0] = xa + (xb - xa) * f0 + rad * np.cos(ph); P[b, 1] = -0.34 + hgt * 4 * f0 * (1 - f0) + rad * np.sin(ph); C[b] = teal * (1.5 * float(a >= 1.0)); S[b] = 0.9
        s.lab += [(-0.65, 0.77, 0.0, cfg.get('left', 'THEIR DARKER SITE'), s.WARM, 1.0), (0.65, 0.77, 0.0, cfg.get('right', 'THEIR BRIGHTER SITE'), s.WARM, 1.0), (0.0, -0.6, 0.0, cfg.get('foot', '1,358 WATCHERS, EACH AT TWO OR MORE SITES'), s.BLUE * 1.4, min(1.0, link * 4)), (0.0, -0.73, 0.0, cfg.get('res_text', 'SAME EYES: THE DARKER SITE READS 1.05 DARKER'), s.CORAL, res)]
        return P, C, S, 0.0, 0.0
    def k_bend(s, cfg, u, tau, t):
        """The faintest star the eye can see against the brightness of the sky: the straight line the first test borrowed ('line'), the dark skies it was fitted for, and the full curve from the same paper ('curve'), which flattens under moonlit skies."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); line = s.kv(cfg, 'line', u, [0, 1], [0.1, 0.35]); curve = s.kv(cfg, 'curve', u, [0, 1], [0.6, 0.85])
        def m0(mu): B = 10 ** (-0.4 * (mu - 12.58)); return -2.5 * np.log10((6.505e-4 * B ** 0.25 - 8.461e-4 * B ** 0.5) ** 2)
        ref = m0(21.83); cur = lambda mu: 6.2 + m0(mu) - ref; lin = lambda mu: 6.2 + 0.426 * (mu - 21.83); X = lambda mu: -1.0 + 2.0 * (23.0 - mu) / 6.0; Y = lambda mg: -0.6 + 1.25 * (mg - 4.0) / 2.9
        ax = slice(0, 2500); P[ax, 0] = -1.05 + 2.1 * r[ax, 0]; P[ax, 1] = -0.6 + g[ax, 1] * 0.003; C[ax] = s.BLUE * 0.6; S[ax] = 0.85
        bd = slice(2500, 7000); P[bd, 0] = X(23.0) + (X(21.0) - X(23.0)) * r[bd, 0]; P[bd, 1] = -0.58 + 1.25 * r[bd, 1]; C[bd] = teal * 0.3; S[bd] = 0.85
        mz = slice(7000, 11000); P[mz, 0] = X(20.0) + (X(17.0) - X(20.0)) * r[mz, 0]; P[mz, 1] = -0.58 + 1.25 * r[mz, 1]; C[mz] = s.WARM * (0.24 * min(1.0, line * 3)); S[mz] = 0.85
        a = slice(11000, 18000); f = r[a, 0]; mu = 23.0 - 6.0 * f; P[a, 0] = X(mu); P[a, 1] = Y(lin(mu)) + g[a, 1] * 0.005; C[a] = s.CORAL[None, :] * (1.7 * (f <= line))[:, None]; S[a] = 0.9
        b = slice(18000, n); f = r[b, 0]; mu = 23.0 - 6.0 * f; P[b, 0] = X(mu); P[b, 1] = Y(cur(mu)) + g[b, 1] * 0.005; C[b] = teal[None, :] * (1.4 * (f <= curve))[:, None]; S[b] = 0.9
        s.lab += [(X(22.0), 0.74, 0.0, cfg.get('fit', 'DARK SKIES: THE LINE BELONGS HERE'), teal * 1.1, 1.0), (X(18.5), 0.74, 0.0, cfg.get('moonlit', 'MOONLIT SKIES'), s.WARM, min(1.0, line * 3)), (X(19.2), Y(lin(19.2)) - 0.15, 0.0, 'THE STRAIGHT LINE', s.CORAL, float(np.clip(line * 6 - 5, 0, 1))), (0.66, Y(cur(18.0)) + 0.2, 0.0, 'THE CURVE IN THE PAPER', teal * 1.1, float(np.clip(curve * 6 - 5, 0, 1))),
                  (-0.86, -0.72, 0.0, 'DARKER SKY', s.BLUE * 1.4, 1.0), (0.84, -0.72, 0.0, 'BRIGHTER SKY', s.BLUE * 1.4, 1.0), (-0.62, -0.46, 0.0, 'HIGHER: FAINTER STARS IN REACH', s.BLUE * 1.4, 1.0), (0.52, 0.42, 0.0, cfg.get('note', 'THE LINE OVERSTATES THE LOSS'), s.CORAL, s.kv(cfg, 'nshow', u, [0, 1], [0.88, 0.93]))]
        return P, C, S, 0.0, 0.0
    def k_beams(s, cfg, u, tau, t):
        """Two Moons, a dim crescent and a bright one, each pointing a beam at the dark-sky brightness it implies on a scale, with its range. 'law' goes from the straight line (two answers) to the curve (one answer)."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); law = s.kv(cfg, 'law', u, [0, 1], [0.45, 0.6]); A0 = cfg.get('line', [[21.10, 21.00, 21.20], [20.90, 20.80, 21.00]]); A1 = cfg.get('curve', [[21.25, 21.20, 21.35], [21.35, 21.25, 21.48]])
        X = lambda v: -0.9 + 1.8 * (v - 20.6) / 1.0; ys = -0.42; sc = slice(0, 3000); P[sc, 0] = -0.98 + 1.96 * r[sc, 0]; P[sc, 1] = ys + g[sc, 1] * 0.003; C[sc] = s.BLUE * 0.7; S[sc] = 0.85
        for k in range(6): s.lab.append((X(20.6 + 0.2 * k), ys - 0.1, 0.0, '%.1f' % (20.6 + 0.2 * k), s.BLUE * 1.4, 1.0))
        col = s.CORAL * 1.6 * (1 - law) + teal * 1.3 * law; q0 = 3000
        for j in range(2):
            mx = -0.5 + 1.0 * j; v, lo, hi = [A0[j][i] + (A1[j][i] - A0[j][i]) * law for i in range(3)]; d = slice(q0, q0 + 2600); q0 += 2600; rad = np.sqrt(r[d, 0]) * 0.12; ph = r[d, 1] * 2 * math.pi; lx = rad * np.cos(ph); ly = rad * np.sin(ph)
            on = lx > (1 - 2 * (0.18, 0.85)[j]) * np.sqrt(np.maximum(0.12 ** 2 - ly ** 2, 0)); P[d, 0] = mx + lx; P[d, 1] = 0.5 + ly; C[d] = np.where(on[:, None], s.WARM[None, :] * 1.7, s.BLUE[None, :] * 0.25) * (0.7 + 0.3 * r[d, 2])[:, None]; S[d] = 0.9
            b = slice(q0, q0 + 3500); q0 += 3500; f = r[b, 0]; P[b, 0] = mx + (X(v) - mx) * f + g[b, 0] * 0.012 * f; P[b, 1] = 0.36 + (ys + 0.04 - 0.36) * f; C[b] = (s.BLUE * 0.8 if j == 0 else s.WARM * 0.7)[None, :] * ((0.3 + 0.7 * r[b, 2]) * (0.55 + 0.75 * np.sin(9 * f - 2.5 * t) ** 2))[:, None]; S[b] = 0.85
            b = slice(q0, q0 + 2000); q0 += 2000; P[b, 0] = X(lo) + (X(hi) - X(lo)) * r[b, 0]; P[b, 1] = ys + 0.04 + 0.05 * j + (r[b, 1] - 0.5) * 0.03; C[b] = col[None, :] * (0.5 + 0.5 * r[b, 2])[:, None]; S[b] = 0.9
            b = slice(q0, q0 + 700); q0 += 700; rad = np.sqrt(r[b, 0]) * 0.03; ph = r[b, 1] * 2 * math.pi; P[b, 0] = X(v) + rad * np.cos(ph); P[b, 1] = ys + 0.04 + 0.05 * j + rad * np.sin(ph); C[b] = s.WARM * 1.7; S[b] = 0.9
            s.lab += [(X(v) + (-0.08 if j == 0 else 0.08) * law, ys + 0.2, 0.0, '%.2f' % v, col / float(np.max(col)) * 1.1, 1.0), (mx + (-0.36 if j == 0 else 0.36), 0.5, 0.0, cfg.get('names', ['A DIM MOON', 'A BRIGHT MOON'])[j], s.WARM, 1.0)]
        s.lab += [(0.0, 0.76, 0.0, cfg.get('t0', 'STRAIGHT LINE: TWO ANSWERS, 0.20 APART'), s.CORAL, 1 - law), (0.0, 0.76, 0.0, cfg.get('t1', 'CURVE: ONE ANSWER, WITHIN 0.10'), teal * 1.1, law), (0.0, -0.66, 0.0, cfg.get('foot', 'HOW DARK THE SAME SKY COMES OUT (A BIGGER NUMBER IS DARKER)'), s.BLUE * 1.4, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_ladder(s, cfg, u, tau, t):
        """Five groups of sites from the darkest to the brightest on a satellite-based map (ticks) and the Moon method's reading for each (dots); the coral bars are the gaps. 'law' moves the dots from the straight-line readings to the curve's. Three suspects are then named ('s1', 's2', 's3')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); atlas = cfg.get('atlas', [21.89, 21.60, 21.25, 20.58, 19.44]); a0 = cfg.get('line', [21.00, 21.30, 21.30, 20.75, 20.45]); a1 = cfg.get('curve', [21.45, 21.70, 21.65, 21.15, 20.95])
        show = s.kv(cfg, 'show', u, [0, 1], [0.02, 0.12]); law = s.kv(cfg, 'law', u, [0, 1], [0.2, 0.35]); move = s.kv(cfg, 'move', u, [0, 0], [0.8, 0.9]); atlas = list(atlas); atlas[4] = atlas[4] + (cfg.get('moved', 20.68) - atlas[4]) * move; Y = lambda v: -0.6 + 1.25 * (v - 19.2) / 2.9; m = 4200
        for i in range(5):
            x = -0.8 + 0.4 * i; v = a0[i] + (a1[i] - a0[i]) * law; a = float(np.clip(show * 5 - i * 0.8, 0, 1)); tk = slice(m * i, m * i + 1300); P[tk, 0] = x + (r[tk, 0] - 0.5) * 0.26; P[tk, 1] = Y(atlas[i]) + g[tk, 1] * 0.004; C[tk] = s.BLUE * (1.6 * a); S[tk] = 0.9
            d = slice(m * i + 1300, m * i + 2300); rad = np.sqrt(r[d, 0]) * 0.036; ph = r[d, 1] * 2 * math.pi; P[d, 0] = x + rad * np.cos(ph); P[d, 1] = Y(v) + rad * np.sin(ph); C[d] = teal * (1.5 * a); S[d] = 0.9
            b = slice(m * i + 2300, m * (i + 1)); P[b, 0] = x + (r[b, 0] - 0.5) * 0.028; P[b, 1] = Y(atlas[i]) + (Y(v) - Y(atlas[i])) * r[b, 1]; C[b] = s.CORAL[None, :] * (1.2 * a * (0.4 + 0.6 * r[b, 2]) * (1 + (1.6 * s.kv(cfg, 'hl', u, [0, 0], [0.2, 0.3]) * (0.5 + 0.5 * math.sin(6 * tau)) if i == 4 else 0.0)))[:, None]; S[b] = 0.85
            if i in (0, 4): s.lab.append((x + (-0.29 if i == 0 else 0.3), (Y(v) + Y(atlas[i])) / 2, 0.0, '%.1f APART' % abs(v - atlas[i]), s.CORAL, a * (1 - move if i == 4 else 1.0)))
        s.lab += [(-0.8, 0.77, 0.0, 'DARKEST SITES', s.WARM, 1.0), (0.8, 0.77, 0.0, 'BRIGHTEST SITES', s.WARM, 1.0), (0.0, 0.77, 0.0, 'HIGHER IS A DARKER SKY', s.BLUE * 1.4, 1.0), (0.55, -0.62, 0.0, cfg.get('moved_text', 'DARKEST SPOT WITHIN 17 KM: 0.3 APART'), teal * 1.1, float(np.clip(move * 4 - 3, 0, 1))), (-0.5, -0.74, 0.0, 'TICKS: THE SATELLITE MAP', s.BLUE * 1.5, 1.0), (0.45, -0.74, 0.0, 'DOTS: THE MOON METHOD', teal * 1.1, 1.0)]
        for k, key in enumerate(('s1', 's2', 's3')): s.lab.append((-0.38, -0.22 - 0.12 * k, 0.0, cfg.get('suspects', ['HAZE?  NO', 'YEARS GONE BY?  NO', 'STOOD SOMEWHERE DARKER?  HOW FAR?'])[k], s.CORAL if k < 2 else s.WARM, s.kv(cfg, key, u, [0, 1], [0.6 + 0.1 * k, 0.65 + 0.1 * k])))
        return P, C, S, 0.0, 0.0
    def k_meter(s, cfg, u, tau, t):
        """What would settle it: a watcher's eye and a sky meter side by side under the same stars, each looking up ('show')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); show = s.kv(cfg, 'show', u, [0, 1], [0.35, 0.5]); rs = np.random.RandomState(352); ns = 90; q0 = 0; xs = rs.uniform(-1.0, 1.0, ns); ys = rs.uniform(0.25, 0.75, ns); mg = rs.uniform(0, 1, ns)
        for i in range(ns):
            b = slice(q0, q0 + 45); q0 += 45; rad = np.sqrt(r[b, 0]) * (0.008 + 0.014 * mg[i]); ph = r[b, 1] * 2 * math.pi; P[b, 0] = xs[i] + rad * np.cos(ph); P[b, 1] = ys[i] + rad * np.sin(ph); C[b] = s.WARM * ((0.4 + 1.2 * mg[i] ** 2) * (0.85 + 0.15 * math.sin(1.8 * t + i))); S[b] = 0.9
        e = slice(q0, q0 + 3000); q0 += 3000; th = (r[e, 0] - 0.5) * 2; up = r[e, 2] < 0.5; P[e, 0] = -0.4 + 0.2 * th; P[e, 1] = -0.3 + np.where(up, 1, -1) * 0.09 * (1 - th ** 2) + g[e, 1] * 0.004; C[e] = s.WARM * 1.3; S[e] = 0.9
        p = slice(q0, q0 + 1500); q0 += 1500; rad = np.sqrt(r[p, 0]) * 0.055; ph = r[p, 1] * 2 * math.pi; gaze = math.sin(0.55 * t); P[p, 0] = -0.4 + 0.045 * gaze + rad * np.cos(ph); P[p, 1] = -0.3 + rad * np.sin(ph); C[p] = teal * 1.4; S[p] = 0.9
        bx = slice(q0, q0 + 4000); q0 += 4000; side = (r[bx, 0] * 4).astype(int) % 4; f = r[bx, 1]; w, hh = 0.17, 0.11; P[bx, 0] = 0.4 + np.where(side == 0, -w, np.where(side == 1, w, -w + 2 * w * f)); P[bx, 1] = -0.3 + np.where(side == 2, -hh, np.where(side == 3, hh, -hh + 2 * hh * f)); C[bx] = teal * (1.3 * show); S[bx] = 0.9
        ln = slice(q0, q0 + 1200); q0 += 1200; ph = r[ln, 1] * 2 * math.pi; P[ln, 0] = 0.4 + 0.05 * np.cos(ph); P[ln, 1] = -0.16 + 0.03 * np.sin(ph); C[ln] = s.WARM * (1.5 * show); S[ln] = 0.9
        for j, x0 in enumerate((-0.4, 0.4)):
            c = slice(q0, q0 + 3500); q0 += 3500; f = r[c, 0]; P[c, 0] = x0 + (r[c, 1] - 0.5) * 0.7 * f + (0.3 * gaze * f if j == 0 else 0.0); P[c, 1] = -0.16 + 0.85 * f; C[c] = (s.WARM if j == 0 else teal)[None, :] * (0.16 * (1 - f) * (1.0 if j == 0 else show))[:, None]; S[c] = 0.85
        s.lab += [(-0.4, -0.52, 0.0, 'A WATCHER', s.WARM, 1.0), (0.4, -0.52, 0.0, 'A SKY METER', teal * 1.1, show), (0.4, -0.32, 0.0, cfg.get('read', '21.4'), teal * 1.1, show), (0.0, -0.72, 0.0, cfg.get('foot', 'THE SAME SKY, THE SAME NIGHT'), s.BLUE * 1.4, show)]
        return P, C, S, 0.0, 0.0
    def k_reach(s, cfg, u, tau, t):
        """How far from the spot on record a watcher would have had to stand: the gap between the map and the Moon method ('pts': km, gap) against distance, drawn as a watcher's dot walks away from a town's glow ('walk', then 'walk2'). Where the line meets zero the two agree. Two struck suspects are named first ('s1', 's2')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); pts = cfg.get('pts', [[0, 1.51], [6, 0.97], [17, 0.27], [33, -0.37]]); kmax = 36.0; w = s.kv(cfg, 'walk', u, [0, 0.65], [0.4, 0.7]) + 0.35 * s.kv(cfg, 'walk2', u, [0, 1], [0.8, 0.95]); far = w * 34.0
        X = lambda km: -0.95 + 1.9 * km / kmax; Y = lambda gp: -0.2 + 0.46 * gp; ks = np.array([q[0] for q in pts], float); gs = np.array([q[1] for q in pts], float)
        gd = slice(0, 2500); P[gd, 0] = -1.05 + 2.1 * r[gd, 0]; P[gd, 1] = -0.6 + g[gd, 1] * 0.003; C[gd] = s.BLUE * 0.7; S[gd] = 0.85
        gl = slice(2500, 8500); P[gl, 0] = X(0) - 0.1 + -np.log(np.maximum(r[gl, 0], 1e-4)) * 0.3; P[gl, 1] = -0.6 - np.log(np.maximum(r[gl, 1], 1e-4)) * 0.11; C[gl] = s.CORAL[None, :] * (0.5 * (P[gl, 0] < 1.0))[:, None]; S[gl] = 0.85
        z = slice(8500, 11000); P[z, 0] = -1.0 + 2.0 * r[z, 0]; P[z, 1] = Y(0) + g[z, 1] * 0.003; C[z] = teal[None, :] * (0.9 * (np.sin(r[z, 0] * 80) > 0))[:, None]; S[z] = 0.85
        c = slice(11000, 19000); km = r[c, 0] * 34.0; P[c, 0] = X(km); P[c, 1] = Y(np.interp(km, ks, gs)) + g[c, 1] * 0.006; C[c] = s.CORAL[None, :] * (1.7 * (km <= far))[:, None]; S[c] = 0.9
        d = slice(19000, 20200); rad = np.sqrt(r[d, 0]) * 0.035; ph = r[d, 1] * 2 * math.pi; P[d, 0] = X(far) + rad * np.cos(ph); P[d, 1] = -0.56 + rad * np.sin(ph) + 0.01 * math.sin(7 * tau); C[d] = teal * 1.6; S[d] = 0.9
        m = slice(20200, 21400); rad = np.sqrt(r[m, 0]) * 0.03; ph = r[m, 1] * 2 * math.pi; P[m, 0] = X(far) + rad * np.cos(ph); P[m, 1] = Y(float(np.interp(far, ks, gs))) + rad * np.sin(ph); C[m] = s.WARM * 1.8; S[m] = 0.9
        st = slice(21400, n); k0 = (r[st, 0] * 70).astype(int); xs = -0.95 + 1.9 * ((k0 * 0.6180339) % 1.0); ys = 0.58 + 0.12 * ((k0 * 0.7548) % 1.0); rad = np.sqrt(r[st, 1]) * 0.012; ph = r[st, 2] * 2 * math.pi
        P[st, 0] = xs + rad * np.cos(ph); P[st, 1] = ys + rad * np.sin(ph); C[st] = s.WARM[None, :] * (1.0 * np.clip((xs - X(0)) / 1.9 * 1.6 - 0.1 + 0.25 * ((k0 * 0.137) % 1.0), 0, 1))[:, None]; S[st] = 0.9
        for i, (kq, gq) in enumerate(pts):
            a = float(np.clip((far - kq) / 1.5 + 1, 0, 1)) if kq > 0 else 1.0; txt = ('%.1f APART' % gq) if gq > 0 else ('%.1f PAST IT' % -gq); s.lab += [(X(kq) + 0.19, Y(gq) + 0.08, 0.0, txt, s.CORAL if gq > 0.6 else (teal * 1.1 if gq > 0 else s.WARM), a), (X(kq), -0.68, 0.0, ('0' if kq == 0 else '%d KM' % kq), s.BLUE * 1.4, a)]
        s.lab += [(0.0, -0.78, 0.0, cfg.get('axis', 'KILOMETRES FROM THE SPOT ON RECORD'), s.BLUE * 1.4, 1.0), (0.6, Y(0) + 0.13, 0.0, cfg.get('zero', 'HERE THE MAP AND THE MOON AGREE'), teal * 1.1, 1.0), (0.5, 0.5, 0.0, 'HAZE?  NO', s.CORAL, s.kv(cfg, 's1', u, [0, 1], [0.05, 0.1])), (0.5, 0.38, 0.0, 'YEARS GONE BY?  NO', s.CORAL, s.kv(cfg, 's2', u, [0, 1], [0.15, 0.2])), (0.5, 0.26, 0.0, 'STOOD SOMEWHERE DARKER?', s.WARM, float(np.clip(w * 20, 0, 1)))]
        return P, C, S, 0.0, 0.0
    def _met(s, P, C, S, r, t, q0, K, thr, seed, m=300, box=(-1.0, 1.0, -0.2, 0.75)):
        """K meteors streaking across a patch of sky, each on its own clock; a meteor of brightness class under 'thr' is not seen. Returns the next free grain and how many classes are in view."""
        rs = np.random.RandomState(seed); x0 = rs.uniform(box[0], box[1] - 0.3, K); y0 = rs.uniform(box[2] + 0.25, box[3], K); ang = rs.uniform(-0.9, -0.3, K); ln = rs.uniform(0.28, 0.5, K); ph = rs.uniform(0, 1, K); cls = (np.arange(K) + 0.5) / K; sp = rs.uniform(0.28, 0.42, K)
        for k in range(K):
            b = slice(q0, q0 + m); q0 += m; q = (t * sp[k] + ph[k]) % 1.0; act = q < 0.3; f = q / 0.3; back = r[b, 0] ** 2 * 0.22; d = np.clip(f * ln[k] - back, 0, None)
            P[b, 0] = x0[k] + math.cos(ang[k]) * d + r[b, 1] * 0.004; P[b, 1] = y0[k] + math.sin(ang[k]) * d + r[b, 2] * 0.004; seen = float(cls[k] >= thr) * float(act) * math.sin(math.pi * min(1.0, f)) ** 0.5
            C[b] = s.WARM[None, :] * (seen * (0.6 + 1.6 * cls[k]) * (1 - r[b, 0] ** 2) ** 2)[:, None]; S[b] = 0.9
        return q0, int((cls >= thr).sum())
    def _sky(s, P, C, S, r, t, q0, ns, limit, seed, box=(-1.0, 1.0, -0.2, 0.75), m=36):
        rs = np.random.RandomState(seed); xs = rs.uniform(box[0], box[1], ns); ys = rs.uniform(box[2], box[3], ns); mag = 6.8 + np.log10(rs.uniform(0.004, 1, ns)) / 0.5
        for i in range(ns):
            b = slice(q0, q0 + m); q0 += m; q = float(np.clip((6.9 - mag[i]) / 4.9, 0, 1)); rad = np.sqrt(r[b, 0]) * (0.006 + 0.013 * q); ph = r[b, 1] * 2 * math.pi; P[b, 0] = xs[i] + rad * np.cos(ph); P[b, 1] = ys[i] + rad * np.sin(ph)
            C[b] = s.WARM * ((0.3 + 1.1 * q * q) * float(np.clip((limit - mag[i]) / 0.15, 0, 1)) * (0.85 + 0.15 * math.sin(1.7 * t + i))); S[b] = 0.9
        return q0
    def k_shower(s, cfg, u, tau, t):
        """Meteors over a star field with a count; the sky loses a magnitude ('veil') and the faint ones go; the count is then scaled up by the usual factor ('fix'), and against the measured one ('fix2')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); veil = s.kv(cfg, 'veil', u, [0, 0], [0.3, 0.5]); fix = s.kv(cfg, 'fix', u, [0, 0], [0.6, 0.7]); fix2 = s.kv(cfg, 'fix2', u, [0, 0], [0.8, 0.9])
        q0 = s._sky(P, C, S, r, t, 0, 120, 6.8 - 1.0 * veil, 82); q0, _ = s._met(P, C, S, r, t, q0, 14, 0.575 * veil, 182)
        hz = slice(q0, n); P[hz, 0] = -1.05 + 2.1 * r[hz, 0]; P[hz, 1] = -0.25 - np.log(np.maximum(r[hz, 1], 1e-4)) * 0.3; C[hz] = s.BLUE[None, :] * (0.28 * veil * (P[hz, 1] < 0.8) * np.sin(math.pi * r[hz, 0]) ** 0.5)[:, None]; S[hz] = 0.85
        seen = int(round(12 / 2.35 ** veil))
        s.lab += [(-0.55, -0.42, 0.0, 'COUNTED THIS HOUR: %d' % seen, s.WARM, 1.0), (0.5, -0.42, 0.0, cfg.get('veil_text', 'ONE MAGNITUDE OF SKY LOST'), s.BLUE * 1.5, veil), (0.0, -0.56, 0.0, cfg.get('fix_text', 'SCALED UP BY THE USUAL FACTOR: 5 x 3 = 15'), teal * 1.1, fix), (0.0, -0.7, 0.0, cfg.get('fix2_text', 'UNDER A DARK SKY THE SAME WATCHER COUNTED 12'), s.CORAL, fix2)]
        return P, C, S, 0.0, 0.0
    def k_moonslide(s, cfg, u, tau, t):
        """The Moon as a dimmer: it slides up a dashed arc ('rise'), the stars thin, a gauge beside it reads the magnitudes of limit taken, and the question about the count appears ('ask')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); rise = s.kv(cfg, 'rise', u, [0, 1], [0.3, 0.7]); ask = s.kv(cfg, 'ask', u, [0, 1], [0.75, 0.82]); loss = 1.2 * rise
        q0 = s._sky(P, C, S, r, t, 0, 130, 6.8 - loss, 282, box=(-1.0, 0.55, -0.3, 0.75)); q0, _ = s._met(P, C, S, r, t, q0, 10, 0.6 * rise, 382, box=(-1.0, 0.5, -0.3, 0.75))
        a = slice(q0, q0 + 2500); q0 += 2500; th = math.pi * (1.0 - 0.62 * r[a, 0]); P[a, 0] = -0.2 + 0.75 * np.cos(th); P[a, 1] = -0.45 + 1.05 * np.sin(th); C[a] = s.BLUE[None, :] * (0.8 * (np.sin(r[a, 0] * 90) > 0))[:, None]; S[a] = 0.85
        thm = math.pi * (1.0 - 0.62 * (0.04 + 0.9 * rise)); mx = -0.2 + 0.75 * math.cos(thm); my = -0.45 + 1.05 * math.sin(thm); d = slice(q0, q0 + 4500); q0 += 4500; rad = np.sqrt(r[d, 0]) * 0.11; ph = r[d, 1] * 2 * math.pi; P[d, 0] = mx + rad * np.cos(ph); P[d, 1] = my + rad * np.sin(ph); C[d] = s.WARM[None, :] * (2.0 * (0.6 + 0.4 * r[d, 2]))[:, None]; S[d] = 0.95
        gz = slice(q0, q0 + 5000); q0 += 5000; P[gz, 0] = 0.82 + (r[gz, 0] - 0.5) * 0.1; P[gz, 1] = -0.45 + r[gz, 1] * 0.9 * (loss / 1.2); C[gz] = s.CORAL[None, :] * (1.5 * (0.4 + 0.6 * r[gz, 2]))[:, None]; S[gz] = 0.9
        fr = slice(q0, q0 + 2500); q0 += 2500; side = r[fr, 2] < 0.5; P[fr, 0] = 0.82 + np.where(side, -0.07, 0.07); P[fr, 1] = -0.45 + r[fr, 0] * 0.9; C[fr] = s.BLUE * 0.7; S[fr] = 0.85
        hl = slice(q0, n); P[hl, 0] = mx + g[hl, 0] * 0.4; P[hl, 1] = my + g[hl, 1] * 0.3; C[hl] = s.BLUE * (0.2 * rise); S[hl] = 0.85
        s.lab += [(0.82, 0.55, 0.0, 'LIMIT TAKEN', s.CORAL, 1.0), (0.82, -0.55, 0.0, '%.1f MAG' % loss, s.CORAL, 1.0), (-0.2, -0.56, 0.0, cfg.get('foot', 'THE MOON: A DIMMER WHOSE SETTING CAN BE COMPUTED'), s.BLUE * 1.4, 1.0), (-0.2, -0.7, 0.0, cfg.get('ask_text', 'FOR EACH MAGNITUDE TAKEN, THE COUNT FALLS BY A FACTOR OF ?'), teal * 1.1, ask)]
        return P, C, S, 0.0, 0.0
    def k_fall(s, cfg, u, tau, t):
        """Two bars first ('bars'): the loss of limit the Moon model predicts and the loss the watchers wrote down. Then the share of meteors still counted against the magnitudes the Moon takes ('curve'): the usual factor and the measured one."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); bars = s.kv(cfg, 'bars', u, [0, 1], [0.1, 0.25]); curve = s.kv(cfg, 'curve', u, [0, 1], [0.5, 0.75]); fa = cfg.get('usual', 3.0); fb = cfg.get('found', 2.35)
        for j, (name, v, col) in enumerate([('PREDICTED FROM THE MOON', 1.0, s.BLUE * 1.5), ('WRITTEN DOWN BY THE WATCHERS', cfg.get('first', 0.97), teal * 1.3)]):
            b = slice(3000 * j, 3000 * (j + 1)); a = float(np.clip(bars * 2 - j, 0, 1)); L = 0.9 * v * a; y = 0.66 - 0.16 * j; P[b, 0] = -0.1 + r[b, 0] * L; P[b, 1] = y + (r[b, 1] - 0.5) * 0.06; C[b] = col[None, :] * ((0.4 + 0.6 * r[b, 2]) * min(1.0, a * 4))[:, None]; S[b] = 0.9
            s.lab += [(-0.58, y - 0.02, 0.0, name, col / float(np.max(col)) * 1.1, min(1.0, a * 4)), (-0.1 + L + 0.1, y - 0.02, 0.0, '%.2f' % (v * a), col / float(np.max(col)) * 1.1, min(1.0, a * 4))]
        X = lambda m: -0.85 + 1.6 * m / 1.5; Y = lambda sh: -0.6 + 0.85 * sh; ax = slice(6000, 9000); half = r[ax, 2] < 0.6; P[ax, 0] = np.where(half, -0.9 + 1.75 * r[ax, 0], X(0) + g[ax, 0] * 0.003); P[ax, 1] = np.where(half, -0.6 + g[ax, 1] * 0.003, -0.6 + 0.88 * r[ax, 0]); C[ax] = s.BLUE * 0.6; S[ax] = 0.85
        for j, (f_, col, dash) in enumerate([(fa, s.WARM * 1.2, True), (fb, teal * 1.5, False)]):
            b = slice(9000 + 6000 * j, 15000 + 6000 * j); m = r[b, 0] * 1.5; P[b, 0] = X(m); P[b, 1] = Y(f_ ** -m) + g[b, 1] * 0.005; C[b] = col[None, :] * ((r[b, 0] <= curve) * (np.sin(r[b, 0] * 110) > 0 if dash else 1.0))[:, None]; S[b] = 0.9
        intro = min(1.0, u * 12) * (1 - min(1.0, max(bars, curve) * 5)); cu = min(1.0, u / 0.2)
        if intro > 0: s._met(P, C, S, r, t, 23000, 10, 0.0, 582, box=(-0.8, 0.8, -0.55, 0.6)); C[23000:26000] *= intro; s.lab += [(0.0, 0.1, 0.0, format(int(921472 * cu), ',') + ' SPORADIC METEORS', s.WARM, intro), (0.0, -0.06, 0.0, format(int(5111 * cu), ',') + ' WATCHERS', teal * 1.1, intro), (0.0, -0.22, 0.0, '27 YEARS, 1984 TO 2011', s.BLUE * 1.5, intro)]
        e = float(np.clip(curve * 6 - 5, 0, 1)); mk = slice(21000, 23000); P[mk, 0] = X(1.0) + g[mk, 0] * 0.003; P[mk, 1] = -0.6 + r[mk, 1] * (Y(fb ** -1) + 0.6); C[mk] = s.BLUE[None, :] * (0.9 * e * (np.sin(r[mk, 1] * 50) > 0))[:, None]; S[mk] = 0.85
        pts = cfg.get('pts', [])
        if intro <= 0:
            for i, (px, py) in enumerate(pts):
                b = slice(23000 + 400 * i, 23000 + 400 * (i + 1)); rad = np.sqrt(r[b, 0]) * 0.03; ph = r[b, 1] * 2 * math.pi; a_ = float(np.clip((curve * 1.5 - px) / 0.1, 0, 1)); P[b, 0] = X(px) + rad * np.cos(ph); P[b, 1] = Y(py) + rad * np.sin(ph); C[b] = s.WARM * (1.9 * a_); S[b] = 0.9
            if pts: s.lab.append((0.6, -0.06, 0.0, cfg.get('pts_text', 'DOTS: THE COUNTS, IN SIX BINS'), s.WARM, e))
        s.lab += [(0.5, 0.06, 0.0, cfg.get('found_text', 'SOLID: MEASURED, 2.35 TIMES FEWER'), teal * 1.1, e), (-0.36, -0.48, 0.0, cfg.get('usual_text', 'DASHED: THE USUAL FACTOR, 3'), s.WARM, e), (X(0.0), -0.7, 0.0, '0', s.BLUE * 1.4, min(1.0, curve * 8)), (X(1.0), -0.7, 0.0, '1 MAGNITUDE TAKEN', s.BLUE * 1.4, min(1.0, curve * 8)), (0.3, 0.26, 0.0, 'SHARE OF METEORS STILL COUNTED', s.BLUE * 1.4, min(1.0, curve * 8))]
        return P, C, S, 0.0, 0.0
    def k_noisyruler(s, cfg, u, tau, t):
        """An illustration, not data: counts against the true limit lie along a steep line; when each limit is written down with an error ('noise') the cloud smears sideways and the fitted line flattens, from the Moon's factor to the plain one."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); noise = s.kv(cfg, 'noise', u, [0, 1], [0.3, 0.7]); K = 180; m = 80; rs = np.random.RandomState(482); xt = rs.uniform(5.0, 6.6, K); e = rs.normal(0, 0.316, K); yy = math.log(2.35) * (xt - 5.8) + rs.normal(0, 0.12, K)
        X = lambda v: -0.9 + 1.8 * (v - 4.3) / 3.0; Y = lambda v: -0.05 + 0.62 * v; xs = xt + noise * e
        for i in range(K):
            b = slice(m * i, m * (i + 1)); rad = np.sqrt(r[b, 0]) * 0.017; ph = r[b, 1] * 2 * math.pi; P[b, 0] = X(xs[i]) + rad * np.cos(ph); P[b, 1] = Y(yy[i]) + rad * np.sin(ph); C[b] = s.WARM * 1.1; S[b] = 0.9
        sl = math.log(2.35) * 0.213 / (0.213 + (noise * 0.316) ** 2); ln = slice(m * K, m * K + 6000); v = 4.6 + 2.4 * r[ln, 0]; P[ln, 0] = X(v); P[ln, 1] = Y(sl * (v - 5.8)) + g[ln, 1] * 0.005; col = teal * 1.5 * (1 - noise) + s.CORAL * 1.8 * noise; C[ln] = col; S[ln] = 0.9
        gh = slice(m * K + 6000, m * K + 9000); v = 4.6 + 2.4 * r[gh, 0]; P[gh, 0] = X(v); P[gh, 1] = Y(math.log(2.35) * (v - 5.8)) + g[gh, 1] * 0.004; C[gh] = teal[None, :] * (0.7 * noise * (np.sin(r[gh, 0] * 80) > 0))[:, None]; S[gh] = 0.85
        ax = slice(m * K + 9000, m * K + 11000); P[ax, 0] = -0.95 + 1.9 * r[ax, 0]; P[ax, 1] = -0.6 + g[ax, 1] * 0.003; C[ax] = s.BLUE * 0.6; S[ax] = 0.85
        s.lab += [(0.0, 0.72, 0.0, 'FACTOR PER MAGNITUDE: %.2f' % math.exp(sl), col / float(np.max(col)) * 1.1, 1.0), (0.0, -0.7, 0.0, 'THE LIMIT AS IT REALLY WAS' if noise < 0.5 else 'THE LIMIT AS WRITTEN DOWN', s.BLUE * 1.4, abs(2 * noise - 1) ** 0.5), (-0.72, 0.5, 0.0, 'METEORS COUNTED', s.BLUE * 1.4, 1.0), (0.62, -0.5, 0.0, cfg.get('foot', 'AN ILLUSTRATION OF THE EFFECT'), s.BLUE * 1.4, 1.0)]
        return P, C, S, 0.0, 0.0
    def k_slices(s, cfg, u, tau, t):
        """Three attempts to break the factor: a placebo with the Moon under the horizon ('pl'), eight slices of the data dropping onto a scale ('grow'), and a small loss against a large one ('dose'). The factor in use stands at 3 as a dashed post."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); pl = s.kv(cfg, 'pl', u, [0, 1], [0.1, 0.25]); vals = cfg.get('vals', [2.32, 2.39, 2.40, 2.26, 2.30, 2.40, 2.33, 2.46]); K = len(vals); grow = s.kv(cfg, 'grow', u, [0, K], [0.4, 0.7]); dose = s.kv(cfg, 'dose', u, [0, 1], [0.85, 0.92])
        hz = slice(0, 2000); P[hz, 0] = -0.95 + 0.62 * r[hz, 0]; P[hz, 1] = 0.56 + g[hz, 1] * 0.003; C[hz] = s.BLUE * (0.8 * pl); S[hz] = 0.85
        mo = slice(2000, 4500); ph = r[mo, 1] * 2 * math.pi; rad = 0.07 + g[mo, 0] * 0.004; P[mo, 0] = -0.64 + rad * np.cos(ph); P[mo, 1] = 0.44 + rad * np.sin(ph) - 0.02 * math.sin(0.8 * t) ** 2; C[mo] = s.WARM[None, :] * (0.9 * pl * (np.sin(ph * 9) > 0))[:, None]; S[mo] = 0.85
        X = lambda v: -0.9 + 1.8 * (v - 2.0) / 1.1; y0 = -0.42; ax = slice(4500, 7000); P[ax, 0] = -0.95 + 1.9 * r[ax, 0]; P[ax, 1] = y0 + g[ax, 1] * 0.003; C[ax] = s.BLUE * 0.7; S[ax] = 0.85
        po = slice(7000, 9000); P[po, 0] = X(3.0) + g[po, 0] * 0.003; P[po, 1] = y0 + 0.5 * r[po, 1]; C[po] = s.WARM[None, :] * (1.0 * (np.sin(r[po, 1] * 50) > 0))[:, None]; S[po] = 0.85
        for i, v in enumerate(vals):
            b = slice(9000 + 900 * i, 9000 + 900 * (i + 1)); a = float(np.clip(grow - i, 0, 1)); a = 1 - (1 - a) ** 3; yy = y0 + 0.06 + 0.055 * (i % 4) + (1 - a) * 0.6; rad = np.sqrt(r[b, 0]) * 0.026; ph = r[b, 1] * 2 * math.pi; P[b, 0] = X(v) + rad * np.cos(ph); P[b, 1] = yy + rad * np.sin(ph); C[b] = teal * (1.5 * min(1.0, a * 3)); S[b] = 0.9
        for j, v in enumerate(cfg.get('dose_vals', [2.37, 2.34])):
            b = slice(16200 + 1200 * j, 16200 + 1200 * (j + 1)); k4 = (r[b, 0] * 4).astype(int) % 4; f = r[b, 1]; cx_ = X(v); cy_ = y0 - 0.1 - 0.0 * j; dx = np.where(k4 == 0, f, np.where(k4 == 1, 1 - f, np.where(k4 == 2, -f, f - 1))) * 0.035; dy = np.where(k4 == 0, 1 - f, np.where(k4 == 1, -f, np.where(k4 == 2, f - 1, f))) * 0.035
            P[b, 0] = cx_ + dx + (0.0 if j == 0 else 0.0); P[b, 1] = cy_ + dy - 0.07 * j; C[b] = s.CORAL * (1.6 * dose); S[b] = 0.9
        for k in range(6): s.lab.append((X(2.0 + 0.2 * k), y0 - 0.32, 0.0, '%.1f' % (2.0 + 0.2 * k), s.BLUE * 1.4, 1.0))
        s.lab += [(0.36, 0.6, 0.0, cfg.get('pl1', 'PLACEBO: THE MOON BELOW THE HORIZON'), s.WARM, pl), (0.36, 0.46, 0.0, cfg.get('pl2', 'COUNT CHANGES BY 0.95: ALMOST NOTHING'), teal * 1.1, float(np.clip(pl * 3 - 2, 0, 1))), (X(2.36), y0 + 0.36, 0.0, cfg.get('g1', 'EIGHT SLICES: 2.26 TO 2.46'), teal * 1.1, float(np.clip(grow - K + 1, 0, 1))), (X(3.0), y0 + 0.57, 0.0, 'THE FACTOR IN USE', s.WARM, 1.0), (X(2.36) + 0.66, y0 - 0.14, 0.0, cfg.get('d1', 'SMALL LOSS 2.37, LARGE LOSS 2.34'), s.CORAL, dose)]
        return P, C, S, 0.0, 0.0
    def k_staff(s, cfg, u, tau, t):
        """Published values of the factor as notes on five lines ('notes': year label, low, high), appearing one by one ('grow'); then the Moon rolls along the bottom line and stops at its own value ('roll')."""
        n, r, g, P, C, S = s.base(); teal = np.array([0.4, 1.0, 0.85], 'float32'); notes = cfg.get('notes', [['A 1994 STUDY', 2.2, 2.5], ['A 2015 STUDY', 2.5, 2.5], ['A 2020 STUDY', 2.49, 2.61], ['CAMERAS, 2024', 2.37, 3.33], ['A 2006 STUDY', 2.8, 3.1]]); K = len(notes); grow = s.kv(cfg, 'grow', u, [0, K], [0.2, 0.6]); roll = s.kv(cfg, 'roll', u, [0, 1], [0.7, 0.9]); X = lambda v: -0.9 + 1.8 * (v - 2.0) / 1.4
        for j in range(K):
            ln = slice(1200 * j, 1200 * (j + 1)); P[ln, 0] = -0.95 + 1.9 * r[ln, 0]; P[ln, 1] = 0.55 - 0.2 * j + g[ln, 1] * 0.003; C[ln] = s.BLUE * 0.45; S[ln] = 0.85
        for j, (name, lo, hi) in enumerate(notes):
            a = float(np.clip(grow - j, 0, 1)); a = 1 - (1 - a) ** 3; y = 0.55 - 0.2 * j; b = slice(6000 + 2200 * j, 6000 + 2200 * (j + 1)); mid = (lo + hi) / 2; q = int(2200 * 0.55); bar = slice(b.start, b.start + q); dot = slice(b.start + q, b.stop)
            P[bar, 0] = X(mid) + (X(lo) - X(mid) + (X(hi) - X(lo)) * r[bar, 0]) * a; P[bar, 1] = y + (r[bar, 1] - 0.5) * 0.03; C[bar] = s.WARM[None, :] * (0.9 * (0.4 + 0.6 * r[bar, 2]) * min(1.0, a * 4))[:, None]; S[bar] = 0.9
            rad = np.sqrt(r[dot, 0]) * 0.035; ph = r[dot, 1] * 2 * math.pi; P[dot, 0] = X(mid) + rad * np.cos(ph); P[dot, 1] = y + rad * np.sin(ph); C[dot] = s.WARM * (1.6 * min(1.0, a * 4)); S[dot] = 0.9
            s.lab.append((X(hi) + 0.05 + 0.017 * (len(name) + 6), y + 0.07, 0.0, '%s: %s' % (name, ('%.2f' % mid) if hi - lo < 0.2 else ('%.1f TO %.1f' % (lo, hi))) if name != 'CAMERAS, 2024' else 'CAMERAS, 2024: 2.85', s.WARM, min(1.0, a * 4)))
        mv = cfg.get('moon', 2.35); mx = X(1.9 + (mv - 1.9) * roll); my = -0.5; d = slice(17000, 22000); rad = np.sqrt(r[d, 0]) * 0.1; ph = r[d, 1] * 2 * math.pi + (mx / 0.1); P[d, 0] = mx + rad * np.cos(ph); P[d, 1] = my + rad * np.sin(ph); C[d] = s.WARM[None, :] * (2.0 * (0.45 + 0.55 * (np.sin(ph * 3) > -0.3)) * min(1.0, roll * 8))[:, None]; S[d] = 0.95
        e = float(np.clip(roll * 8 - 7, 0, 1)); vl = slice(22000, 25000); P[vl, 0] = X(mv) + g[vl, 0] * 0.003; P[vl, 1] = -0.38 + 1.05 * r[vl, 1]; C[vl] = teal[None, :] * (1.2 * e * (np.sin(r[vl, 1] * 60) > 0))[:, None]; S[vl] = 0.85
        for k in range(8): s.lab.append((X(2.0 + 0.2 * k), -0.72, 0.0, '%.1f' % (2.0 + 0.2 * k), s.BLUE * 1.4, 1.0))
        s.lab += [(X(mv) + 0.42, -0.5, 0.0, cfg.get('moon_text', 'THE MOON: 2.35'), teal * 1.1, e), (0.42, -0.4, 0.0, cfg.get('chk_text', 'THEIR BRIGHTNESS TALLIES: NO CONTRADICTION'), s.CORAL, s.kv(cfg, 'chk', u, [0, 0], [0.8, 0.9]))]
        return P, C, S, 0.0, 0.0
    # ---- Epic result of 28 Dec 2026, "two flaws in a diamond": seven pictures made for it. They are built with a small stage of their own:
    # any number of evenly laid grains (so lines are clean on a television), one moving camera, and light that falls on what is near it.
    TL = np.array([0.36, 1.0, 0.84], 'float32'); ICE = np.array([0.66, 0.84, 1.0], 'float32')
    def _w(s, cfg, key, tau, dur=0.8, lag=0.0): return float(ease((tau - cfg['T'][key] - lag) / dur))
    def _sp(s, x):                                              # arrives, goes a little past, settles
        x = np.clip(x, 0, 1); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
    def _open(s, pos=(0, 0, 0), zoom=1.0, yaw=0.0, pitch=0.0, fog=0.0): s._lv = 1.0; s._L = []; s._cm = (np.array(pos, 'float32'), float(zoom), (rot_x(-pitch) @ rot_y(yaw)).astype('float32'), fog); s.lab = []; s.lsz = 25; s.lmap = {}
    def _put(s, P, col, b=1.0, S=1.0):
        P = np.atleast_2d(np.asarray(P, 'float32')); m = len(P); b = np.broadcast_to(np.asarray(b, 'float32'), (m,)); col = np.asarray(col, 'float32')
        s._L.append((P, (col if col.ndim == 2 else col[None, :]) * b[:, None], np.broadcast_to(np.asarray(S, 'float32'), (m,))))
    def _see(s, P): p, z, M, f = s._cm; return ((np.atleast_2d(np.asarray(P, 'float32')) - p) * z) @ M.T
    def _say(s, p, txt, col, a=1.0, dx=0.0, dy=0.0, size=None):
        q = s._see(p)[0]; s.lab.append((float(q[0]) + dx * (1 + 0.35 * float(q[2])), float(q[1]) + dy * (1 + 0.35 * float(q[2])), float(q[2]), txt, np.asarray(col, 'float32'), float(a)))
        if size: s.lmap[txt] = size
    def _close(s, cfg=None, top=None):
        """Projects everything. Light fades out before the caption band at the bottom, and before 'top' (a height in pixels) where words stand; labels fade before the frame's edge."""
        z, fog = s._cm[1], s._cm[3]; P = s._see(np.concatenate([q[0] for q in s._L])); C = np.concatenate([q[1] for q in s._L]).astype('float32'); S = np.concatenate([q[2] for q in s._L]).astype('float32'); near = np.clip((1 + 0.35 * P[:, 2] - 0.42) / 0.2, 0, 1)
        if cfg is not None:
            (cx, cy), R_ = cfg['c'], cfg['R']; per = 1 / np.clip(1 + 0.35 * P[:, 2], 0.4, 3.0); sy = cy - R_ * P[:, 1] * per; near = near * np.clip((868 - sy) / 34, 0, 1)
            if top: near = near * np.clip((sy - top) / 40, 0, 1)
            lab = []
            for x, y, zz, tx, col, al in s.lab:
                p_ = 1 / float(np.clip(1 + 0.35 * zz, 0.4, 3.0)); hw = 7.6 * len(tx); X_, Y_ = cx + R_ * x * p_, cy - R_ * y * p_; al = al * float(np.clip(min(X_ - hw - 30, 1890 - X_ - hw) / 40 + 1, 0, 1)); lab.append((x, y, zz, tx, col, al))
                if os.environ.get('LABCHK') and al > 0.1: print('LAB %s u %s x %d-%d y %d-%d a %.2f' % (cfg['kind'], tx, X_ - hw, X_ + hw, Y_, Y_ + 27, al))
            s.lab = lab
        C = C * (1.4 * s._lv * near * np.exp(-fog * np.maximum(P[:, 2], 0)))[:, None]; m = len(P); n = s.N
        if m < n: k = n - m; P = np.concatenate([P, P[np.arange(k) % m]]); C = np.concatenate([C, np.zeros((k, 3), 'float32')]); S = np.concatenate([S, np.ones(k, 'float32')]); m = n
        if not hasattr(s, '_pm'): s._pm = {}
        if m not in s._pm: s._pm[m] = np.random.default_rng(m).permutation(m)
        q = s._pm[m]; a, b = q[:n], q[n:]; s.more = (P[b], C[b], S[b]); return P[a], C[a], S[a], 0.0, 0.0
    def _ln(s, A, B, m): f = ((np.arange(m) + 0.5) / m)[:, None].astype('float32'); return np.asarray(A, 'float32') * (1 - f) + np.asarray(B, 'float32') * f
    def _path(s, pts, m):                                       # m grains evenly along a bent line, and how far along each one is
        pts = np.asarray(pts, 'float32'); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); f = (np.arange(m) + 0.5) / m
        return np.stack([np.interp(f * d[-1], d, pts[:, k]) for k in range(3)], 1).astype('float32'), f.astype('float32')
    def _sph(s, m):
        if not hasattr(s, '_sc'): s._sc = {}
        if m not in s._sc:
            k = np.arange(m) + 0.5; y = 1 - 2 * k / m; a = k * 2.3999632; q = np.sqrt(1 - y * y); N = np.stack([q * np.cos(a), y, q * np.sin(a)], 1).astype('float32'); Lg = np.array([-0.45, 0.7, -0.55], 'float32')
            s._sc[m] = (N, (0.10 + 1.25 * np.clip(N @ Lg, 0, 1) ** 1.1 + 0.16 * np.clip(1 - np.abs(N[:, 2]) * 1.8, 0, 1) ** 2) * np.where(N[:, 2] > 0.1, 0.10, 1.0))
        return s._sc[m]
    def _ball(s, p, rad, col, b=1.0, m=900, S=1.0):
        N, sh = s._sph(m); s._put(np.asarray(p, 'float32') + N * rad, col, sh * b, S)
        if m >= 100: p = np.asarray(p, 'float32'); q = max(0.8, rad * s._cm[1] * 320); s._put([p], col, b * 0.15 * 6.2832 * (0.55 * q) ** 2, 0.55 * q); s._put([p + np.array([-0.33, 0.40, -0.8], 'float32') * rad], np.asarray(col) * 0.4 + s.WARM * 0.6, b * 0.42 * 6.2832 * (0.20 * q) ** 2, max(0.7, 0.20 * q))      # a soft body and one bright highlight: a bead, not a disc
    def _halo(s, p, col, b=1.0, sig=40.0):                      # soft light around a source
        for q_, k_ in ((1.0, 0.10), (0.45, 0.22)): s._put([p], col, 0.8 * b * k_ * 6.2832 * (sig * q_) ** 2, sig * q_)
    def _bar(s, x0, x1, y, z, hw, hh, col, b, m, t, light=None, face=0.14):
        """A bar of clear diamond: twelve bright edges and faint faces. 'light' is brightness along it, given as a function of x."""
        me = m // 2; out = []
        for sy in (-1, 1):
            for sz in (-1, 1): out.append(s._ln((x0, y + sy * hh, z + sz * hw), (x1, y + sy * hh, z + sz * hw), me // 4))
        P = np.concatenate(out); up = np.repeat([0.55, 0.5, 1.15, 0.85], me // 4); q = (P[:, 0] - x0) / max(1e-6, x1 - x0); sh = 0.75 + 0.6 * np.exp(-((((q * 1.0 - t * 0.09) % 1) - 0.5) / 0.05) ** 2)
        s._put(P, col, b * up * sh, 0.85)
        for xe in (x0, x1):
            c = [(xe, y - hh, z - hw), (xe, y + hh, z - hw), (xe, y + hh, z + hw), (xe, y - hh, z + hw), (xe, y - hh, z - hw)]; s._put(s._path(c, 160)[0], col, b * 1.1, 0.85)
        mf = m - me; r = s.rnd[np.arange(mf) % s.N]; f = (np.arange(mf) + 0.5) / mf; X = x0 + (x1 - x0) * f; sd = r[:, 0] < 0.5
        Q = np.stack([X, np.where(sd, y + hh, y - hh + 2 * hh * r[:, 1]), np.where(sd, z - hw + 2 * hw * r[:, 1], z - hw)], 1); s._put(Q, col, b * face * (0.6 + 0.8 * r[:, 2]), 0.95)
        if light is not None: k = np.arange(mf); Q2 = np.stack([X, y + s.gau[k % s.N, 0] * hh * 0.3, z + s.gau[k % s.N, 1] * hw * 0.3], 1); return Q2, X
    def _tin(s, p, t, b=1.0, rad=0.07, col=None, m=2000, ph=0.0):
        col = s.CORAL if col is None else col; br = 1 + 0.08 * math.sin(2.1 * t + ph); s._ball(p, rad * br, col * 0.75 + s.WARM * 0.25, 1.15 * b * 1100 / m * 1.5, m, 1.7); s._halo(p, col, 0.9 * b, 46 * (rad / 0.07) ** 0.7)

    def k_tinflaws(s, cfg, u, tau, t):
        """Inside a diamond: carbon atoms in their real tetrahedral order, and two places where a tin atom sits between two missing carbons. Light goes from one to the other and lights the crystal as it passes. Below, five minutes of seconds: one mark for this chip, all of them for the rival."""
        w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); th = cfg.get('thumb', 0)
        if not hasattr(s, '_xtal'):
            a0 = 0.46; B4 = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]); I = np.stack(np.meshgrid(*[np.arange(-8, 9)] * 3, indexing='ij'), -1).reshape(-1, 3); A = (I[:, None, :] + B4[None]).reshape(-1, 3) * a0; nb = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) * a0 / 4
            R = np.array([[1, -1, 0], [0, 0, 1], [-1, -1, 0]], 'float64'); R /= np.linalg.norm(R, axis=1)[:, None]; A = A @ R.T; nb = nb @ R.T; A[:, 1] += 0.06; Bc = (A[:, None, :] + nb[None]).reshape(-1, 3); Ac = np.repeat(A, 4, 0)
            inb = lambda p, m=0.0: (np.abs(p[:, 0]) < 2.25 + m) & (np.abs(p[:, 1] - 0.06) < 0.31 + m) & (p[:, 2] > -0.24 - m) & (p[:, 2] < 1.9 + m)
            k = inb(Ac) & inb(Bc); Ac, Bc = Ac[k], Bc[k]; mid = (Ac + Bc) / 2; pick = []
            for tx in (-1.22, 1.22): pick.append(int(np.argmin(np.linalg.norm(mid - np.array([tx, 0.04, -0.05]), axis=1))))
            tin = mid[pick]; gone = np.concatenate([Ac[pick], Bc[pick]]); at = np.unique(np.round(np.concatenate([Ac, Bc]), 4), axis=0); lost = lambda p: (np.linalg.norm(p[:, None] - gone[None], axis=2) < 0.02).any(1)
            at = at[~lost(at)]; kb = ~(lost(Ac) | lost(Bc)); Ac, Bc = Ac[kb], Bc[kb]
            def push(p): 
                for c in tin: d = p - c; L = np.linalg.norm(d, axis=1)[:, None]; p = p + d / np.maximum(L, 0.05) * 0.05 * np.exp(-(L / 0.3) ** 2)
                return p
            at, Ac, Bc = push(at), push(Ac), push(Bc); f = ((np.arange(30) + 0.5) / 30)[None, :, None]; bd = (Ac[:, None] * (1 - f) + Bc[:, None] * f).reshape(-1, 3); ca = np.concatenate([at, at + np.array([-0.007, 0.009, -0.01])])
            Q = np.concatenate([ca, bd]).astype('float32'); clear = 1 - 0.88 * np.maximum(*[np.exp(-(np.hypot(Q[:, 0] - c[0], Q[:, 1] - c[1]) / 0.105) ** 4) for c in tin]); s._xtal = (Q, (clear * np.concatenate([np.full(len(at), 88.0), np.full(len(at), 21.0), np.full(len(bd), 0.62)])).astype('float32'), tin.astype('float32'), [np.linalg.norm(Q - c, axis=1).astype('float32') for c in tin], np.concatenate([np.full(len(at), 4.6), np.full(len(at), 1.7), np.full(len(bd), 1.0)]).astype('float32'))
        Q, bb, tin, ds, sz = s._xtal; ig = max(w('two', 1.0), th); lk = max(w('link', 1.2), th); ask = w('ask', 2.6); strips = w('best', 0.7) * (1 - 0.6 * ask)
        s._open((0, 0.12 * th, 0), 0.82 if th else 0.92 + 0.10 * w('zero', 6.0) + 0.05 * ask, 0.13 * math.sin(0.24 * t + 0.4) * (1 - 0.5 * ask), 0.10 + 0.04 * math.sin(0.3 * t), 0.42)
        sec = s._w(cfg, 'best', tau, 3.0, 0.2); done = float(np.clip((tau - cfg['T']['five']) / 1.4, 0, 1)); fl = math.exp(-max(0, tau - cfg['T']['five']) * 1.1) * (tau >= cfg['T']['five'])      # the one link in five minutes
        since = tau - cfg['T']['link']; gap = float(np.linalg.norm(tin[1] - tin[0])); hold = lk * (0.55 + 0.45 * math.exp(-max(0, since - 1.2) * 0.8) + 0.9 * fl + 0.55 * ask) * (1 if th else 1 - 0.45 * strips * (1 - fl) * (1 - ask))
        lit = np.zeros(len(Q), 'float32')
        for j in (0, 1):
            lit += ig * (1.0 + 0.7 * hold) * np.exp(-(ds[j] / 0.24) ** 2) * 1.1
            for t0 in (cfg['T']['two'] + 0.25 * j, cfg['T']['single'], cfg['T']['link'] + 0.2, cfg['T']['five'], cfg['T']['ask'] + 0.6): 
                q = tau - t0; 
                if 0 < q < 2.6: lit += 1.1 * np.exp(-((ds[j] - q * 0.85) / 0.075) ** 2) * (1 - q / 2.6) ** 1.5
        col = s.ICE[None, :] * (0.56 + 0.10 * np.sin(Q[:, 0] * 3 - 0.7 * t + Q[:, 2] * 2))[:, None] + (s.CORAL * 0.7 + s.WARM * 0.3)[None, :] * (1.4 * lit)[:, None]; s._put(Q, col, bb * (np.clip((Q[:, 0] + 1.75) / 0.4, 0, 1) if th else 1.0), sz)
        for j in (0, 1): s._tin(tin[j], t, ig * (1.35 + 0.5 * hold), 0.088 * (0.4 + 0.6 * float(s._sp(ig))), ph=j * 2.0)
        m = 7800; f = (np.arange(m) + 0.5) / m; on = (np.minimum(f, 1 - f) < lk * 0.5 + 0.002); k = np.arange(m) % 3                 # light climbs out of the crystal at each atom, crosses the open space above it and meets in the middle
        up = 1 - (1 - np.minimum(1, np.sin(np.pi * f) * 1.0)) ** 1.65; base = tin[0] + (tin[1] - tin[0]) * (f - 0.10 * np.sin(2 * np.pi * f) * 0.9)[:, None]; base = base + np.stack([0 * f, up * 0.56, 0 * f], 1)
        env = np.sin(np.pi * f) ** 0.8; wv = np.where(k < 2, np.sin(f * 2 * np.pi * 9 + (k % 2) * np.pi - 3.0 * t) * env * 0.022, 0.0); base = base + np.stack([0 * f, wv, np.cos(f * 2 * np.pi * 9 - 3.0 * t) * env * 0.02], 1)
        pul = np.exp(-((((f - 0.40 * t) % 1) - 0.5) / 0.03) ** 2) + np.exp(-((((-f - 0.40 * t) % 1) - 0.5) / 0.03) ** 2); s._put(base, s.WARM * 0.7 + s.CORAL * 0.3, on * hold * (0.62 + 1.5 * pul), 0.95 + 0.4 * pul)
        cen = (tin[0] + tin[1]) / 2 + np.array([0, 0.56, 0], 'float32'); mt = math.exp(-max(0, since - 1.0) * 1.6) * (since > 1.0) + fl; s._halo(cen, s.WARM, 0.45 * mt, 60)
        # five minutes, one mark a second
        x0, x1 = -0.62, 1.70; xs = x0 + (x1 - x0) * (np.arange(300) + 0.5) / 300
        riv = float(np.clip((tau - cfg['T']['rival'] - 0.5) / (cfg['T']['second'] + 0.35 - cfg['T']['rival'] - 0.5), 0, 1)); inv = s._cm[2]; z_ = s._cm[1]
        def flat(P): return (np.asarray(P, 'float32') @ inv) / z_ + s._cm[0]                                                                  # the strips stay square to the viewer while the crystal turns
        if not th:
            for y, lit_, c in ((-0.40, None, s.TL), (-0.525, riv, s.CORAL)):
                M = 12; yy = np.tile((np.arange(M) + 0.5) / M - 0.5, 300) * 0.055; X = np.repeat(xs, M); i = np.repeat(np.arange(300), M)
                if lit_ is None: br = 0.20 + 0.35 * (i <= sec * 300) * (sec < 0.999) + 1.6 * np.exp(-np.maximum(0, sec * 300 - i) / 10) * (i <= sec * 300) * (sec < 0.999) + 5.0 * (i >= 298) * done * (0.8 + 0.2 * math.sin(3 * t)); a_ = strips * (1 + 0.6 * ask * (i >= 298))
                else: br = np.where(i < lit_ * 300, 1.15 + 1.4 * np.exp(-np.maximum(0, lit_ * 300 - i) / 10) * (lit_ < 1) + 0.35 * np.sin(i * 0.12 - 5 * t), 0.20); a_ = strips * w('rival', 0.5) * (1 - 0.35 * ask)
                s._put(flat(np.stack([X, y + yy * (1.0 if lit_ is not None else np.where(i >= 298, 1 + 0.6 * done, 1.0)), 0 * X - 0.3], 1)), c, br * a_, 0.9)
            s._halo(flat([[x1 - 0.01, -0.40, -0.3]])[0], s.TL, 0.9 * done * strips, 44)
            for y, tx, c, a_ in ((-0.40, 'THIS CHIP: AT BEST 1 LINK', s.TL, strips), (-0.525, 'THE RIVAL: UP TO 1 A SECOND', s.CORAL * 1.1, strips * w('rival', 0.5))): s.lab.append((-1.22, y + 0.035, -0.3, tx, c, a_))
            s.lab.append((0.54, -0.29, -0.3, 'FIVE MINUTES, ONE MARK A SECOND', s.ICE, strips * (1 - ask)))
        return s._close(cfg)

    def _cav(s, c, sc, half, atom, wave, amp, col, colm, t, m, close=1.0, tilt=0.0, bm=1.0, out=0.0, drop=0.0, miss=0.0):
        """One tiny box of mirrors: two curved dishes facing each other, an atom between them, and light bouncing as a standing wave. 'wave' half-waves fit when it is a whole number."""
        c = np.asarray(c, 'float32'); half2 = half + (1 - close) * 0.75; mm = m // 4
        for sg in (-1, 1):
            k = np.arange(mm); q = np.sqrt((k + 0.5) / mm); an = k * 2.3999632 if mm > 700 else (k % 2) * np.pi + np.pi / 2; ring = np.round(q * 7) / 7 if mm > 700 else q; rr = 0.30 * ring; P = np.stack([sg * (half2 - 0.30 * rr ** 2 / 0.3 * 0.9 + 0.0), rr * np.sin(an), rr * np.cos(an) * 0.8], 1)
            if tilt or drop: ca, sa = math.cos(tilt * sg + drop * 1.7 * sg), math.sin(tilt * sg + drop * 1.7 * sg); x = P[:, 0] - sg * half2; P = np.stack([sg * half2 + x * ca - P[:, 1] * sa, x * sa + P[:, 1] * ca, P[:, 2]], 1)
            P[:, 0] += sg * drop * 0.5; P[:, 1] -= drop ** 2 * 1.3; s._put(c + P * sc, colm, bm * close ** 2 * (0.42 + 0.9 * (ring > 0.93)) * (1 - 0.5 * drop), 0.9)
        mw = m // 2; f = (np.arange(mw) + 0.5) / mw; lay = np.arange(mw) % 5; x = (2 * f - 1) * half * 0.97; env = np.sin(np.pi * wave * f); fit = abs(wave - round(wave)) < 0.02; cs_ = math.cos(5.0 * t) if fit else 0.55 + 0.45 * math.cos(5.0 * t); y = env * cs_ * 0.17 * amp * (1 - 0.23 * lay) if fit else env * cs_ * 0.26 * amp * (1 - 0.16 * lay)
        s._put(c + np.stack([x, y, 0 * x], 1) * sc, col, (1 - drop) * close * min(1.0, amp * 1.5) * (0.35 + 0.9 * np.abs(env)) * (1.0 - 0.12 * lay), 0.95)
        if miss > 0: ye = math.sin(math.pi * wave) * (0.55 + 0.45 * math.cos(5.0 * t)) * 0.26 * amp; q_ = c + np.array([half * 0.97, ye, -0.02]) * sc; s._ball(q_, 0.026 * sc, s.CORAL, 1.7 * miss, 240, 1.0); s._halo(q_, s.CORAL, 1.1 * miss, 22)      # where the wave runs into the mirror instead of closing on it
        if atom: s._ball(c, 0.066 * sc, atom[0] * 0.75 + s.WARM * 0.25, atom[1], 4200 if m > 3000 else 260, 1.9 if m > 3000 else 1.1); s._halo(c, atom[0], 0.75 * atom[1], 20 + 24 * sc)
        if out > 0: q = np.arange(mw // 2); f2 = (q + 0.5) / (mw // 2); s._put(c + np.stack([half + 0.02 + f2 * (0.42 if m < 3000 else 0.13), s.gau[q, 1] * 0.012 * (1 + 2 * f2), s.gau[q, 2] * 0.01], 1) * sc, col, out * (1 - f2) ** 1.2 * (0.8 + 0.9 * np.sin(f2 * 30 - 9 * t) ** 2), 0.95)
    def k_tunedbox(s, cfg, u, tau, t):
        """A web of small memories passing single particles of light; the view goes into one of them as two mirrors close around its atom and the light between them builds up; then back out to twelve such boxes, of which few fit their atom."""
        w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); dive = w('until', 2.6) * (1 - w('every', 1.8)); grid = w('until', 2.0) if dive > 0.3 else w('every', 1.4) if tau > cfg['T']['every'] else 0.0; late = tau > cfg['T']['strong'] + 0.6
        gx = np.array([[-0.80, 0.0, 0.80][k % 3] for k in range(9)]); gy = np.array([0.62 - 0.60 * (k // 3) for k in range(9)]); G = np.stack([gx, gy, 0 * gx], 1); rs = np.random.RandomState(28); Nw = G + np.stack([rs.uniform(-0.17, 0.17, 9), rs.uniform(-0.17, 0.17, 9), rs.uniform(-0.35, 0.35, 9)], 1); k0 = 4
        mix = float(late) if dive < 0.02 or late else 0.0; pos = (Nw * (1 - mix) + G * mix).astype('float32'); foc = pos[k0] * dive; z = 1.0 + 1.72 * dive
        s._open(foc, z, 0.30 * math.sin(0.27 * t) * (1 - 0.7 * dive) * (1 - 0.7 * mix), 0.10 + 0.08 * dive, 0.25)
        net = (1 - w('until', 1.4)) * float(not late); br = 0.55 + 0.45 * net
        ed = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 5), (3, 4), (4, 5), (3, 6), (4, 7), (5, 8), (6, 7), (7, 8), (0, 4), (4, 8), (2, 4)]
        if net > 0.01:
            for j, (a, b) in enumerate(ed):
                bow = np.array([0, 0.10 * math.sin(j * 2.1), 0.12 * math.cos(j)], 'float32'); m = 420; f = (np.arange(m) + 0.5) / m; L = pos[a] + (pos[b] - pos[a]) * f[:, None] + bow * np.sin(np.pi * f)[:, None]; q = (t * 0.42 + j * 0.381) % 1.0; q = q if j % 2 else 1 - q; dr = float(np.clip((tau - 0.5 - 0.09 * j) / 0.9, 0, 1))
                s._put(L, s.BLUE, net * (0.30 * (f < dr)), 0.85); hd = pos[a] + (pos[b] - pos[a]) * q + bow * math.sin(math.pi * q); tail = np.exp(-(((f - q) * (1 if j % 2 else -1)) / 0.13) ** 2) * (((f - q) * (1 if j % 2 else -1)) < 0); s._put(L, s.WARM, net * dr * 1.5 * tail, 1.0); s._ball(hd, 0.013, s.WARM, 2.0 * net * dr, 60, 1.1); s._halo(hd, s.WARM, 0.8 * net * dr, 15)
        fits = [4, 6]; wv = [4.42, 3.42, 4.6, 3.6, 4.0, 3.36, 4.0, 3.5, 4.45]; hue = [s.CORAL, np.array([1.0, 0.72, 0.4], 'float32'), np.array([1.0, 0.45, 0.5], 'float32')]; few = w('few', 1.2)
        for k in range(9):
            me = k == k0; c1 = w('box', 1.6) if me else 0.0; cl = max(c1, (float(np.clip((tau - cfg['T']['every'] - 0.6 - 0.09 * k) / 0.8, 0, 1)) if not me else 0)); cl = float(s._sp(cl)) if cl < 1 else 1.0; ok = k in fits; col = hue[k % 3]
            vis = 1.0 if me else (1.0 - min(1.0, 4.0 * dive)) ** 2; tune = (1 - few) * 0.16 * math.sin(2.3 * t + k * 1.9) if not me else 0.0                                    # the others keep adjusting and never settle
            strong = w('strong', 1.6) if me else (0.6 if ok else 0.4); wave = 4.0 if me else (4.0 + 0.45 * (1 - few) * math.cos(1.3 * t) if ok else wv[k] + 0.05 * math.sin(1.7 * t + k)); amp = (0.28 + 0.95 * strong if me else (0.65 + 0.5 * few if ok else 0.62)) * min(1.0, max(cl, 0))
            sc = 1.0 if me and mix < 0.5 else 0.8; sc = 1.0 - 0.2 * w('every', 1.8) if me else 0.8; bm = (1.1 if ok else 1.0 - 0.5 * few) * vis; cm = s.ICE if (ok or few < 0.05) else s.ICE * (1 - few) + s.CORAL * 0.8 * few
            if not me: col = col * vis
            if me: dn_ = 1 - 0.55 * w('every', 1.8); col = col * dn_; cm = cm * dn_ * (1 - 0.3 * w('every', 1.8))
            s._cav(pos[k], sc, 0.36, (col, vis * ((0.9 + 0.5 * strong) if ok else 0.9 * (1 - 0.45 * few))), wave, amp, (s.WARM * 0.75 + s.CORAL * 0.25) * (dn_ if me else 1) if ok else col, cm, t, 9000 if me else 1500, cl, tune + (0 if ok else 0.22 * few * (1 if k % 2 else -1)), bm, (strong if me else few) * (0.9 if ok else 0) * (1 - 0.35 * few), 0.0, 0.0 if ok else few * vis)
        a = w('until', 1.2) * dive; s._say(pos[4], 'ONE ATOM', s.CORAL * 1.1, dive ** 2 * w('tuned', 0.5) * (1 - w('strong', 0.4)), dy=-0.42); s._say(pos[4], 'MIRROR', s.ICE, dive ** 8 * w('box', 0.6, 0.8), dx=-0.88, dy=1.01); s._say(pos[4], 'MIRROR', s.ICE, dive ** 8 * w('box', 0.6, 0.8), dx=0.88, dy=1.01)
        s.lab += [(0.0, 1.0, 0.0, 'QUBITS, TALKING BY LIGHT', s.WARM, net * w('light', 0.5)), (0.0, -0.93, 0.0, 'THE LIGHT BUILDS UP', s.WARM, dive ** 8 * w('strong', 0.6)), (0.0, -0.93, 0.0, 'WRONG SIZE, NO FIT (AN ILLUSTRATION)', s.ICE, w('few', 0.6))]
        s._lv = float(np.clip((tau / u - tau) / 0.5, 0, 1)) if u > 0 else 1.0; return s._close(cfg)      # it goes before the next words come up in its place

    def k_twobars(s, cfg, u, tau, t):
        """The mirrors fall away from the atom and a plain bar of diamond takes their place. A second bar, the chip, the cold. Each atom sends a particle of light; the two meet at a half-silvered mirror; an early click, a late click, and the atoms are joined without touching. Then the fidelity against the line at fifty."""
        T_ = cfg['T']; w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); wide = w('two', 2.4); met = w('fid', 1.4); leave = float(np.clip((s.durs[2] - tau) / 0.55, 0, 1)); y0 = -0.30; zb = 0.40; go = w('each', 1.6, -0.6); A = [np.array([-0.95, y0, -zb], 'float32'), np.array([-0.95, y0, zb], 'float32')]
        s._open(np.array([-0.95, y0, -zb]) * (1 - wide) + np.array([-0.60 + 0.50 * go, 0.02 + 0.25 * met, 0]) * wide, 2.5 - (1.44 + 0.13 * go + 0.05 * met) * wide, 0.05 + (0.26 + 0.05 * math.sin(0.25 * t)) * wide, 0.12 + 0.50 * wide, 0.10)
        ent = w('ent', 1.0); bx = w('sits', 2.8); drop = float(np.clip((tau - T_['drop']) / 1.3, 0, 1))
        if drop < 1: s._cav(A[0], 0.8, 0.36, None, 4.0, 0.9 * (1 - drop), s.WARM, s.ICE, t, 7000, 1.0, 0.0, 1.1 * (1 - drop ** 1.6), 0.0, drop)
        BS = np.array([0.72, y0, 0.0], 'float32'); DT = [np.array([1.16, y0, zb * 0.9], 'float32'), np.array([1.16, y0, -zb * 0.9], 'float32')]; xe = 0.02; fib = w('each', 1.2) if tau > T_['each'] else 0.0
        # single particles: (start time, travel time, bar)
        runs = [(T_['send'] + 0.0, T_['meet'] - T_['send'] + 0.9), (T_['early'] - 1.25, 1.35), (T_['late'] - 1.25, 1.35)]; tint = [np.array([1.0, 0.62, 0.30], 'float32'), np.array([0.55, 0.62, 1.0], 'float32')]; arr = T_['meet'] + 1.2; runs = [(T_['send'], arr - T_['send'])]      # one particle of light from each atom, and only one
        for j in (0, 1):
            grow = bx if j == 0 else w('two', 1.4, 0.7); zz = A[j][2]
            if grow > 0.004:
                L0, L1 = -0.95 - 0.33 * grow, -0.95 + (xe + 0.95) * grow * ((0.40 + 0.60 * wide) if j == 0 else 1); r = s._bar(L0, L1, y0, zz, 0.055, 0.05, s.ICE, (0.95 + 0.4 * (1 - wide)) * min(1.0, 3.0 * grow) ** 1.5, 9000, t + j, True); Q2, X = r
                gl = w('guide', 1.0) * (1 - 0.65 * fib); d = X + 0.95; wavep = np.sin(d * 26 - 6 * t * np.sign(d)); s._put(Q2, s.WARM * 0.6 + s.CORAL * 0.4, 1.7 * gl * (0.5 + 0.5 * wavep) * np.exp(-np.abs(d) * 0.5), 2.0)
            c = np.array([[xe, y0, zz], [0.25, y0, zz], [0.48, y0, zz * 0.62], [0.62, y0, zz * 0.24], [0.72, y0, 0.0]]); tt = np.linspace(0, 1, 40); cs = np.stack([(1 - tt) ** 3 * xe + 3 * (1 - tt) ** 2 * tt * 0.42 + 3 * (1 - tt) * tt ** 2 * 0.40 + tt ** 3 * 0.72, 0 * tt + y0, (1 - tt) ** 3 * zz + 3 * (1 - tt) ** 2 * tt * zz + 3 * (1 - tt) * tt ** 2 * zz * 0.35], 1)
            G, f = s._path(cs, 1500); s._put(G, s.BLUE, fib * 0.75 * (f < fib * 1.02), 0.9); G2, f2 = s._path(np.stack([BS, DT[j]]), 700); s._put(G2, s.BLUE, w('each', 1.0, 0.8) * 0.75, 0.9)
            whole = np.concatenate([np.array([A[j]]), cs]); W1, fw = s._path(whole, 2600)
            for q, (ts, dur) in enumerate(runs):
                h = (tau - ts) / dur
                if 0 < h < 1.25:
                    h2 = min(1.0, h); hd = np.array([np.interp(h2, fw, W1[:, i]) for i in range(3)], 'float32'); off = 1 - max(0, h - 1) / 0.25; tail = np.exp(-np.maximum(0, h2 - fw) / 0.09) * (fw <= h2); s._put(W1, tint[j], 2.6 * tail * off, 1.15); s._ball(hd, 0.036, tint[j], 2.0 * off, 400, 1.1); s._halo(hd, tint[j], 1.4 * off, 38)
                    s._halo(A[j], tint[j], 1.6 * math.exp(-max(0, tau - ts) * 4), 60)
            hit = 0.0
            tc = T_['early'] if j == 0 else T_['late']; q = tau - tc - 0.1; hit = (math.exp(-q * 1.5) if q > 0 else 0.0)
            hz = float(np.clip((tau - arr) / 0.8, 0, 1)) * (1 - 0.5 * float(np.clip((tau - T_['early'] - 0.1) / 0.2, 0, 1)) - 0.5 * float(np.clip((tau - T_['late'] - 0.1) / 0.2, 0, 1)))      # after the mirror the light is on both ways out at once, until a click
            if hz > 0.01: G4, f4 = s._path(np.stack([BS, DT[j]]), 2400); kk = np.arange(2400); G4 = G4 + s.gau[kk] * np.array([0.0, 0.022, 0.022]) * np.sin(np.pi * np.clip(f4 * 0.9 + 0.1, 0, 1))[:, None]; two = np.sin(f4 * 16 - 4 * t) > 0; s._put(G4, np.where(two[:, None], tint[0][None], tint[1][None]) * 0.55 + s.WARM * 0.45, hz * (0.55 + 0.35 * np.sin(f4 * 16 - 4 * t) ** 2), 1.7); s._halo(DT[j], s.TL, 0.25 * hz * (0.6 + 0.4 * math.sin(5 * t + 3 * j)), 50)
            if q > -0.35: G3, f3 = s._path(np.stack([BS, DT[j]]), 700); h = np.clip((q + 0.35) / 0.35, 0, 1); s._put(G3, s.WARM, 2.6 * np.exp(-np.maximum(0, h - f3) / 0.25) * (f3 <= h) * math.exp(-max(0, q) * 3), 1.1)
            da = w('each', 0.8, 0.9 + 0.2 * j); k = np.arange(1500); an = k * 2.3999632; q_ = np.sqrt((k + 0.5) / 1500); rg = np.where(k % 3 == 0, 1.0, q_); an = np.where(k % 3 == 0, k / 1500 * 2 * np.pi, an); dc = s.TL
            s._put(DT[j] + np.stack([0.06 * (1 - rg ** 2) , 0.115 * rg * np.sin(an), 0.115 * rg * np.cos(an)], 1), dc, da * (0.55 + 0.7 * (rg > 0.999) + 2.6 * hit), 1.3); s._halo(DT[j], s.TL, 1.7 * hit + 0.12 * da, 70)
            s._tin(A[j], t, (1.0 if j == 0 else w('two', 0.8, 1.3)) * (1 + 0.9 * ent * math.exp(-((1.24 * (tau - T_['ent'])) % 1.0) * 3.0)), 0.052, m=3600 if wide < 0.6 else 1100, ph=0.0 if ent > 0.5 else j * 2.2)
            s._say(DT[j], 'EARLY CLICK' if j == 0 else 'LATE CLICK', s.TL, w('early' if j == 0 else 'late', 0.3) * (1 - w('fid', 0.6)), dx=-0.10 if j == 0 else -0.12, dy=0.38 if j == 0 else -0.19)
        ms = w('each', 0.8, 0.6); blend = float(np.clip((tau - arr + 0.1) / 0.5, 0, 1)) * (1 - float(np.clip((tau - T_['late']) / 0.4, 0, 1))); hm = max(0.0, 1 - abs(tau - arr) / 0.6)                            # the half-silvered mirror, a pane standing where the paths cross
        k = np.arange(2200); a_ = s.rnd[k, 0] * 2 - 1; b_ = s.rnd[k, 1] * 2 - 1; eg = k % 4 < 2; sd = (k // 4) % 4; e = np.linspace(-1, 1, 2200); a_ = np.where(eg, np.select([sd == 0, sd == 1, sd == 2], [e, 1 + 0 * e, e], -1), a_); b_ = np.where(eg, np.select([sd == 0, sd == 1, sd == 2], [1 + 0 * e, e, -1 + 0 * e], e), b_)
        s._put(BS + np.stack([a_ * 0.15, b_ * 0.15 + 0.03, 0.0 * a_], 1), s.ICE, ms * np.where(eg, 1.2, 0.35 * (k % 2) + 0.15) * (1 + 1.2 * hm), 0.95); s._halo(BS, s.WARM, 1.0 * hm, 60)
        if blend > 0.01:                                       # two colours turn round each other and cannot be told apart any more
            mm = 1500; an = np.arange(mm) * 2.3999632; q_ = np.sqrt((np.arange(mm) + .5) / mm) * 0.085; mx = min(1.0, max(0, tau - arr) / 1.8); aa = an + 3.0 * t; side = (np.sin(aa + q_ * 40) > 0)[:, None]; cc = np.where(side, tint[0][None], tint[1][None]) * (1 - mx) + s.WARM[None] * mx; s._put(BS + np.stack([q_ * np.cos(aa), q_ * np.sin(aa) + 0.0, 0 * q_ - 0.02], 1), cc, 1.1 * blend * (1 - (q_ / 0.09) ** 2), 1.6); s._halo(BS, s.WARM, 0.45 * blend * (1 + 0.3 * math.sin(4 * t)), 46)
        s._say(BS, 'WHOSE LIGHT? NO ONE CAN TELL', s.WARM, w('when', 0.5) * (1 - w('early', 0.4, -0.3)), dx=-0.16, dy=-0.47); s._say(BS, 'HALF-SILVERED MIRROR', s.ICE, w('mirror', 0.5) * (1 - w('early', 0.4, -0.5)), dx=0.0, dy=0.66)
        ch = w('chip', 1.0) * (1 - 0.3 * met); gx = np.linspace(-1.36, 0.10, 25); m = 130; g1 = np.concatenate([s._ln((x, y0 - 0.075, -0.62), (x, y0 - 0.075, 0.62), m) for x in gx]); fz = np.tile(np.linspace(0, 1, m), len(gx)); s._put(g1, s.acc, ch * 0.20 * (fz < ch * 1.02), 0.85)
        rim = s._path([(-1.36, y0 - 0.075, -0.62), (0.10, y0 - 0.075, -0.62), (0.10, y0 - 0.075, 0.62), (-1.36, y0 - 0.075, 0.62), (-1.36, y0 - 0.075, -0.62)], 2400); s._put(rim[0], s.ICE, 0.8 * ch * (rim[1] < ch * 1.01), 0.9)
        fr = w('fridge', 1.4); k = np.arange(5200); lay = k % 4; an = k * 2 * np.pi / 5200 * 4; yy = [y0 - 0.12, y0 + 0.16, y0 + 0.44, y0 + 0.72]; ya = np.array(yy)[lay]; on = np.clip(fr * 4.4 - lay, 0, 1); s._put(np.stack([-0.63 + 0.90 * np.cos(an), ya + (1 - on) * 0.25, 0.86 * np.sin(an)], 1), s.BLUE, 0.7 * on * (0.55 + 0.45 * np.sin(an * 2 + 0.8 * t + lay)) * (1 - 0.55 * fib), 0.9)      # the cold can, ring by ring
        k = np.arange(1500); ph = (s.rnd[k, 3] - t * 0.035 * (0.5 + s.rnd[k, 4])) % 1; rr = np.sqrt(s.rnd[k, 0]) * 0.9; an = s.rnd[k, 1] * 6.2832 + 0.1 * t; s._put(np.stack([-0.63 + rr * np.cos(an), y0 - 0.1 + 0.85 * ph, rr * 0.86 * np.sin(an)], 1), s.ICE, 0.75 * fr * np.sin(np.pi * ph) * (0.4 + 0.6 * np.sin(3 * t + k) ** 2), 1.0)      # frost settling
        s._say((-0.63, y0 + 0.72, 0), 'JUST UNDER 1 DEGREE', s.BLUE * 1.5, w('under', 0.5) * (1 - w('each', 0.5)), dy=0.62); s._say((-0.63, y0 + 0.72, 0), 'ABOVE ABSOLUTE ZERO', s.BLUE * 1.5, w('zero', 0.5) * (1 - w('each', 0.5)), dy=0.52)
        if ent > 0.01:                                         # no thread between them: the two atoms beat in step, and the gap stays empty
            beat = (0.62 * (tau - T_['ent'])) % 1.0; e = np.linspace(0, 2 * np.pi, 1100, endpoint=False).astype('float32')
            for j in (0, 1):
                for lag in (0.0, 0.5):
                    q = (beat + lag) % 1.0; rr = 0.075 + 0.150 * q; s._put(A[j] + np.stack([rr * np.cos(e) * 1.0, 0 * e + 0.0, rr * np.sin(e)], 1), s.TL, ent * 1.5 * (1 - q) ** 1.4 * min(1.0, q * 6), 1.15); s._put(A[j] + np.stack([rr * np.cos(e), rr * np.sin(e), 0 * e], 1), s.TL, ent * 0.0, 1.0)
                s._halo(A[j], s.TL, ent * (0.30 + 0.75 * math.exp(-((beat * 2) % 1.0) * 3.0)), 58)
        s._say((-0.95, y0, 0), 'NEVER TOUCHED', s.CORAL * 1.15, w('never', 0.5) * (1 - w('fid', 0.5)), dx=0.33, dy=0.035)
        if met > 0.01:                                          # the scale: 0 to 100, the line at 50, the fill to 73
            inv, z_ = s._cm[2], s._cm[1]; flat = lambda P: (np.asarray(P, 'float32') @ inv) / z_ + s._cm[0]; X0, X1, Y = -1.18, 1.18, 0.70; XX = lambda v: X0 + (X1 - X0) * v / 100; v = 73 * w('pct', 1.3)
            P, f = s._path([(X0, Y - .08, -.2), (X1, Y - .08, -.2), (X1, Y + .08, -.2), (X0, Y + .08, -.2), (X0, Y - .08, -.2)], 2600); s._put(flat(P), s.ICE, 0.7 * met * leave, 0.9); m = 14000; k = np.arange(m); X = X0 + (XX(v) - X0) * (k + 0.5) / m; s._put(flat(np.stack([X, Y + ((k * 0.6180339) % 1 - .5) * 0.145, 0 * X - .2], 1)), s.TL, leave * met * (v / 73) * (0.75 + 0.12 * np.sin(X * 9 - 3 * t) + 1.4 * np.exp(-(XX(v) - X) / 0.03)), 1.7)
            ln = w('fifty', 0.6); s._put(flat(s._ln((XX(50), Y - .17 * ln - 0.02, -.25), (XX(50), Y + .17 * ln + 0.02, -.25), 700)), s.CORAL, 2.2 * ln * leave, 1.1); s._halo(flat([[XX(50), Y, -.25]])[0], s.CORAL, 0.9 * ln * leave * (0.6 + 0.4 * math.sin(3 * t)), 40)
            s.lab += [(XX(50), Y + 0.31, -.2, 'THE LINE: 50', s.CORAL * 1.1, ln), (XX(max(v, 12)), Y - 0.12, -.2, '%d%%' % round(v), s.TL, w('pct', 0.4))]; s.lmap['%d%%' % round(v)] = 44
        return s._close(cfg)

    def k_elevensteps(s, cfg, u, tau, t):
        """822 linked pairs fly in and stand in rows; they pour into the mark at 73. The printed error bar and my own, nearly twice as wide; then my bar is laid down, end to end, eleven times, from 73 to the line at 50."""
        T_ = cfg['T']; w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); ay = -0.42; zm = w('work', 2.4, 0.9) * (1 - w('sits', 1.6, -1.2)); s._open((1.30 * zm, -0.199 * zm, 0), 1 + 0.9 * zm, 0.03 * math.sin(0.3 * t), 0.05); X = lambda v: -2.0 + (np.asarray(v, 'float32') - 48) / 28 * 4.0; sg, sp = 2.1, 1.1
        ax = w('work', 1.3, -0.2); s._put(s._ln((-2.15, ay, 0), (2.15, ay, 0), 3000), s.ICE, 0.75 * ax * (np.linspace(0, 1, 3000) < ax), 0.9)
        for v in range(48, 77, 1): s._put(s._ln((X(v), ay, 0), (X(v), ay - (0.045 if v % 5 == 0 else 0.022), 0), 30 if v % 5 == 0 else 16), s.ICE, 0.8 * ax, 0.85)
        for v in (55, 60, 65, 70, 75): s._say((X(v), ay - 0.03, 0), str(v), s.ICE * 0.8, ax, dy=-0.045)
        s._put(s._ln((X(50), ay - 0.06, 0), (X(50), ay + 0.62 * ax, 0), 900), s.CORAL, 1.6 * ax * (1 + 0.8 * w('line', 0.5) * (0.6 + 0.4 * math.sin(4 * t))), 1.1); s._halo((X(50), ay + 0.3, 0), s.CORAL, 0.5 * ax, 60); s._say((X(50), ay - 0.03, 0), '50', s.CORAL * 1.1, ax, dy=-0.045); s._say((X(50), ay + 0.72, 0), 'THE LINE', s.CORAL * 1.1, w('work', 0.5, 0.9))
        # the pairs: 137 across, 6 deep = 822
        K = 822; i = np.arange(K); cx = (i % 100 - 49.5) * 0.0385; cy = 0.56 - (i // 100) * 0.118; rs = s.rnd[:K]; a = np.clip((tau - T_['rests'] - 1.1 * (i / K) + 0.7) / 0.9, 0, 1); a = 1 - (1 - a) ** 3; fx = cx * 0.8 + (rs[:, 0] - 0.5) * 1.6; fy = cy + 0.5 + rs[:, 1] * 0.8; px = fx + (cx - fx) * a; py = fy + (cy - fy) * a + 0.10 * np.sin(np.pi * a)
        b = ease((tau - T_['work'] - 0.9 * rs[:, 2]) / 1.5); tx = X(73) + s.gau[:K, 0] * 0.012; ty = ay + 0.12 + 0.02 * s.gau[:K, 1]; px = px + (tx - px) * b; py = py + (ty - py) * b + 0.28 * np.sin(np.pi * b) * (rs[:, 3] - 0.3); wob = 0.006 * np.sin(2.2 * t + i * 0.7)
        N, sh = s._sph(26); q = np.repeat(np.stack([px, py + wob, 0 * px], 1), 26, 0); al = np.repeat(np.minimum(a * 3, 1) * (1 - 0.93 * b ** 3), 26); flash = np.repeat(np.exp(-((i % 100) / 100 - ((0.35 * t) % 1.3)) ** 2 / 0.005), 26); gap = 0.024 * np.repeat(1 - 0.6 * b, 26)
        for sgn, c in ((1, s.CORAL), (-1, s.TL)): Q = q + np.tile(N, (K, 1)) * 0.0135; Q[:, 1] += sgn * gap; s._put(Q, c, al * (1.25 + 1.5 * flash) * np.tile(0.5 + sh, K), 0.9)
        f = np.tile((np.arange(6) + .5) / 6 * 2 - 1, K); Q = np.repeat(np.stack([px, py + wob, 0 * px], 1), 6, 0); Q[:, 1] += f * 0.017; s._put(Q, s.WARM, np.repeat(np.minimum(a * 3, 1) * (1 - b), 6) * 0.9, 0.85)
        got = w('work', 1.0, 0.9); s._ball((X(73), ay + 0.12, 0), 0.035 * (0.3 + 0.7 * got), s.WARM, 1.5 * got, 900, 1.0); s._halo((X(73), ay + 0.12, 0), s.WARM, 1.0 * got, 46); s._put(s._ln((X(73), ay, 0), (X(73), ay + 0.085, 0), 80), s.WARM, got, 0.9); s._say((X(73), ay - 0.03, 0), '73', s.WARM, got, dy=-0.045)
        s.lab.append((-0.60, -0.355, 0, '822 LINKED PAIRS', s.WARM, w('rests', 0.6, 1.0) * (1 - w('work', 0.6))))
        def ebar(y, half, c, a_, th=0.045):
            if a_ < 0.005: return
            y = float(y); m = 2400; x = (np.arange(m) + .5) / m * 2 - 1; dx = 4.0 / 28 * half * float(s._sp(a_)); s._put(np.stack([X(73) + x * dx, y + 0 * x, 0 * x], 1), c, 1.0 * min(1, a_ * 3), 1.0)
            for e in (-1, 1): s._put(s._ln((X(73) + e * dx, y - th, 0), (X(73) + e * dx, y + th, 0), 160), c, 1.5 * min(1, a_ * 3), 1.05)
            k = np.arange(1800); s._put(np.stack([X(73) + (s.rnd[k, 0] * 2 - 1) * dx, y + (s.rnd[k, 1] * 2 - 1) * th * 0.8, 0 * k], 1), c, 0.22 * min(1, a_ * 3), 1.0)
        pr = w('error', 0.9) ; mine = w('nearly', 1.7, 0.1); go = w('sits', 0.6, -0.7); keep = 1 - go
        ebar(ay + 0.25, sp, s.ICE, pr * keep + 0.0, 0.04); ebar(ay + 0.38, sp + (sg - sp) * mine, s.CORAL, w('error', 0.9, 0.3) * keep, 0.045)
        for e_ in (-1, 1): g_ = s._ln((X(73) + e_ * 4.0 / 28 * sp, ay + 0.30, 0), (X(73) + e_ * 4.0 / 28 * sp, ay + 0.43, 0), 200); s._put(g_, s.ICE, 0.9 * mine * keep * (np.sin(np.arange(200) * 0.35) > 0), 0.95)      # how wide the printed one was, carried up to mine
        s._say((X(73) - 0.68, ay + 0.25, 0), 'THE PRINTED ONE', s.ICE, pr * keep * (1 - w('matter', 0.4, -0.5)), dy=0.03); s._say((X(73) - 0.68, ay + 0.38, 0), 'MY ERROR BAR', s.CORAL * 1.1, w('error', 0.6, 0.3) * keep * (1 - w('matter', 0.4, -0.5)), dy=0.03)
        t0 = T_['eleven'] - 0.15; st = (T_['line'] - t0) / 11; hold = w('holds', 1.0, -1.0); wd = 23.0 / 11
        for j in range(11):
            a_ = float(np.clip((tau - t0 - j * st) / 0.42, 0, 1))
            if a_ <= 0: continue
            v1 = 73 - j * wd; v0 = v1 - wd; xa, xb = X(v0) + 0.012, X(v1) - 0.012; an = (1 - float(s._sp(a_))) * 2.4; m = 2700; k = np.arange(m); x = (k + .5) / m; edge = k % 3 == 0; xx = (xb - xa) * x; hh = np.where(edge, np.where(k % 2 == 0, 1, -1), ((k // 3) % 9 - 4) / 5.0) * 0.055                      # each bar swings over the end of the last one and drops into place
            Pp = np.stack([xb - xx * math.cos(an), ay + 0.12 + hh + xx * math.sin(an), 0 * x], 1); new = math.exp(-max(0, tau - t0 - j * st - 0.42) * 2.2) * (a_ >= 1); run = math.exp(-((((t * 0.55) % 1.35) - (10 - j) / 10) / 0.09) ** 2) * hold
            c = s.CORAL * (1 - 0.75 * hold) + s.TL * 0.75 * hold; s._put(Pp, c, np.where(edge, 1.25, 0.34 * (1 - 0.09 * ((k // 3) % 9))) * (1 + 1.4 * new + 1.6 * run), 0.95); s._halo(((xa + xb) / 2, ay + 0.12, 0), c, 0.55 * (new + run), 40); s.lab.append(((xa + xb) / 2, ay + 0.29, 0, str(j + 1), s.WARM, a_))
        s.lab.append((X(61.5), ay + 0.46, 0, 'ELEVEN OF MY ERROR BARS, END TO END', s.WARM, w('above', 0.6, 0.3)))
        return s._close(cfg, 285 + 95 * w('work', 0.3, -0.4) * (1 - w('error', 0.5, -0.5)))

    def k_wafer(s, cfg, u, tau, t):
        """The chip itself: exactly 8,336 bars, one mark each. The view starts down among them, rises until all are in sight, a line of light passes over and about one in a hundred stays dark; then down to a single bar carrying many colours past atoms of different colours; then up again as the bars light in waves."""
        T_ = cfg['T']; w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); nc, nr = 64, 131; th = cfg.get('thumb', 0)
        if not hasattr(s, '_waf'):
            c, r_ = np.meshgrid(np.arange(nc), np.arange(nr), indexing='ij'); c, r_ = c.ravel(), r_.ravel(); cor = (np.minimum(c, nc - 1 - c) < 3) & (np.minimum(r_, nr - 1 - r_) < 4); c, r_ = c[~cor], r_[~cor]      # 64 x 131 less twelve places at each corner = 8,336
            assert len(c) == 8336; x = (c - (nc - 1) / 2) * 0.066 + np.sign(c - 31.5) * 0.0 + (c // 8 - 3.5) * 0.02; z = (r_ - (nr - 1) / 2) * 0.0165 + (r_ // 22 - 2.5) * 0.02; dead = np.zeros(8336, bool); dead[np.random.RandomState(99).permutation(8336)[:86]] = True
            f0 = int(np.argmin(np.hypot(x - 0.02, z + 0.25))); dead[np.hypot(x - x[f0], z - z[f0]) < 0.12] = False; short = 86 - int(dead.sum()); free = np.nonzero(~dead & (np.hypot(x - x[f0], z - z[f0]) > 0.2))[0]; dead[np.random.RandomState(5).permutation(free)[:short]] = True; s._waf = (x.astype('float32'), z.astype('float32'), dead, f0)
        x, z, dead, f0 = s._waf; F0 = np.array([x[f0], 0, z[f0]], 'float32'); out = w('carries', 3.2); dn = w('plain', 2.2); up = w('copy', 2.6); close = max(1 - out, dn * (1 - up)); close = 0.0 if th else close
        lz = math.exp(math.log(13.0) * close) if dn < 0.01 else math.exp(math.log(24.0) * close); drift = 0.05 * math.sin(0.25 * t); pos = F0 * close + np.array([0.0, 0, 0.0]) * (1 - close); pos = pos + np.array([0.022 * (tau - 3) * (1 - out), 0, 0.012 * (tau - 3) * (1 - out)]) * close
        yaw = (0.10 + drift) * (1 - 0.7 * up) * (1 - close) + (0.62 - 0.05 * tau) * close * (dn < 0.01) + (0.30 + drift) * close * (dn >= 0.01); pitch = 0.74 * (1 - close) + (0.42 if dn < 0.01 else 0.36) * close
        s._open(pos + np.array([0, 0.0, -0.30 * (1 - close)]), (0.70 - 0.05 * up) * lz, yaw, pitch, 0.10 + 0.25 * close); near = np.hypot(x - F0[0], z - F0[2]); m = 13; tp = 330 + 45 * w('plain', 0.3, -0.35) if tau > T_['carries'] else None; f = (np.arange(m) + .5) / m
        xx = (x[:, None] + (f[None] - .5) * 0.052).ravel(); zz = np.repeat(z, m); sw = -2.6 + 5.4 * float(np.clip((tau - T_['nine'] + 0.2) / 2.6, 0, 1)); tested = np.repeat(np.clip((sw - x) / 0.05, 0, 1) if tau > T_['nine'] - 0.2 else 0 * x, m); D = np.repeat(dead, m); tested = np.maximum(tested, th)
        wave = np.exp(-((((np.hypot(x - F0[0], (z - F0[2]) * 1.4) - 0.9 * (tau - T_['copy'] - 0.6)) % 1.1) - 0.25) / 0.09) ** 2) * up if tau > T_['copy'] else 0 * x; dk = np.clip((sw - x) / 0.6, 0, 1) if tau > T_['nine'] - 0.2 else 0 * x; sh = (0.5 + 0.28 * np.sin(x * 2.2 + 0.6 * t) + 0.18 * np.sin(z * 5 - 0.4 * t)) * (1 - dk) + dk * (0.62 + 0.10 * np.sin(x * 2.2 + 0.6 * t)); scan = np.exp(-((x - sw) / 0.05) ** 2) * (abs(sw) < 2.4)
        pop = np.clip((out * 2.6 - np.hypot(x, z)) / 0.3, 0, 1) if out < 1 else 1.0; b = np.repeat(sh * (0.75 + 0.25 * pop) + 1.5 * scan + 1.5 * wave * ~dead, m) * (1.35 - 1.1 * min(1, close * 1.6)); col = np.where(D[:, None], s.CORAL[None] * (np.repeat(np.exp(-np.clip(sw - x, 0, 9) / 0.35), m) * tested)[:, None] * 1.5 + s.ICE[None] * (0.55 * (1 - tested))[:, None], s.ICE[None] * 0.55 + (s.TL * 0.55)[None] * tested[:, None]); s._put(np.stack([xx, 0 * xx, zz], 1), col, b * np.where(D, 1 + 1.4 * tested - 1.0 * tested * (1 - np.repeat(np.exp(-np.clip(sw - x, 0, 9) / 0.35), m)), 1.0) * np.where(D, 1 - np.clip(tested, 0, 1) * (1 - np.repeat(np.exp(-np.clip(sw - x, 0, 9) / 0.35), m)), 1.0), np.where(D, 0.72 + 0.55 * tested, 0.72))
        if close > 0.02:                                       # near the eye the marks become real bars
            idx = np.argsort(near)[:70]
            for j in idx:
                me = j == f0; far = math.exp(-(near[j] / 0.11) ** 2); amp = close ** 2 * (1.0 if me else (0.75 * far + 0.12) * (1 - 0.55 * dn)); r = s._bar(x[j] - 0.026, x[j] + 0.026, 0.0, z[j], 0.0033, 0.003, s.ICE, amp, 5200 if me else 1700, t + j * 0.37, True); Q2, X = r
                g_ = 0.5 + 0.5 * np.sin((X - x[j]) * 330 - 5 * t + j); s._put(Q2, s.WARM * 0.5 + s.CORAL * 0.5, amp * (0.16 + 0.5 * g_ ** 3) * (1 - dn if me else 1 - 0.8 * dn), 0.9)
        wall = s._path([(-2.32, 0, -1.2), (2.32, 0, -1.2), (2.32, 0, 1.2), (-2.32, 0, 1.2), (-2.32, 0, -1.2)], 5000); s._put(wall[0], s.ICE, 0.75 * (1 - close) * (0.7 + 0.5 * np.sin(wall[1] * 12.566 - 1.2 * t)), 0.95)
        colr = dn * (1 - up)
        if colr > 0.01:                                        # many colours in one plain bar, and atoms of different colours that all send light down it
            cs = [np.array(c, 'float32') for c in ((1.0, 0.30, 0.28), (1.0, 0.62, 0.2), (0.95, 0.95, 0.35), (0.35, 1.0, 0.5), (0.3, 0.75, 1.0), (0.72, 0.45, 1.0))]; m = 2600; f = (np.arange(m) + .5) / m; on = w('colours', 1.6, -1.2)
            for q, c in enumerate(cs):
                xq = x[f0] - 0.055 + 0.110 * f; yq = 0.0012 * np.sin(f * 2 * np.pi * (4 + 1.3 * q) - (3 + 0.5 * q) * t) + (q - 2.5) * 0.00055; zq = z[f0] + (q - 2.5) * 0.0008; env = np.clip(np.minimum(f, 1 - f) / 0.2, 0, 1); s._put(np.stack([xq, yq, zq + 0 * f], 1), c, colr * on * env * (0.55 + 1.6 * np.exp(-((((f * 1.3 - 0.4 * t + q * 0.17) % 1) - .5) / 0.09) ** 2)), 1.0)
            who = (tau - T_['match'] + 1.6) / 0.9; i0 = int(max(0, math.floor(who))) % 6
            for q in range(3): qq = float(np.clip((tau - T_['match'] + 0.9 - 0.45 * q) / 0.6, 0, 1)); c = cs[(0, 3, 5)[q]]; xp = x[f0] + (-0.015, 0.0, 0.015)[q]; s._ball((xp, 0.02 * (1 - float(s._sp(qq))), z[f0]), 0.0021, c * 0.7 + 0.3, 1.5 * colr * min(1, qq * 2), 700, 1.0); s._halo((xp, 0.02 * (1 - float(s._sp(qq))), z[f0]), c, 0.8 * colr * qq, 46)
        s.lab += [(1.60, 0.86, 0, 'DARK: ABOUT 1 IN 100', s.CORAL * 1.1, w('intact', 0.6, -0.9) * (1 - w('plain', 0.6))), (1.60, 0.96, 0, 'EVERY MARK IS ONE BAR: 8,336', s.ICE, w('carries', 0.7, 2.6) * (1 - w('plain', 0.6))), (0, -0.56, 0, 'ONE BAR, MANY COLOURS, ANY OF THESE ATOMS', s.WARM, colr * w('match', 0.6) * (1 - w('copy', 0.4)))]
        s._lv = float(np.clip((tau / u - tau) / 0.5, 0, 1)) if u > 0 else 1.0; return s._close(cfg, tp)

    def k_patience(s, cfg, u, tau, t):
        """The catch, in four pictures. A floor of ten thousand grains, each a hundred attempts: sparks jump and fall back, three stay up; then attempts rain down inside a ring of three hundred seconds. Two cavity boxes far apart trade a link a second, 300 to 1. Ninety atoms on two sides are examined, and four pairs join across the gap. Last, a floor of a hundred dashed circles, one of them rising: expected, not shown."""
        T_ = cfg['T']; w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); A = 1 - w('box', 1.0, -0.4); B = w('box', 1.0) * (1 - w('bars', 1.0, -0.2)); C_ = w('bars', 1.0, 0.1) * (1 - w('fix', 1.0, -0.3)); D = w('fix', 1.0, 0.1); s._open((0, 0, 0), 1.0, 0.05 * math.sin(0.33 * t), 0.02); TA = 0.41; ca_, sa_ = math.cos(TA), math.sin(TA)
        def lay(x, h, z): x, h, z = np.asarray(x, 'float32'), np.asarray(h, 'float32'), np.asarray(z, 'float32'); return np.stack(np.broadcast_arrays(x, h * ca_ + z * sa_ + 0.01, z * ca_ - h * sa_), -1)      # a floor seen from above and in front
        if A > 0.003:
            n0 = 10000; k = np.arange(n0) + 0.5; rs = s.rnd[:n0]; r0 = 0.86 * np.sqrt(k / n0); an = k * 2.3999632 + 0.03 * t; fly = 1 - A; X = r0 * np.cos(an) * (1 + 0.5 * fly); Z = r0 * np.sin(an) * (1 + 0.5 * fly); ph = np.clip((tau - 0.2 - 0.9 * r0 - 0.4 * rs[:, 2]) / 0.8, 0, 1); ph = 1 - (1 - ph) ** 3
            rain = w('thousand', 0.7, -0.4) * (1 - w('every5', 0.6, 0.3)); per_ = 0.26 + 0.30 * rain; q = ((per_ * t + rs[:, 3] * 7.0) % 1.0) / 0.13; act = (q < 1) & (rs[:, 0] < 0.55 + 0.45 * rain); up = np.where(act, 4 * q * (1 - q), 0) * (0.05 + 0.15 * rs[:, 4]); wav = 0.72 + 0.28 * np.sin(r0 * 11 - 1.5 * t)
            col = s.BLUE[None] * 0.7 + s.ICE[None] * 0.3; col = np.where(act[:, None], (s.WARM * 0.8 + s.CORAL * 0.2)[None], col); s._put(lay(X, up + (1 - ph) * 0.5, Z), col, ph * A * np.where(act, 2.6 * (1 - 0.6 * np.clip(q, 0, 1)), 1.75 * wav), np.where(act, 1.7, 1.5))
            hit = (1423, 4310, 7718)
            for q_, hh in enumerate(hit):
                a_ = w('three', 0.9, 0.38 * q_); top = 0.34 * float(s._sp(a_)) + 0.012 * math.sin(2 * t + q_ * 2); m = 260; st_ = lay(np.full(m, X[hh]), np.linspace(0, top, m), np.full(m, Z[hh])); s._put(st_, s.CORAL * 0.6 + s.WARM * 0.4, 1.4 * a_ * A * np.linspace(0.15, 1, m), 1.2); p = st_[-1]; s._ball(p, 0.036 * min(1.0, a_ * 2) + 1e-4, s.WARM, 1.8 * a_ * A, 700, 1.1); s._halo(p, s.CORAL, 1.3 * a_ * A * (0.85 + 0.15 * math.sin(3 * t + q_)), 44); s._halo(st_[0], s.CORAL, 0.9 * a_ * A, 28)
            if rain > 0.01:                                      # a thousand attempts a second: they come down like rain
                nd = 1500; m = 7; i = np.arange(nd); sp_ = 1.5 + 0.8 * s.rnd[i, 0]; fq = (t * sp_ + s.rnd[i, 1] * 9) % 1.0; cyc = np.floor(t * sp_ + s.rnd[i, 1] * 9); rr = 0.86 * np.sqrt((s.rnd[i, 2] + cyc * 0.618) % 1.0); aa = 6.2832 * ((s.rnd[i, 3] + cyc * 0.381) % 1.0); hh = np.repeat(0.46 * (1 - fq), m) + np.tile(np.linspace(0, 0.085, m), nd)
                s._put(lay(np.repeat(rr * np.cos(aa), m), hh, np.repeat(rr * np.sin(aa), m)), s.ICE, rain * A * np.tile(np.linspace(1.0, 0.1, m), nd) * np.repeat(np.minimum(1, (1 - np.abs(2 * fq - 1)) * 5), m) * 0.95, 0.95); sel = fq > 0.90; s._put(lay(rr * np.cos(aa), 0.004, rr * np.sin(aa)), s.WARM, rain * A * sel * 3.2, 1.8)
            sw = float(np.clip((tau - T_['thousand']) / (T_['every5'] + 0.75 - T_['thousand']), 0, 1)); ra = w('thousand', 0.9, -0.7) * A; m = 18; k = np.repeat(np.arange(300), m); rr = (0.94 + np.tile((np.arange(m) + .5) / m, 300) * np.where(k % 60 == 0, 0.13, 0.08)) * (1.25 - 0.25 * ra); an = np.pi / 2 - k / 300 * 2 * np.pi; s._put(lay(rr * np.cos(an), 0 * rr, rr * np.sin(an)), s.TL, ra * np.where(k < sw * 300, 0.85 + 2.2 * np.exp(-(sw * 300 - k) / 8), 0.20), 1.0)      # three hundred seconds
            e = math.pi / 2 - sw * 2 * math.pi; s._halo(lay(0.98 * math.cos(e), 0, 0.98 * math.sin(e)), s.TL, ra * (1.0 if sw < 1 else 0), 40); dn = w('every5', 0.6, 0.6) * A; hp = 0.10 * float(s._sp(dn))
            for sg in (-1, 1): s._ball(lay(sg * 0.075, hp, 0.98), 0.044 * min(1.0, 2 * dn) + 1e-4, s.CORAL, 1.9 * dn, 900, 1.1)
            s._put(s._ln(lay(-0.075, hp, 0.98), lay(0.075, hp, 0.98), 260), s.WARM, 2.0 * dn, 1.3); s._halo(lay(0, hp, 0.98), s.WARM, 1.1 * dn * (1 + 0.15 * math.sin(4 * t)), 60)
            s.lab += [(0, -0.565, 0, 'ONE GRAIN = 100 ATTEMPTS', s.ICE, A * min(1.0, max(0.0, (tau - 1.6) / 0.5)) * (1 - w('thousand', 0.4, -0.9))), (0.0, 0.61, 0, 'ONE PAIR IN 5 MINUTES', s.TL, dn)]
            s.lab.append((0.0, 0.56, 0, '3 IN A MILLION', s.WARM, A * w('three', 0.5, 0.9) * (1 - w('thousand', 0.4, -0.5))))
        if B > 0.003:                                           # two boxes of mirrors, far apart, one long fibre, a link a second
            pl = math.exp(-((t % 1.0)) * 3.0)
            for sg in (-1, 1):
                c = np.array([sg * 0.84, 0.30, 0.0]); e = np.linspace(0, 2 * np.pi, 1400, endpoint=False)
                for q_ in range(4): s._put(c + np.stack([(0.16 + 0.055 * q_) * np.cos(e), 0 * e - 0.235, (0.16 + 0.055 * q_) * 0.9 * np.sin(e) * 1.0], 1) + np.stack([0 * e, 0.10 * np.sin(e) * (0.5 + 0.2 * q_), 0 * e], 1), s.BLUE, B * (0.55 - 0.11 * q_), 1.0)      # its own room: a pool of light on its own floor
                s._cav(c, 0.66, 0.36, (s.CORAL, B * (0.9 + 1.0 * pl)), 4.0, 0.75 + 0.45 * pl, s.WARM, s.ICE, t, 5200, 1.0, 0.0, 1.25 * B)
            m = 3000; f = (np.arange(m) + .5) / m; fb = np.stack([-0.58 + 1.16 * f, 0.30 - 0.05 * np.sin(np.pi * f) + 0.0 * f, 1.3 * np.sin(np.pi * f) ** 0.8], 1); q = (t % 1.0); s._put(fb, s.BLUE, 0.7 * B, 1.0); s._put(fb, s.WARM, 2.6 * B * (np.exp(-np.abs(f - q * 0.62) / 0.035) + np.exp(-np.abs(1 - f - q * 0.62) / 0.035)) * (q < 0.82), 1.3); s._halo((0, 0.25, 1.3), s.WARM, 1.6 * B * math.exp(-((q - 0.82) % 1.0) * 5), 50)
            s.lab += [(0, 0.60, 0, 'TWO LABORATORIES, UP TO 1 A SECOND', s.WARM, B * w('two', 0.5, -2.0))]
            na = max(0.0, math.floor(tau - T_['box'] - 0.8) + min(1.0, ((tau - T_['box'] - 0.8) % 1) * 3)); n3 = na + (300 - na) * float(ease((tau - T_['three100'] + 1.1) / 2.2)); k = np.arange(300); Nn, sh = s._sph(40); cx = (k % 50 - 24.5) * 0.0415; cy = -0.085 - (k // 50) * 0.0435; on = np.clip(n3 - k, 0, 1); py = cy + np.where(on > 0, (1 - on) ** 2 * 0.35, 0); q = np.stack([cx, py, 0 * cx], 1); lv = 0.07 + on * (1.0 + 0.6 * np.exp(-np.maximum(0, n3 - k) / 9) + 0.18 * np.sin(cx * 7 - 4 * t))
            s._put(q, s.CORAL, B * lv * 42, 4.6); s._put(q + np.array([-0.005, 0.006, -0.01]), s.CORAL * 0.4 + s.WARM * 0.6, B * lv * 10, 1.7)
            one = B * w('three100', 0.6, 0.6); s._ball((-0.56, -0.50, 0), 0.026, s.TL, 1.9 * one, 400, 1.0); s._halo((-0.56, -0.50, 0), s.TL, 1.2 * one, 32); s.lab += [(0.0, -0.355, 0, 'CAVITY ROUTE, 5 MINUTES: UP TO 300 LINKS', s.CORAL * 1.1, B * w('three100', 0.5)), (0.17, -0.47, 0, 'THIS CHIP, 5 MINUTES: AT BEST 1 LINK', s.TL, one)]
        if C_ > 0.003:                                          # ninety atoms on the two sides of the chip; a pair is one from each side
            if not hasattr(s, '_nin'):
                rg = np.random.RandomState(41); pts = []; side = []
                for sd, cnt in ((-1, 45), (1, 45)):
                    got = []
                    while len(got) < cnt:
                        c = np.array([rg.uniform(-1, 1), rg.uniform(-1, 1)])
                        if np.hypot(*c) < 1 and all(np.hypot((c[0] - g_[0]) * 0.40, (c[1] - g_[1]) * 0.47) > 0.082 for g_ in got): got.append(c)
                    pts += [(sd * 0.62 + c[0] * 0.40, 0.03 + c[1] * 0.47) for c in got]; side += [sd] * cnt
                s._nin = (np.array(pts), np.array(side))
            P2, sd = s._nin; k = np.arange(90); ap = s._sp(np.clip((tau - T_['bars'] - 0.1 - 0.008 * k) / 0.7, 0, 1)); L_ = np.nonzero(sd < 0)[0]; R2 = np.nonzero(sd > 0)[0]; prs = []; used = set()
            for yy, xl, xr in ((0.36, -0.42, 0.55), (0.12, -0.62, 0.36), (-0.12, -0.36, 0.72), (-0.33, -0.58, 0.46)):
                a_ = min((q for q in L_ if q not in used), key=lambda q: np.hypot(P2[q, 0] - xl, P2[q, 1] - yy)); b_ = min((q for q in R2 if q not in used), key=lambda q: np.hypot(P2[q, 0] - xr, P2[q, 1] - yy)); used |= {a_, b_}; prs.append((a_, b_))
            keep = np.zeros(90, bool); keep[list(used)] = True; swp = -1.15 + 2.35 * float(np.clip((tau - T_['ninety'] + 0.2) / (T_['four'] - T_['ninety'] + 0.1), 0, 1)); ex = np.clip((swp - P2[:, 0]) / 0.04, 0, 1); fl = np.exp(-((swp - P2[:, 0]) / 0.05) ** 2) * (abs(swp) < 1.14); drift = np.stack([0.008 * np.sin(1.1 * t + k), 0.008 * np.cos(0.9 * t + 2 * k), 0.10 * np.sin(k * 1.7)], 1); P = np.concatenate([P2, np.zeros((90, 1))], 1) + drift
            jit = 0.006 * np.sin(t * (7 + k % 5) + k * 2)[:, None] * np.array([1, 0.6, 0]) * (~keep)[:, None]; P = P + jit; Nn, sh = s._sph(260); br = np.where(keep, 1.25 + 0.5 * ex, 1.15 - 0.62 * ex) + 1.6 * fl; colr = np.where((keep & (ex > .5))[:, None], s.TL[None], s.CORAL[None]); s._put(np.repeat(P, 260, 0) + np.tile(Nn, (90, 1)) * np.repeat(0.033 * ap * (1 + 0.25 * keep * ex), 260)[:, None], np.repeat(colr, 260, 0), C_ * np.repeat(br, 260) * np.tile(sh, 90), 1.0); s._put(P + np.array([-0.010, 0.013, -0.03]), s.WARM, C_ * br * np.clip(ap, 0, 1) ** 3 * 9, 1.9)
            if abs(swp) < 1.14: s._put(s._ln((swp, -0.50, -0.05), (swp, 0.56, -0.05), 1500), s.ICE, 1.3 * C_, 1.2); s._put(s._ln((swp - 0.03, -0.50, -0.05), (swp - 0.03, 0.56, -0.05), 700), s.ICE, 1.2 * C_, 6.0)
            for q, (a, b) in enumerate(prs):
                l = w('usable', 0.8, -0.9 + 0.30 * q) * C_
                if l > 0.01: m = 1500; f = (np.arange(m) + .5) / m; Lk = P[a] + (P[b] - P[a]) * f[:, None]; Lk[:, 1] += 0.07 * np.sin(np.pi * f) * (1 if q < 2 else -1); Lk[:, 2] -= 0.12 * np.sin(np.pi * f); s._put(Lk, s.WARM * 0.6 + s.TL * 0.4, l * (np.minimum(f, 1 - f) < 0.5 * l + .01) * (0.85 + 1.9 * np.exp(-((((f - 0.5 * t + 0.27 * q) % 1) - .5) / 0.06) ** 2)), 1.25); s._halo(P[a], s.TL, 0.9 * l, 38); s._halo(P[b], s.TL, 0.9 * l, 38)
            s.lab += [(0, -0.555, 0, '90 ATOMS EXAMINED, ON THE TWO SIDES', s.CORAL * 1.1, C_ * w('ninety', 0.5) * (1 - w('usable', 0.4, -0.7))), (0, -0.555, 0, '4 USABLE PAIRS, ONE ATOM FROM EACH SIDE', s.TL, C_ * w('usable', 0.5))]
        if D > 0.003:                                           # the same floor, but only outlines: a hope, not a result
            k = np.arange(100); gx = (k % 10 - 4.5) * 0.178; gz = (k // 10 - 4.5) * 0.178; one = w('one', 0.9); m = 84; a2 = np.tile(np.arange(m) / m * 2 * np.pi, 100); wh = s._sp(np.clip((tau - T_['fix'] - 0.2 - 0.06 * (k % 10 + k // 10)) / 0.6, 0, 1)); me = k == 45; lift = np.where(me, 0.40 * float(s._sp(one)) + 0.012 * math.sin(2 * t) * one, 0.0); dash = np.sin(a2 * 7 + 1.5 * t) > -0.15; wave = 0.55 + 0.45 * np.sin(gx * 4 + gz * 3 - 2.2 * t); rad = 0.062 * wh * (1 + 0.55 * me * one)
            s._put(lay(np.repeat(gx, m) + np.repeat(rad, m) * np.cos(a2), np.repeat(lift, m), np.repeat(gz, m) + np.repeat(rad, m) * np.sin(a2)), np.where(np.repeat(me, m)[:, None], (s.WARM * one + s.ICE * (1 - one))[None], s.ICE[None]), D * dash * np.repeat(0.50 + 0.65 * wave + 1.6 * me * one, m), 1.05)
            g5 = lay(np.full(400, gx[45]), np.linspace(0, lift[45], 400), np.full(400, gz[45])); s._put(g5, s.WARM, D * one * 1.3 * (np.sin(np.arange(400) * 0.20 - 2 * t) > 0), 1.1); s._halo(g5[-1], s.WARM, D * one * 0.75 * (0.7 + 0.3 * math.sin(2.6 * t)) * (1 - 0.45 * w('none', 0.6)), 60)
            s.lab += [(0, 0.60, 0, 'THE AUTHORS EXPECT: 1 IN 100', s.WARM, D * one), (0, -0.555, 0, 'NOT SHOWN YET', s.CORAL * 1.15, D * w('none', 0.5))]
        return s._close(cfg)

    def k_tworoads(s, cfg, u, tau, t):
        """Fifteen stones, nine of them lit as the scores are spoken. Then the stones rise and lay themselves out as two roads running to the same far lights: tuned boxes stand up along one, each set to its own atom; plain bars are laid end to end along the other. A light sets out on each. Both stop close to a thousand qubits, neither there yet."""
        T_ = cfg['T']; w = lambda k, d=0.8, l=0.0: s._w(cfg, k, tau, d, l); s._open((0, 0, 0), 1.0, 0.035 * math.sin(0.3 * t), 0.30, 0.0); lit = [(3, 'three'), (4, 'four'), (2, 'reach2')]; y0 = -0.36; XA, XB = -1.95, 0.94; zz = (0.62, -0.24); B = w('other', 2.4)
        lane = lambda side, f: np.stack([(XA + (XB - XA) * np.asarray(f, 'float32')) * (1.27 if side == 0 else 1.0), y0 + 0 * np.asarray(f, 'float32'), zz[side] + 0 * np.asarray(f, 'float32')], -1); cnt = [0, 0]
        for g_ in range(3):
            n_, key = lit[g_]; zc = -0.06 + 0.52 * g_
            for j in range(5):
                i = g_ * 5 + j; a = float(s._sp(np.clip((tau - 0.35 - 0.08 * i) / 0.6, 0, 1))); on = float(np.clip((tau - T_[key] - 0.16 * j) / 0.35, 0, 1)) if j < n_ else 0.0; bp = math.sin(math.pi * min(1.0, on)) * 0.09; side = 0 if g_ == 2 or (g_ == 1 and j < 3) else 1; idx = cnt[side]; cnt[side] += 1; f_ = (idx + 0.5) / (8 if side == 0 else 7)
                q = float(ease((tau - T_['road'] + 0.55 - 0.05 * i) / 1.6)); br_ = 1 + 0.012 * math.sin(1.3 * t + i); c0 = np.array([0.30 + (j - 2) * 0.56, y0 + bp - (1 - a) * 0.3 + 0.010 * math.sin(1.2 * t + 0.8 * i), zc]); c1 = lane(side, f_); c = c0 * (1 - q) + c1 * q + np.array([0, 0.40 * math.sin(math.pi * q), 0]); k = np.arange(2400); rg = k % 3 == 0; an = np.where(rg, (k // 6) * 2 * np.pi / 400, k * 2.3999632); qq = np.where(rg, 1.0, np.sqrt((k + .5) / 2400)); R0 = 0.215 * (1 - 0.35 * q) * br_; P = np.stack([R0 * qq * np.cos(an), np.where(rg & (k % 2 == 0), -0.045 * (1 - 0.6 * q), 0.0), R0 * 0.85 * qq * np.sin(an)], 1)
                road_c = s.CORAL * 0.45 + s.ICE * 0.55 if side == 0 else s.TL * 0.6 + s.ICE * 0.4; col = (s.TL * on + s.ICE * (1 - on)) * (1 - q) + road_c * q; br = a * (1 - 0.85 * B * side) * (np.where(rg, 0.75, 0.14) + on * (1 - q) * np.where(rg, 0.9, 0.62) * (1 + 0.25 * math.sin(2.2 * t + i))); s._put(c + P, col, br * np.where(rg, 1.0, 1.25), np.where(rg, 1.1, 2.6)); s._halo(c, s.TL, on * (1 - q) * (0.45 + 0.9 * math.exp(-max(0, tau - T_[key] - 0.16 * j) * 2)), 64)
            s._say((-1.32, y0, zc), ['SIZE', 'PROOF', 'REACH'][g_], s.WARM, min(1.0, max(0.0, (tau - 0.8 - 0.4 * g_) / 0.5)) * (1 - w('road', 0.6, -0.7)), dy=0.03)
        A = w('road', 3.0, 0.5); B = w('other', 2.4); line = w('road', 1.8, 0.3)
        for side in (0, 1):
            m = 5200; f = (np.arange(m) + .5) / m; P = lane(side, f); sh = 0.75 + 0.5 * np.exp(-((((f - 0.18 * t) % 1) - .5) / 0.05) ** 2)
            for e in (-1, 1): Q = P.copy(); Q[:, 2] += e * 0.21; s._put(Q, s.ICE, 0.50 * line * (f < line * 1.02) * sh * (0.45 + 0.55 * (e < 0)), 1.0)
        nb = 8; h = (tau - T_['which'] + 0.4) / 3.3; go = 0.955 * (1 - (1 - min(1.0, max(0.0, h))) ** 2.0)
        for j in range(nb):
            f = (j + 0.5) / nb; a = float(np.clip(A * (nb + 1.5) - j * 1.05, 0, 1)); pas = math.exp(-((go - f) / 0.05) ** 2) * (h > 0)
            if a > 0.01: c = lane(0, f) + np.array([0, 0.225, 0]); tw = 0.55 * (1 - a) + 0.06 * math.sin(2.6 * t + j * 1.4) * (1 - min(1, max(0, h * 2))); s._cav(c, 0.62, 0.32 + 0.02 * math.sin(j * 2.4), (s.CORAL, (0.95 + 1.2 * pas) * a), 4.0 if j % 3 else 2.0, (0.75 + 0.35 * pas) * a, s.WARM, s.ICE, t + j * 0.3, 3200, a, tw, (1.0 + 0.7 * pas) * a)      # each box is set to its own atom, one after another
        nk = 15
        for j in range(nk):
            a = float(np.clip(B * (nk + 4) - j, 0, 1))
            if a <= 0.01: continue
            p0, p1 = lane(1, (j + 0.04) / nk), lane(1, (j + 0.96) / nk); up = (1 - float(s._sp(a))) * 0.5; pas = math.exp(-((go - (j + .5) / nk) / 0.04) ** 2) * (h > 0); cc = s.TL * 0.6 + s.ICE * 0.4
            for dz, dy, b_ in ((-0.085, 0.10, 1.0), (0.085, 0.10, 0.75), (-0.085, 0.0, 0.7), (0.085, 0.0, 0.4)): s._put(s._ln(p0 + [0, dy + up, dz], p1 + [0, dy + up, dz], 150), cc, a * b_ * (1.2 + 0.8 * pas), 1.05)
            for pe in (p0, p1): s._put(s._path([pe + [0, up, -0.085], pe + [0, up, 0.085], pe + [0, 0.10 + up, 0.085], pe + [0, 0.10 + up, -0.085], pe + [0, up, -0.085]], 130)[0], cc, a * 0.9, 1.0)
            if j % 2 == 0: pm = (p0 + p1) / 2 + np.array([0, 0.05 + up, 0]); s._ball(pm, 0.040, s.CORAL, (1.5 + 1.0 * pas) * a, 420, 1.0); s._halo(pm, s.CORAL, (0.35 + 0.8 * pas) * a, 28)
        fr = w('road', 2.4, 0.4); k = np.arange(1000); rr = np.sqrt((k + .5) / 1000); an = k * 2.3999632 + 0.05 * t; q = np.stack([1.66 + 0.38 * rr * np.cos(an) + 0.02 * s.gau[k, 0], -0.02 + 0.40 * rr * np.sin(an) + 0.02 * s.gau[k, 1], 0.25 + 0.25 * s.gau[k, 2] * (1 - rr)], 1); q[:, 0] += 0.006 * np.sin(1.3 * t + k); q[:, 1] += 0.006 * np.cos(1.1 * t + 2 * k); arr = np.clip((tau - T_['qub'] + 0.7 - 1.3 * rr) / 0.6, 0, 1); lv = fr * (0.35 + 0.25 * np.sin(1.6 * t + k * 2.3)) + 1.35 * arr * (0.75 + 0.25 * np.sin(2.4 * t + k)); s._put(q, s.WARM * 0.6 + s.CORAL * 0.4, lv * 9, 5.0); s._put(q, s.WARM, lv * 10, 2.2)      # a thousand of them, exactly
        s._halo((1.66, -0.02, 0.25), s.WARM, 0.18 * fr + 0.35 * w('qub', 1.0), 150)
        if h > 0:                                              # neither is ahead: two lights, and they stop short together
            for side in (0, 1):
                q = go + 0.012 * math.sin(1.9 * t + (0 if side == 0 else math.pi)) * min(1.0, h); dy = 0.225 if side == 0 else 0.05; c = lane(side, q) + np.array([0, dy, -0.03]); m = 1400; f = np.linspace(max(0, q - 0.20), q, m); s._put(lane(side, f) + np.array([0, dy, -0.03]), s.WARM, 2.6 * np.linspace(0, 1, m) ** 2, 1.6); s._ball(c, 0.045, s.WARM, 2.3, 700, 1.1); s._halo(c, s.WARM, 2.0 * (1 + 0.12 * math.sin(3 * t)), 60)
        s.lab += [(-0.40, 0.30, 0, 'A TUNED BOX FOR EVERY ATOM', s.CORAL * 1.1, w('road', 0.6, 1.4)), (-0.40, -0.185, 0, 'ONLY BARS, AND PATIENCE', s.TL, w('other', 0.6, 0.8)), (1.60, 0.54, 0, 'A THOUSAND QUBITS', s.WARM, w('qub', 0.6))]
        return s._close(cfg)
    # >>> new_kinds_sqagers.py
    # ---- Side quest of 30 Dec 2026, "Who gets better with age?": seven pictures made for it.
    # They are drawn on a sheet the size of the screen (place = pixels, c [960, 540], R 540): a soft painted layer of half-size pixels, in which near things hide far ones, with sharp grains of light on top.
    QPK = np.array([1.0, 0.56, 0.62], 'float32'); QGD = np.array([1.0, 0.72, 0.32], 'float32'); QGN = np.array([0.30, 0.92, 0.66], 'float32'); QIC = np.array([0.62, 0.82, 1.0], 'float32'); QWM = np.array([1.0, 0.84, 0.62], 'float32')
    def _q0(s, cfg, u=0.0, tau=0.0):
        """Start a sheet."""
        if not hasattr(s, '_Q'):
            s._Q = {}; yy, xx = np.mgrid[0:540, 0:960].astype('float32'); s._Q['X'], s._Q['Y'] = xx * 2 + 1, yy * 2 + 1
        s._im = np.zeros((540, 960, 3), 'float32'); s._ql = []; s._qb = None; s.lab = []; s.lsz = 25; s.lmap = {}; s._qT = cfg.get('T', {}); s._qk = float(np.clip((tau / max(u, 1e-6) - tau) / 0.45, 0, 1)) if cfg.get('clear') and u > 0.5 else 1.0; return s._Q
    def _qw(s, key, tau, dur=0.8, lag=0.0): return float(ease((tau - s._qT[key] - lag) / dur))
    def _qp(s, X, Y, col, b=1.0, S=1.0):
        """Grains at pixel places. b is the light of one grain."""
        X = np.atleast_1d(np.asarray(X, 'float32')); Y = np.broadcast_to(np.asarray(Y, 'float32'), X.shape); m = len(X); col = np.asarray(col, 'float32')
        c = (col if col.ndim == 2 else col[None, :]) * np.broadcast_to(np.asarray(b, 'float32'), (m,))[:, None]; s._ql.append((X, Y, c, np.broadcast_to(np.asarray(S, 'float32'), (m,))))
    def _qbase(s, X, Y, col, b=1.0, S=1.0): s._qp(X, Y, col, b, S); s._qb = s._ql.pop()          # the grains that travel from scene to scene: the same number, in the same order, all scene long
    def _qglow(s, x, y, col, b, sig): s._qp([x], [y], col, b * 6.2832 * sig * sig, sig)          # a soft light; b is its brightness at the middle
    def _qline(s, pts, m, col, b=1.0, S=0.9):
        p, f = s._path(np.c_[np.asarray(pts, 'float32'), np.zeros(len(pts))], m); s._qp(p[:, 0], p[:, 1], col, b, S); return p, f
    def _qlab(s, x, y, txt, col, a=1.0, size=None):
        s.lab.append(((x - 960) / 540, (540 - y) / 540, 0.0, txt, np.asarray(col, 'float32'), float(a)))
        if size: s.lmap[txt] = size
    def _qend(s, cfg, thumb=False):
        """Turn the sheet into grains. Everything fades out above the caption band."""
        Q = s._Q; n = s.N; k = 0.373 if thumb else s._qk; s.lab = [q[:5] + (q[5] * s._qk,) for q in s.lab]; sf = 1.32 if not thumb else 1.04; im = s._im; im = im * np.clip((866 - Q['Y']) / 46 if not thumb else (1040 - Q['Y']) / 90, 0, 1)[:, :, None] * k; on = im.sum(2) > 0.006
        X, Y, C, S = [Q['X'][on]], [Q['Y'][on]], [im[on] * 4.0], [np.full(int(on.sum()), (1.12 if not thumb else 0.9) / sf, 'float32')]
        for x, y, c, z in s._ql: X.append(x); Y.append(y); C.append(c * (np.clip((866 - y) / 46 if not thumb else (1040 - y) / 90, 0, 1) * k)[:, None]); S.append(z / sf)
        X = np.concatenate(X); Y = np.concatenate(Y); C = np.concatenate(C).astype('float32'); S = np.concatenate(S).astype('float32'); s.more = (np.stack([(X - 960) / 540, (540 - Y) / 540, 0 * X], 1).astype('float32'), C, S)
        P = np.zeros((n, 3), 'float32'); Cb = np.zeros((n, 3), 'float32'); Sb = np.ones(n, 'float32')
        if s._qb is not None: x, y, c, z = s._qb; m = min(n, len(x)); P[:m, 0] = (x[:m] - 960) / 540; P[:m, 1] = (540 - y[:m]) / 540; Cb[:m] = c[:m] * (np.clip((866 - y[:m]) / 46, 0, 1) * k)[:, None]; Sb[:m] = z[:m] / sf
        return P, Cb, Sb, 0.0, 0.0
    def _qsoft(s, X, Y, col, w, blur=1.1, solid=1.0):
        """Grains laid on as paint, not as light: where they are thick they hide what is behind, and their colours mix instead of burning out."""
        ix = np.floor(X / 2).astype(int); iy = np.floor(Y / 2).astype(int); k = (ix >= 0) & (ix < 960) & (iy >= 0) & (iy < 540) & (w > 0.002)
        if not k.any(): return
        q = iy[k] * 960 + ix[k]; w = np.broadcast_to(w, X.shape)[k]; A = np.bincount(q, w, 518400).reshape(540, 960).astype('float32'); B = np.stack([np.bincount(q, w * col[k, c], 518400) for c in range(3)], -1).reshape(540, 960, 3).astype('float32')
        A, B = cv2.GaussianBlur(A, (0, 0), blur), cv2.GaussianBlur(B, (0, 0), blur); a = (1 - np.exp(-A * solid))[:, :, None]; s._im = s._im * (1 - a) + B / np.maximum(A, 1e-4)[:, :, None] * a
    def _qnoise(s, w, h, cell, seed, octs=4, ax=1.0):
        """Cloudy texture, 0 to 1. ax stretches it sideways."""
        key = ('n', w, h, cell, seed, octs, ax)
        if key not in s._Q:
            rs = np.random.RandomState(seed); a = np.zeros((h, w), 'float32'); tot = 0
            for o in range(octs):
                c = max(1.5, cell / 2 ** o); g = rs.rand(int(h / c) + 3, int(w / (c * ax)) + 3).astype('float32'); a += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * 0.55 ** o; tot += 0.55 ** o
            a /= tot; s._Q[key] = np.clip((a - 0.5) * 1.9 + 0.5, 0, 1)
        return s._Q[key]
    def _qtree(s, seed, H, x0, y0, wide, spread=1.0, dep=7):
        """One bare tree, H pixels tall, its foot at x0, y0. Gives the grains of the wood and the places where leaves sit."""
        rs = np.random.RandomState(seed); W_, tips = [], []; st = [(0.0, 0.0, 90 + rs.uniform(-4, 4), 0.27, 0.026, 0, 0.0, -1)]
        while st:
            x, y, an, L, r, d, dist, bough = st.pop(); ns = 5 if d < 3 else 3; bend = rs.uniform(-7, 7)
            for j in range(ns):
                an += bend / ns * 2 + rs.uniform(-6, 6) + (90 - an) * (0.09 if d > 1 else 0.04); a = math.radians(an); x1, y1 = x + math.cos(a) * L / ns, y + math.sin(a) * L / ns; r1 = r * (1 - 0.30 / ns)
                W_.append((x, y, x1, y1, r * (1.5 if d == 0 and j == 0 else 1), r1, d, dist, bough)); x, y, r = x1, y1, r1; dist += L / ns
                if d >= dep - 2: tips.append((x, y, dist, bough))
            if d < dep:
                nc = 2 if rs.rand() < 0.62 or d == 0 else 3; off = rs.uniform(22, 38) * spread
                for c in range(nc): q = (c / (nc - 1) - 0.5) * 2; st.append((x, y, an + q * off + rs.uniform(-7, 7), L * rs.uniform(0.70, 0.90), r * rs.uniform(0.62, 0.76), d + 1, dist, bough if d != 1 else (0 if bough < 0 else bough) + c + int(1000 * (x + 3)) * 10))
        W_ = np.array(W_, 'float32'); tips = np.array(tips, 'float32'); mid = float(np.percentile(tips[:, 0], [4, 96]).mean()) * 0.6; hw = float(np.diff(np.percentile(tips[:, 0], [4, 96]))[0]) / 2
        gx = lambda x, y: (x - mid * np.clip(y / 0.5, 0, 1)) * (1 - (1 - min(1.0, wide / 2 / H * W_[:, 3].max() / hw)) * np.clip((y - 0.18) / 0.25, 0, 1)); W_[:, 0], W_[:, 2], tips[:, 0] = gx(W_[:, 0], W_[:, 1]), gx(W_[:, 2], W_[:, 3]), gx(tips[:, 0], tips[:, 1]); top = max(W_[:, 3].max(), 1e-3); k = H / top; ln = np.hypot(W_[:, 2] - W_[:, 0], W_[:, 3] - W_[:, 1]) * k; rad = (W_[:, 4] + W_[:, 5]) / 2 * k; m = np.maximum(2, (ln * np.maximum(1.2, 2 * rad) * 0.8)).astype(int); i = np.repeat(np.arange(len(W_)), m)
        f = rs.rand(len(i)).astype('float32'); v = rs.uniform(-1, 1, len(i)).astype('float32'); dx, dy = (W_[i, 2] - W_[i, 0]), (W_[i, 3] - W_[i, 1]); q = np.hypot(dx, dy) + 1e-9; nx, ny = -dy / q, dx / q; R_ = np.maximum(0.45, (W_[i, 4] + (W_[i, 5] - W_[i, 4]) * f) * k)
        X = (W_[i, 0] + dx * f) * k + nx * v * R_; Y = (W_[i, 1] + dy * f) * k + ny * v * R_; sh = 0.30 + 0.95 * np.clip(v * (nx * -0.75 + ny * 0.55), 0, 1) + 0.18 * np.abs(v) ** 3 + 0.12 * rs.rand(len(i)); sh *= np.where(R_ < 0.8, 0.62, 1.0)
        return dict(X=(x0 + X * 1.0).astype('float32'), Y=(y0 - Y).astype('float32'), sh=sh.astype('float32'), h=(Y / H).astype('float32'), d=W_[i, 6], S=np.where(R_ < 0.8, 0.8, 1.0).astype('float32'), tx=(x0 + tips[:, 0] * k).astype('float32'), ty=(y0 - tips[:, 1] * k).astype('float32'), tb=tips[:, 3])
    def _qthumb(s, cfg, t):
        """For the thumbnail only: one great tree, its crown a brain in leaf, blossom and gold, and one person looking up at it."""
        Q = s._q0(cfg); X, Y = Q['X'], Q['Y']; bx, by, Wb = 985.0, 402.0, 470; rgb, al, band, sp, G = s._qbrain(Wb); L = rgb.sum(2); h, w_ = al.shape; rs = np.random.RandomState(3); gy = np.mgrid[0:h, 0:w_][0]; ys, xs = np.nonzero((al > 0.5) & (gy < h * 0.80)); kp = rs.rand(len(xs)) < np.clip(0.2 + 0.95 * G[ys, xs], 0, 1); xs, ys = xs[kp], ys[kp]; i = rs.randint(0, len(xs), 70000)
        px = (xs[i] + rs.rand(70000) - w_ / 2) * 2 + rs.normal(0, 2.4, 70000); py = (ys[i] + rs.rand(70000) - h * 0.435) * 2 + rs.normal(0, 2.4, 70000); r1, r2 = rs.rand(70000), rs.rand(70000); f = np.clip((px / 470 + 1) / 2 + 0.16 * (r1 - 0.5) + 0.05 * np.sin(py * 0.02), 0, 1); pal = np.stack([np.interp(f, [0, 0.30, 0.46, 0.68, 0.82, 1], [a, a, b, b, c, c]) for a, b, c in zip(s.QGN, s.QPK, s.QGD)], 1); b = (0.10 + 1.2 * L[ys[i], xs[i]] / 1.7) * (0.55 + 0.8 * r2) * 1.25
        n1 = s._qnoise(960, 540, 170, 91, 5, 2.4); hill = 925 - 40 * np.exp(-((X - bx) / 620) ** 2); s._im += (np.exp(-((X - bx) / 760) ** 2 - ((Y - 420) / 520) ** 2) * (0.35 + 0.8 * n1) * (Y < hill))[..., None] * np.array([0.05, 0.13, 0.22], 'float32') + (np.exp(-np.clip(Y - hill, 0, None) / 70) * (Y >= hill) * np.exp(-((X - bx) / 620) ** 2) * (0.4 + 0.8 * s._qnoise(960, 540, 26, 92, 4, 5.0)))[..., None] * (np.array([0.06, 0.20, 0.18], 'float32') + s.QGD * 0.10)
        s._im *= (np.clip(X / 420, 0, 1) ** 1.5 * np.clip(Y / 260, 0, 1) ** 1.5)[..., None]
        tr = s._qtree(41, 660, bx + 85, 915, 700, 1.0, 7); s._qsoft(tr['X'], tr['Y'], (np.array([0.50, 0.62, 0.72], 'float32')[None] + s.QWM[None] * 0.2) * tr['sh'][:, None], np.where(tr['S'] < 0.9, 0.3, 0.8), 0.62, 1.6); s._qsoft(bx + px, by + py, pal * b[:, None], 0.75 * np.clip(0.3 + G[ys[i], xs[i]], 0, 1), 1.1, 1.3); on = r2 > 0.66; s._qp(bx + px[on], by + py[on], pal[on] * 0.65 + 0.35, b[on] * 2.2, 1.3); s._qglow(bx, by, s.QPK * 0.5 + s.QGD * 0.5, 0.05, 340)
        body = s._qbody(s._qjoints('stand', 0.4, wear=1, hair=1), 132); s._qstand(body, 618, 936, s.QWM, lx=0.7, ly=0.5, amb=0.22, dif=0.95, rim=0.9, rcol=s.QGD); s._qp(bx + rs.normal(-60, 330, 60), rs.uniform(600, 900, 60), s.QPK * 0.7 + s.QGD * 0.3, 60, 3.0); s._qbase([bx], [by], s.QWM, 0.0, 1.0); s.lab = []; return s._qend(cfg, True)
    def k_latebloom(s, cfg, u, tau, t):
        """Twenty trees, one for each person in twenty. The year turns and their leaves go, all but one. Nine blossom; a gust of luck takes the blossom from most; then every tree opens one late bough of gold, and the light finds the one that never lost its leaves."""
        if cfg.get('thumb'): return s._qthumb(cfg, t)
        Q = s._q0(cfg, u, tau); th = cfg.get('thumb', 0); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT
        if 'lb' not in Q:
            rs = np.random.RandomState(30); L = []
            back = [(90 + 174 * k, 672 - 20 * math.sin(math.pi * k / 10), [226, 250, 236, 258, 240, 262, 238, 256, 232, 250, 228][k]) for k in range(11)]
            front = [(112 + 212 * k, 806 + 8 * (k % 2), [272, 292, 278, 300, 288, 300, 276, 292, 270][k]) for k in range(9)]
            for j, (x, y, h) in enumerate(back + front): L.append(s._qtree(100 + 7 * j, h, x, y, 158 if j < 11 else 196, 0.95, 6 if j < 11 else 7))
            Q['lbf'] = [(x, y, h) for x, y, h in back + front]; bl = [1, 3, 6, 8, 11, 12, 14, 16, 18]; keep = [14, 16]; ev = 15; F = []; W_ = []
            for j, d in enumerate(L):
                x0_ = Q['lbf'][j][0]; near = j >= 11; m = 1300 if not near else 3300; i = rs.randint(0, len(d['tx']), m); sg = 5.2 if near else 3.4; q = rs.rand(m); bs = np.unique(d['tb']); lb = (d['tx'] > x0_ - 12) if j == 13 else d['tb'] == bs[np.argmax([d['tx'][d['tb'] == b].max() if j % 2 else -d['tx'][d['tb'] == b].min() for b in bs])]
                F.append(np.stack([d['tx'][i] + rs.normal(0, sg, m), d['ty'][i] + rs.normal(0, sg, m), np.full(m, j), q, lb[i], rs.rand(m), rs.rand(m), np.full(m, near)], 1)); W_.append(np.stack([d['X'], d['Y'], d['sh'], np.full(len(d['X']), j), d['h'], d['S'], np.full(len(d['X']), near)], 1))
            F = np.concatenate(F).astype('float32'); W_ = np.concatenate(W_).astype('float32'); F = F[rs.permutation(len(F))]; Q['lb'] = (F, W_[rs.permutation(len(W_))], bl, keep, ev)
        F, W_, bl, keep, ev = Q['lb']; X, Y = Q['X'], Q['Y']; feet = Q['lbf']
        fall = float(np.clip((tau - T['after'] + 0.3) / 2.2, 0, 1)); half = T['half']; luck = T['luck']; late = w('late', 1.6, -0.5); rare = w('rare', 1.6, -0.2); three = w('three', 0.8, -0.1)
        sway = lambda x, h, k: (np.sin(0.9 * t + x * 0.011) * 1.6 + np.sin(2.1 * t + x * 0.03) * 0.7) * h * k; g_ = float(np.exp(-((tau - luck - 0.4) / 0.9) ** 2)); gust = 9 * g_
        # sky, hill and mist
        n1 = s._qnoise(960, 540, 150, 3, 5, 2.2); hill = 676 - 22 * np.exp(-((X - 960) / 620) ** 2) + 6 * np.sin(X * 0.006 + 1); sky = np.exp(-((hill - Y) / 170).clip(0) ** 1.1) * np.clip((hill - Y) / 4 + 1, 0, 1); dusk = 1 - 0.35 * fall
        s._im += (sky * (0.35 + 0.9 * n1))[:, :, None] * (np.array([0.05, 0.15, 0.24], 'float32') * dusk + np.array([0.20, 0.10, 0.09], 'float32') * (0.25 + 0.5 * three))
        gr = s._qnoise(960, 540, 26, 5, 4, 5.0); fl = np.clip((Y - hill) / 6, 0, 1) * np.exp(-((Y - hill) / 120).clip(0)); s._im += (fl * (0.25 + 0.9 * gr))[:, :, None] * np.array([0.05, 0.17, 0.17], 'float32')
        if not th: s._im *= np.clip((Y - 262) / 70, 0, 1)[:, :, None]
        # what each tree carries now
        j = F[:, 2].astype(int); near = F[:, 7]; r1, r2 = F[:, 5], F[:, 6]; x, y, _, _ = F[:, 0].copy(), F[:, 1].copy(), 0, 0; H0 = np.array([f[2] for f in feet], 'float32')[j]; hh = np.clip((np.array([f[1] for f in feet], 'float32')[j] - y) / H0, 0, 1); x += sway(x, hh, 1.0) + gust * hh * (0.6 + near * 0.6)
        isb = np.isin(j, bl); kp = np.isin(j, keep); e = j == ev; col = np.zeros((len(F), 3), 'float32'); br = np.zeros(len(F), 'float32'); lit = 0.45 + 0.75 * r2; crown = 0.55 + 0.75 * hh
        td = T['after'] - 0.3 + 1.5 * x / 1920 + 1.4 * F[:, 3]; dt = np.clip(tau - td, 0, None) * ~e; turn = np.clip(dt / 0.7, 0, 1) if not th else 1.0 * ~e; sum_ = np.where(e, 1.0, np.clip(1 - (dt - 0.5) / 1.5, 0, 1)); fx = np.where(dt > 0.5, (dt - 0.5), 0)       # the leaves turn, let go and drift down
        if th: sum_ = e * 1.0
        c1 = s.QGN[None] * (1 - turn)[:, None] + np.array([0.95, 0.52, 0.26], 'float32')[None] * np.asarray(turn)[:, None]; b1 = sum_ * lit * crown * np.where(e, 1.0 + 1.0 * rare, 0.95)
        xl, yl = x + fx * (34 + 40 * r1) + 9 * np.sin(3 * fx + 6 * r2) * (fx > 0), y + 60 * fx + 26 * fx ** 2 * 0.6
        order = {b: i for i, b in enumerate([12, 3, 16, 8, 1, 14, 6, 18, 11])}; tb = np.array([half - 0.45 + 0.19 * order.get(q, 0) for q in range(20)], 'float32')[j]; op = np.where(isb, np.clip((tau - tb - 0.7 * r1) / 0.6, 0, 1), 0.0) if not th else isb * 1.0
        blow = np.where(isb & (~kp | (F[:, 3] < 0.12)) & (F[:, 3] < 0.93), 1.0, 0.0); tg = luck - 0.85 + 0.6 * x / 1920 + 0.8 * r2; dg = np.clip(tau - tg, 0, None) * blow * (not th); xb = x + 190 * dg + 90 * dg ** 2 + 16 * np.sin(5 * dg + 7 * r1) * (dg > 0); yb = y - 26 * dg * np.sin(2.2 * dg + 6 * r1) + 42 * dg ** 2 * r2; b2 = op * np.clip(1 - dg / 1.9, 0, 1) * lit * crown * 1.55 * (1 + 0.5 * three * kp)
        gb = (F[:, 4] > 0.5) & ~e; og = late * np.clip((late * 1.6 - r1 * 0.6), 0, 1) * gb * (F[:, 3] < 0.92); b3 = og * lit * 1.9 * (0.9 + 0.1 * np.sin(2 * t + 7 * r1)) * (1 - 0.15 * rare * (1 - three)); b2 = b2 * (1 - np.clip(og * 1.5, 0, 1))
        sz = np.where(near > 0.5, 1.9, 1.35); amp = sz ** 2 * 1.35; dimk = np.where(near > 0.5, 1.0, 0.72); pick = np.argmax(np.stack([b1, b2, b3]), 0)
        if th: b3 = b3 * 0 + gb * (F[:, 3] < 0.6) * lit * 1.2
        # shaded as round crowns: light from the upper left, dusk below
        cx = np.array([f[0] for f in feet], 'float32')[j]; cw = np.where(near > 0.5, 98, 79); vol = np.clip(0.62 - 0.34 * (F[:, 0] - cx) / cw + 0.75 * (hh - 0.62) / 0.38, 0.16, 1.35) * (0.55 + 0.9 * r2)
        pk = s.QPK[None] * (0.75 + 0.25 * r1[:, None]) + 0.22 * (r1[:, None] > 0.6); parts = [(xl, yl, c1, b1 / lit / crown), (x, y, np.repeat(s.QGD[None], len(F), 0), b3 / lit), (xb, yb, pk, b2 / lit / crown)]
        for nr in (0, 1):
            m = near == nr; mw = W_[:, 6] == nr; jw = W_[:, 3].astype(int); hot = np.zeros(20, 'float32'); hot[ev] = 0.9 * rare; hot[keep] = 0.4 * three; xw = W_[:, 0] + sway(W_[:, 0], W_[:, 4], 1.0) + gust * W_[:, 4] * (0.6 + W_[:, 6] * 0.6)
            cw_ = (np.array([0.42, 0.62, 0.78], 'float32')[None] * (1 + hot[jw])[:, None] + s.QWM[None] * (0.10 + 0.5 * hot[jw])[:, None]) * (W_[:, 2] * (0.85 if nr else 0.42))[:, None]
            s._qsoft(xw[mw], W_[mw, 1], cw_[mw], np.where(W_[mw, 5] < 0.9, 0.34, 0.8), 0.62, 1.6)
            for X_, Y_, C_, B_ in parts:
                on = m & (B_ > 0.02)
                if on.any(): s._qsoft(X_[on], Y_[on], C_[on] * (np.minimum(vol[on], 1.15) * (0.62 if nr else 0.36) * np.clip(B_[on], 0.5, 1.7))[:, None], np.clip(B_[on], 0, 1) * (1.5 if nr else 1.15), 1.25 if nr else 1.0, 1.5)
        for X_, Y_, C_, B_ in parts: on = (F[:, 6] > 0.72) & (B_ > 0.02); s._qp(X_[on], Y_[on], C_[on] * 0.7 + 0.3, B_[on] * np.minimum(vol[on], 1.1) * np.where(near[on] > 0.5, 1.25, 0.55), np.where(near[on] > 0.5, 1.1, 0.9))
        nb = min(s.N, len(W_)); s._qbase(xw[:nb], W_[:nb, 1], cw_[:nb], np.where(W_[:nb, 4] < 0.45, 0.5, 0.16), W_[:nb, 5])
        # light that falls on the grass
        for k, (fx_, fy_, fh) in enumerate(feet):
            nr = k >= 11; c_, b_ = None, 0
            if k in bl: o = float(np.clip((tau - half - 0.19 * order[k]) / 0.9, 0, 1)) * (1 if k in keep else 1 - 0.85 * float(np.clip((tau - luck) / 1.4, 0, 1))); c_, b_ = s.QPK, 0.16 * (o if not th else 1)
            if k == ev: c_, b_ = s.QGN, 0.10 + 0.16 * rare
            if b_ > 0.004: q = np.exp(-((X - fx_) / (fh * 0.42)) ** 2 - ((Y - fy_ - 6) / (26 if nr else 13)) ** 2); s._im += (q * b_ * (0.5 + gr))[:, :, None] * c_; s._qglow(fx_, fy_ - fh * 0.62, c_, b_ * 0.5, fh * 0.30)
        if not th:
            s._qlab(960, 818, 'ONE TREE = ONE PERSON IN TWENTY', s.QIC, w('yale', 0.8) * (1 - w('late', 0.8, -0.8)))
            for i_, (k, nm, c_) in enumerate(((13, '1', s.QGD), (14, '2', s.QPK * 0.7 + 0.3), (ev, '3', s.QGN))): a_ = w('three', 0.32, -0.30 + 0.24 * i_); s._qlab(feet[k][0], feet[k][1] - feet[k][2] - 92 + 14 * (1 - a_), nm, c_, a_, 54); s._qglow(feet[k][0], feet[k][1] - feet[k][2] * 0.66, c_, 0.10 * a_, 84)
        return s._qend(cfg, th)
    # ---- people: rounded bodies lit like small sculptures, never outlines
    def _qjoints(s, pose, ph=0.0, k=1.0, wear=0, hair=0):
        """Joints of a body one unit tall (x forward or right, y up, feet at 0) as a list of rounded limbs: x0, y0, r0, x1, y1, r1."""
        sn, cs = math.sin, math.cos; L = []
        def limb(hx, hy, a, b, l1, l2, r0, r1, r2, z=1.0):                    # a = angle of the upper part from straight down, b = bend of the lower part
            kx, ky = hx + l1 * sn(a), hy - l1 * cs(a); ex, ey = kx + l2 * sn(a + b), ky - l2 * cs(a + b); L.append((hx, hy, r0, kx, ky, r1, z)); L.append((kx, ky, r1, ex, ey, r2, z)); return ex, ey
        if pose == 'walk':
            A = 0.46 * k; bob = 0.012 * cs(2 * ph); hy = 0.515 + bob; ln = 0.05 * k
            for q, z in ((ph + math.pi, 0.72), (ph, 1.0)):
                a = A * sn(q); bend = -(0.10 + 0.85 * k * max(0.0, cs(q)) ** 1.5 * 0.75); ex, ey = limb(0, hy, a + 0.05, bend, 0.245, 0.235, 0.058, 0.040, 0.026, z); L.append((ex, ey + 0.004, 0.022, ex + 0.052, ey - 0.006 + 0.03 * max(0, a), 0.016, z))
            sx, sy = ln, 0.79 + bob; L.append((sx * 0.7, sy - 0.10, 0.080, 0.0 - 0.012 * wear, (0.36 if wear == 0 else 0.20) + bob, 0.094 + 0.034 * wear, 0.95, (0.39 if wear == 0 else 0.25) + bob)) if wear < 2 else None; limb(sx, sy, -A * 0.85 * sn(ph + math.pi), 0.42, 0.155, 0.145, 0.034, 0.027, 0.020, 0.7); L.append((0, hy + 0.01, 0.074, sx * 0.8, sy - 0.05, 0.082, 1.0)); L.append((sx * 0.8, sy - 0.04, 0.076, sx, sy, 0.052, 1.0)); L.append((sx, sy + 0.02, 0.030, sx + 0.012, sy + 0.08, 0.028, 1.0)); L.append((sx + 0.018, 0.925 + bob, 0.050, sx + 0.024, 0.948 + bob, 0.052, 1.0)); L.append([(sx, 0.955 + bob, 0.050, sx + 0.004, 0.96 + bob, 0.050, 1.0), (sx - 0.030, 0.965 + bob, 0.034, sx - 0.046, 0.972 + bob, 0.030, 1.0), (sx - 0.006, 0.95 + bob, 0.054, sx - 0.014, 0.885 + bob, 0.034, 1.0)][hair]); limb(sx, sy, -A * 0.85 * sn(ph), 0.42, 0.155, 0.145, 0.036, 0.028, 0.021, 1.15)
        else:
            sw = 0.006 * sn(ph); hw, sh = 0.040, 0.090; P = dict(stand=((0.17, -0.10), (-0.17, 0.10)), hold=((0.62, 0.10), (-0.62, -0.10)), up=((2.65, 0.25), (-2.65, -0.25)), wave=((0.12, 0.08), (-2.35, -0.55)), left=((0.12, 0.08), (-1.05, -0.10)), right=((1.05, 0.10), (-0.12, -0.08)), reach=((1.75 + 0.9 * sn(ph), 0.15), (-1.75 - 0.9 * sn(ph), -0.15)))[pose]
            for sg in (-1, 1): L.append((sg * hw, 0.50, 0.052, sg * (hw + 0.002), 0.27, 0.037, 1.0)); L.append((sg * (hw + 0.004), 0.27, 0.038, sg * (hw + 0.006), 0.04, 0.025, 1.0)); L.append((sg * (hw + 0.006), 0.026, 0.024, sg * (hw + 0.022), 0.016, 0.018, 1.0))
            L.append((sw * 0.5, 0.60, 0.078, sw, 0.71, 0.086, 1.0)); L.append((sw * 0.5, 0.62, 0.080, 0, (0.30, 0.02, 0.52)[wear], (0.102, 0.150, 0.080)[wear], 1.0, (0.36, 0.16, 0)[wear])); L.append((sw, 0.805, 0.040, sw - sh * 0.86, 0.752, 0.037, 1.0)); L.append((sw, 0.805, 0.040, sw + sh * 0.86, 0.752, 0.037, 1.0)); L.append((sw, 0.80, 0.030, sw, 0.87, 0.026, 1.0)); L.append((sw, 0.920, 0.047, sw, 0.945, 0.053, 1.0)); L.append([(sw, 0.955, 0.050, sw + 0.004, 0.96, 0.050, 1.0), (sw + 0.012, 1.018, 0.026, sw + 0.018, 1.022, 0.026, 1.0), (sw - 0.022, 0.945, 0.048, sw - 0.030, 0.88, 0.030, 0.9)][hair]); L.append((sw + 0.022, 0.945, 0.048, sw + 0.030, 0.88, 0.030, 0.9)) if hair == 2 else None
            for (a, b), sg in zip(P, (1, -1)): limb(sw + sg * sh * 0.96, 0.752, a, b, 0.16, 0.15, 0.033, 0.027, 0.020, 1.1)
        return [q for q in L if q]
    def _qbody(s, limbs, H, key=None, wide=0.75, up=1.12):
        """A body H half-size pixels tall as (how solid, how it faces) on a small sheet; its feet stand at the middle of the bottom edge, 0.08 H up."""
        if key is not None and ('b', key, H) in s._Q: return s._Q[('b', key, H)]
        h, w = int(H * (up + 0.08)) + 4, int(H * wide * 2) + 4; yy, xx = np.mgrid[0:h, 0:w].astype('float32'); xx = (xx - w / 2 + 0.5) / H; yy = (h - H * 0.08 - yy - 0.5) / H; Z = np.zeros((h, w), 'float32'); Dm = np.zeros((h, w), 'float32')
        for x0, y0, r0, x1, y1, r1, z, *cut in limbs:
            dx, dy = x1 - x0, y1 - y0; q = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); r = r0 + (r1 - r0) * q; d = np.hypot(xx - x0 - dx * q, yy - y0 - dy * q); d = np.where(yy < cut[0], 9.0, d) if cut else d; Dm += np.exp(np.clip((r - d) / 0.0075, -30, 14)); Z += np.where(d < r, np.maximum(np.sqrt(np.maximum(r * r - d * d, 0)) + (z - 1) * 0.10 + 0.02, 0) ** 5, 0)      # limbs melt into one another, so it reads as one clothed body
        Dm = -0.0075 * np.log(Dm + 1e-12); Z = Z ** 0.2; al = np.clip(0.5 - Dm * H, 0, 1); cloth = np.clip((0.66 - yy) / 0.25, 0, 1) * np.clip((yy - 0.10) / 0.05, 0, 1) * np.clip(Z / 0.05, 0, 1); Z = Z + (0.0034 * np.sin(xx * 92 + 7 * yy + 2.2 * np.sin(9 * yy)) * cloth if H > 70 else 0); Zs = cv2.GaussianBlur(np.maximum(Z, -0.02), (0, 0), max(0.7, H * 0.013)); gy, gx = np.gradient(Zs * H); q = np.sqrt(gx * gx + gy * gy + 0.35); N = np.stack([-gx / q, gy / q, 0.592 / q], -1).astype('float32'); out = (al.astype('float32'), N)
        if key is not None: s._Q[('b', key, H)] = out
        return out
    def _qstand(s, body, X, Y, col, lx=-0.6, ly=0.5, lz=0.6, amb=0.16, dif=0.9, rim=0.5, rcol=None, a=1.0, flip=False, sil=None):
        """Put a body on the sheet with its feet at X, Y (pixels), hiding what is behind it."""
        al, N = body; h, w = al.shape; H = h / 1.2; x0, y0 = int(round(X / 2 - w / 2)), int(round(Y / 2 - h + (h - 4) / 1.2 * 0.08))
        if flip: al = al[:, ::-1]; N = N[:, ::-1] * np.array([-1, 1, 1], 'float32')
        a0, a1, b0, b1 = max(0, y0), min(540, y0 + h), max(0, x0), min(960, x0 + w)
        if a1 <= a0 or b1 <= b0: return
        sl = (slice(a0 - y0, a1 - y0), slice(b0 - x0, b1 - x0)); al = al[sl] * a; N = N[sl]; q = math.sqrt(lx * lx + ly * ly + lz * lz); d = np.clip((N[..., 0] * lx + N[..., 1] * ly + N[..., 2] * lz) / q, 0, 1); r_ = np.clip(1 - N[..., 2], 0, 1) ** 2 * np.clip(0.4 + N[..., 1] * 0.8 + N[..., 0] * lx * 0.6, 0, 1.4)
        rgb = np.asarray(col, 'float32') * (amb + dif * d)[..., None] + np.asarray(col if rcol is None else rcol, 'float32') * (rim * r_)[..., None]; s._im[a0:a1, b0:b1] = s._im[a0:a1, b0:b1] * (1 - al[..., None]) + rgb * al[..., None]
    def _qtext(s, txt, size, step=1.0):
        """Words made of fine grains, sharp at full size; places counted from the middle of the word."""
        key = ('t', txt, size, step)
        if key not in s._Q:
            f = s.serif(size); w = int(f.getlength(txt)) + 12; im = Image.new('L', (w, int(size * 1.6)), 0); ImageDraw.Draw(im).text((6, 4), txt, font=f, fill=255); a = np.asarray(im, 'float32') / 255; ys, xs = np.nonzero(a > 0.12); s._Q[key] = (xs - w / 2.0, ys - size * 0.75, a[ys, xs])
        return s._Q[key]
    def _qhead(s, cx, cy, R_, ex_, lx, a, turn=0.0):
        """A sculpted head, R_ pixels from middle to crown. ex_ = smile, mouth open, brow slant, brow lift."""
        sm, op, bs, bl = ex_; m = int(R_ * 1.5); yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype('float32'); X0 = xx / R_; y = -yy / R_; G = lambda x0, y0, sx, sy: np.exp(-((x - x0) / sx) ** 2 - ((y - y0) / sy) ** 2)
        wd = 0.72 * np.where(y > 0, 1.0, 1 - 0.34 * np.clip(-y, 0, 1.05) ** 1.7); r2 = (X0 / wd) ** 2 + (y / 1.0) ** 2; ins = np.clip((1 - np.sqrt(r2)) * R_ * 0.72 + 0.5, 0, 1); z = 0.78 * np.sqrt(np.clip(1 - r2, 0, 1)); x = X0 - (turn + 0.10) * z * 0.9; ax_ = np.abs(x)
        z = z - 0.150 * (G(0.27, 0.13, 0.155, 0.105) + G(-0.27, 0.13, 0.155, 0.105)) + 0.085 * (G(0.27, 0.105, 0.105, 0.062) + G(-0.27, 0.105, 0.105, 0.062)) + 0.075 * np.exp(-((y - (0.29 + 0.07 * bl + bs * 0.16 * (ax_ - 0.27))) / 0.050) ** 2) * np.exp(-((ax_ - 0.27) / 0.20) ** 4)
        nl = np.clip((0.26 - y) / 0.44, 0, 1); z = z + (0.045 + 0.155 * nl ** 1.3) * np.exp(-(x / (0.050 + 0.045 * nl)) ** 2) * np.clip((y + 0.24) / 0.07, 0, 1) * np.clip((0.40 - y) / 0.2, 0, 1) + 0.05 * (G(0.085, -0.16, 0.05, 0.05) + G(-0.085, -0.16, 0.05, 0.05))
        my = -0.47 + sm * (0.62 * x ** 2 - 0.035); hw = 0.235 + 0.05 * max(0, sm) - 0.075 * op; mk = np.exp(-(x / hw) ** 4); gp = 0.115 * op; z = z + 0.060 * mk * (np.exp(-((y - my - 0.050 - gp) / 0.040) ** 2) + 1.15 * np.exp(-((y - my + 0.055 + gp) / 0.045) ** 2)) - (0.040 + 0.16 * op) * mk * np.exp(-((y - my) / (0.020 + gp * 0.9)) ** 2) + 0.075 * max(0, sm) * (G(0.37, -0.20, 0.13, 0.12) + G(-0.37, -0.20, 0.13, 0.12)) + 0.05 * G(0, -0.80, 0.16, 0.12)
        gy, gx = np.gradient(cv2.GaussianBlur(z * R_, (0, 0), max(0.7, R_ * 0.012))); q = np.sqrt(gx * gx + gy * gy + 1); N = np.stack([-gx / q, gy / q, 1 / q], -1); L = np.array([np.clip(lx, -0.85, 0.85), 0.45, 0.62], 'float32'); L /= np.linalg.norm(L); d = np.clip(N @ L, 0, 1); L2 = np.array([-0.62 if lx > 0 else 0.62, 0.55, 0.25], 'float32'); d2 = np.clip(N @ (L2 / np.linalg.norm(L2)), 0, 1) ** 2; rim = np.clip(1 - N[..., 2], 0, 1) ** 2
        lid = np.exp(-((y - (0.095 - 0.35 * (ax_ - 0.27) ** 2 - 0.02 * op)) / (0.013 + 0.026 * op)) ** 2) * np.exp(-((ax_ - 0.27) / 0.115) ** 4); hole = mk * np.exp(-((y - my) / (0.014 + gp * 0.8)) ** 4) * (0.6 + 0.4 * op)
        rgb = s.QWM * (0.05 + 0.80 * d ** 1.25)[..., None] + s.QIC * (0.34 * d2 + 0.30 * rim)[..., None]; rgb = rgb * (1 - 0.78 * np.clip(lid + hole, 0, 1))[..., None]; al = ins * a * np.clip((y + 1.02) / 0.10, 0, 1)
        nk = np.clip((0.33 + 0.5 * np.clip(-y - 1.02, 0, 1) ** 1.5 - np.abs(X0)) * R_ * 0.5, 0, 1) * (y < -0.70) * np.clip((y + 1.28) / 0.22, 0, 1) * a; nc = np.clip(0.30 + 0.5 * X0 * np.sign(lx) / 0.33 * 0.5, 0.06, 1); rgb = rgb * al[..., None] + (s.QWM * 0.42 * nc[..., None]) * (nk * (1 - al))[..., None]; al = al + nk * (1 - al)
        hs = cv2.resize(al.astype('float32'), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); s._qput(np.zeros(hs.shape + (3,), 'float32'), hs, cx, cy); on = al > 0.02; s._qp(cx + xx[on], cy + yy[on], rgb[on], 1.0, 0.72)
    def k_lifepeaks(s, cfg, u, tau, t):
        """A mountain range whose sideways place is age, from ten to eighty. A low sun travels along behind it and lights each summit in its turn: speed, digits, the long plateau of faces, and words, last. Then the people who were tested: a different one at every age."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; ax = lambda a: 95 + (a - 10) * 24.0; X, Y = Q['X'], Q['Y']
        if 'hm' not in Q:
            nx, nz = 3000, 900; wx = np.linspace(-1500, 3400, nx, dtype='float32')[None, :]; zz = np.linspace(0.62, 3.2, nz, dtype='float32')[:, None]; dz = (zz - 1) * 1150; n1 = s._qnoise(nx, nz, 325, 11, 5, 0.6); n3 = s._qnoise(nx, nz, 225, 13, 5, 0.7); rg2 = 1 - np.abs(2 * n3 - 1); rg = np.zeros((nz, nx), 'float32'); w_ = 1.0
            for o, cell in enumerate((74, 40, 21, 11, 6)): a_ = 1 - np.abs(2 * s._qnoise(nx, nz, cell, 40 + o, 1, 0.75) - 1); a_ = a_ ** 2 * w_; rg += a_ * 0.54 ** o; w_ = np.clip(a_ * 1.6, 0.25, 1)
            rg = np.clip(rg / 1.55, 0, 1.15); n2 = s._qnoise(nx, nz, 60, 12, 5, 0.7)
            wob = 34 * (n1 - 0.5); h = 9 * n1 + 10 * n2; env = np.zeros((nz, nx), 'float32')
            for a, r, A, sharp in ((18.6, 200, 1.0, 1.12), (22.6, 165, 0.90, 1.1), (65, 270, 1.0, 1.1)): d = np.hypot((wx - ax(a) + wob * np.clip(np.abs(wx - ax(a)) / 60, 0, 1)) * (1.0 if a < 30 else 0.95), dz * 0.9 + wob * 0.3); e = np.clip(1 - d / r, 0, 1) ** sharp * A; env = np.maximum(env, e)
            d = np.hypot(np.maximum(0, np.abs(wx - ax(50)) - 10 * 24.0 + 26), np.maximum(0, np.abs(dz) - 30)); env = np.maximum(env, 0.93 * np.clip(1.10 - d / 165, 0, 1) ** 1.25)
            top = np.clip((env - 0.86) / 0.08, 0, 1); far = np.clip((zz - 1.45) / 0.5, 0, 1); h = h + env * 246 * (1 - 0.40 * (1 - rg) * (1 - np.clip(env, 0, 1) ** 2.2) * (1 - 0.95 * np.clip((env - 0.80) / 0.1, 0, 1)) * np.clip(env * 4, 0, 1)) + 26 * (rg - 0.45) * np.clip(env * 2.5, 0, 1) * (1 - top) + far * (92 * rg2 ** 1.6 * (0.5 + n1) * (0.72 + 0.4 * rg) + 24); gx = np.gradient(h, axis=1) / (4900.0 / nx); gz = np.gradient(h, axis=0) / (2.58 * 1150 / nz); q = np.sqrt(gx ** 2 + gz ** 2 + 1); Q['hm'] = (np.dstack([h, -gx / q, 1 / q]).astype('float32'), np.dstack([-gz / q, env, n2]).astype('float32'))
            iz = 1 / np.linspace(1 / 0.70, 1 / 3.1, 320); Q['iz'] = np.sort(np.concatenate([iz, np.linspace(0.83, 1.06, 260)])).astype('float32')
        sun = ax(float(np.interp(tau, [0, 4, T['speed'] + 0.8, T['digits'] + 0.6, T['faces'] + 1.0, T['forty'], T['sixty'] + 0.4, T['words'] + 1.2, 40], [8, 11, 18.6, 22.6, 38, 41, 59, 65, 67]))); cam = 26 * math.sin(0.10 * t) + 0.03 * (sun - 960)
        z = Q['iz'][:, None]; mx = 960 + cam + (np.arange(960, dtype='float32')[None, :] * 2 + 1 - 960) * z - cam * (1 if True else 0) * z ** 0; mx = np.broadcast_to(960 + (np.arange(960, dtype='float32')[None, :] * 2 + 1 - 960) * z + cam * (z - 1), (len(z), 960)).astype('float32'); mu = (mx + 1500) / 4900 * 2999; mv = np.broadcast_to((z - 0.62) / 2.58 * 899, mu.shape).astype('float32')
        A, B = cv2.remap(Q['hm'][0], mu, mv, cv2.INTER_LINEAR), cv2.remap(Q['hm'][1], mu, mv, cv2.INTER_LINEAR); h, Nx, Ny, Nz, env, tex = A[..., 0], A[..., 1], A[..., 2], B[..., 0], B[..., 1], B[..., 2]
        rise = 0.35 + 0.65 * ease(tau / 2.5) if tau < 2.5 else 1.0; ys = 640 + (170 - h * rise) / z; yc = np.minimum.accumulate(ys, 0)
        lx, ly, lz = sun - mx, 210.0, -170.0 + 0 * mx; q = np.sqrt(lx * lx + ly * ly + lz * lz); dif = np.clip((Nx * lx + Ny * ly + Nz * lz) / q, 0, 1); fall = np.exp(-np.abs(sun - mx) / 430); fog = np.exp(-np.clip(z - 1.15, 0, None) * 1.25); snow = np.clip((env - 0.40 + 0.7 * (tex - 0.5)) * 3.4, 0, 1) * np.clip((Ny - 0.34) * 5, 0.15, 1)
        warm = np.zeros_like(mx)
        for a0, a1, key, wd in ((18.6, 18.6, 'speed', 95), (22.6, 22.6, 'digits', 85), (40, 60, 'faces', 95), (65, 65, 'words', 150)): dd = np.maximum(0, np.abs(mx - ax((a0 + a1) / 2)) - (ax(a1) - ax(a0)) / 2); warm = np.maximum(warm, w(key, 1.2, 0.2) * np.exp(-(dd / wd) ** 2) * np.clip((env - 0.18) / 0.5, 0, 1) * (np.abs(z - 1) < 0.3))
        warm = warm * (1 - 0.35 * w('caution', 1.2)); base = np.array([0.055, 0.15, 0.20], 'float32')[None, None] * (0.45 + 0.75 * tex)[..., None] * (1 - snow[..., None] * 0.2) + np.array([0.17, 0.27, 0.36], 'float32')[None, None] * (snow * (0.35 + 0.65 * np.clip(Nx * -0.45 + Ny * 0.75, 0, 1)))[..., None]
        col = base * (0.30 + 1.25 * dif * (0.25 + 0.75 * fall))[..., None] + s.QGD[None, None] * (dif * fall * (0.12 + 0.24 * snow))[..., None] + (s.QGD * 0.75 + s.CORAL * 0.25)[None, None] * (warm * (0.10 + 0.62 * dif) * (0.35 + 0.55 * snow + 0.4 * tex))[..., None]; col = col * fog[..., None] + np.array([0.04, 0.10, 0.16], 'float32') * (1 - fog)[..., None] * 0.8
        # sky, with the low sun's light coming up behind the range
        n1 = s._qnoise(960, 540, 170, 31, 5, 2.6); gl = np.exp(-((X - sun) / 330) ** 2 - ((Y - 640) / 120) ** 2); s._im += (np.exp(-np.clip(690 - Y, 0, None) / 120) * (0.4 + 0.8 * n1))[..., None] * np.array([0.05, 0.12, 0.19], 'float32') + (gl * (0.30 + 0.35 * n1))[..., None] * (s.QGD * 0.7 + s.CORAL * 0.3)
        nr = len(z); r_ = np.clip(np.floor((yc) / 2), 0, 540).astype(int); hist = np.bincount((r_ * 960 + np.arange(960)[None, :]).ravel(), minlength=541 * 960).reshape(541, 960)[:540]; idx = nr - np.cumsum(hist, 0); idx = np.clip(idx, 0, nr); hit = idx < nr; idx = np.minimum(idx, nr - 1); land = col[idx, np.arange(960)[None, :]]; m = cv2.GaussianBlur(hit.astype('float32'), (0, 0), 0.6)[..., None]; s._im = s._im * (1 - m) + land * m * (1 - 0.5 * w('caution', 1.4))
        # the skyline as a fine bright edge, and stars that the base grains keep
        sky = np.array([0], 'float32'); edge = yc[-1]; k = np.arange(s.N); q = s.rnd; ex = q[:, 0] * 1920; ey = np.interp(ex, np.arange(960) * 2 + 1, edge); up = q[:, 1] ** 3 * 5; near = np.exp(-np.abs(ex - sun) / 300); s._qbase(ex, ey + up, (s.QIC[None] * (1 - near[:, None]) + s.QWM[None] * near[:, None]), (0.10 + 0.55 * near) * (1 - up / 6), 0.85)
        se = lambda a: float(np.interp(ax(a), np.arange(960) * 2 + 1, edge)); gone = 1 - w('caution', 1.0, -0.3)
        # age along the foot
        s._qlab(960, 836, 'ONLY THE AGES ARE TO SCALE', s.QIC * 0.85, 0.8 * w('mapped', 0.8, 0.3), 20)
        yA = 797
        for a in range(10, 81, 10): s._qlab(ax(a), yA + 6, str(a), s.QIC * 0.9, 0.85 * w('mapped', 0.8, -0.4 + 0.06 * (a - 10) / 10)); s._qline([(ax(a), yA - 12), (ax(a), yA + 2)], 24, s.QIC, 0.5 * w('mapped', 0.8, -0.4), 0.9)
        s._qlab(ax(80) + 82, yA + 6, 'AGE', s.QIC, 0.85 * w('mapped', 0.8))
        # speed: a streak that is gone almost before it is seen; it passes again and again
        for t0 in (T['speed'], T['speed'] + 1.0, T['speed'] + 1.9):
            p = (tau - t0) / 0.55
            if 0 < p < 1.5: f = np.linspace(0, 1, 500); hx = -60 + 900 * p; xx = hx - 300 * (1 - f); yy = se(18.6) - 26 - 0.10 * (xx - ax(18.6)) - 0.00012 * (xx - ax(18.6)) ** 2; s._qp(xx, yy, s.QWM, f ** 3 * 5 * min(1, 3 * (1.5 - p)), 1.3); s._qglow(hx, yy[-1], s.QWM, 0.8 * min(1, 3 * (1.5 - p)), 16)
        def flag(a, key, txt, dx=0, dy=0, lag=0.3):
            a_ = w(key, 0.6, lag); y0 = se(a); s._qglow(ax(a), y0 - 4, s.QWM, 0.9 * a_, 7); s._qglow(ax(a), y0 - 4, s.QGD, 0.20 * a_, 40); s._qlab(ax(a) + dx, y0 - 58 + dy, txt, s.QGD * 0.6 + 0.4, a_)
        flag(18.6, 'speed', 'SPEED', -76, 26); flag(22.6, 'digits', 'DIGITS', 52, 8)
        # a string of digits, one after another, held for a moment above their summit
        ds = '7 3 9 1 4 8 2'.split()
        for i_, d_ in enumerate(ds): a_ = float(ease((tau - T['string'] - 0.17 * i_) / 0.3)) * (1 - float(ease((tau - T['faces'] + 0.2 - 0.12 * i_) / 0.5))); px, py, pa = s._qtext(d_, 44); s._qp(px + ax(22.6) + 140 + 40 * i_, py + se(22.6) - 62 - 6 * math.sin(1.4 * t + i_ * 0.8), s.QWM, 0.62 * pa * a_, 0.8)
        # three heads on the plateau, carved out of light, their feelings changing
        for i_ in range(3):
            a_ = float(ease((tau - T['faces'] - 0.05 - 0.22 * i_) / 0.6)) * (1 - 0.35 * w('words', 1.0, 1.0)) * gone; fx = ax(43.2 + 6.8 * i_)
            if a_ < 0.01: continue
            q = ((tau - T['faces']) * 0.40 + i_ * 1.0) % 4; md = [(1.0, 0.10, 0.25, 0.15), (-0.85, 0.0, -0.55, -0.25), (0.0, 1.0, 0.0, 1.0), (-0.35, 0.0, 0.9, -0.1)]; k0 = int(q); f = float(ease((q - k0 - 0.55) / 0.45)); ex_ = [md[k0][c] * (1 - f) + md[(k0 + 1) % 4][c] * f for c in range(4)]
            s._qhead(fx, se(43.2 + 6.8 * i_) - 74, 66, ex_, (sun - fx) / 300, a_, 0.10 * math.sin(0.6 * t + i_))
        s._qlab(ax(50), se(50) - 190, 'FACES', s.QGD * 0.6 + 0.4, w('faces', 0.6, 0.4) * gone)
        # words, rising from the last summit like birds
        flag(65, 'words', 'WORDS', 0, 0, 0.5)
        for i_, (wd, x_, y_, sz) in enumerate((('wry', 1770, 336, 48), ('luminous', 1298, 185, 46), ('gossamer', 1770, 455, 42), ('kindred', 1534, 198, 42), ('ebb', 1332, 312, 40), ('solace', 1737, 214, 46), ('steadfast', 1555, 308, 40), ('serendipity', 1527, 430, 44))):
            p = float(np.clip((tau - T['words'] - 0.25 - 0.27 * i_) / 1.7, 0, 1)); e_ = 1 - (1 - p) ** 3; a_ = min(1, 2.2 * p) * (1 - w('caution', 1.2, -0.2 + 0.05 * i_)); px, py, pa = s._qtext(wd, sz); x0, y0 = ax(65), se(65) - 10; sc = 0.25 + 0.75 * e_; xn_, yn_ = x0 + (x_ - x0) * e_, y0 + (y_ - y0) * e_; a_ = a_ * float(max(np.clip((478 - yn_ - 0.36 * sz * sc) / 26, 0, 1), np.clip((abs(xn_ - x0) + px.min() * sc - 52) / 26, 0, 1))); s._qp(px * sc + x0 + (x_ - x0) * e_, py * sc + y0 + (y_ - y0) * e_ - 8 * math.sin(0.9 * t + i_) , s.QWM if i_ % 3 else s.QGD, 0.85 * pa * a_ * sc ** 2, 0.8)
        # the people who were tested: somebody else at every age
        ppl = w('people', 1.4, -0.5); hue = [s.QGN, s.QPK, s.QIC, s.QGD, s.CORAL, s.BLUE, s.QGN * 0.6 + s.QIC * 0.4, s.QPK * 0.6 + s.QGD * 0.4]; ages = list(range(10, 81, 5))
        if ppl > 0.01:
            for i_, a in enumerate(ages):
                a_ = float(ease((tau - T['people'] + 0.4 - 0.07 * i_) / 0.5)); Hh = int(1.45 * [58, 78, 84, 80, 86, 79, 83, 77, 85, 80, 82, 76, 81, 78, 77][i_]); body = s._qbody(s._qjoints(['stand', 'stand', 'wave', 'stand'][i_ % 4] if a != 10 else 'wave', i_, wear=(i_ * 2) % 3, hair=(i_ + 1) % 3), Hh // 2, ('lp', i_)); s._qstand(body, ax(a), yA - 14 + 10 * (1 - a_), hue[(i_ * 3) % 8] * 0.95, a=a_, amb=0.30, rim=0.6)
            th_ = w('same', 1.5); br_ = w('through', 0.7, -0.1); f = np.linspace(0, 1, 1500); xx = ax(10) + f * (ax(80) - ax(10)); dash = (np.sin(xx * 0.32) > -0.2) & (f < th_); d_ = 1 - br_; s._qp(xx, yA - 72 + 40 * br_ ** 2 * np.abs(np.sin(f * 40)) + 0 * xx, s.CORAL, dash * 1.6 * d_, 1.1); s._qlab(950, 512, 'NOT ONE LIFE, FOLLOWED', s.CORAL * 1.1, w('same', 0.7, 0.2))
        return s._qend(cfg)
    def k_onebyone(s, cfg, u, tau, t):
        """Three people step into the light, one by one; then eleven thousand lights on a plain, for up to twelve years; then a hundred of them, close: heads that light for thinking better, feet that hurry for walking faster, and both kinds counted once. Last, the hundred part into the hopeful and the less hopeful."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; X, Y = Q['X'], Q['Y']
        if 'ob' not in Q:
            rs = np.random.RandomState(12); hop = np.array([(c < 10) for r in range(5) for c in range(20)]); lo, hi = np.flatnonzero(hop), np.flatnonzero(~hop); imp = np.concatenate([rs.permutation(lo)[:23], rs.permutation(hi)[:22]]); imp = rs.permutation(imp); thk = np.zeros(100, bool); wlk = np.zeros(100, bool); thk[imp[:32]] = True; wlk[imp[17:45]] = True      # 32 + 28 - 15 = 45
            K = 11300; c_ = 0.0305; rows = []; z_ = 1.0; got = 0
            while got < K:                                                          # loose rows of people, closer together the further off they are; the edges are ragged, and every one of them is inside the picture
                x0_ = 742 + 105 / z_ ** 1.5 + rs.uniform(0, 80) * (0.3 + 0.7 / z_); x1_ = 1898 - 34 * (0.5 + 0.5 * math.sin(1.9 * z_ + 1.0)) - rs.uniform(0, 95) * (0.3 + 0.7 / z_); dx = 44.0 / z_; m = min(K - got, int((x1_ - x0_) / dx)); xs_ = x0_ + (np.arange(m) + 0.5) * (x1_ - x0_) / m + rs.uniform(-0.38, 0.38, m) * dx; rows.append(np.stack([xs_, z_ + c_ * rs.uniform(-0.40, 0.40, m)], 1)); got += m; z_ += c_
            Q['zfar'] = z_; RR = np.concatenate(rows)[rs.permutation(K)]; zz = np.ones(s.N); fx = np.full(s.N, 1400.0); zz[:K] = RR[:, 1]; fx[:K] = RR[:, 0]; Q['ob'] = (hop, thk, wlk, rs.permutation(100), zz.astype('float32'), fx.astype('float32'), rs.permutation(np.flatnonzero(thk)), rs.permutation(np.flatnonzero(wlk)))
        hop, thk, wlk, perm, zz, fx, oth, ow = Q['ob']; plain = w('study', 1.6, -0.2) * (1 - w('n32', 1.0, -0.9)); crowd = w('n32', 0.9, -0.75); part = w('ageing', 1.6, -0.7); n1 = s._qnoise(960, 540, 160, 51, 5, 2.4)
        # ground light
        sun = part; s._im += (np.exp(-((X - 1450) / 520) ** 2 - ((Y - 640) / 240) ** 2) * (0.30 + 0.7 * n1))[..., None] * np.array([0.035, 0.085, 0.12], 'float32') * (0.4 + 0.6 * max(plain, crowd))
        if part > 0: s._im += (np.exp(-((X - 1215) / 260) ** 2 - ((Y - 560) / 330) ** 2) * (0.35 + 0.6 * n1) * part)[..., None] * (s.QGD * 0.20)
        # three people, one by one
        big = 1 - w('study', 0.9, -0.1)
        if big > 0.01:
            for i_, (key, x_, pose, hue, H, lag) in enumerate((('people', 1180, 0, s.QIC, 262, -0.3), ('one', 1450, 1, s.QWM, 246, -0.2), ('one', 1720, 2, s.QGN, 270, 0.55))):
                a_ = w(key, 0.8, lag) * big; 
                if a_ < 0.01: continue
                s._im += (np.exp(-((X - x_) / 150) ** 2 - ((Y - 832) / 17) ** 2) * 0.30 * a_)[..., None] * hue; s._im += (np.exp(-((X - x_) / 120) ** 2 - ((Y - 520) / 260) ** 2) * 0.07 * a_)[..., None] * hue
                s._qstand(s._qbody(s._qjoints('stand', 0.9 * t + 2 * i_, wear=pose, hair=pose), H), x_, 834, hue, a=a_, amb=0.10, dif=0.85, rim=0.7, rcol=hue * 0.5 + 0.5)
        # eleven thousand lights on a plain
        k = np.arange(s.N); on = k < 11300; hor = 318.0; px = fx; bh = 60 / zz; pf = hor + 508 / zz + (9 * np.sin(px * 0.0052 + 0.7) + 5 * np.sin(px * 0.013 + 3 * np.log(zz))) / zz ** 0.2 - 15 * np.exp(-((px - 1520) / 230) ** 2) * np.clip((zz - 2.5) / 2.5, 0, 1); py = pf - 0.62 * bh; yr = float(np.clip((tau - T['up'] + 0.75) / (T['twelve'] + 0.12 - T['up'] + 0.75), 0, 1)); sweep = np.exp(-((px - (640 + 1400 * yr)) / 170) ** 2) * (0 < yr < 1)
        if plain > 0.01:
            s._im += (np.exp(-np.abs(Y - hor - 62) / 44) * (0.35 + 0.9 * n1) * np.clip((X - 640) / 420, 0, 1) * plain)[..., None] * (s.QWM * 0.09 + s.QIC * 0.05); s._im += (np.clip((Y - hor - 60) / 60, 0, 1) * np.clip((X - 640) / 360, 0, 1) * (0.25 + 0.6 * s._qnoise(960, 540, 34, 53, 4, 6.0)) * plain)[..., None] * np.array([0.035, 0.075, 0.095], 'float32')
        inn = np.clip((plain * 1.7 - 0.7 * (1 - 1 / zz) - 0.15 * s.rnd[:, 1]) / 0.85, 0, 1); lb = on * inn * (1.7 + 50 / zz ** 1.6) * (0.78 + 0.22 * np.sin(1.5 * t + 6 * s.rnd[:, 2])) * (1 + 0.8 * sweep); hue = np.where((s.rnd[:, 1] < 0.62)[:, None], s.QWM[None], np.where((s.rnd[:, 1] < 0.84)[:, None], s.QIC[None], s.QGD[None]))
        if plain > 0.01:                                                            # under every light somebody stands
            if 'bd' not in Q:
                rb = np.random.RandomState(9); lv = rb.rand(26); wd = np.interp(lv, [0, 0.55, 0.80, 0.86, 1.0], [0.09, 0.13, 0.13, 0.05, 0.055]); nr = np.flatnonzero(on & (zz < 1.95)); Q['bd'] = (lv, rb.uniform(-1, 1, 26) * wd, nr[np.argsort(-zz[nr])])
            lv, wd, nr = Q['bd']
            for za, zb_ in ((4.4, 3.9), (3.9, 3.5), (3.5, 3.15), (3.15, 2.85), (2.85, 2.6), (2.6, 2.35), (2.35, 2.14), (2.14, 1.95)):      # further off: small dark shapes, each row hiding the one behind it
                j = np.flatnonzero(on & (zz <= za) & (zz > zb_)); xb = (px[j][:, None] + bh[j][:, None] * wd[None]).ravel(); yb = (pf[j][:, None] - bh[j][:, None] * lv[None]).ravel(); sh = (0.30 + 0.9 * np.exp(-((lv - 0.62) / 0.2) ** 2))[None] * (0.8 + 0.4 * s.rnd[j, 3])[:, None]; s._qsoft(xb, yb, (hue[j] * 0.5 + s.QIC * 0.35)[:, None, :].repeat(26, 1).reshape(-1, 3) * (0.20 * sh * (1 + 1.1 * sweep[j])[:, None]).ravel()[:, None], np.repeat(inn[j] * np.clip((4.4 - zz[j]) / 0.9, 0, 1), 26) * 0.42, 0.7, 1.7)
            for j in nr:                                                           # near by: whole people, holding their light
                if inn[j] > 0.02: v = int(j) % 3; body = s._qbody(s._qjoints('stand', j, wear=v, hair=(v + 1) % 3), int(round(bh[j] / 2 * (0.94 + 0.12 * s.rnd[j, 4]))), ('pl', v)); s._qstand(body, px[j], pf[j], hue[j] * 0.5 + s.QIC * 0.3, lx=0.0, ly=-0.1, lz=0.9, a=float(inn[j]), amb=0.10, dif=0.26 + 0.35 * float(sweep[j]), rim=0.32)
            j = np.flatnonzero(on & (zz < 4)); s._qp(px[j], py[j], hue[j], 0.085 * inn[j] * 6.28 * (8 / zz[j]) ** 2 * (1 + sweep[j]), 8 / zz[j])
        # the hundred: five rows of twenty
        G = []
        for i in range(100):
            r, c = divmod(i, 20); sc = 0.80 + 0.055 * r; gap = 52 * part * (1 if c >= 10 else -1); x_ = 1450 + ((c - 9.5) * 43.5 + (11 if r % 2 else -11)) * (0.88 + 0.03 * r) * (1 - 0.055 * part) + gap * 0.62; y_ = 318 + 126 * r + 2 * r * r - 34; G.append((x_, y_, 112 * sc))
        G = np.array(G, 'float32'); ig = k % 100; tx = G[ig, 0] + (s.rnd[:, 3] - 0.5) * 26; ty = G[ig, 1] - s.rnd[:, 4] * G[ig, 2]; mv = np.clip(crowd * 1.4 - s.rnd[:, 0] * 0.4, 0, 1); mv = mv * mv * (3 - 2 * mv); hs = s.WARM[None] * 0.6 + s.QIC[None] * 0.4
        s._qbase(px + (tx - px) * mv, py + (ty - py) * mv, hue, lb * (1 - mv) + 5 * on * mv * (1 - mv), 0.80 + 1.35 / zz * (1 - mv))
        s._qlab(1400, 306, 'MORE THAN 11,000 PEOPLE, ONE LIGHT EACH', s.QWM, w('more', 0.7, 0.2) * (1 - w('n32', 0.4, -0.9))); ny = 1 + int(11.999 * yr); s._qlab(1400, 244, 'YEAR %d' % ny, s.QGD, w('up', 0.4, -0.8) * (1 - w('n32', 0.4, -0.9)), 40)
        if crowd > 0.01:
            tT, tW = T['n32'] + 0.05, T['n28'] + 0.05; oT = np.full(100, 99.0); oT[oth] = tT + 1.25 * np.arange(32) / 32; oW = np.full(100, 99.0); oW[ow] = tW + 1.6 * np.arange(28) / 28; hd = ease((tau - oT) / 0.5); wk = ease((tau - oW) / 0.6); fin = w('n45', 0.9, 0.0)
            for i in range(100):
                x_, y_, H = G[i]; a_ = float(np.clip(crowd * 1.7 - 0.7 * perm[i] / 100, 0, 1)); L_ = max(hd[i], wk[i]); 
                if wk[i] > 0.3: body = s._qbody(s._qjoints('walk', 2 * math.pi * ((int(((t * 1.05 + i * 0.37) % 1) * 20)) / 20), 1.0, i % 3, (i + 1) % 3), int(H / 2), ('ow', i % 3, int(((t * 1.05 + i * 0.37) % 1) * 20)))
                else: body = s._qbody(s._qjoints('stand', i, wear=i % 3, hair=(i + 1) % 3), int(H / 2), ('os', i % 3))
                dim = 1 - 0.45 * fin * (1 - L_); cold = np.array([0.26, 0.40, 0.50], 'float32') * dim; warm = s.QWM * 0.85; col = cold * (1 - 0.62 * L_ * (0.6 + 0.4 * fin)) + warm * 0.62 * L_ * (0.6 + 0.4 * fin)
                if wk[i] > 0.01: s._qp(x_ - np.linspace(4, 36, 26), y_ - 5 - 3 * np.sin(np.linspace(0, 5, 26) + 9 * t), s.QGN, wk[i] * a_ * np.linspace(1, 0, 26) ** 1.4 * 7, 2.1); s._qglow(x_ + 2, y_ - 3, s.QGN, 0.62 * wk[i] * a_, 11)
                s._qstand(body, x_, y_, col, a=a_, amb=0.25, dif=0.9, rim=0.35)
                if hd[i] > 0.01: s._qglow(x_ + (3 if wk[i] > 0.3 else 0), y_ - H * 0.94, s.QGD, 0.95 * hd[i] * a_, 9.5); s._qglow(x_, y_ - H * 0.94, s.QGD, 0.13 * hd[i] * a_, 26)
            late = 1 - part; yb = 846 - 26
            s._qlab(1160, 128, '32 THOUGHT BETTER', s.QGD, w('n32', 0.45, 0.15) * late); s._qlab(1480, 128, '28 WALKED FASTER', s.QGN, w('n28', 0.45, 0.15) * late); s._qlab(1756, 128, '45 EITHER', s.QWM, w('n45', 0.45, 0.15) * late); s._qlab(1450, yb, 'ONE FIGURE = 1 PERSON IN 100', s.QIC, w('higher', 0.6) * (1 - w('n45', 0.6)))
            s._qlab(1215, 128, 'MORE HOPEFUL', s.QGD, w('ageing', 0.5, 0.3)); s._qlab(1690, 128, 'LESS HOPEFUL', s.QIC, w('ageing', 0.5, 0.6)); s._qlab(1450, yb, 'A SMALL TILT. AN ILLUSTRATION, NOT THE STUDY\'S COUNTS', s.QIC, w('little', 0.5, -0.1))
        return s._qend(cfg)
    def k_tideluck(s, cfg, u, tau, t):
        """A night sea seen from the side. A boat is a person, its height is the score, the waves are the noise of the test, and the bright line is where each one started. The tide goes out for everybody; the waves still lift twenty-eight boats in a hundred over the line."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; X, Y = Q['X'], Q['Y']
        if 'tl' not in Q:
            rs = np.random.RandomState(4); q = np.array([__import__('statistics').NormalDist().inv_cdf((i + 0.5) / 100) for i in range(100)], 'float32'); p1 = rs.permutation(100); p2 = rs.permutation(100); h1 = -18.1 + 31 * q; h1 = h1 + 6 * np.sign(h1); h2 = -10.1 + 31 * q; h2 = h2 + 6 * np.where(h2 > 16, 1, -1); A, B, R1, R2 = [np.zeros(100, 'float32') for _ in range(4)]; A[p1], B[p2], R1[p1], R2[p2] = h1, h2, np.arange(100)[::-1], np.arange(100)[::-1]
            Q['tl'] = (A, B, R1, R2, rs.uniform(0, 6.28, 100), rs.permutation(100))
        A, B, R1, R2, ph, pm = Q['tl']; UN = 13.0
        out = w('suppose', 2.0, -1.9); wide = w('howmany', 1.7, -0.7); z = float(np.exp(np.interp(out, [0, 1], [math.log(7.4), math.log(2.35)]) * (1 - wide))); me = 49; walk = w('walking', 2.2, -0.2); bar = 16 * w('stricter', 1.0, -0.1); slip = w('slipped', 1.5, -0.4) * (1 - walk); waves = w('howmany', 2.6, 0.2); real1 = w('found', 0.9, -0.4) * (1 - w('walking', 0.8, -0.4)); real2 = w('faster', 1.6, -1.6); some = w('some', 1.2, -0.3); calm = w('some', 3.0, 0.2)
        # every boat's height over its own starting line
        bob = 2.6 * np.sin(1.5 * t + ph); up1 = np.where((R1 >= 28) & (R1 < 32), 1.0, 0.0); H1 = A + up1 * real1 * (9 + 3 * (R1 - 28) - A); up2 = (R2 >= 20) & (R2 < 27); H2 = B + up2 * real2 * (16 + 10 + 5 * (R2 - 20) % 24 - B)
        flat = -18.1 * slip; h = flat * (1 - waves) + H1 * waves; h = h * (1 - walk) + H2 * walk; h = h + bob * (0.35 + 0.65 * waves)
        if calm > 0: lift = 34 + 3 * np.sin(ph); h = h * (1 - calm * 0.9 * ~up2) + (np.where(up2, lift, h) - h) * calm * up2 - 10 * calm * ~up2
        near = 1 - out                                                                      # close to one boat: the first sitting on the line, the second a hair above it, then up and down
        s1, s2, nz = T['two'] - 0.5, T['two'] + 0.4, T['noisy']; hh = 0.0
        g1 = float(ease((tau - T['gain'] + 0.6) / 1.0)); rough = w('noisy', 1.4, -0.4) * near; on_ = T['once'] - 0.1; own = 2.6 * g1 + float(np.interp(ease(np.interp(tau, [nz - 0.3, on_, on_ + 0.35, T['twice'] + 0.35, T['twice'] + 0.8, T['moves'] + 0.3, T['moves'] + 1.0], [0, 1, 1.0001, 2, 2.0001, 3, 3]) % 1 if tau < T['moves'] + 0.3 and tau > nz - 0.3 else 0) + (int(np.interp(tau, [nz - 0.3, on_, on_ + 0.35, T['twice'] + 0.35, T['twice'] + 0.8, T['moves'] + 0.3], [0, 1, 1.0001, 2, 2.0001, 3])) if tau > nz - 0.3 else 0), [0, 1, 2, 3], [0, 12.0, -13.5, 6.0])) * near
        h = h * (1 - near) + near * (np.where(np.arange(100) == me, own, 3.0 * np.sin(1.3 * t + ph) * (0.5 + 2.2 * rough))); fade = np.clip((985 - X) / 210, 0, 1) ** 1.5
        fx, fy = 500.0, 480.0; col_ = lambda i: (i % 20 - 9.5); base = lambda r: 236 + 127 * r + 1.5 * r * r; sc = lambda r: 0.90 + 0.028 * r; bx = np.array([497 + col_(i) * 44.6 * sc(i // 20) + (8 if (i // 20) % 2 else -8) for i in range(100)]); by = np.array([base(i // 20) for i in range(100)]); fx, fy = bx[me], by[me] - 6; bx = fx + (bx - fx) * (1 + 1.5 * near)
        far_ = 1 - wide; cx = 410 * near + (497 * (1 - near)) * far_ + fx * (1 - near) * (1 - far_); cy = 516 * near + (1 - near) * (566 * far_ + fy * (1 - far_)); SX = lambda x: cx + (x - fx) * z; SY = lambda y: cy + (y - fy) * z
        # sky over the water
        n1 = s._qnoise(960, 540, 170, 61, 5, 2.4); s._im += (np.exp(-np.abs(Y - 250) / 210) * (0.3 + 0.8 * n1) * fade * (0.6 + 0.4 * out))[..., None] * np.array([0.035, 0.085, 0.14], 'float32')
        xs = Q['X'][0, :500]; lampc = np.zeros((100, 3), 'float32'); lamp = np.zeros(100, 'float32')
        order = np.argsort(np.argsort(np.where(R1 < 28, bx, 9e9))); t28 = T['about'] - 0.1 + 1.15 * order / 28; lk1 = np.where(R1 < 28, ease((tau - (T['alone'] - 0.7 + 0.02 * order)) / 0.6) * 0.45 + 0.55 * ease((tau - t28) / 0.35), 0) * (1 - walk); lamp += lk1; lampc += s.CORAL[None] * lk1[:, None]
        l4 = up1 * real1; lamp += l4; lampc += s.QGN[None] * l4[:, None]; o2 = np.argsort(np.argsort(np.where(R2 < 27, bx, 9e9))); lk2 = np.where(R2 < 27, ease((tau - (T['tseven'] - 0.1 + 0.9 * o2 / 27)) / 0.4), 0); luck2 = w('against', 1.0, -0.1); c2 = np.where((R2 < 20)[:, None], s.QWM[None] * (1 - luck2) + s.CORAL[None] * luck2, s.QWM[None] * (1 - luck2) + s.QGN[None] * luck2); k2 = lk2 * np.where(R2 < 20, 1 - 0.75 * some, 1 + 0.6 * some); lamp += k2; lampc += c2 * k2[:, None]
        for r in range(5):
            i = np.arange(20) + 20 * r; yb = SY(base(r)); 
            rv = float(np.clip((yb - 150) / 50, 0, 1))
            if rv <= 0 or yb - 100 * z > 900: continue
            xb = SX(bx[i]); hb = h[i] * z; k = np.clip(np.searchsorted(xb, xs) - 1, 0, 18); f = np.clip((xs - xb[k]) / (xb[k + 1] - xb[k]), -0.9, 1.9); f_ = np.clip(f, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); surf = hb[k] * (1 - f_) + hb[k + 1] * f_ + (0.9 * np.sin(xs * 0.09 / z ** 0.6 + 1.7 * t + r) + 0.6 * np.sin(xs * 0.17 / z ** 0.6 - 2.3 * t)) * z ** 0.5; ys = yb - surf
            wl = float(slip * (1 - waves) + 0.0); 
            for m_ in range(5):                                                   # posts in the water: what stays wet shows how far everybody slipped
                xm = SX(fx + (bx[i[2 + 4 * m_]] + 0.5 * (bx[i[3 + 4 * m_]] - bx[i[2 + 4 * m_]]) - fx)); hw = 1.7 * z; pa = rv * float(np.clip((880 - xm) / 90, 0, 1)) * out * (1 - 0.65 * waves)
                if not (-20 < xm < 985) or pa < 0.02: continue
                yt_, yl_, yw_ = yb - 24 * z, yb, yb + 30 * z; x0_, x1_ = int(max(0, (xm - hw) / 2)), int(min(960, (xm + hw) / 2 + 1)); y0_, y1_ = int(max(0, yt_ / 2)), int(np.clip(yw_ / 2, 0, 540))
                if x1_ > x0_ and y1_ > y0_: gy_ = np.arange(y0_, y1_) * 2 + 1; wet = np.clip((gy_ - yl_) / 2 + 0.5, 0, 1)[:, None, None]; sh_ = np.linspace(1.2, 0.45, x1_ - x0_)[None, :, None]; c_ = (np.array([0.24, 0.30, 0.34], 'float32') * (1 - wet) + (s.QGN * 0.36 + s.QIC * 0.20) * wet) * sh_; s._im[y0_:y1_, x0_:x1_] = s._im[y0_:y1_, x0_:x1_] * (1 - pa) + c_ * pa
                s._qline([(xm - hw, yl_), (xm + hw, yl_)], int(10 * z), s.QGD, 1.6 * pa * slip, 1.0)
                if 0 < slip < 1 or (slip >= 1 and tau < T['slipped'] + 3): k_ = np.arange(22); q = (k_ * 0.381 + 1.3 * t) % 1; s._qp(xm + hw * np.sin(k_ * 9.1), yl_ + q * 17 * z, s.QIC, pa * 5 * (1 - q) * min(1, 4 * slip), 1.2)
            # boats first: the water in front of them covers the hull's foot
            for j_ in range(20):
                q = i[j_]; X_, Y_ = xb[j_], yb - hb[j_]; sz = 1.0 * sc(r) * z ** 0.94
                if not (-60 < X_ < 990) or Y_ > 900: continue
                a_ = rv * float(np.clip((985 - X_) / 70, 0, 1)); L_ = float(min(1.5, lamp[q])); H = 40 * sz; tilt = (surf[min(499, max(0, int(X_ / 2 + 6)))] - surf[min(499, max(0, int(X_ / 2 - 6)))]) / 24 * 0.7
                bod = s._qbody(s._qjoints('stand', 0.7 * t + q if z > 3 else q, wear=q % 3, hair=(q + 1) % 3), max(8, int(H / 2)), ('tb', q % 3, 1) if (z <= 1.001 or z > 5.199 and False) else None) if (z < 1.001 or near > 0.02 or True) else None
                cc = np.array([0.26, 0.42, 0.55], 'float32') if near < 0.5 or q != me else s.QWM * 0.8; mixl = min(1.0, L_); cc = cc * (1 - mixl) + (lampc[q] / max(lamp[q], 1e-3) * 0.55 + s.QWM * 0.35) * mixl * min(1.3, max(1, L_)) if L_ > 0.01 else cc
                v = np.linspace(-1, 1, 15); ct, st = math.cos(-tilt), math.sin(-tilt); Rm = np.array([[ct, st], [-st, ct]]); rim_ = -3.4 - 4.2 * np.abs(v) ** 2.4; pl = lambda P_: np.asarray(P_, 'float32') * sz @ Rm + [X_, Y_]; back = pl(np.r_[np.c_[v * 19, rim_], np.c_[v[::-1] * 19, rim_[::-1] - 3.6 * (1 - v ** 2) ** 0.6]]); front = pl(np.r_[np.c_[v * 19, rim_], np.c_[v[::-1] * 12.5, 5.2 - 3.4 * np.abs(v) ** 2.2]])
                def slab(P_, c0, lo, hi):
                    x0_, x1_, y0_, y1_ = int(max(0, P_[:, 0].min() / 2 - 2)), int(min(960, P_[:, 0].max() / 2 + 3)), int(max(0, P_[:, 1].min() / 2 - 2)), int(min(540, P_[:, 1].max() / 2 + 3))
                    if x1_ > x0_ + 1 and y1_ > y0_ + 1:
                        M = np.zeros((y1_ - y0_, x1_ - x0_), 'uint8'); cv2.fillPoly(M, [np.round((P_ / 2 - [x0_, y0_]) * 16).astype('int32')], 255, cv2.LINE_AA, 4); M = (M / 255.0 * a_)[..., None]; g_ = np.linspace(hi, lo, y1_ - y0_)[:, None, None]
                        if z > 3: g_ = g_ * (0.86 + 0.14 * np.cos((np.arange(y0_, y1_)[:, None] * 2 + 1 - Y_) / sz * 2.3))[..., None] * np.linspace(1.25, 0.65, x1_ - x0_)[None, :, None]
                        s._im[y0_:y1_, x0_:x1_] = s._im[y0_:y1_, x0_:x1_] * (1 - M) + c0 * g_ * M
                slab(back, cc, 0.10, 0.22); s._qline(back[15:], int(40 * z ** 0.8), cc * 0.5 + 0.2, 0.6 * a_, 0.8)
                s._qstand(bod, X_, Y_ + 1.5 * sz, cc, a=a_, amb=0.26, dif=0.88, rim=0.45)
                slab(front, cc, 0.14, 0.62); s._qline(front[:15], int(46 * z ** 0.85), cc * 0.6 + 0.35, 1.2 * a_, 0.85)
                if z > 1.5: s._ql_after = getattr(s, '_ql_after', []) + [([X_], [Y_ + 19 * sz], cc, 0.10 * a_ * min(1, z - 1.5) * 6.28 * (9 * sz) ** 2, 9 * sz)]
                if L_ > 0.01: c_ = lampc[q] / max(lamp[q], 1e-3); s._qglow(X_, Y_ - H * 0.55, c_, 0.30 * L_ * a_, 15 * sz); s._qglow(X_, Y_ - H * 0.95, c_, 0.55 * L_ * a_, 5.5 * sz)
            y0_, y1_ = int(max(0, (yb - 95 * z) / 2)), int(min(540, (yb + 175 * z) / 2)); d = Y[y0_:y1_, :500] - ys[None, :]; body_ = np.clip(d / 2 + 0.5, 0, 1); dep = np.exp(-np.maximum(d, 0) / (34 * z ** 0.8)); tx = s._qnoise(960, 540, 40, 62, 4, 4.0)[y0_:y1_, :500]; slope = np.gradient(ys) / 2; lit = np.clip(0.55 + 0.9 * slope, 0.1, 1.5)
            wat = (np.array([0.012, 0.055, 0.085], 'float32')[None, None] + (dep * (0.35 + 0.9 * tx) * lit[None])[..., None] * np.array([0.05, 0.19, 0.26], 'float32') + (np.exp(-np.maximum(d, 0) / 3.2) * lit[None] * 0.8)[..., None] * np.array([0.20, 0.42, 0.50], 'float32')) ; al = (body_ * fade[y0_:y1_, :500] * np.clip(1.15 - np.maximum(d, 0) / (150 * z), 0, 1) * 0.96 * rv)[..., None]; s._im[y0_:y1_, :500] = s._im[y0_:y1_, :500] * (1 - al) + wat * al
            for q_ in getattr(s, '_ql_after', []): s._qp(*q_)
            s._ql_after = []
            s._qp(np.repeat(xs, 2)[:1000] + np.tile([0, 1], 500), np.interp(np.arange(1000), np.arange(500) * 2 + 0.5, ys), s.QIC, 0.55 * rv * np.clip((985 - np.arange(1000)) / 80, 0, 1) * np.repeat(lit, 2), 0.8)
            # the starting line (and the stricter bar)
            la = 1.5 * rv * (1 if r == me // 20 else min(1.0, out * 1.4)) * float(np.clip((tau - 1.0) / 0.8, 0, 1)); xl = np.arange(40, 960, 1.0); yl = SY(base(r) - bar); s._qp(xl, yl, s.QGD, la * ((xl % 14) < 9) * np.clip((960 - xl) / 60, 0, 1) * np.clip((xl - 40) / 30, 0, 1) * (1 + 0.9 * w('stricter', 0.4) * (1 - w('stricter', 1.4, 0.6))), 0.9)
        # first and second sitting, close up
        if near > 0.02:
            yl = SY(base(me // 20)); a1 = near * w('improved', 0.6) ; s._qlab(170, yl - 40, 'FIRST SITTING', s.QGD, a1 * float(near > 0.6) * (1 - w('noisy', 0.5, -0.4)))
            a2 = near * w('gain', 0.6, 0.1) * (1 - w('noisy', 0.5, -0.6)); s._qlab(410, yl + 96, 'SECOND SITTING: ANY GAIN AT ALL COUNTS', s.QGN, a2)
            for tm, lb, o_ in ((on_ + 0.05, 'FIRST TRY', 14.6), (T['twice'] + 0.35, 'SECOND TRY', -10.9)):
                f_ = float(ease((tau - tm) / 0.3)) * float(near > 0.5) * near
                if f_ > 0: ym = yl - o_ * z; s._qline([(cx + 175, ym), (cx + 285, ym)], 130, s.QWM, 2.2 * f_, 1.2); s._qlab(cx + 372, ym - 16, lb, s.QWM, f_)
        s._qbase(s.rnd[:, 0] * 960, 200 + s.rnd[:, 1] * 640, s.QIC, 0.8 * (s.rnd[:, 2] > 0.90) * np.clip((900 - s.rnd[:, 0] * 960) / 80, 0, 1) * (0.5 + 0.5 * np.sin(2.2 * t + 40 * s.rnd[:, 3])) * out, 0.9)
        yt = 129; one = 1 - w('walking', 0.6, -0.5)
        s._qlab(497, yt, 'ONE BOAT = ONE PERSON IN 100', s.QIC, w('howmany', 0.5, 0.7) * (1 - w('noise', 0.4, -0.6))); s._qlab(497, yt, 'THE TIDE GOES OUT FOR EVERYONE', s.QIC, w('slipped', 0.5, -0.1) * (1 - w('howmany', 0.4, -0.4))); s._qlab(640, 91, 'WAVES = TEST NOISE, A LEVEL I ASSUMED', s.QIC, w('noise', 0.5, -0.1), 23)
        s._qlab(300, yt, '28 ABOVE THE LINE BY LUCK', s.CORAL * 1.1, w('about', 0.45, 0.3) * one); s._qlab(740, yt, 'THE STUDY FOUND 32', s.QGN, w('found', 0.45, 0.1) * one)
        s._qlab(497, yt, 'WALKING: THE BAR IS RAISED', s.QGD, w('stricter', 0.6, -0.2) * (1 - w('tseven', 0.3, -0.35))); s._qlab(240, yt, '27 WALKED FASTER', s.QWM, w('tseven', 0.45, 0.1) * (1 - 0.4 * some)); s._qlab(530, yt, '20 BY LUCK', s.CORAL * 1.1, w('against', 0.5, 0.5) * (1 - 0.4 * some)); s._qlab(790, yt, '7 BEYOND LUCK', s.QGN, w('against', 0.5, 1.2))
        return s._qend(cfg)
    def _qbrain(s, Wb):
        """A brain seen from the side, looking left, as a calm carved thing: folds grown by the computer inside a plain outline. Wb is its width in half-size pixels."""
        key = ('br', Wb)
        if key in s._Q: return s._Q[key]
        k = Wb / 2.16; w, h = int(Wb * 1.08), int(k * 1.98); yy, xx = np.mgrid[0:h, 0:w].astype('float32'); x = (xx - w / 2) / k; y = (h * 0.435 - yy) / k
        def ell(cx, cy, a, b, r=0.0): c, q = math.cos(r), math.sin(r); u, v = (x - cx) * c + (y - cy) * q, -(x - cx) * q + (y - cy) * c; return 1 - np.sqrt((u / a) ** 2 + (v / b) ** 2)
        cer = np.maximum.reduce([ell(0.02, 0.10, 0.96, 0.64), ell(-0.42, 0.03, 0.62, 0.54, 0.12), ell(0.55, 0.0, 0.50, 0.52, -0.15)]); cer = np.where(y < -0.34 + 0.10 * x, np.minimum(cer, (y + 0.42 - 0.10 * x) * 3), cer); tem = ell(-0.16, -0.36, 0.62, 0.235, 0.20); cbl = ell(0.60, -0.56, 0.345, 0.225, 0.12); d = np.clip(((x - 0.24) * 0.10 + (y + 0.42) * -0.55) / 0.3125, 0, 1); stem = 1 - np.hypot(x - 0.24 - 0.10 * d, y + 0.42 + 0.55 * d) / (0.115 - 0.02 * d)
        rs = np.random.RandomState(8); wl = 0.150 * k
        def folds(wl, sx=1.0, n=26):
            a = rs.rand(h, w).astype('float32') - 0.5; a = cv2.GaussianBlur(a, (0, 0), wl * 0.3)
            for _ in range(n): a = cv2.GaussianBlur(a, (0, 0), sigmaX=wl * 0.17 * sx, sigmaY=wl * 0.17) - cv2.GaussianBlur(a, (0, 0), sigmaX=wl * 0.34 * sx, sigmaY=wl * 0.34); a = np.tanh(a / (a.std() + 1e-6) * 1.4)
            return a
        f1 = folds(wl); f2 = np.sin(2 * np.pi * ((y + 0.56) - 0.55 * (x - 0.52) ** 2 + 0.03 * (x - 0.6)) / 0.062) * 0.75 + 0.2; syl = np.abs(y - (-0.165 + 0.30 * (x + 0.2) + 0.05 * np.sin(5 * x))); syl = np.where((x > -0.72) & (x < 0.42), syl, 9); hem = np.zeros((h, w), 'float32'); G = np.zeros((h, w), 'float32'); al = np.zeros((h, w), 'float32')
        for m_, f_, amp, dome in ((stem, None, 0, 0.16), (cbl, f2, 0.030, 0.26), (cer, f1, 0.066, 0.60), (tem, f1[::-1], 0.060, 0.30)):
            a_ = np.clip(m_ * k * 0.5, 0, 1); g_ = np.clip((f_ + 0.80) / 1.25, 0, 1) ** 0.45 if f_ is not None else np.ones((h, w), 'float32'); z_ = dome * np.sqrt(np.clip(1 - (1 - np.clip(m_, 0, 1)) ** 2, 0, 1)) + amp * g_; hem = hem * (1 - a_) + z_ * a_; G = G * (1 - a_) + g_ * np.clip(m_ * k * 0.35, 0, 1) * a_; al = np.maximum(al, a_)
        gr = np.exp(-(syl / 0.022) ** 2) * (cer > 0.03); hem = hem - 0.05 * gr; G = G * (1 - 0.85 * gr); hs = cv2.GaussianBlur(hem * k, (0, 0), 0.9); gy, gx = np.gradient(hs); q = np.sqrt(gx ** 2 + gy ** 2 + 1); N = np.stack([-gx / q, gy / q, 1 / q], -1)
        lit = np.clip(N @ np.array([-0.52, 0.66, 0.54], 'float32'), 0, 1); rim = np.clip(1 - N[..., 2], 0, 1) ** 1.6 * np.clip(0.3 + N[..., 1] + 0.5 * N[..., 0], 0, 1.3); pearl = np.array([0.60, 0.72, 0.86], 'float32'); rgb = (pearl * (0.05 + 0.62 * lit ** 1.4)[..., None] + s.QPK * (0.12 * lit * G)[..., None] + s.QIC * (0.55 * rim)[..., None]) * (0.34 + 0.66 * G)[..., None]
        cm = np.maximum(cer, tem); inside = (cm > 0.012); sul = ((G < 0.42) & inside) | ~inside; dist = cv2.distanceTransform((~sul).astype('uint8'), cv2.DIST_L2, 5); band = np.exp(-((dist - 0.030 * k) / (0.024 * k)) ** 2) * inside * np.clip(cm * k * 0.4, 0, 1); ys, xs = np.nonzero((G < 0.5) & (np.maximum(cm, cbl) > 0.02)); out = (rgb.astype('float32'), al, band.astype('float32'), np.stack([xs - w / 2, ys - h * 0.435], 1).astype('float32'), G); s._Q[key] = out; return out
    def _qput(s, rgb, al, X, Y, oy=0.5):
        """Lay a painted piece on the sheet with its middle at X, Y."""
        h, w = al.shape; x0, y0 = int(round(X / 2 - w / 2)), int(round(Y / 2 - h * oy)); a0, a1, b0, b1 = max(0, y0), min(540, y0 + h), max(0, x0), min(960, x0 + w)
        if a1 > a0 and b1 > b0: q = al[a0 - y0:a1 - y0, b0 - x0:b1 - x0, None]; s._im[a0:a1, b0:b1] = s._im[a0:a1, b0:b1] * (1 - q) + rgb[a0 - y0:a1 - y0, b0 - x0:b1 - x0] * q
    def k_stillwater(s, cfg, u, tau, t):
        """Someone over eighty stands at the edge of still water, and the reflection is their memory, decades younger; when the voice says they hold, the water goes still. Then 290 lights, 79 of them bright; a brain whose outer layer glows whole; two brains, one clear, one with motes of amber that dim nothing; and last a small party walking close together into a clearing sky, on a path that is a strand of their genes."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; X, Y = Q['X'], Q['Y']; cx = 1450.0; n1 = s._qnoise(960, 540, 170, 71, 5, 2.4); side = np.clip((X - 960) / 160, 0, 1) if False else np.clip((X - 930) / 220, 0, 1)
        a1 = 1 - w('team', 0.9, -0.3); a2 = w('team', 1.0, -0.1) * (1 - w('outer', 1.0, -0.6)); a3 = w('brains', 1.4, 0.2) * (1 - w('share', 0.9, -0.5)); a4 = w('share', 1.2, -0.1)
        if a1 > 0.01:                                                             # the shore
            yw = 508.0; hold = w('hold', 1.0, -0.3); glow = np.exp(-((X - cx) / 420) ** 2 - ((Y - yw) / 210) ** 2); s._im += (glow * (0.35 + 0.8 * n1) * side * a1)[..., None] * np.array([0.05, 0.12, 0.18], 'float32')
            old, young = np.array([0.72, 0.82, 0.92], 'float32'), s.QGD * 0.8 + s.QWM * 0.2; keep = s._im; s._im = np.zeros_like(keep); body = s._qbody(s._qjoints('stand', 0.8 * t, wear=0, hair=0), 156); my = w('memory', 1.4, -0.6); s._qstand(body, cx, yw, young, amb=0.22, dif=0.95, rim=0.8, rcol=s.QWM); fig = s._im; s._im = keep
            rw = int(yw / 2); rows = np.arange(rw, min(540, 2 * rw)); src = fig[2 * rw - rows - 1]; d = (rows - rw).astype('float32'); A = (1 - 0.96 * hold) * (0.8 + d * 0.026); shx = A * np.sin(d * 0.30 - 2.2 * t) + 0.6 * A * np.sin(d * 0.13 + 1.5 * t); mx = (np.arange(960, dtype='float32')[None, :] + shx[:, None]).astype('float32'); src = cv2.remap(src.astype('float32'), mx, np.broadcast_to(np.arange(len(rows), dtype='float32')[:, None], mx.shape).astype('float32'), cv2.INTER_LINEAR)
            wat = np.exp(-d / 95)[:, None] * (0.45 + 0.75 * s._qnoise(960, 540, 30, 72, 4, 7.0)[rw:rw + len(rows)] * (1 - 0.45 * hold)) * np.exp(-((X[rw:rw + len(rows)] - cx) / 330) ** 2) * side[rw:rw + len(rows)]; s._im[rw:rw + len(rows)] += (wat * a1)[..., None] * np.array([0.05, 0.13, 0.17], 'float32') + src * (a1 * my * (0.62 + 0.5 * hold) * np.exp(-d / 260))[:, None, None]
            s._qstand(body, cx, yw, old, a=a1, amb=0.12, dif=0.85, rim=0.75, rcol=s.QIC); s._qglow(cx + 2, yw - 292, s.QIC, 0.16 * a1, 34); s._qglow(cx, yw + 292, s.QGD, (0.14 + 0.20 * hold) * a1 * my, 44)
            f = np.linspace(-1, 1, 900); s._qp(cx + f * 420, yw + 0.6 * np.sin(f * 60 + 2 * t) * (1 - hold), s.QIC, a1 * 1.1 * (1 - f ** 2) ** 1.5, 0.9)
            for i_ in range(4): q = ((t * 0.32 + i_ / 4) % 1); an = np.linspace(0, 6.2832, 420); s._qp(cx + np.cos(an) * (40 + 330 * q), yw + 4 + np.sin(an) * (4 + 34 * q) * (np.sin(an) > 0) , s.QIC, 0.65 * a1 * (1 - q) ** 1.5 * (1 - hold) * (np.sin(an) > 0), 0.9)
            s._qlab(cx - 208, 330, 'OVER 80', s.QIC, w('eighty', 0.6, -0.3) * a1); s._qlab(cx + 262, 664, 'A MEMORY 20 TO', s.QGD, w('twenty', 0.6) * a1); s._qlab(cx + 262, 696, '30 YEARS YOUNGER', s.QGD, w('twenty', 0.6) * a1)
        # 290 lights, 79 of them bright; they gather into the brain
        i = np.arange(290); an = i * 2.3999632 + 0.05 * t; rr = 322 * np.sqrt((i + 0.5) / 290); lx, ly = cx + rr * np.cos(an), 470 + rr * np.sin(an) * 0.96
        if 'pk' not in Q: Q['pk'] = np.random.RandomState(79).permutation(290)
        if a2 > 0.01 or (tau > T['team'] and tau < T['outer'] + 1):
            on = np.clip((tau - T['followed'] - 0.05 + 0.4 - 1.7 * i / 290) / 0.35, 0, 1); br = np.where(Q['pk'] < 79, ease((tau - T['examined'] - 0.3 - 1.4 * Q['pk'] / 79) / 0.4), 0); go = w('outer', 1.0, -0.9); X_, Y_ = lx + (cx - lx) * 0.35 * go, ly + (440 - ly) * 0.35 * go; dimm = (1 - 0.55 * w('examined', 1.2) * (br < 0.5)) * on * a2 * (0.9 + 0.1 * np.sin(2 * t + i))
            s._qp(X_, Y_, s.QIC[None] * (1 - br)[:, None] + s.QGD[None] * br[:, None], (52 + 150 * br) * dimm, 3.0 + 1.6 * br); s._qp(X_, Y_, s.QIC[None] * (1 - br)[:, None] + s.QGD[None] * br[:, None], (90 + 420 * br) * dimm * 0.35, 9.0)
            s._qlab(cx - 170, 106, '290 FOLLOWED', s.QIC, w('two', 0.6) * a2); s._qlab(cx + 170, 106, '79 BRAINS EXAMINED', s.QGD, w('seventy', 0.45, 0.1) * a2)
        nb = s.N
        if a3 > 0.01:
            two = w('never', 1.4, -0.7); lay = w('outer', 1.2, -0.1); cor = lay * (1 - 0.35 * two); oth = w('others', 1.0, -0.3); un = w('untouched', 0.9, -0.3)
            for sd in ((0,) if two < 0.01 else (-1, 1)):
                Wb = 320; k = 1 - 0.36 * two; rgb, al, band, sp, G = s._qbrain(Wb); X_ = cx + sd * 232 * two; Y_ = 455 + 6 * math.sin(0.7 * t + sd); v = a3 if sd <= 0 else a3 * (two if two < 1 else 1) * (0.35 + 0.65 * oth)
                img = rgb * (1 - 0.35 * lay + 0.45 * two) + (s.QGD * (1 - 0.75 * two) + s.QIC * 0.55 * two) * (band * (0.95 * cor))[..., None]; 
                if sd > 0 and oth > 0:                                                  # motes that settle in the folds and change nothing else
                    if 'mt' not in Q: rs = np.random.RandomState(5); m_ = sp[rs.randint(0, len(sp), 1500)]; m_ = m_[(m_[:, 1] < 34)]; ke = [m_[0]]; [ke.append(q) for q in m_ if min(np.hypot(*(np.array(ke) - q).T)) > 23]; Q['mt'] = np.array(ke[:44])
                    M = Q['mt']; o_ = ease((tau - T['others'] + 0.1 - 1.0 * np.arange(len(M)) / len(M)) / 0.45); h0, w0 = al.shape; img = img.copy()
                    for (mx_, my_), oo in zip(M, o_):
                        if oo < 0.01: continue
                        rr_ = 6.6 * (0.6 + 0.4 * oo) + 1.6 * math.sin(mx_ * 3.1); cx0, cy0 = mx_ + w0 / 2, my_ + h0 * 0.435 - 14 * (1 - oo); a0_, a1_, b0_, b1_ = int(max(0, cy0 - 10)), int(min(h0, cy0 + 11)), int(max(0, cx0 - 10)), int(min(w0, cx0 + 11)); yy, xx = np.mgrid[a0_:a1_, b0_:b1_].astype('float32'); dd = np.hypot(xx - cx0, yy - cy0); mk = (np.clip(rr_ - dd + 0.5, 0, 1) * oo)[..., None]; sh = np.clip(0.50 + 0.62 * (cx0 - xx + cy0 - yy) / (1.42 * rr_), 0.16, 1.1); hl = np.exp(-((xx - cx0 + 0.35 * rr_) ** 2 + (yy - cy0 + 0.4 * rr_) ** 2) / (0.09 * rr_ ** 2 + 0.6)); halo = np.exp(-(np.maximum(dd - rr_, 0) / 1.8) ** 2)[..., None] * oo; img[a0_:a1_, b0_:b1_] = img[a0_:a1_, b0_:b1_] * (1 - 0.55 * halo) * (1 - mk) + (np.array([1.0, 0.44, 0.10], 'float32') * sh[..., None] * 1.15 + s.QWM * 0.7 * hl[..., None]) * mk
                s._qglow(X_, Y_, s.QIC, 0.055 * v, 230 * k)
                if k < 0.999: h_, w_ = al.shape; img = cv2.resize(img, (int(w_ * k), int(h_ * k)), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (int(w_ * k), int(h_ * k)), interpolation=cv2.INTER_AREA)
                s._qput(img, al * v, X_, Y_, 0.435); j = (s.rnd[:5200, 4] * (len(sp) - 1)).astype(int); jx_, jy_ = (s.rnd[:5200, 0] - 0.5) * 2.4, (s.rnd[:5200, 1] - 0.5) * 2.4; wv = np.exp(-(((sp[j, 0] / 170 * 0.5 + 0.6 * sp[j, 1] / 170 - 0.33 * t) % 1 - 0.5) / 0.09) ** 2); s._qp(X_ + sp[j, 0] * 2 * k + jx_, Y_ + sp[j, 1] * 2 * k + jy_, s.QWM, v * wv * (0.55 + 0.5 * un) * 0.9, 1.5)
            s._qlab(cx, 128, 'THE OUTER LAYER', s.QGD, w('outer', 0.6, 0.2) * (1 - two) * a3); s._qlab(cx - 232, 690, 'NEVER BUILT IT UP', s.QIC, w('never', 0.5, -0.1) * a3); s._qlab(cx + 232, 690, 'BUILT IT UP, UNTOUCHED', s.QIC, w('others', 0.5, 0.2) * a3)
        if a4 > 0.01:                                                              # the walk
            yg = 716.0; clo = w('close', 1.8, -0.5); q_ = w('quicker', 1.2, -0.3); mood = w('less', 2.0, -0.3); gene = w('edge', 1.4, -0.7); hzn = np.exp(-np.clip(yg - Y, 0, None) / 250) * (Y < yg + 2) * side
            cl = np.clip(s._qnoise(960, 540, 120, 74, 5, 2.8) - 0.30 - 0.62 * mood * np.exp(-((X - cx - 60) / 420) ** 2), 0, 1); s._im += (hzn * (0.55 + 0.6 * n1) * a4)[..., None] * np.array([0.035, 0.09, 0.14], 'float32') + (np.exp(-((X - cx - 90) / 360) ** 2 - ((Y - yg) / 230) ** 2) * mood * (0.5 + 0.5 * n1) * a4 * (Y < yg + 2) * side)[..., None] * (s.QGD * 0.42 + s.CORAL * 0.10); s._im += (cl * np.exp(-((Y - 330) / 120) ** 2) * side * a4 * (1 - 0.9 * mood))[..., None] * np.array([0.20, 0.26, 0.33], 'float32')
            sp_ = tau - T['share']; sp2 = max(0, tau - T['quicker']); go = 0.92 * sp_ + 0.40 * sp2 * min(1, sp2 / 1.5) * 0.9; adv = go * 88
            who = [(-2, 0.94, 1, 1, s.QPK * 0.55 + s.QWM * 0.35), (-1, 1.02, 0, 0, s.QIC * 0.85), (0, 1.0, 0, 1, s.QWM * 0.95), (1, 0.97, 1, 2, s.QGN * 0.7 + 0.12), (2, 0.90, 2, 0, s.QGD * 0.55 + s.QIC * 0.3)]
            for j_ in (0, 4, 1, 3, 2):
                q, hh, we, ha, c_ = who[j_]; far = 330 * (1 if q > 0 else -1) * (1 - clo) if q else 0; X_ = cx + 20 + q * 92 + far; a_ = a4 * (1 if q == 0 else clo); H = int(150 * hh); body = s._qbody(s._qjoints('walk', 2 * math.pi * (go * 0.92 + 0.17 * j_), 0.82 + 0.30 * q_, we, ha), H)
                tr = np.linspace(0, 1, 260); 
                s._qp(X_ - 14 - tr * 150, yg - 5 - 9 * tr * np.abs(np.sin(tr * 7 + 5 * t + j_)), s.QGN * 0.7 + s.QWM * 0.3, a_ * q_ * (1 - tr) ** 1.6 * 4.5, 1.8)
                s._im += (np.exp(-((X - X_ + 14) / 74) ** 2 - ((Y - yg - 7) / 9) ** 2) * 0.20 * a_)[..., None] * c_; s._qstand(body, X_, yg + 2, c_, lx=0.2 + 0.4 * mood, ly=0.62, a=a_, amb=0.16 + 0.06 * mood, dif=0.9, rim=0.75, rcol=s.QWM * mood + s.QIC * (1 - mood))
            for q in (-1.5, -0.5, 0.5, 1.5): s._qglow(cx + 20 + q * 92, yg - 170, s.QWM, 0.10 * clo ** 3 * a4, 44)
            ph_ = np.linspace(0, 1, 2600); gx = 1010 + 880 * ph_; an = (gx + adv) * 0.030; amp = 26; ed = np.clip((gx - 1010) / 120, 0, 1) * np.clip((1890 - gx) / 80, 0, 1)
            for sg, c_ in ((1, s.QIC), (-1, s.QGN)): y_ = 762 + sg * amp * np.sin(an); dp = 0.55 + 0.45 * sg * np.cos(an); s._qp(gx, y_, c_, a4 * ed * dp * (0.25 + 0.85 * gene), 1.1)
            n0 = int((1010 + adv) * 0.030 / (math.pi / 6)); 
            for m_ in range(n0 - 2, n0 + 56):
                rx = m_ * math.pi / 6 / 0.030 - adv
                if 1015 < rx < 1885: s_ = math.sin(m_ * math.pi / 6); special = (m_ % 19) == 7; s._qline([(rx, 762 - amp * s_), (rx, 762 + amp * s_)], 40, s.QGD if special else s.QIC * 0.8, a4 * float(np.interp(rx, [1010, 1130, 1810, 1890], [0, 1, 1, 0])) * (0.10 + 0.30 * gene + (2.2 * gene if special else 0)), 1.0 + 0.5 * special)
            s._qlab(cx, 822 - 4, 'A SMALL EDGE IN THEIR GENES', s.QGD, w('edge', 0.6) * a4)
        s._qbase(cx + s.gau[:, 0] * 300, 420 + s.gau[:, 1] * 230, s.QIC, 0.9 * (s.rnd[:, 2] > 0.965) * (0.6 + 0.4 * np.sin(1.4 * t + 30 * s.rnd[:, 3])) * np.clip((cx + s.gau[:, 0] * 300 - 1010) / 60, 0, 1), 0.95)
        return s._qend(cfg)
    def _qroom(s, kind, t, W_=236, H_=166):
        """One lit room as a shadow play: a mask of what stands in front of the lamp. Drawn four times too large and shrunk."""
        z = 2; M = np.zeros((H_ * z, W_ * z), 'uint8'); P = lambda q: tuple(int(round(v * z * 16)) for v in q); sn, cs = math.sin, math.cos
        def ln(*q, th=8):
            for a, b in zip(q[:-1], q[1:]): cv2.line(M, P(a), P(b), 255, max(1, int(th * z)), cv2.LINE_AA, 4)
        dot = lambda x, y, r: cv2.circle(M, P((x, y)), int(r * z * 16), 255, -1, cv2.LINE_AA, 4); poly = lambda *q: cv2.fillPoly(M, [np.array([P(v) for v in q], 'int32')], 255, cv2.LINE_AA, 4); F = H_ - 6
        def stand(x, h=112, lean=0.0, face=1, hair=0, skirt=False):                 # a standing body; gives back the shoulder
            sx, sy = x + lean * h, F - 0.80 * h; ln((x - 5, F - 3), (x - 3 + lean * 0.4 * h, F - 0.48 * h), th=10); ln((x + 6, F - 3), (x + 3 + lean * 0.4 * h, F - 0.48 * h), th=10); ln((x + lean * 0.4 * h, F - 0.46 * h), (sx, sy + 6), th=21); poly((x - 14, F - 0.22 * h), (x + 15, F - 0.22 * h), (sx + 9, sy + 14), (sx - 9, sy + 14)) if skirt else None; ln((sx, sy), (sx + 2 * face, sy - 12), th=7); dot(sx + 3 * face, sy - 0.135 * h - 4, 9.5); dot(sx - 6 * face, sy - 0.18 * h - 3, 6) if hair else None; return sx, sy + 4
        def sit(x, y, face=1, hair=0, back=0.0):                                    # a seated one, hips at x, y
            sx, sy = x - face * back * 40, y - 46; ln((x, y), (sx, sy), th=21); ln((x, y + 3), (x + face * 34, y + 1), th=12); ln((x + face * 34, y + 1), (x + face * 36, F - 3), th=10); ln((x + face * 36, F - 3), (x + face * 46, F - 3), th=6); ln((sx, sy), (sx + 2 * face, sy - 12), th=7); dot(sx + 3 * face, sy - 21, 9.5); dot(sx - 6 * face, sy - 25, 6) if hair else None; return sx, sy + 4
        if kind == 'read':
            ln((74, F - 36), (74, F - 88), th=22); ln((74, F - 26), (122, F - 26), th=24); ln((66, F - 4), (66, F - 20), th=5); ln((126, F - 4), (126, F - 20), th=5); x, y = sit(92, F - 42, 1, 1, 0.12); ln((x, y), (x + 14, y + 26), (x + 34, y + 14), th=7); q = 2 * sn(0.5 * t); poly((x + 28, y + 16), (x + 46, y - 4 + q), (x + 49, y - 1 + q), (x + 33, y + 20)); poly((x + 30, y + 18), (x + 56, y + 6), (x + 57, y + 10), (x + 33, y + 22)); ln((182, F), (182, 50), th=3); poly((164, 58), (200, 58), (192, 32), (172, 32)); ln((172, F - 2), (192, F - 2), th=4)
        elif kind == 'piano':
            poly((136, F), (136, F - 74), (196, F - 74), (196, F)); poly((112, F - 46), (140, F - 46), (140, F - 38), (112, F - 38)); ln((116, F), (116, F - 40), th=4); ln((44, F - 34), (84, F - 34), th=6); ln((50, F), (50, F - 32), th=4); ln((78, F), (78, F - 32), th=4); x, y = sit(64, F - 40, 1, 0, -0.10 + 0.05 * sn(1.4 * t)); a = 3 * sn(7 * t); ln((x, y), (x + 20, y + 24), (118, F - 52 + a), th=7); ln((x, y), (x + 22, y + 20), (126, F - 52 - a), th=7); poly((152, F - 74), (180, F - 74), (176, F - 92), (156, F - 92))
        elif kind == 'dance':
            c = 9 * sn(1.3 * t); x1, y1 = stand(100 + c, 116, 0.05 * cs(1.3 * t), 1); x2, y2 = stand(136 + c, 106, -0.06 + 0.05 * cs(1.3 * t), -1, 1, True); ln((x1, y1), (x1 - 2 + 16, y1 + 22), (x2 - 2, y2 + 22), th=7); u_ = 6 * sn(1.3 * t); ln((x1, y1), (x1 + 22, y1 - 6), (x1 + 46, y1 - 22 + u_), th=6); ln((x2, y2), (x1 + 46, y1 - 22 + u_), th=6)
        elif kind == 'paint':
            ln((158, F), (172, 44), th=4); ln((196, F), (178, 44), th=4); poly((140, 52), (200, 46), (203, 104), (143, 110)); x, y = stand(86, 114, 0.02, 1, 1, True); a = 1.8 * t; ln((x, y), (x + 26, y + 16), (134 + 5 * sn(a), y + 4 + 11 * cs(a * 0.8)), th=7); ln((x, y), (x + 12, y + 28), (x + 28, y + 34), th=7); dot(x + 32, y + 34, 7)
        elif kind == 'plants':
            x, y = stand(78, 114, 0.04, 1); ln((x, y), (x + 20, y + 22), (x + 44, y + 16), th=7); poly((x + 40, y + 10), (x + 60, y + 10), (x + 58, y + 30), (x + 42, y + 30)); ln((x + 58, y + 24), (x + 76, y + 6), th=4)
            for px, h in ((160, 40), (190, 58), (214, 34)):
                poly((px - 11, F - 22), (px + 11, F - 22), (px + 8, F), (px - 8, F)); ln((px, F - 20), (px + 2 * sn(t + px), F - 22 - h), th=3)
                for j in range(5): b = (F - 28 - h * (j + 1) / 5.5); g = 1 if j % 2 else -1; e = 13 - j; cv2.ellipse(M, (int((px + g * e * 0.7) * z), int(b * z)), (int(e * 0.75 * z), int(4 * z)), -28 * g + 4 * sn(t + j), 0, 360, 255, -1, cv2.LINE_AA)
        elif kind == 'cook':
            poly((132, F), (132, F - 46), (206, F - 46), (206, F)); poly((146, F - 48), (184, F - 48), (184, F - 68), (146, F - 68)); ln((184, F - 62), (198, F - 64), th=4); x, y = stand(98, 112, 0.05, 1, 1); a = 3.2 * t; ln((x, y), (x + 18, y + 22), (164 + 7 * cs(a), F - 82 + 2 * sn(a)), th=7); ln((164 + 7 * cs(a), F - 84), (166 + 9 * cs(a), F - 62), th=3)
            for px in (38, 52, 66): ln((px, 30), (px, 46), th=2); cv2.ellipse(M, (int(px * z), int(52 * z)), (int(6 * z), int(7 * z)), 0, 0, 360, 255, -1, cv2.LINE_AA)
            ln((28, 30), (78, 30), th=3)
        elif kind == 'talk':
            ln((86, F - 46), (154, F - 46), th=6); ln((120, F - 44), (120, F), th=6); ln((104, F - 2), (136, F - 2), th=5); x, y = sit(58, F - 38, 1, 0); x2, y2 = sit(182, F - 38, -1, 1); a = 7 * sn(2.1 * t); ln((x, y), (x + 20, y + 20), (x + 34, y + 6 - max(0, a)), th=7); ln((x2, y2), (x2 - 20, y2 + 20), (x2 - 36, y2 + 8 - max(0, -a)), th=7)
            for px in (46, 194): ln((px, F - 30), (px, F - 84), th=5); ln((px, F - 30), (px + (24 if px < 100 else -24), F - 30), th=5)
            poly((104, F - 50), (114, F - 50), (113, F - 60), (105, F - 60)); poly((128, F - 50), (138, F - 50), (137, F - 60), (129, F - 60))
        elif kind == 'stars':
            x, y = stand(88, 112, 0.05, 1); ln((118, F - 78), (182, F - 118), th=11); ln((108, F - 72), (120, F - 79), th=7); ln((146, F - 94), (134, F), th=4); ln((146, F - 94), (148, F), th=4); ln((146, F - 94), (166, F), th=4); ln((x, y), (x + 14, y + 20), (120, F - 74), th=7)
        elif kind == 'rest':
            ln((70, F - 34), (176, F - 34), th=22); ln((68, F - 40), (62, F - 76), th=18); ln((178, F - 40), (180, F - 58), th=16); ln((76, F), (76, F - 20), th=5); ln((170, F), (170, F - 20), th=5); ln((96, F - 54), (158, F - 48), th=17); dot(82, F - 68, 10); ln((88, F - 60), (98, F - 54), th=9); q = 1.5 * sn(1.1 * t); cv2.ellipse(M, (int(128 * z), int((F - 62 - q) * z)), (int(17 * z), int(9 * z)), 0, 0, 360, 255, -1, cv2.LINE_AA); dot(144, F - 71 - q, 7); poly((139, F - 75 - q), (141, F - 84 - q), (145, F - 77 - q)); poly((144, F - 77 - q), (149, F - 84 - q), (150, F - 74 - q)); ln((112, F - 60), (104, F - 72 + 3 * sn(1.7 * t)), th=3)
        elif kind == 'stretch':                                                    # the same step, in both windows, at the same moment
            a = 0.5 - 0.5 * cs(2.0 * t); lean = 0.10 * sn(1.0 * t); x, y = stand(118, 116, lean, 1); 
            for g in (-1, 1): b = 0.3 + 2.5 * a; ln((x + g * 6, y), (x + g * (6 + 24 * sn(b)), y + 24 * cs(b)), (x + g * (6 + 24 * sn(b) + 22 * sn(b + 0.15)), y + 24 * cs(b) + 22 * cs(b + 0.15)), th=7)
        return cv2.resize(M, (W_ // 2, H_ // 2), interpolation=cv2.INTER_AREA).astype('float32') / 255
    def k_ninewindows(s, cfg, u, tau, t):
        """A block of flats at night: nine windows, nine different lives. Two windows then do the same exercise, step for step, and carry the same drop of blood; and a board of exactly 89 lamps on the roof reads the windows, and calls two of three right."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; X, Y = Q['X'], Q['Y']; rs = np.random.RandomState(6); ox = 86
        wx = [ox + 24 + 272 * (k % 3) for k in range(9)]; wy = [252 + 204 * (k // 3) for k in range(9)]; W_, H_ = 236, 166; n1 = s._qnoise(960, 540, 170, 81, 5, 2.4)
        if 'wall' not in Q:
            a = np.zeros((540, 960), 'float32'); br = s._qnoise(960, 540, 3.2, 82, 2, 3.0); m = ((X > ox - 8) & (X < ox + 836) & (Y > 236)).astype('float32'); course = 0.75 + 0.25 * ((Y / 9) % 1 > 0.22); Q['wall'] = m * (0.35 + 0.55 * br + 0.3 * s._qnoise(960, 540, 60, 83, 3)) * course * np.clip((X - ox + 200) / 900, 0.3, 1)
        s._im += (np.exp(-((X - 500) / 560) ** 2 - ((Y - 330) / 260) ** 2) * (0.3 + 0.8 * n1))[..., None] * np.array([0.035, 0.08, 0.13], 'float32'); s._im = s._im * (1 - (Q['wall'] > 0)[..., None] * 0.9) + Q['wall'][..., None] * np.array([0.030, 0.070, 0.095], 'float32')
        kinds = ['read', 'dance', 'piano', 'plants', 'talk', 'paint', 'cook', 'rest', 'stars']; hue = np.array([[1.0, .70, .36], [1.0, .52, .46], [.95, .78, .50], [.62, .88, .58], [1.0, .66, .34], [.98, .74, .56], [1.0, .60, .30], [.46, .66, .98], [.42, .56, .92]], 'float32'); order = [4, 1, 6, 2, 3, 8, 0, 5, 7]; ex = w('often', 1.0, -0.4) * (1 - w('computer', 0.9, -0.5)); bl = w('blood', 0.9, -0.5) * (1 - w('computer', 0.9, -0.5)); pc = w('computer', 1.0, -0.2); verd = w('tell', 1.0)
        for k in range(9):
            o_ = float(ease((tau - T['way'] + 0.5 - 0.62 * order.index(k)) / 0.7)) if order.index(k) else float(ease((tau - 0.9) / 0.8)); x0, y0 = wx[k], wy[k]; pair = k in (3, 4); f = o_ * (1 - (0.80 * ex if not pair else 0)) * (1 - 0.45 * pc * (1 - verd)) * (1 - (0.72 * verd if k < 6 else 0)); jx, jy = x0 // 2, y0 // 2; h_, w_ = H_ // 2, W_ // 2; yy, xx = np.mgrid[0:h_, 0:w_].astype('float32'); lx, ly = {0: (91, 22), 7: (112, 34)}.get(k, (w_ * 0.5, 14))
            lamp = 0.28 + 0.95 * np.exp(-((xx - lx) / 46) ** 2 - ((yy - ly) / 40) ** 2); fl = 1 + (0.13 * math.sin(5 * t) * math.sin(2.3 * t) if k == 7 else 0.02 * math.sin(3 * t + k)); room = np.repeat((lamp * f * fl * 0.62)[..., None], 3, 2) * (hue[k] * (1 - (ex if pair else 0)) + s.QWM * (ex if pair else 0)); room = room + 0.018
            sil = s._qroom(kinds[k], t + k) if f > 0.02 else np.zeros((h_, w_), 'float32')
            if pair and ex > 0.01: sil = sil * (1 - ex) + s._qroom('stretch', t) * ex * (1 - bl)
            room = room * (1 - 0.93 * sil[..., None]) + (np.clip(cv2.GaussianBlur(sil, (0, 0), 1.3) - sil, 0, 1) * f * 0.25)[..., None] * s.QWM; room = room * (1 - 0.60 * (bl if pair else 0)); tw_ = 1.0 if k == 3 else 0.965
            if k == 8: room += (np.exp(-((xx - 96) / 16) ** 2 - ((yy - 14) / 12) ** 2) * 0.25 * f)[..., None] * s.QIC
            s._im[jy:jy + h_, jx:jx + w_] = room; fr = np.array([(x0, y0), (x0 + W_, y0), (x0 + W_, y0 + H_), (x0, y0 + H_), (x0, y0)], 'float32'); vc, va = s.QIC * 0.75, 0.55 + 0.35 * f
            if k >= 6: r_ = w('only', 0.28, 0.02 + 0.42 * (k - 6)); vc = vc * (1 - r_) + (s.QGN if k < 8 else s.CORAL) * r_; va += 1.6 * r_; s._qglow(x0 + W_ / 2, y0 + H_ / 2, s.QGN if k < 8 else s.CORAL, 0.06 * r_, 150)
            s._qline(fr, 820, vc, va, 0.95); s._qline([(x0 + W_ / 2, y0 + 2), (x0 + W_ / 2, y0 + H_ - 2)], 150, s.QIC * 0.3, 0.25 * (1 - ex) + 0.02, 0.9); s._qline([(x0 - 7, y0 + H_ + 6), (x0 + W_ + 7, y0 + H_ + 6)], 260, s.QIC, 0.55 + 0.4 * f, 1.0)
            s._im += (np.exp(-((X - x0 - W_ / 2) / 150) ** 2 - ((Y - y0 - H_ / 2) / 110) ** 2) * 0.055 * f)[..., None] * hue[k] * (Q['wall'] > 0)[..., None]
            if pair and bl > 0.01:                                                 # one drop each, and nothing in it to tell them apart
                cx_, cy_ = x0 + W_ / 2, y0 + H_ / 2 + 10; dx, dy = X - cx_, Y - cy_; q = np.clip((-dy + 8) / 58, 0, 1); rad = np.where(dy > -8, np.hypot(dx, dy + 0) / (34 * tw_), np.abs(dx) / np.maximum(34 * tw_ * (1 - q) ** 0.75 * np.sqrt(1 - (8 / 34) ** 2 * 0), 0.5)); ins = np.clip((1 - rad) * 14, 0, 1) * (dy > -66) * (dy < 36); sh = 0.28 + 0.85 * np.exp(-((dx + 12) ** 2 + (dy + 2) ** 2) / 300) + 0.35 * np.clip(rad, 0, 1) ** 4; s._im = s._im * (1 - ins[..., None] * bl) + (ins * sh * bl)[..., None] * np.array([1.0, 0.36, 0.34], 'float32') * 1.0; s._qglow(cx_, cy_, s.CORAL, 0.10 * bl, 60)
                for j in range(7): an = j * 2.4 + (1.9 + 0.35 * math.sin(3.7 * j) if k == 4 else 0.0); s._qp([cx_ + 5 * math.sqrt(j) * 2.0 * math.cos(an + 0.3 * t)], [cy_ + 4 + 4 * math.sqrt(j) * 2.0 * math.sin(an + 0.3 * t)], s.QWM, 34 * bl, 2.2)
        # the board of 89 lamps
        n = np.arange(89); r_ = np.where(n < 29, 0, np.where(n < 59, 1, 2)); c_ = np.where(n < 29, n + 0.5, np.where(n < 59, n - 29, n - 59)); bx, by = ox + 43 + c_ * 26.0 - 6, 148 + r_ * 26; on = np.clip((tau - T['given'] - 0.25 - 0.75 * n / 89) / 0.2, 0, 1); tw = 0.75 + 0.25 * np.sin(6 * t + n * 1.7)
        brd = pc; s._qlab(ox + 414, 160, 'NINE INVENTED LIVES, TO ILLUSTRATE', s.QIC, w('way', 0.6, 0.1) * (1 - w('computer', 0.5, -0.7))); s._qp(bx, by, s.QIC, 16 * brd * (1 - on), 2.6); s._qp(bx, by, s.QGN * 0.7 + 0.25, on * (150 + 60 * tw), 3.6); s._qp(bx, by, s.QGN, on * 130 * tw, 10.0); s._qline([(ox + 14, 130), (ox + 814, 130), (ox + 814, 218), (ox + 14, 218), (ox + 14, 130)], 1700, s.QIC, 0.9 * brd, 0.9)
        for x_ in (ox + 120, ox + 700): s._qline([(x_, 218), (x_, 238)], 30, s.QIC, 0.5 * brd, 1.2)
        s._qline([(ox - 8, 238), (ox + 836, 238)], 900, s.QIC, 0.8, 1.0)
        scan = (tau - T['about']) / 1.7                                               # it reads the block from top to bottom
        if 0 < scan < 1: ys = 240 + 600 * scan; s._im += (np.exp(-((Y - ys) / 26) ** 2) * (X > ox) * (X < ox + 828) * 0.20 * math.sin(math.pi * scan))[..., None] * s.QGN; s._qline([(ox, ys), (ox + 828, ys)], 900, s.QGN, 1.6 * math.sin(math.pi * scan), 1.0)
        e2 = ex; s._qlab(wx[3] + W_ / 2, wy[3] - 34, 'SUPER AGER', s.QGD, e2); s._qlab(wx[4] + W_ / 2, wy[4] - 34, 'NEIGHBOUR', s.QIC, e2); s._qlab((wx[3] + wx[4] + W_) / 2, wy[6] - 33, 'REPORTED: JUST AS OFTEN', s.QWM, w('same', 0.5, -0.4) * (1 - w('blood', 0.5, -0.6))); s._qlab((wx[3] + wx[4] + W_) / 2, wy[6] - 33, 'NO DIFFERENCE FOUND', s.QWM, bl * w('blood', 0.6, 0.3))
        for k, tx in ((6, 'RIGHT'), (7, 'RIGHT '), (8, 'WRONG')): s._qlab(wx[k] + W_ / 2, wy[k] - 34, tx, s.QGN if k < 8 else s.CORAL * 1.1, w('only', 0.28, 0.02 + 0.42 * (k - 6)))
        s._qlab(ox + 646, 92, '89 FACTS, ONE LAMP EACH', s.QGN, w('facts', 0.6, -0.1))
        q = s.rnd; gx, gy = ox - 6 + q[:, 0] * 840, 240 + q[:, 1] * 600; free = ~((((gx - wx[0]) % 272) < W_ + 4) & (((gy - wy[0]) % 204) < H_ + 4)); s._qbase(gx, gy, s.QIC, 0.5 * free * (q[:, 2] > 0.70) * (0.4 + 0.6 * q[:, 3]), 0.8)
        return s._qend(cfg)
    def k_whicharrow(s, cfg, u, tau, t):
        """A great tree whose crown is a brain, and people on the grass. A stream of light runs between them: one way, then the other, then it stops, because nobody knows. At the close the crown lets words go like leaves, one of the people hurries, one keeps every light, and all of them walk together under the tree."""
        Q = s._q0(cfg, u, tau); w = lambda k_, d_=0.8, l_=0.0: s._qw(k_, tau, d_, l_); T = s._qT; X, Y = Q['X'], Q['Y']; bx, by = 1492.0, 508.0; Wb = 300
        if 'bt' not in Q:
            rgb, al, band, sp, G = s._qbrain(Wb); L = rgb.sum(2); h, w_ = al.shape; rs = np.random.RandomState(77); ys, xs = np.nonzero((al > 0.5) & (np.mgrid[0:h, 0:w_][0] < h * 0.80)); keep = rs.rand(len(xs)) < np.clip(0.25 + 0.9 * G[ys, xs], 0, 1); xs, ys = xs[keep], ys[keep]; i = rs.randint(0, len(xs), 26000); px = (xs[i] + rs.rand(26000) - w_ / 2) * 2 + rs.normal(0, 2.2, 26000); py = (ys[i] + rs.rand(26000) - h * 0.435) * 2 + rs.normal(0, 2.2, 26000); tr = s._qtree(41, 430, bx + 50, 824, 400, 1.0, 7)
            Q['bt'] = (px.astype('float32'), py.astype('float32'), (L[ys[i], xs[i]] / 1.7).astype('float32'), G[ys[i], xs[i]].astype('float32'), rs.rand((26000)).astype('float32'), rs.rand(26000).astype('float32'), tr)
        px, py, L, G, r1, r2, tr = Q['bt']; gath = w('itis', 3.4, -0.6); warm = max(0.25, w('everything', 1.6, -1.4)); wm2 = w('itis', 2.0, -0.2)
        n1 = s._qnoise(960, 540, 170, 91, 5, 2.4); hill = 800 - 34 * np.exp(-((X - bx) / 520) ** 2); sky = np.exp(-np.clip(hill - Y, 0, None) / 210) * np.clip((hill - Y) / 4 + 1, 0, 1); s._im += (sky * (0.35 + 0.8 * n1))[..., None] * np.array([0.035, 0.095, 0.15], 'float32') + (np.exp(-((X - 1240) / 520) ** 2 - ((Y - 800) / 190) ** 2) * (Y < hill) * (0.4 + 0.6 * n1) * wm2)[..., None] * (s.QGD * 0.30 + s.CORAL * 0.08)
        s._im *= np.clip((Y - 262) / 90, 0, 1)[..., None]; gr = s._qnoise(960, 540, 26, 92, 4, 5.0); fl = np.clip((Y - hill) / 5, 0, 1) * np.exp(-np.clip(Y - hill, 0, None) / 60); s._im += (fl * (0.3 + 0.9 * gr) * (0.5 + 0.9 * np.exp(-((X - bx) / 420) ** 2)))[..., None] * (np.array([0.05, 0.16, 0.16], 'float32') + s.QGD * 0.09 * wm2)
        # the tree
        hw = tr['h']; sw = 2.0 * np.sin(0.8 * t + hw * 2) * hw; s._qsoft(tr['X'] + sw, tr['Y'], (np.array([0.44, 0.58, 0.70], 'float32')[None] + s.QWM[None] * 0.22 * wm2) * (tr['sh'] * 0.85)[:, None], np.where(tr['S'] < 0.9, 0.3, 0.8), 0.62, 1.6)
        pulse = np.exp(-((((px / 640 + 0.35 * py / 420) + 0.5 - 0.20 * t) % 1 - 0.5) / 0.10) ** 2); q = r1; pal = np.where((q < 0.62)[:, None], s.QGN[None] * 0.85 + 0.08, np.where((q < 0.84)[:, None], s.QGD[None], s.QPK[None])); mixw = wm2 * 0.4; pal = pal * (1 - mixw) + s.QGD[None] * mixw; X_ = bx + px + 3 * np.sin(0.9 * t + py * 0.01) + 1.4 * np.sin(2.2 * t + r2 * 6); Y_ = by + py + 1.2 * np.sin(1.9 * t + r1 * 6); b = (0.10 + 1.25 * L) * (0.55 + 0.75 * r2) * (0.92 + 0.35 * warm)
        s._qsoft(X_, Y_, pal * b[:, None], np.full(len(X_), 0.62, 'float32') * np.clip(0.3 + G, 0, 1), 1.05, 1.2); on = r2 > 0.62; s._qp(X_[on], Y_[on], pal[on] * 0.65 + 0.3, (b * (0.9 + 1.6 * pulse) * 1.5)[on], 1.0); s._qglow(bx, by, s.QGN * (1 - mixw) + s.QGD * mixw, 0.05 + 0.05 * wm2, 250)
        # people on the grass
        soc, che, qk = w('sociable', 0.8, -0.3), w('cheerful', 0.8, -0.3), w('quick', 0.9, -0.3); wf = w('faster', 2.4, -1.2) * (1 - gath); few = w('rare', 1.2, -0.3) * (1 - w('itis', 0.9, -1.0)); xs_ = [300, 392, 560, 742]; tgt = [1010, 1096, 1186, 1286]; ppl = [('right', 1, 1, s.QPK * 0.55 + s.QWM * 0.35, soc, 91), ('left', 0, 0, s.QIC * 0.9, soc, 95), ('up', 2, 2, s.QGD * 0.7 + s.QWM * 0.25, che, 90), ('walk', 0, 1, s.QGN * 0.7 + 0.14, qk, 94)]
        for j_, (pose, we, ha, c_, lit, H) in enumerate(ppl):
            x_ = xs_[j_] + (tgt[j_] - xs_[j_]) * gath + (150 * wf if j_ == 3 else 0); go = gath > 0.002 and gath < 0.995 or gath >= 0.995; L_ = 0.42 + 0.58 * lit
            moving = (j_ == 3 and (qk > 0.05 or wf > 0)) or (0.002 < gath); ph = 2 * math.pi * (0.95 * t + 0.21 * j_); 
            if moving: k_ = (0.72 + 0.35 * max(wf, 0)) if gath < 0.002 else 0.85; body = s._qbody(s._qjoints('walk', ph * (1 + 0.0 * wf), k_, we, ha), H)
            else: P_ = s._qjoints('stand', 0.8 * t + j_, wear=we, hair=ha); P2 = s._qjoints(pose if pose != 'walk' else 'stand', 0.8 * t + j_, wear=we, hair=ha); e_ = lit * (1 - w('so', 1.0, -0.2) * (j_ == 2)); body = s._qbody([tuple(a * (1 - e_) + b_ * e_ for a, b_ in zip(p_, q_)) for p_, q_ in zip(P_, P2)], H)
            dimp = 1 - 0.5 * few * (j_ != 1); yb = 822 - 6 * gath; s._im += (np.exp(-((X - x_) / 62) ** 2 - ((Y - yb - 2) / 9) ** 2) * 0.24 * L_ * dimp)[..., None] * c_; s._qstand(body, x_, yb, c_ * (L_ * dimp + (0.35 * few if j_ == 1 else 0)), lx=0.7, ly=0.5, amb=0.18, dif=0.9, rim=0.75, rcol=s.QWM)
            if j_ == 3: tr_ = np.linspace(0, 1, 260); s._qp(x_ - 14 - tr_ * 190, yb - 6 - 10 * tr_ * np.abs(np.sin(tr_ * 7 + 6 * t)), s.QGN * 0.7 + s.QWM * 0.3, max(0.7 * qk * (1 - w('notother', 1.0)), 1.6 * wf) * (1 - tr_) ** 1.5 * 6, 1.9)
        s._qglow(346, 640, s.QWM, 0.10 * soc * (1 - gath), 40)
        if few > 0.01: k = np.arange(40); an = k * 2.39996 + 0.35 * t; lv = (k + 0.5) / 40; s._qp(392 + (50 - 14 * lv) * np.cos(an), 812 - 150 * lv + 9 * np.sin(an), s.QGD, few * (40 + 26 * np.sin(2 * t + k)) * (0.55 - 0.45 * np.sin(an)), 2.4)      # every light held close round one person
        # the stream between them
        fwd = w('healthy', 1.0, -0.2) * (1 - w('notother', 0.7, -0.2)); ask = (1 - w('healthy', 0.8, -0.2)) * w('nobody', 0.8, -0.2); rev = w('notother', 0.9, -0.1) * (1 - w('trial', 1.0, -0.4)); none = w('trial', 0.9, 0.0) * (1 - w('so', 0.8, -0.3)); f = np.linspace(0, 1, 3000); ax_ = np.array([1212.0, 872.0]); xx = ax_[0] + (ax_[1] - ax_[0]) * f; yy = 612 + 84 * f - 62 * np.sin(np.pi * f); wd = (s.gau[:3000, 0]) * (7 + 5 * np.sin(np.pi * f)); dirn = 0.5 + 0.5 * math.sin(2.6 * tau)
        for a_, sg, c_ in ((fwd + ask * dirn, 1, s.QGN * 0.6 + s.QWM * 0.4), (0.8 * rev + ask * (1 - dirn), -1, s.CORAL)):
            if a_ < 0.01: continue
            fl_ = 0.5 + 0.5 * np.sin((f * sg - 0.55 * t) * 2 * np.pi * 5); s._qp(xx, yy + wd, c_, a_ * (0.5 + 2.4 * fl_ ** 3) * np.sin(np.pi * np.clip(f, 0.03, 0.97)) ** 0.4, 1.4); s._qp(xx, yy, c_, a_ * 0.9, 1.2); tip, bk = (xx[-1], yy[-1]) if sg > 0 else (xx[0], yy[0]), sg; d_ = np.array([-0.80, 0.60]) if sg > 0 else np.array([0.80, -0.35]); d_ /= np.hypot(*d_); nrm = np.array([-d_[1], d_[0]]); A_ = np.array(tip) + d_ * 14
            for z_ in (-1, 1): s._qline([A_, A_ - d_ * 44 + nrm * 26 * z_], 260, c_, 2.6 * a_, 1.7)
            s._qglow(A_[0], A_[1], c_, 0.22 * a_, 34)
        s._qp(xx, yy, s.QIC, none * 1.5 * (np.sin(f * 2 * np.pi * 11) > 0.1) * (0.8 + 0.2 * math.sin(3 * t)), 1.2); s._qlab(1030, 486, '?', s.QWM, max(none, 0.8 * ask), 74)
        # words let go like leaves
        for i_, (wd_, x_, y_, sz) in enumerate((('halcyon', 1010, 452, 44), ('quip', 1106, 338, 42), ('mellow', 1800, 300, 40), ('lilt', 1016, 590, 42), ('candour', 1784, 700, 40), ('evergreen', 1130, 690, 44))):
            p = float(np.clip((tau - T['words'] + 0.35 - 0.24 * i_) / 1.8, 0, 1)); 
            if p <= 0: continue
            e_ = 1 - (1 - p) ** 3; a_ = min(1, 2.4 * p) * (1 - w('what', 1.6, 0.6)); sx, sy = bx + (x_ - bx) * 0.55, by + (y_ - by) * 0.4; sc = 0.3 + 0.7 * e_; gx, gy, ga = s._qtext(wd_, sz); s._qp(gx * sc + sx + (x_ - sx) * e_ + 5 * math.sin(0.8 * t + i_), gy * sc + sy + (y_ - sy) * e_ - 8 * math.sin(0.9 * t + 2 * i_), s.QWM if i_ % 2 else s.QGD, 0.85 * ga * a_ * sc ** 2, 0.8)
        q = s.rnd; dr = (q[:, 1] + 0.045 * t * (0.6 + q[:, 2])) % 1; onp = q[:, 3] < 0.0045; ptx = bx + 60 + (q[:, 0] - 0.62) * 900 - 60 * np.sin(3 * dr + 6 * q[:, 4]); s._qbase(ptx, 470 + 350 * dr, s.QPK * 0.6 + s.QGD * 0.4, onp * 26 * np.sin(np.pi * dr) * (0.5 + 0.9 * wm2), 2.1)
        return s._qend(cfg)
    # <<< new_kinds_sqagers.py
    # >>> new_kinds_epic1230.py
    # ---- Epic result of 30 Dec 2026, "Superconductivity near 0 C": seven pictures made for it.
    # A small ray tracer of their own (real refraction in diamond and ice, C code below) laid over a painted sheet of half-size pixels, with grains of light on top. Places are pixels; c [960, 540], R 540.
    _VSRC = r'''
#include <math.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static inline V v(float a, float b, float c) { V r = {a, b, c}; return r; }
static inline V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V sub(V a, V b) { return v(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V mul(V a, float k) { return v(a.x * k, a.y * k, a.z * k); }
static inline V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V nrm(V a) { return mul(a, 1.0f / sqrtf(dot(a, a) + 1e-20f)); }
static inline float clp(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static inline float sst(float a, float b, float x) { x = clp((x - a) / (b - a)); return x * x * (3 - 2 * x); }
typedef struct { int ns, nc, np, nl, ne; const float *sph, *cap, *pol, *pl, *lit, *env, *flo; const float *bs, *bc; } Sc;      /* one scene */
static inline float hsh(int x, int y, int z) { unsigned h = (unsigned)x * 374761393u + (unsigned)y * 668265263u + (unsigned)z * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffff) / 65535.0f; }
static float noi(V p) { int i = (int)floorf(p.x), j = (int)floorf(p.y), k = (int)floorf(p.z); float a = p.x - i, b = p.y - j, c = p.z - k, r = 0; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c);
  for (int q = 0; q < 8; q++) r += hsh(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2)) * ((q & 1) ? a : 1 - a) * (((q >> 1) & 1) ? b : 1 - b) * ((q >> 2) ? c : 1 - c); return r; }
static V envc(const Sc* S, V d) { const float* e = S->env; float k = clp(0.5f + 0.5f * d.y); V c = v(e[3] + (e[0] - e[3]) * k, e[4] + (e[1] - e[4]) * k, e[5] + (e[2] - e[5]) * k);
  for (int i = 0; i < S->ne; i++) { const float* b = e + 6 + 8 * i; float w = d.x * b[0] + d.y * b[1] + d.z * b[2]; if (w > b[3]) { w = sst(b[3], b[4], w); c.x += b[5] * w; c.y += b[6] * w; c.z += b[7] * w; } } return c; }
/* solid things: balls (x y z r, R G B, glow, shine, metal) and rods (a, b, r, R G B, glow, shine, metal, skip) */
#define CH 11
static inline int miss(const float* b, V o, V d, float t) { V c = sub(v(b[0], b[1], b[2]), o); float q = dot(c, d), r2 = b[3] * b[3], cc = dot(c, c); if (cc <= r2) return 0; if (q < 0) return 1; if (cc - q * q > r2) return 1; return q - b[3] > t; }
static int opaq(const Sc* S, V o, V d, float* t, V* n, const float** m) { int hit = 0;
  for (int i = 0; i < S->ns; i++) { if (i % CH == 0 && miss(S->bs + 4 * (i / CH), o, d, *t)) { i += CH - 1; continue; } const float* s = S->sph + 10 * i; V c = sub(o, v(s[0], s[1], s[2])); float b = dot(c, d), q = b * b - dot(c, c) + s[3] * s[3]; if (q < 0) continue; q = sqrtf(q); float h = -b - q; if (h < 1e-4f || h >= *t) continue; *t = h; *n = mul(add(c, mul(d, h)), 1 / s[3]); *m = s + 4; hit = 1; }
  for (int i = 0; i < S->nc; i++) { if (i % CH == 0 && miss(S->bc + 4 * (i / CH), o, d, *t)) { i += CH - 1; continue; } const float* s = S->cap + 14 * i; V a = v(s[0], s[1], s[2]), ba = sub(v(s[3], s[4], s[5]), a), oa = sub(o, a); float r = s[6], bb = dot(ba, ba), bd = dot(ba, d), bo = dot(ba, oa), dd = dot(d, oa), oo = dot(oa, oa), A = bb - bd * bd, B = bb * dd - bo * bd, C = bb * oo - bo * bo - r * r * bb, h = B * B - A * C; if (h < 0) continue;
    float q = (-B - sqrtf(h)) / A, y = bo + q * bd; if (!(y > 0 && y < bb)) { V oc = y <= 0 ? oa : sub(oa, ba); float b2 = dot(d, oc), c2 = dot(oc, oc) - r * r; h = b2 * b2 - c2; if (h < 0) continue; q = -b2 - sqrtf(h); }
    if (q < 1e-4f || q >= *t) continue; *t = q; V p = add(oa, mul(d, q)); float f = clp(dot(p, ba) / bb); *n = mul(sub(p, mul(ba, f)), 1 / r); *m = s + 7; hit = 1; }
  return hit; }
static V shade(const Sc* S, V p, V n, V d, const float* m) { V col = v(m[0], m[1], m[2]), L = nrm(v(-0.45f, 0.75f, -0.55f)); float k = dot(n, L); float sh = 1; if (k > 0) { float t = 50; V q; const float* w; if (opaq(S, add(p, mul(n, 2e-3f)), L, &t, &q, &w)) sh = 0.25f; } k = clp(k) * sh;
  float rim = clp(1 + dot(n, d)); rim = rim * rim * rim; V h = nrm(sub(L, d)); float sp = powf(clp(dot(n, h)), 60) * sh * m[4]; V R = sub(d, mul(n, 2 * dot(d, n))); V e = envc(S, R);
  V c = add(mul(col, 0.10f + 0.95f * k + 0.10f * clp(0.5f + 0.5f * n.y)), v(0.35f * rim * 0.7f, 0.35f * rim * 0.85f, 0.35f * rim)); c = add(mul(c, 1 - 0.7f * m[5]), mul(had(e, add(mul(col, m[5]), v(0.06f, 0.06f, 0.06f))), 0.8f)); c = add(c, v(sp, sp, sp));
  for (int i = 0; i < S->nl; i++) { const float* l = S->lit + 7 * i; V q = sub(v(l[0], l[1], l[2]), p); float r2 = dot(q, q); float w = clp(dot(n, q) / sqrtf(r2 + 1e-9f)) / (1 + r2 * l[6]); c = add(c, mul(had(col, v(l[3], l[4], l[5])), w)); }
  return add(c, mul(col, m[3] * (0.55f + 0.45f * clp(-dot(n, d))))); }
static float enter(const Sc* S, const float* P, V o, V d, V* n, float* edge) { V c = sub(v(P[6], P[7], P[8]), o); float b = dot(c, d); if (dot(c, c) - b * b > P[9] * P[9]) return -1; if (b < 0 && dot(c, c) > P[9] * P[9]) return -1; const float* q = S->pl + 4 * (int)P[0]; int m = (int)P[1]; float t0 = -1e9f, t1 = 1e9f; int k = -1;
  for (int i = 0; i < m; i++, q += 4) { float a = q[0] * d.x + q[1] * d.y + q[2] * d.z, h = q[3] - (q[0] * o.x + q[1] * o.y + q[2] * o.z); if (fabsf(a) < 1e-7f) { if (h < 0) return -1; continue; } h /= a; if (a < 0) { if (h > t0) { t0 = h; k = i; } } else if (h < t1) t1 = h; }
  if (t0 > t1 || t0 < 1e-4f || k < 0) return -1; q = S->pl + 4 * (int)P[0]; *n = v(q[4 * k], q[4 * k + 1], q[4 * k + 2]); V p = add(o, mul(d, t0)); float e = 1e9f;
  for (int i = 0; i < m; i++) if (i != k) { float cs = q[4 * i] * n->x + q[4 * i + 1] * n->y + q[4 * i + 2] * n->z, g = q[4 * i + 3] - (q[4 * i] * p.x + q[4 * i + 1] * p.y + q[4 * i + 2] * p.z); if (cs > 0.99999f) continue; g /= sqrtf(1 - cs * cs + 1e-6f); if (g < e) e = g; } *edge = e; return t0; }
static float fres(float c, float n) { float r0 = (n - 1) / (n + 1); r0 *= r0; float k = 1 - c; float k2 = k * k; return r0 + (1 - r0) * k2 * k2 * k; }
static int refr(V d, V n, float eta, V* o) { float c = -dot(n, d), k = 1 - eta * eta * (1 - c * c); if (k < 0) return 0; *o = nrm(add(mul(d, eta), mul(n, eta * c - sqrtf(k)))); return 1; }
static V trace(const Sc* S, V o, V d, int dep, float* al, float px);
static V glass(const Sc* S, const float* P, V p, V n, V d, float edge, int dep, float px) { float ior = P[2]; V col, thr = v(1, 1, 1); float F = fres(-dot(n, d), ior), a0; V R = sub(d, mul(n, 2 * dot(d, n))); V rc = envc(S, R); { float t = 60; V m; const float* w; if (opaq(S, add(p, mul(n, 1e-3f)), R, &t, &m, &w)) rc = shade(S, add(p, mul(R, t)), m, R, w); } col = mul(rc, F * 1.15f);
  V i; if (!refr(d, n, 1 / ior, &i)) return col; thr = mul(thr, 1 - F); V o = sub(p, mul(n, 1e-4f)); const float* q0 = S->pl + 4 * (int)P[0]; int m = (int)P[1]; float fog = P[11];
  for (int b = 0; b < (dep ? 3 : 7); b++) { float t1 = 1e9f; int k = -1; const float* q = q0; for (int j = 0; j < m; j++, q += 4) { float a = q[0] * i.x + q[1] * i.y + q[2] * i.z; if (a < 1e-6f) continue; float h = (q[3] - (q[0] * o.x + q[1] * o.y + q[2] * o.z)) / a; if (h < t1) { t1 = h; k = j; } } if (k < 0) break; if (t1 < 0) t1 = 0;
    float t = t1; V nn; const float* w; int hit = opaq(S, o, i, &t, &nn, &w); float L = t; if (fog > 0) { V mid = add(o, mul(i, L * 0.5f)); float g = noi(mul(mid, 3.1f)) * 0.6f + noi(mul(mid, 8.3f)) * 0.4f; float f = 1 - expf(-fog * L * (0.25f + 2.2f * g * g)); V fc = add(v(0.20f, 0.34f, 0.44f), v(0, 0, 0)); for (int z = 0; z < S->nl; z++) { const float* l = S->lit + 7 * z; V qv = sub(v(l[0], l[1], l[2]), mid); float ww = 0.5f / (1 + dot(qv, qv) * l[6]); fc = add(fc, v(l[3] * ww, l[4] * ww, l[5] * ww)); } col = add(col, mul(had(thr, fc), f)); thr = mul(thr, 1 - f); }
    thr = had(thr, v(expf(-P[3] * L), expf(-P[4] * L), expf(-P[5] * L))); if (hit) { col = add(col, had(thr, shade(S, add(o, mul(i, t)), nn, i, w))); break; }
    q = q0 + 4 * k; V N = v(q[0], q[1], q[2]), pe = add(o, mul(i, t1)), out; float ci = dot(N, i); V IN = mul(N, -1);
    if (refr(i, IN, ior, &out)) { float co = clp(dot(out, N)), G = fres(co, ior); V c; float tt = 60; V n2; const float* w2; V po = add(pe, mul(N, 1e-3f)); int solid = opaq(S, po, out, &tt, &n2, &w2), oth = 0; float ed; for (int z = 0; z < S->np; z++) { const float* P2 = S->pol + 12 * z; if (P2 == P) continue; V n3; float h = enter(S, P2, po, out, &n3, &ed); if (h > 0 && h < tt) oth = 1; }
      if (oth && dep < 1) c = trace(S, po, out, dep + 1, &a0, px); else if (solid) c = shade(S, add(po, mul(out, tt)), n2, out, w2); else if (S->flo[0] > 0 && out.y < -0.02f && dep < 1) c = trace(S, po, out, dep + 1, &a0, px); else { V r, bl; c = envc(S, out); if (P[2] > 2 && refr(i, IN, ior * 0.986f, &r) && refr(i, IN, ior * 1.016f, &bl)) { c.x = envc(S, r).x; c.z = envc(S, bl).z; } }
      col = add(col, mul(had(thr, c), 1 - G)); thr = mul(thr, G); if (thr.y < 0.03f) break; }
    i = sub(i, mul(N, 2 * ci)); o = sub(pe, mul(N, 1e-4f)); }
  float e = clp(1.3f - edge / (px * 1.0f)); return add(col, mul(v(0.62f, 0.85f, 1.0f), e * P[10])); }
static V trace(const Sc* S, V o, V d, int dep, float* al, float px) { float t = 200; V n = v(0, 0, 0); const float* m = 0; int hit = opaq(S, o, d, &t, &n, &m); int kp = -1; float ke = 0; V kn = n;
  for (int i = 0; i < S->np; i++) { V q; float e; float h = enter(S, S->pol + 12 * i, o, d, &q, &e); if (h > 0 && h < t) { t = h; kp = i; ke = e; kn = q; } }
  const float* f = S->flo;                                       /* on, height, ripple, time, R G B, reach, frost */
  if (f[0] > 0 && d.y < -1e-4f) { float h = (f[1] - o.y) / d.y; if (h > 0 && h < t) { V p = add(o, mul(d, h)); float a = expf(-h * h / (f[7] * f[7])); float g1 = noi(v(p.x * 2.3f + f[3] * 0.25f, p.z * 3.1f, f[3] * 0.5f)) - 0.5f, g2 = noi(v(p.x * 2.9f, p.z * 2.1f - f[3] * 0.2f, 7 + f[3] * 0.45f)) - 0.5f, fr = noi(v(p.x * 1.3f, p.z * 1.3f, 3)) * 0.5f + noi(v(p.x * 6, p.z * 6, 5)) * 0.3f + noi(v(p.x * 19, p.z * 19, 6)) * 0.2f; V N = nrm(v(g1 * f[2], 1, g2 * f[2])); V R = sub(d, mul(N, 2 * dot(d, N))); if (R.y < 0.01f) R.y = 0.01f; float F = 0.10f + 0.9f * fres(clp(-dot(N, d)), 1.33f); V c = v(0, 0, 0); float b; if (dep < 1) { V z = trace(S, add(p, mul(N, 1e-3f)), nrm(R), dep + 1, &b, px * 2); c = mul(z, F * (b > 0.01f ? 1 : 0.35f)); }
      V base = v(f[4], f[5], f[6]); c = add(c, mul(base, 0.35f + 0.9f * f[8] * fr * fr * 2)); for (int i = 0; i < S->nl; i++) { const float* l = S->lit + 7 * i; V q = sub(v(l[0], l[1], l[2]), p); float w = 0.35f / (1 + dot(q, q) * l[6]); c = add(c, mul(v(l[3], l[4], l[5]), w * (0.12f + f[8] * fr * 0.5f))); }
      *al = a; return mul(c, a); } }
  if (kp >= 0) { *al = 1; return glass(S, S->pol + 12 * kp, add(o, mul(d, t)), kn, d, ke, dep, px * t); }
  if (hit) { *al = 1; return shade(S, add(o, mul(d, t)), n, d, m); }
  *al = 0; return dep ? envc(S, d) : v(0, 0, 0); }
void vrt(float* out, int w, int h, float x0, float y0, float st, int spp, const float* cam, int ns, const float* sph, int nc, const float* cap, int np, const float* pol, const float* pl, int nl, const float* lit, int ne, const float* env, const float* flo) {
  static float bs[4 * 400], bc[4 * 400];                         /* neighbours in the list share a bounding ball, so most rays skip them */
  for (int g = 0; g * CH < ns && g < 400; g++) { float lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f}; for (int i = g * CH; i < ns && i < (g + 1) * CH; i++) for (int k = 0; k < 3; k++) { float c = sph[10 * i + k], r = sph[10 * i + 3]; if (c - r < lo[k]) lo[k] = c - r; if (c + r > hi[k]) hi[k] = c + r; } float q = 0; for (int k = 0; k < 3; k++) { bs[4 * g + k] = (lo[k] + hi[k]) / 2; q += (hi[k] - lo[k]) * (hi[k] - lo[k]) / 4; } bs[4 * g + 3] = sqrtf(q) + 1e-3f; }
  for (int g = 0; g * CH < nc && g < 400; g++) { float lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f}; for (int i = g * CH; i < nc && i < (g + 1) * CH; i++) for (int e = 0; e < 2; e++) for (int k = 0; k < 3; k++) { float c = cap[14 * i + 3 * e + k], r = cap[14 * i + 6]; if (c - r < lo[k]) lo[k] = c - r; if (c + r > hi[k]) hi[k] = c + r; } float q = 0; for (int k = 0; k < 3; k++) { bc[4 * g + k] = (lo[k] + hi[k]) / 2; q += (hi[k] - lo[k]) * (hi[k] - lo[k]) / 4; } bc[4 * g + 3] = sqrtf(q) + 1e-3f; }
  Sc S = {ns, nc, np, nl, ne, sph, cap, pol, pl, lit, env, flo, bs, bc}; V o = v(cam[0], cam[1], cam[2]), r = v(cam[3], cam[4], cam[5]), up = v(cam[6], cam[7], cam[8]), f = v(cam[9], cam[10], cam[11]); float fl = cam[12], cx = cam[13], cy = cam[14];
#pragma omp parallel for schedule(dynamic, 6)
  for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { V c = v(0, 0, 0); float A = 0; for (int k = 0; k < spp; k++) { float jx = spp == 1 ? 0.5f : (k + 0.5f) / spp, jy = spp == 1 ? 0.5f : spp == 2 ? 0.75f - 0.5f * k : ((k * 2 + 1) % spp + 0.5f) / spp; float X = (x0 + (i + jx) * st - cx) / fl, Y = (cy - (y0 + (j + jy) * st)) / fl; V d = nrm(add(f, add(mul(r, X), mul(up, Y)))); float a = 0; V q = trace(&S, o, d, 0, &a, st / fl); if (q.x > 6) q.x = 6; if (q.y > 6) q.y = 6; if (q.z > 6) q.z = 6; c = add(c, q); A += a; }
    float* p = out + 4 * (j * w + i); p[0] = c.x / spp; p[1] = c.y / spp; p[2] = c.z / spp; p[3] = A / spp; } }
'''
    VIC = np.array([0.62, 0.84, 1.0], 'float32'); VAM = np.array([1.0, 0.70, 0.34], 'float32'); VTL = np.array([0.34, 0.95, 0.80], 'float32'); VWH = np.array([0.93, 0.97, 1.0], 'float32'); VCR = np.array([1.0, 0.52, 0.38], 'float32')
    def _v0(s, cfg, tau):
        if not hasattr(s, '_V'):
            import hashlib; h = hashlib.md5(s._VSRC.encode()).hexdigest()[:10]; so = '/tmp/recap/out/vrt_%s.so' % h
            if not os.path.exists(so): c_ = so[:-3] + '.c'; open(c_, 'w').write(s._VSRC); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', c_, '-o', so + '.tmp', '-lm']); os.replace(so + '.tmp', so)
            yy, xx = np.mgrid[0:540, 0:960].astype('float32'); s._V = dict(X=xx * 2 + 1, Y=yy * 2 + 1, lib=ctypes.CDLL(so), T={})
        s._vb = np.zeros((540, 960, 3), 'float32'); s._vr = []; s._vl = []; s._vgl = []; s._vm = None; s._vg = None; s.lab = []; s.lsz = 34; s._vth = bool(cfg.get('thumb')); s.lmap = {}; s._vT = cfg.get('T', {}); return s._V
    def _vw(s, key, tau, dur=0.8, lag=0.0): return float(ease((tau - s._vT[key] - lag) / dur))
    def _vn(s, w, h, cell, seed, octs=5, ax=1.0):
        """Cloudy texture, 0 to 1."""
        key = ('n', w, h, cell, seed, octs, ax)
        if key not in s._V:
            rs = np.random.RandomState(seed); a = np.zeros((h, w), 'float32'); tot = 0
            for o in range(octs): c = max(1.5, cell / 2 ** o); g = rs.rand(int(h / c) + 3, int(w / (c * ax)) + 3).astype('float32'); a += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * 0.55 ** o; tot += 0.55 ** o
            s._V[key] = np.clip((a / tot - 0.5) * 1.9 + 0.5, 0, 1)
        return s._V[key]
    # --- grains of light, in pixels
    def _vp(s, X, Y, col, b=1.0, S=1.0):
        X = np.atleast_1d(np.asarray(X, 'float32')); Y = np.broadcast_to(np.asarray(Y, 'float32'), X.shape); m = len(X); col = np.asarray(col, 'float32'); s._vl.append((X, Y, (col if col.ndim == 2 else col[None, :]) * np.broadcast_to(np.asarray(b, 'float32'), (m,))[:, None], np.broadcast_to(np.asarray(S, 'float32'), (m,))))
    def _vbase(s, X, Y, col, b=1.0, S=1.0): s._vp(X, Y, col, b, S); s._vg = s._vl.pop()      # the grains that travel from scene to scene; same number and order all scene long
    def _vglow(s, x, y, col, b, sig):
        """A soft light. Wide ones are painted, because a wide grain is cut off square."""
        if sig < 12: s._vp([x], [y], col, b * 6.2832 * sig * sig, sig)
        elif b > 0.002: s._vgl.append((float(x), float(y), np.asarray(col, 'float32') * b, float(sig)))
    def _vline(s, pts, col, b=1.0, S=0.95, step=0.7, upto=1.0, dash=0.0):
        """An evenly lit line through pixel places. upto = how much of it is drawn; dash = length of a dash in pixels."""
        p = np.asarray(pts, 'float32'); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = max(2, int(d[-1] / step)); f = (np.arange(m) + 0.5) / m * d[-1]; x, y = np.interp(f, d, p[:, 0]), np.interp(f, d, p[:, 1]); a = np.clip((upto * d[-1] - f) / 3, 0, 1) * b
        if dash: a = a * np.clip((np.abs((f / dash) % 2 - 1) - 0.42) * 8, 0, 1)
        s._vp(x, y, col, a, S)
    def _vlab(s, x, y, txt, col, a=1.0, size=None):
        s.lab.append(((x - 960) / 540, (540 - y) / 540, 0.0, txt, np.asarray(col, 'float32'), float(a)))
        if size: s.lmap[txt] = size
    # --- solid things for the ray tracer
    def _vanvil(s, tip, ax, k, rot=0.0, cul=0.13, slope=50, table=1.0, edge=0.22, tint=(0.05, 0.02, 0.012)):
        """A brilliant-cut diamond whose cut-off tip sits at 'tip' and whose body points along 'ax'; k = its half width."""
        ax = np.asarray(ax, 'float64'); ax = ax / np.linalg.norm(ax); q = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0]); e1 = np.cross(ax, q); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); M = np.stack([e1, ax, e2], 1); L = [(0, -1, 0, 0)]; sl = math.radians(slope); hp = (1 - cul) * math.tan(sl)
        for j in range(16): a = 2 * math.pi * j / 16 + rot; f = sl + (0.045 if j % 2 else 0); L.append((math.sin(f) * math.cos(a), -math.cos(f), math.sin(f) * math.sin(a), math.sin(f) * cul * (1.0 if j % 2 == 0 else 1.06)))
        for j in range(16): a = 2 * math.pi * (j + 0.5) / 16 + rot; L.append((math.cos(a), 0, math.sin(a), 1.0))
        for j in range(16): a = 2 * math.pi * j / 16 + rot; c = math.radians(36 if j % 2 == 0 else 44); L.append((math.sin(c) * math.cos(a), math.cos(c), math.sin(c) * math.sin(a), math.sin(c) * 1.0 + math.cos(c) * (hp + 0.05)))
        L.append((0, 1, 0, hp + 0.05 + 0.34 * table)); L = np.array(L); N = L[:, :3] @ M.T; tip = np.asarray(tip, 'float64'); d = L[:, 3] * k + N @ tip; top = hp + 0.05 + 0.34 * table; mid = tip + ax * k * top * 0.62; br = k * math.hypot(1.02, top * 0.62)
        return dict(pl=np.c_[N, d], ior=2.42, ab=[v_ / k for v_ in tint], c=mid, r=br, edge=edge, fog=0.0)
    def _vbox(s, c, h, R=None, bev=0.10, ior=1.31, fog=0.5, edge=0.35, ab=(0.10, 0.03, 0.015)):
        """A block with cut corners (ice)."""
        L = []; h = np.asarray(h, 'float64'); R = np.eye(3) if R is None else np.asarray(R, 'float64')
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    k = abs(x) + abs(y) + abs(z)
                    if k: n = np.array([x, y, z], 'float64') / math.sqrt(k); L.append(np.r_[R @ n, np.abs(n) @ h - (0, 0, bev * 0.72, bev * 1.28)[k] * h.min() + (R @ n) @ np.asarray(c)])
        return dict(pl=np.array(L), ior=ior, ab=ab, c=np.asarray(c), r=float(np.linalg.norm(h)), edge=edge, fog=fog)
    def _venv(s, t=0.0, k=1.0, warm=0.0, lamps=16):
        """What the stones mirror: a dark room with a few lamps."""
        E = [0.05, 0.10, 0.14, 0.012, 0.03, 0.045]; rs = np.random.RandomState(8); a0 = 0.05 * t
        for x, y, z, w, c, b in [(-0.7, 0.75, -0.5, 0.90, s.VWH, 1.9), (0.9, 0.35, -0.3, 0.93, s.VIC, 1.3), (0.2, 0.9, 0.6, 0.90, s.VIC, 1.1), (-0.8, -0.2, 0.7, 0.93, s.VTL, 0.5), (0.5, -0.6, 0.6, 0.94, s.VAM, 0.35 + 0.5 * warm), (0.1, 0.1, 1.0, 0.95, s.VIC, 0.4), (-0.2, 0.2, -1.0, 0.95, s.VIC, 0.35)] + [(*rs.normal(0, 1, 3), 0.988, s.VWH, 3.2) for _ in range(lamps)]:
            d = np.array([x, y, z], 'float64'); d /= np.linalg.norm(d); d = np.array([d[0] * math.cos(a0) + d[2] * math.sin(a0), d[1], -d[0] * math.sin(a0) + d[2] * math.cos(a0)]); E += [*d, w - (1 - w) * 0.6, 1 - (1 - w) * 0.55, *(np.asarray(c) * b * k)]
        return np.array(E, 'float32')
    def _vcam(s, pos, at, f, c=(960, 560)):
        pos, at = np.asarray(pos, 'float64'), np.asarray(at, 'float64'); w = at - pos; w /= np.linalg.norm(w); r = np.cross([0, 1, 0], w); r /= np.linalg.norm(r); u = np.cross(w, r); s._vcm = np.r_[pos, r, u, w, f, c[0], c[1]].astype('float32'); return s._vcm
    def _vat(s, p):
        """Where a place in the scene lands on the screen."""
        c = s._vcm.astype('float64'); q = np.atleast_2d(np.asarray(p, 'float64')) - c[:3]; z = np.maximum(q @ c[9:12], 1e-3); return c[13] + c[12] * (q @ c[3:6]) / z, c[14] - c[12] * (q @ c[6:9]) / z, c[12] / z
    def _vray(s, box, balls=(), rods=(), stones=(), lights=(), env=None, floor=None, step=1, spp=2, a=1.0, tone=1.0, soft=0, foot=0):
        """Trace the scene inside box (x0, y0, x1, y1) and lay it over the sheet. balls: x y z r, R G B, glow, shine, metal. rods: a, b, r, R G B, glow, shine, metal, 0. lights: x y z, R G B, fall-off."""
        x0, y0, x1, y1 = [int(q) // 4 * 4 for q in box]; x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(1920, x1), min(1080 if s._vth else 880, y1)
        if x1 <= x0 or y1 <= y0 or a <= 0.003: return
        w, h = (x1 - x0) // step, (y1 - y0) // step; out = np.zeros((h, w, 4), 'float32'); F = lambda q, k: np.ascontiguousarray(np.asarray(q, 'float32').reshape(-1, k)) if len(q) else np.zeros((1, k), 'float32'); B, D, G = F(balls, 10), F(rods, 14), F(lights, 7); E = s._venv() if env is None else env; fl = np.asarray(floor if floor is not None else [0] * 9, 'float32'); pl, po, k = [], [], 0
        for q in stones: pl.append(q['pl']); po.append([k, len(q['pl']), q['ior'], *q['ab'], *q['c'], q['r'], q['edge'], q['fog']]); k += len(q['pl'])
        pl = np.ascontiguousarray(np.concatenate(pl).astype('float32')) if pl else np.zeros((1, 4), 'float32'); po = F(po, 12); f = ctypes.c_float
        s._V['lib'].vrt(fp(out), w, h, f(x0), f(y0), f(step), spp, fp(s._vcm), len(balls), fp(B), len(rods), fp(D), len(stones), fp(po), fp(pl), len(lights), fp(G), (len(E) - 6) // 8, fp(E), fp(fl))
        out[..., :3] *= tone
        if soft: out *= np.clip((np.arange(h, dtype='float32') + 0.5) * step / soft, 0, 1)[:, None, None]
        if foot: out *= (np.clip((h - 0.5 - np.arange(h, dtype='float32')) * step / foot, 0, 1)[:, None] * np.clip((w / 2 - np.abs(np.arange(w, dtype='float32') + 0.5 - w / 2)) * step / 14, 0, 1)[None, :])[..., None]
        s._vlay(out, x0, y0, step, a)
    def _vlay(s, out, x0, y0, step=1, a=1.0):
        """Lay a picture (colour already multiplied by its cover) over the sheet; a full-size one replaces the sheet there."""
        h, w = out.shape[:2]; j0, i0 = y0 // 2, x0 // 2
        if step == 2: q = s._vb[j0:j0 + h, i0:i0 + w]; q[:] = q * (1 - out[..., 3:] * a) + out[..., :3] * a; return
        for q in s._vr:                                            # already a full-size picture here: lay the new one over that
            if q[0] <= x0 and q[1] <= y0 and q[0] + q[2].shape[1] >= x0 + w and q[1] + q[2].shape[0] >= y0 + h: z = q[2][y0 - q[1]:y0 - q[1] + h, x0 - q[0]:x0 - q[0] + w]; z[:] = z * (1 - out[..., 3:] * a) + out[..., :3] * a; return
        bg = cv2.resize(s._vb[j0:j0 + h // 2, i0:i0 + w // 2], (w, h), interpolation=cv2.INTER_LINEAR); s._vb[j0:j0 + h // 2, i0:i0 + w // 2] = 0; s._vm = np.ones((540, 960), 'float32') if s._vm is None else s._vm; s._vm[j0:j0 + h // 2, i0:i0 + w // 2] = 0; s._vr.append([x0, y0, bg * (1 - out[..., 3:] * a) + out[..., :3] * a])
    def _vend(s, cfg, u, tau, low=866, soft=46, fade=0.5):
        """Turn it all into grains. Everything is gone above the caption band, and at the very end of the scene."""
        D = tau / max(u, 1e-6); k = float(np.clip((D - tau) / fade, 0, 1)) if cfg.get('clear') and u > 0.3 else 1.0; Q = s._V; band = lambda y: np.clip((low - y) / soft, 0, 1) * k; X, Y, C, S = [], [], [], []; s.lab = [q[:5] + (q[5] * k,) for q in s.lab]
        def shed(im, x0, y0, st, mask=None):
            h, w = im.shape[:2]
            for gx, gy, c, sg in s._vgl:
                q = 3.4 * sg; i0, i1, j0, j1 = [int(np.clip(v_, 0, m_)) for v_, m_ in (((gx - q - x0) / st, w), ((gx + q - x0) / st + 1, w), ((gy - q - y0) / st, h), ((gy + q - y0) / st + 1, h))]
                if i1 <= i0 or j1 <= j0: continue
                ex = np.exp(-((x0 + (np.arange(i0, i1) + 0.5) * st - gx) / sg) ** 2 / 2).astype('float32'); ey = np.exp(-((y0 + (np.arange(j0, j1) + 0.5) * st - gy) / sg) ** 2 / 2).astype('float32'); v = np.clip(ey[:, None] * ex[None] - 0.004, 0, 1); v = v if mask is None else v * mask[j0:j1, i0:i1]; im[j0:j1, i0:i1] += v[..., None] * c
        shed(s._vb, 0, 0, 2, s._vm); [shed(q[2], q[0], q[1], 1) for q in s._vr]
        im = s._vb * band(Q['Y'])[:, :, None]; on = im.sum(2) > 0.005; X.append(Q['X'][on]); Y.append(Q['Y'][on]); C.append(im[on] * 4.0); S.append(np.full(int(on.sum()), 1.06 / 1.32, 'float32'))
        for x0, y0, im in s._vr:
            h, w = im.shape[:2]; im = im * band(np.arange(y0, y0 + h, dtype='float32') + 0.5)[:, None, None]; j, i = np.nonzero(im.sum(2) > 0.006); X.append((i + x0 + 0.5).astype('float32')); Y.append((j + y0 + 0.5).astype('float32')); C.append(im[j, i]); S.append(np.full(len(i), 0.45, 'float32'))
        for x, y, c, z in s._vl: X.append(x); Y.append(y); C.append(c * band(y)[:, None]); S.append(z / 1.32)
        X, Y, C, S = [np.concatenate(q).astype('float32') for q in (X, Y, C, S)]; s.more = (np.stack([(X - 960) / 540, (540 - Y) / 540, 0 * X], 1), C, S); n = s.N; P = np.zeros((n, 3), 'float32'); Cb = np.zeros((n, 3), 'float32'); Sb = np.ones(n, 'float32')
        if s._vg is not None: x, y, c, z = s._vg; m = min(n, len(x)); P[:m, 0] = (x[:m] - 960) / 540; P[:m, 1] = (540 - y[:m]) / 540; Cb[:m] = c[:m] * band(y[:m])[:, None]; Sb[:m] = z[:m] / 1.32
        
        if s._vth: k_ = 1.32 / 1.04; m3 = s.more; f_ = lambda p: np.stack([(p[:, 0] * 540 + 960 - 1480) / 330, (560 - 540 + p[:, 1] * 540) / 330, 0 * p[:, 0]], 1).astype('float32'); s.more = (f_(m3[0]), m3[1], m3[2] * k_); P = f_(P); Cb = Cb * 0; s.lab = []
        return P, Cb, Sb, 0.0, 0.0
    def _vring(s, c, rx, ry, rad, ph, yaw=0.0, col=None, glow=1.0, m=44, gap=0.0, still=1.0):
        """A closed loop of wire with pulses of current running round it, as rods for the tracer. gap breaks it into dashes."""
        col = s.VIC if col is None else np.asarray(col, 'float32'); a = np.arange(m + 1) / m * 2 * math.pi; x, y = np.sin(a) * rx, np.cos(a) * ry; P = np.stack([c[0] + x * math.cos(yaw), c[1] + y, c[2] + x * math.sin(yaw)], 1); f = (np.arange(m) + 0.5) / m; w = 0.05 + 2.4 * np.exp(-((((f * 3 - ph) % 1) - 0.5) / 0.11) ** 2); w = still * w + (1 - still) * 0.12
        on = np.ones(m, bool) if gap <= 0 else ((np.arange(m) % 4) < 4 - 2.0 * gap); k = np.nonzero(on)[0]; return [[*P[j], *P[j + 1], rad, *(col * 0.7 + 0.3), 1.9 * glow * w[j], 0.7, 0.3, 0] for j in k], P
    def k_iceloop(s, cfg, u, tau, t):
        """A loop of current that never dims. Cold closes round it as cloudy ice; three labs, three blocks, now clear and wet; then two great diamonds take hold of one."""
        if cfg.get('thumb'): return s._vthumb(cfg, t)
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); X, Y = s._V['X'], s._V['Y']
        ice = w('needs', 1.7, -0.5); clear = w('three', 1.8, -0.9); side = w('three', 1.5, -0.8); wet = w('starts', 2.4, 0.0); away = w('catch', 1.5, -0.5); shut = float(np.clip((tau - s._vT['catch'] + 0.3) / (s._vT['enormous'] - s._vT['catch'] + 0.4), 0, 1)); shut = shut ** 2.2; hit = tau - s._vT['enormous'] - 0.1; lift = float(ease((hit - 0.15) / 1.6)); doubt = w('true', 0.5, -0.35); run = 0.75 * t
        cx, cy = 960, 612 + 26 * lift; s._vcam((0.0, 1.0, -9.2), (0, 0.0, 0), 1400 + 620 * (1 - w('three', 2.0, -1.4)) + 0 * lift, (cx, cy)); yaw = 0.55 * math.sin(0.33 * t) * (1 - 0.7 * away); fy = -1.02
        # cold room behind
        n1 = s._vn(960, 540, 190, 21, 5, 1.8); room = np.exp(-((Y - 640) / 230) ** 2 - ((X - 960) / 900) ** 2); s._vb += (room * (0.25 + 0.8 * n1))[..., None] * (np.array([0.05, 0.14, 0.22], 'float32') * (0.7 + 0.8 * ice * (1 - 0.6 * wet)) + np.array([0.04, 0.05, 0.05], 'float32') * wet); s._vb *= np.clip((Y - 300) / 90, 0, 1)[..., None]
        shake = 0.02 * math.exp(-max(hit, 0) * 5) * math.sin(70 * hit) if hit > 0 else 0.0; y0 = 0.14 * lift; ys = y0 + shake; wh = s.VWH * 0.75 + s.VTL * 0.25 * wet
        R, P0 = s._vring((0, ys, 0), 0.44, 0.62, 0.062, run, yaw, wh, 1.0 * (1 - 0.35 * doubt), gap=doubt); rods = list(R); lights = [[0, ys, 0, 0.35, 0.75, 1.0, 1.4]]; tiltR = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); st = []
        def block(x, y, a, k, sz=0.98): return s._vbox((x, y, 0), (sz * 0.92, sz, sz * 0.80), tiltR(a), bev=0.13 + 0.10 * wet, ior=1.0 + 0.31 * k, fog=(2.6 * (1 - clear) + 0.10) * k, edge=0.55 * k, ab=(0.16 * k, 0.05 * k, 0.03 * k))
        if ice > 0.004: st.append(block(0, ys, 0.32 * (1 - away) + 0.04 * math.sin(0.4 * t), ice))
        if side > 0.004 and away < 0.995:
            for sg, a, ph in ((-1, -0.28, 0.33), (1, 0.62, 0.7)): x = sg * (3.05 + 5.5 * (1 - side) + 5.5 * away ** 1.5); rr, _ = s._vring((x, 0, 0), 0.44, 0.62, 0.062, run + ph, yaw + 0.2 * sg, wh); rods += rr; st.append(block(x, 0, a, 1.0)); lights.append([x, 0, 0, 0.30, 0.65, 0.9, 1.4])
        if shut > 0:
            for sg in (-1, 1): st.append(s._vanvil((sg * (0.90 + 5.2 * (1 - shut)), ys, 0), (sg, 0, 0), 1.56, 0.12 + 0.1 * sg, cul=0.30, slope=47))
        half = max(260, 170 * (0 if side < 0.004 else 3.05 + 5.5 * (1 - side) + 1.35), 0 if shut <= 0 else 640 + 880 * (1 - shut)); half = min(half, 960); env = s._venv(t, 0.75 + 0.15 * wet)
        rip = 0.02 + 0.16 * wet + 0.5 * math.exp(-max(hit, 0) * 0.9) * (hit > 0); fl = [1, fy, rip, t, 0.03, 0.075, 0.105, 13, 1.0 * ice * (1 - 0.8 * wet) + 0.12]
        s._vray((0, 560, 1920, 868), rods=[q for q in rods][::1], stones=(), lights=lights, env=env, floor=fl, step=2, spp=1, a=1.0); y1 = 330 if shut <= 0 else 300
        s._vray((cx - half, y1, cx + half, 868), rods=rods, stones=st, lights=lights, env=env, floor=fl, spp=2)
        
        for j in range(3): a = 2 * math.pi * ((run + 0.5 + j) / 3 % 1); q = s._vat((math.sin(a) * 0.44 * math.cos(yaw), ys + math.cos(a) * 0.62, math.sin(a) * 0.44 * math.sin(yaw))); s._vglow(q[0][0], q[1][0], s.VWH, 0.55 * (1 - 0.75 * ice * (1 - clear)) * (1 - doubt) * min(1, tau / 1.5), 26)
        gx, gy, _ = s._vat((0, ys, 0)); s._vglow(gx[0], gy[0], s.VIC, 0.10 + 0.10 * math.exp(-max(hit, 0) * 3) * (hit > 0), 170)
        # sparks that ride the loop: the same number, never one fewer
        n = s.N; r, g = s.rnd, s.gau; m = 1500; ps = ((r[:m, 0] + run / 3) % 1) * (len(P0) - 1); i0 = ps.astype(int); f = (ps - i0)[:, None]; Q = P0[i0] * (1 - f) + P0[np.minimum(i0 + 1, len(P0) - 1)] * f; q = g[:m] * 0.028; xs, ys_, _ = s._vat(Q + q); Xg = np.empty(n); Yg = np.empty(n); b = np.zeros(n); S = np.full(n, 1.0); Xg[:m], Yg[:m] = xs, ys_; b[:m] = 1.1 * (1 - 0.6 * ice * (1 - clear)) * (1 - 0.8 * doubt)
        k = np.arange(m, n); fall = (r[m:, 1] * 620 + (14 + 30 * r[m:, 2]) * t) % 620; Xg[m:] = (r[m:, 0] * 2000 + 26 * np.sin(0.5 * t + 6.28 * r[m:, 3]) + 12 * t * (r[m:, 4] - 0.3)) % 2000 - 40; Yg[m:] = 320 + fall; S[m:] = 0.8 + 1.3 * r[m:, 4] ** 4; b[m:] = (r[m:, 2] < 0.10 + 0.22 * ice * (1 - wet)) * (0.5 + 2.0 * r[m:, 3] ** 3) * S[m:] ** 2 * (0.25 + 0.9 * ice * (1 - 0.9 * wet)) * np.clip((Yg[m:] - 320) / 60, 0, 1); s._vbase(Xg, Yg, s.VWH, b, S)
        # drops running off the wet blocks
        if wet > 0.1 and away < 0.98:
            for j in range(9): ph = (0.55 * tau + 0.37 * j) % 1.0; bx = (0, -3.05, 3.05)[j % 3] * (1 + 1.8 * away ** 1.5 * (j % 3 > 0)); x, y, sc_ = s._vat((bx + (j * 0.61 % 1 - 0.5) * 1.5, -0.98 + 0.9 * (1 - ph) if j % 2 else -0.6 - 0.4 * ph * ph, -0.85)); s._vp(x, y, s.VWH, 26 * wet * (1 - away) * (1 - ph), 1.8)
        if 0 < hit < 1.2:
            for sg in (-1, 1): x, y, _ = s._vat((sg * 0.9, y0, 0)); s._vglow(x[0], y[0], s.VWH, 0.9 * math.exp(-hit * 5), 40 + 160 * hit)
        s._vlab(960, 352, 'WATER FREEZES AT 0 °C', s.VWH, w('water', 0.6, -0.9) * (1 - w('kitchen', 0.4, -0.4)), 42); s._vlab(960, 352, 'A KITCHEN FREEZER: ABOUT −18 °C', s.VWH, w('kitchen', 0.5, 0.05) * (1 - w('catch', 0.4, -0.55)), 42)
        return s._vend(cfg, u, tau)
    def k_sevenyears(s, cfg, u, tau, t):
        """Depth in ice is temperature: the surface is 0. Most superconductors shine only in the deep. In 2019 one is made between diamonds just under the surface; its light then runs on through seven years without rising. Two sparks jump to room temperature and are struck out."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r = s.rnd
        zm = w('crushed', T['record'] - T['crushed'] + 0.6, -0.5); p = 1.16 * (7.5 / 1.16) ** zm; y0 = 505.0; yT = lambda T_: y0 - p * T_; yr = lambda k: 762 + 148.0 * k; run = 0.75 * t
        # the ice: cloudy sheets, light from above, cracks; it swells past as we come up
        surf = y0 + 5 * np.sin(X * 0.004 + 1) + 7 * (s._vn(960, 540, 60, 31, 4, 3.0) - 0.5); dep = (Y - surf); inn = np.clip(dep / 3, 0, 1); dg = np.clip(dep, 0, None) / p
        key = 'icebig'
        if key not in s._V: a_ = s._vn(1400, 1400, 210, 33, 6, 2.4); c_ = 1 - np.abs(2 * s._vn(1400, 1400, 260, 34, 4, 1.5) - 1); s._V[key] = np.dstack([a_, np.clip((c_ - 0.955) / 0.045, 0, 1) ** 1.5]).astype('float32')
        k_ = 7.5 / p; M = np.array([[k_ ** 0.5, 0, 90 * (k_ ** 0.5 - 1) * 0], [0, k_ ** 0.8, -239 * k_ ** 0.8 + 30]], 'float32'); tx = cv2.warpAffine(s._V[key], M, (960, 540), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        lum = (0.16 + 0.95 * np.exp(-dg / 26) + 0.35 * np.exp(-dg / 110)) * (0.30 + 0.85 * tx[..., 0]) + 0.12 * tx[..., 1] * np.exp(-dg / 60); s._vb += (inn * lum)[..., None] * np.array([0.10, 0.30, 0.44], 'float32') * 0.85; s._vb += (np.exp(-(dep / 5) ** 2) * (0.35 + 0.8 * tx[..., 0]))[..., None] * s.VIC * 0.55
        air = np.clip(-dep / 3, 0, 1) * np.exp(-np.clip(-dep, 0, None) / 120) * np.clip((X - 860) / 260, 0, 1); s._vb += (air * (0.3 + 0.7 * s._vn(960, 540, 160, 35, 4, 3.0)))[..., None] * np.array([0.05, 0.13, 0.17], 'float32')
        # loops in the deep
        deep = 1 - w('crushed', 1.6, 0.0); L = [(1090, -172, 74), (420, -200, 46), (740, -216, 40), (1440, -208, 48), (1690, -168, 56), (1822, -218, 34), (170, -174, 52), (600, -158, 36)]; sink = w('below', T['resist'] - T['below'] - 0.7, 0.2); on = w('loses', 1.4, 0.1)
        for j, (x, T_, rr) in enumerate(L):
            a = np.linspace(0, 2 * math.pi, 60); lit = on if j == 0 else w('most', 0.7, 0.1 + 0.22 * j); T0 = T_ * sink + 26 * (1 - sink) if j == 0 else T_; y = yT(T0); y = y0 + (y - y0) if zm < 0.01 else y; c_, s_ = np.cos(a + run * 2.2), np.sin(a + run * 2.2); px, py = x + rr * 1.5 * np.sin(a), y + rr * 0.62 * np.cos(a)
            if y > 1100: continue
            dull = 2.6 * (j == 0) * (1 - on) * min(1, tau / 0.8); s._vline(np.c_[px, py], s.VCR, dull * (0.7 + 0.3 * math.sin(31 * t) * math.sin(17 * t)), 1.2)
            if j == 0 and dull > 0.02: s._vglow(x, y, s.VCR, 0.16 * dull / 2.6 * (0.8 + 0.2 * math.sin(23 * t)), 70); k = np.arange(170); ag = (r[k, 0] + t * (0.7 + 0.5 * r[k, 1])) % 1; s._vp(x + rr * 1.5 * np.sin(6.283 * r[k, 2]) + 9 * np.sin(5 * ag + 6 * r[k, 3]), y + rr * 0.62 * np.cos(6.283 * r[k, 2]) - 95 * ag, s.VCR * 0.8 + 0.2, 2.6 * dull * (1 - ag) * r[k, 4], 1.7)      # it sheds heat until it is cold enough
            if lit > 0.01: f = np.arange(260) / 260 * 2 * math.pi; q = 0.35 + 2.4 * np.exp(-((((f / 2 / math.pi * 3 - run) % 1) - 0.5) / 0.13) ** 2); s._vp(x + rr * 1.5 * np.sin(f), y + rr * 0.62 * np.cos(f), s.VTL * 0.5 + s.VWH * 0.5, 3.2 * q * lit * deep, 1.7); s._vglow(x, y, s.VTL, 0.13 * lit * deep, 48)
        s._vlab(960, 806, 'THE LOOPS’ DEPTHS ARE AN ILLUSTRATION', s.VIC, w('most', 0.6, 0.1) * (1 - w('compound', 0.6, -0.4)), 32); s._vlab(1690, y0 - 54, '0 °C', s.VWH, w('zero', 0.5, -0.5), 40)
        # 2019: made between two diamonds, just under the surface
        made = w('compound', 0.9, 0.3); y23 = y0 + 7.5 * 23; sq = w('crushed', 1.0, 0.0); Rk = w('record', 0.7, -0.3)
        if made > 0.004:
            s._vcam((0, 0.35, -8), (0, 0, 0), 800, (yr(0), y23)); g_ = 0.10 + 1.2 * (1 - sq); st = [s._vanvil((0, g_, 0), (0, 1, 0), 1.0, 0.1 + 0.05 * tau, slope=52), s._vanvil((0, -g_, 0), (0, -1, 0), 1.0, 0.1 + 0.05 * tau, slope=52)]
            pts = s._vcage(0.30 - 0.17 * sq, 0.4 * tau)[0]; balls = [[*q, 0.045 - 0.02 * sq, *s.VWH, 0.5 + 2 * Rk, 0.5, 0] for q in pts] + [[0, 0, 0, 0.13 - 0.03 * sq, *s.VAM, 0.4 + 2.2 * Rk, 0.6, 0]]
            s._vray((yr(0) - 132, 520, yr(0) + 132, 866), balls=balls, stones=st, lights=[[0, 0, 0, 1.5 * Rk, 1.3 * Rk, 1.0 * Rk, 1.2]], env=s._venv(t, 0.62), a=made); s._vglow(yr(0), y23, s.VWH, 0.55 * Rk, 34)
        s._vlab(yr(0) - 215, y23 - 28, '−23 °C', s.VWH, w('c23', 0.5, -0.45), 50); s._vlab(yr(0) - 215, y23 + 34, '2019', s.VIC, w('compound', 0.4, 0.3), 38)
        # seven years on the level
        go = float(np.clip((tau - T['then'] - 0.1) / (T['higher'] - T['then'] - 0.6), 0, 1)); xh = yr(0) + 26 + (yr(7) - yr(0) - 26) * go
        if go > 0:
            q = np.linspace(yr(0) + 26, xh, max(2, int((xh - yr(0)) / 0.8))); s._vp(q, y23 + 0 * q, s.VWH, 1.5, 1.1); s._vp(q, y23 + 0 * q, s.VTL, 6, 5.0) if len(q) > 3 else None; s._vglow(xh, y23, s.VWH, 1.5, 9); s._vglow(xh, y23, s.VTL, 0.35, 46)
            for k in range(1, 8): a = float(np.clip((xh - yr(k) + 26) / 26, 0, 1)); s._vlab(yr(k), y23 + 34, str(2019 + k), s.VWH * 0.4 + s.VIC * 0.6, a, 36); s._vline([(yr(k), y23 - 9), (yr(k), y23 + 14)], s.VIC, 1.2 * a, 1.1)
        # two claims
        gone = w('withdrawn', 0.7, 0.10); out_ = w('withdrawn', 0.32, -0.12); strike = float(np.clip((tau - T['withdrawn'] + 0.42) / 0.24, 0, 1)); st2 = float(np.clip((tau - T['withdrawn'] + 0.16) / 0.24, 0, 1)); yR = y0 - 7.5 * 21; la = w('room', 0.6, -0.2)
        for k, lag in ((1, 0.0), (4, 0.45)):
            f = float(np.clip((tau - T['two'] - lag) / 0.95, 0, 1)); f = 1 - (1 - f) ** 3
            if f <= 0: continue
            x = yr(k); y = y23 + (yR - y23) * f + 210 * gone ** 2; al = (1 - out_); tl = np.linspace(0, 1, 260); s._vp(np.full(260, x), y + (y23 - y) * tl * 0.96, s.VAM, 2.2 * al * (1 - tl) ** 1.4 * (1 - 0.75 * w('published', 0.8)), 1.8); s._vglow(x, y, s.VAM, 1.4 * al, 13); s._vglow(x, y, s.VAM, 0.32 * al, 54)
            z = 44; s._vline([(x - z, yR + z), (x + z, yR - z)], s.VCR, 15.0 * (strike > 0), 3.4, upto=strike); s._vline([(x - z, yR - z), (x + z, yR + z)], s.VCR, 15.0 * (st2 > 0), 3.4, upto=st2); s._vglow(x, y, np.array([0.45, 0.45, 0.48]), 0.5 * out_ * (1 - gone), 13)
            if gone > 0: rr = r[:260]; ag = gone; s._vp(x + (rr[:, 0] - 0.5) * 90 * ag, yR + 260 * ag * rr[:, 1] * ag + 10 * (rr[:, 2] - 0.5), s.VAM, 3.0 * (1 - ag) * rr[:, 3], 1.5)
        s._vline([(yr(1) + 60, yR), (yr(7) + 30, yR)], s.VAM, 0.9 * la, 1.0, upto=la, dash=16); s._vlab(yr(5) + 150, yR - 52, 'ROOM TEMPERATURE', s.VAM, la, 36)
        # frost in the ice: the grains that travel
        n = s.N; Xg = (r[:, 0] * 1960 - 20 + 3 * t * (r[:, 3] - 0.5)); q = 6 + 330 * r[:, 1] ** 1.6; Yg = y0 + q; b = (r[:, 2] < 0.5) * (0.25 + 1.6 * r[:, 4] ** 4) * np.exp(-q / 190) * (0.8 + 0.3 * np.sin(1.3 * t + 6.28 * r[:, 3])); s._vbase(Xg, Yg, s.VIC, b, 0.8 + 0.8 * r[:, 4] ** 5)
        return s._vend(cfg, u, tau)
    def _vcage(s, k, a, c=(0, 0, 0), tilt=0.35):
        """The 24 corners of a cage of hydrogen, its 36 edges, and its turned axes."""
        if 'cage' not in s._V:
            P = sorted({p for q in [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)] for sg in range(8) for p in [tuple(float(q[i]) * (1 if (sg >> i) & 1 else -1) + 0.0 for i in range(3))]}); P = np.array(P); D = np.linalg.norm(P[:, None] - P[None], axis=2); s._V['cage'] = (P / math.sqrt(5), [(i, j) for i in range(24) for j in range(i) if D[i, j] < 1.5])
        P, E = s._V['cage']; M = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); B = np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]]); M = B @ M; return (P * k) @ M.T + np.asarray(c), E, M
    def _vthumb(s, cfg, t):
        """For the thumbnail only: two diamonds, tip to tip, on one block of ice with a zero of light in it."""
        s._v0(cfg, 1.0); X, Y = s._V['X'], s._V['Y']; cx = 1560; s._vcam((0, 0.35, -9.0), (0, 0, 0), 1500, (cx, 540)); s._vb += (np.exp(-((X - cx) / 420) ** 2 - ((Y - 540) / 480) ** 2) * (0.35 + 0.7 * s._vn(960, 540, 190, 21, 5, 1.8)))[..., None] * np.array([0.05, 0.17, 0.27], 'float32')
        R, _ = s._vring((0, 0, 0), 0.40, 0.58, 0.075, 0.6, 0.0, s.VWH); R = [q[:10] + [max(q[10], 1.3)] + q[11:] for q in R]; a = 0.30; M = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); st = [s._vbox((0, 0, 0), (0.84, 0.90, 0.70), M, bev=0.2, fog=0.03, edge=0.8, ab=(0.16, 0.05, 0.03))] + [s._vanvil((0, 0.92 * q, 0), (0, q, 0), 1.86, 0.15 + 0.1 * q, slope=52, cul=0.30, edge=0.5) for q in (-1, 1)]
        s._vray((1212, 0, 1908, 1080), rods=R, stones=st, lights=[[0, 0, 0, 0.12, 0.25, 0.34, 1.4]], env=s._venv(cfg.get('envt', 21.0), 0.62), spp=4); s._vglow(cx, 540, s.VIC, 0.10, 210); return s._vend(cfg, 0.5, 1.0, low=1040, soft=150)
    def k_recipe(s, cfg, u, tau, t):
        """A search among many cages of atoms; one is chosen and scandium drops in. Three teams, three pairs of diamonds; we go into one: a speck of metal and hydrogen, squeezed, lit by a laser. Then three threads of resistance run level towards the cold and begin to fall just past 0."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r, g, n = s.rnd, s.gau, s.N; Xg = np.full(n, 480.0); Yg = np.full(n, 480.0); bg = np.zeros(n); Sg = np.full(n, 1.0); Cg = np.repeat(s.VIC[None], n, 0)
        n1 = s._vn(960, 540, 200, 41, 5, 1.4); s._vb += (np.exp(-((X - 490) / 520) ** 2 - ((Y - 500) / 380) ** 2) * (0.2 + 0.8 * n1))[..., None] * np.array([0.03, 0.09, 0.13], 'float32')
        pick = w('search', 1.4, 0.1); add = float(np.clip((tau - T['add'] + 0.1) / 0.85, 0, 1)); toDac = w('three', 0.9, -0.35)
        # --- the search: a field of small cages, each its own recipe
        if tau < T['three'] + 0.8:
            nx, ny = 8, 6; m = 24; cel = np.arange(nx * ny); P24 = s._vcage(1.0, 0, tilt=0)[0]; ids = np.repeat(cel, m); q = np.tile(P24, (nx * ny, 1)); a = 0.5 * t + ids * 1.7; sx = 1 + 0.35 * np.sin(ids * 2.3); sy = 1 + 0.35 * np.cos(ids * 3.1); x = q[:, 0] * np.cos(a) + q[:, 2] * np.sin(a); z = -q[:, 0] * np.sin(a) + q[:, 2] * np.cos(a); y = q[:, 1] * math.cos(0.4) - z * math.sin(0.4)
            gx, gy = 105 + (ids % nx) * 110.0, 178 + (ids // nx) * 112.0; head = (tau * 34) % (nx * ny); sweep = np.exp(-(((ids - head + 5) % (nx * ny) - 5) / 3.0) ** 2); fade = (1 - pick) * min(1, tau / 0.9); s._vp(gx + x * 34 * sx * (1 + 0.6 * pick), gy + y * 34 * sy * (1 + 0.6 * pick), s.VIC, (11 + 34 * sweep) * (0.7 - 0.4 * z) * fade, 1.7); s._vp(105 + (cel % nx) * 110.0, 178 + (cel // nx) * 112.0, s.VAM, (80 + 190 * np.exp(-(((cel - head + 5) % (nx * ny) - 5) / 3.0) ** 2)) * fade, 3.6)
            s._vlab(490, 806, 'MANY RECIPES (AN ILLUSTRATION)', s.VIC, (1 - pick))
        if pick > 0.01 and toDac < 0.99:
            k = 0.86 * (0.35 + 0.65 * float(s._vsp(pick))) * (1 - 0.92 * toDac); s._vcam((0, 0, -9), (0, 0, 0), 1500, (490, 480)); tn = 0.35 * t; VA, EA, VB, EB, zA, zB = s._vtwocages(); M = np.array([[1, 0, 0], [0, math.cos(0.30), -math.sin(0.30)], [0, math.sin(0.30), math.cos(0.30)]]) @ np.array([[math.cos(0.42), -math.sin(0.42), 0], [math.sin(0.42), math.cos(0.42), 0], [0, 0, 1]]) @ np.array([[math.cos(tn), 0, math.sin(tn)], [0, 1, 0], [-math.sin(tn), 0, math.cos(tn)]]); balls, rods = [], []; ap = ease(add)
            for V_, E_, app in ((VB, EB, 1.0), (VA, EA, 0.25 + 0.75 * ap)):
                Q_ = (V_ * k) @ M.T
                for q_ in Q_: balls.append([*q_, 0.080 * k * app ** 0.3, 0.86, 0.94, 1.0, 0.25 * app, 0.8, 0.1])
                for i, j in E_: rods.append([*Q_[i], *Q_[j], 0.019 * k, 0.45, 0.68, 0.85, 0.10 * app, 0.4, 0.2, 0])
            cc = lambda sg: M @ np.array([0, zB if sg < 0 else zA, 0]) * k; balls.append([*cc(-1), 0.46 * k, *(s.VAM * 0.95), 0.10, 0.9, 0.35]); ps = cc(1) + np.array([0, 3.6 * (1 - s._vsp(add)) * (add < 1), 0])
            if add > 0.01: balls.append([*ps, 0.33 * k, *(s.VTL * 0.95), 0.16 + 0.9 * math.exp(-max(tau - T['scandium'], 0) * 1.6) * (add >= 1), 0.9, 0.35])
            s._vray((40, 140, 940, 850), balls=balls, rods=rods, lights=[[*(ps + np.array([0, 0, 0])), *(s.VTL * 1.2 * ap), 1.5]], env=s._venv(t, 0.8, lamps=0), spp=1 if toDac > 0 else 2, a=min(1, pick * 2) * (1 - toDac))
            la = 1 - toDac; x, y, _ = s._vat([cc(-1), cc(1)]); s._vlab(205, 744, 'LANTHANUM', s.VAM, w('recipe', 0.5, -0.2) * la); s._vline([(205, 736), (x[0], y[0])], s.VAM, 0.9 * w('recipe', 0.5, -0.2) * la, 1.0); s._vlab(806, 300, 'SCANDIUM', s.VTL, w('scandium', 0.4, 0.0) * la); s._vline([(716, 322), (x[1], y[1])], s.VTL, 0.9 * w('scandium', 0.4, 0.0) * la, 1.0); s._vlab(490, 806, 'THE PREDICTED CRYSTAL, SIMPLIFIED', s.VWH, w('recipe', 0.5, 0.0) * la)
        # --- three pairs of diamonds, then into one, then back to three
        zin = w('each', 1.6, -0.3); back = w('every', 1.3, -0.35); close = float(np.clip((tau - T['between']) / (T['million'] + 0.6 - T['between']), 0, 1)); close = 1 - (1 - close) ** 2; las = w('laser', 0.35, -0.1) * (1 - w('every', 0.5, -0.5)); hot = w('laser', 0.9, 0.1); env = s._venv(t, 0.72)
        rowY = [286.0, 462.0, 638.0]
        if toDac > 0.01:
            def pair(c, f, k_, gap, box, a_, rot, i):
                s._vcam((0, 0.45, -8), (0, 0, 0), f, c); st = [s._vanvil((0, gap, 0), (0, 1, 0), 1.0, rot, slope=53, cul=0.15), s._vanvil((0, -gap, 0), (0, -1, 0), 1.0, rot + 0.2, slope=53, cul=0.15)]; h_ = hot if i == 1 else hot * back; B = []; rs = np.random.RandomState(5 + i)
                sq = np.clip(gap / 0.055, 0.35, 6); r_ = 0.10; B.append([0, 0, 0, 0.052, *(np.array([0.75, 0.78, 0.82]) * (1 - h_) + s.VAM * h_), 0.15 + 3.0 * h_, 1.0, 0.7]); mv = 26
                for q in range(mv): a1 = q * 2.39996 + 0.2 * t; rr = 0.055 + 0.075 * ((q + 0.5) / mv) ** 0.5; B.append([rr * math.cos(a1), 0.05 * (0.4 + sq * 0.5) * math.sin(q * 1.7) * 0.8, rr * math.sin(a1), 0.013, *(s.VWH * (1 - 0.4 * h_) + s.VAM * 0.4 * h_), 0.35 + 1.2 * h_, 0.5, 0])
                s._vray(box, balls=B, stones=st, lights=[[0, 0, 0, 2.4 * h_, 1.7 * h_, 0.8 * h_, 1.3]], env=env, a=a_, spp=2 if f < 1500 else 1, soft=int(70 * np.clip((f - 1000) / 800, 0, 1))); s._vglow(c[0], c[1], s.VAM, (0.9 * h_ + 0.25 * las) * a_, 0.035 * f)
            if zin < 0.995 and back < 0.01:
                for i, x0 in enumerate((205, 490, 775)):
                    if i == 1: continue
                    x = 490 + (x0 - 490) * (1 + 1.6 * zin); f = 960 * (1 + 0.8 * zin); a_ = toDac * float(np.clip(1 - 2.6 * zin, 0, 1)); bx = (max(40, x - 138), 240, min(490 - 146, x + 138) if i == 0 else x + 138, 744) if i == 0 else (max(490 + 146, x - 138), 240, min(950, x + 138), 744); pair((x, 490), f, 1, 0.42, bx, a_, 0.2 * i + 0.1 * t, i)
            if back < 0.01: f = 960 * (1 + 1.75 * zin); hw = 144 + 306 * zin; pair((490, 490), f, 1, (0.42 - 0.17 * zin) * (1 - close) + 0.050 * close, (490 - hw, max(130, 490 - 250 * (1 + 1.75 * zin)), 490 + hw, min(866, 490 + 254 * (1 + 1.75 * zin))), toDac, 0.2 + 0.1 * t, 1)
            else:
                for i in range(3): e = float(ease(back)); f = 2640 * (1 - e) + 470 * e if i == 1 else 470; c = (490 * (1 - e) + 150 * e, 490 * (1 - e) + rowY[i] * e if i == 1 else rowY[i]); hw = 88 * e + (450 * (1 - e) if i == 1 else 0); hh = 92 * e + (350 * (1 - e) if i == 1 else 0); pair(c, f, 1, 0.05, (max(40, c[0] - hw), max(140, c[1] - hh), min(950, c[0] + hw), min(866, c[1] + hh)), 1.0 if i == 1 else e ** 3, 0.2 + 0.4 * i + 0.1 * t, i) if i == 1 or e > 0.6 else None
        fl_ = float(np.clip(1 - 2.6 * zin, 0, 1)); s._vlab(205, 756, 'CHINA', s.VWH, w('china', 0.4, -0.05) * fl_, 36); s._vlab(490, 756, 'CHINA', s.VWH, w('china', 0.4, 0.15) * fl_, 36); s._vlab(775, 756, 'GERMANY', s.VWH, w('germany', 0.4, 0.0) * fl_, 36)
        lo = 1 - w('between', 0.8, 0.6); s._vlab(220, 470, 'METAL SPECK', s.VWH, w('metal', 0.4) * lo); s._vline([(342, 491), (470, 490)], s.VWH, 1.4 * w('metal', 0.4) * lo, 1.0); s._vlab(764, 450, 'HYDROGEN', s.VWH, w('hydrogen', 0.4) * lo); s._vlab(764, 490, 'SOURCE', s.VWH, w('hydrogen', 0.4) * lo); s._vline([(668, 491), (538, 491)], s.VWH, 1.4 * w('hydrogen', 0.4) * lo, 1.0)
        # pressure felt: bands of strain light in the tips, and grains driven inwards
        prs = close * (1 - w('every', 0.5, -0.5)) * (zin > 0.9)
        if prs > 0.01:
            for sg in (-1, 1):
                for j in range(7): ph = (j / 7 + 0.16 * t) % 1; rr = 40 + 270 * (1 - ph); a = np.linspace(-0.62, 0.62, 200); s._vp(490 + rr * np.sin(a), 490 + sg * (14 + rr * np.cos(a)), s.VIC * 0.7 + s.VTL * 0.3, 3.2 * prs * ph * (1 - ph) * 2 * np.cos(a * 2.3), 2.6)
            cnt = float(np.clip((tau - T['million'] + 0.5) / 1.0, 0, 1)); ca = w('million', 0.4, -0.5) * (1 - w('laser', 0.4, -0.5)); s._vlab(212, 424, 'ABOUT', s.VIC, ca); s._vlab(212, 466, '%s ×' % format(int(round(2e6 * ease(cnt) / 1e4) * 1e4), ','), s.VWH, ca, 46); s._vlab(766, 446, 'THE AIR’S', s.VWH, ca, 38); s._vlab(766, 490, 'PRESSURE', s.VWH, ca, 38)
        if las > 0.01:
            for q, b_, sg in ((3.0, 5.0, 0), (9.0, 1.4, 0)): yy = np.arange(140, 486, 0.8 if q < 5 else 3.0); s._vp(490 + 0 * yy + 0.4 * np.sin(yy + 40 * t), yy, s.VTL * 0.35 + np.array([0.25, 0.9, 0.35], 'float32') * 0.65, b_ * las * (3.75 if q > 5 else 1) * 2.2, q)
            s._vlab(830, 152, 'LASER', np.array([0.5, 1.0, 0.65], 'float32'), las, 40); s._vline([(770, 175), (512, 175)], np.array([0.5, 1.0, 0.65], 'float32'), 1.8 * las, 1.2)
        # --- the three threads
        if back > 0.3:
            xT = lambda c: 505 - 20.5 * c; b0 = w('every', 0.8, 0.5); sr = np.clip((tau - T['every'] - 0.6) / (T['fall'] - T['every'] - 0.1), 0, 1); edge = [-2.6, -2.6, -6.0]; hue = [s.VTL, s.VIC, s.VAM]
            q = np.arange(196, 742, 0.8); s._vp(xT(0) + 0 * q, q, s.VWH, 1.5 * w('zero', 0.6, -0.5), 1.2); s._vglow(xT(0), 480, s.VIC, 0.10 * w('zero', 0.6, -0.5), 70); s._vlab(xT(0), 146, '0 °C', s.VWH, w('zero', 0.5, -0.4), 42); s._vlab(800, 756, 'COLDER →', s.VIC, b0); s._vlab(330, 756, 'RESISTANCE', s.VIC, b0); s._vlab(490, 814, 'SHAPES DRAWN; ONLY THE TEMPERATURES ARE REPORTED', s.VIC * 0.85, b0, 30)
            for i in range(3):
                y = rowY[i]; xe = xT(edge[i]); x = np.arange(236, 236 + (xe + 235 - 236) * sr, 0.7); d = np.clip(x - xe, 0, None); yy = y - 34 + 0.0024 * d ** 2.0; al = np.exp(-(d / 118) ** 2.4)
                s._vp(x, yy, s.VWH, 1.4 * al, 1.05); s._vp(x[::4], yy[::4], hue[i], 9 * al[::4], 4.2); fx = 236 + ((r[:300, 0] * 700 + 90 * t) % 700); d2 = np.clip(fx - xe, 0, None); s._vp(fx, y - 34 + 0.0024 * d2 ** 2 + g[:300, 0] * 3, hue[i] * 0.4 + 0.6, 3.0 * np.exp(-(d2 / 118) ** 2.4) * (fx < 236 + (xe - 1) * sr), 1.5)
                key, lag = (('m3', -0.75), ('m3', -0.45), ('third', -1.9))[i]; k_ = w(key, 0.45, lag) if i < 2 else w('six', 0.45, -0.75); 
                if k_ > 0.01: s._vglow(xe, y - 34, hue[i], 0.9 * k_, 12); s._vline([(xe, y - 34), (xe, y - 82)], hue[i], 1.6 * k_, 1.1, upto=k_); s._vlab(xe + 150 + 10 * (i == 2), y - 98, 'ABOVE −3 °C' if i < 2 else '−6 °C AT BEST', hue[i], k_, 40 - 2 * (i == 2))
        # dust that travels: a cloud round the diamonds
        q = 260 + 200 * r[:, 0]; an = 6.283 * r[:, 1] + 0.05 * t * (1 + r[:, 2]); Xg = 490 + q * 1.05 * np.cos(an); Yg = 490 + q * 0.85 * np.sin(an); bg = (r[:, 3] < 0.10) * (0.4 + 1.8 * r[:, 4] ** 3); s._vbase(Xg, Yg, Cg, bg, 0.9 + 0.9 * r[:, 4] ** 4)
        return s._vend(cfg, u, tau)
    def _vsp(s, x): x = np.clip(x, 0, 1); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
    def _vfall(s, col, pts, wid, t, front, b, seed, mute=0.0):
        """A ribbon of falling light: pts is its middle line; front is how much of it has run; wid its breadth in depth."""
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = d[-1]; rs = np.random.RandomState(seed); m = int(L * 30); f, v, z = [rs.rand(m).astype('float32') for _ in range(3)]; x, y = np.interp(f * L, d, pts[:, 0]), np.interp(f * L, d, pts[:, 1]); sl = np.gradient(pts[:, 1]) / np.maximum(np.hypot(np.gradient(pts[:, 0]), np.gradient(pts[:, 1])), 1e-6); st = np.interp(f * L, d, sl); th = np.floor(v * 46); hv = np.sin(th * 12.9898) * 43758.5453; hv = hv - np.floor(hv)
        flow = 0.5 + 0.5 * np.sin((f * L * (0.020 + 0.016 * hv) - t * (3.2 + 2.2 * hv)) + 40 * hv); on = np.clip((front - f) * L / 26, 0, 1); br = (0.18 + 0.95 * flow ** 2.2) * (0.35 + 0.9 * hv) * on; vv = (th / 45 - 0.5) * wid
        X_, Y_ = x + vv * 0.55 + (z - 0.5) * 1.6, y - vv * 0.62 + (z - 0.5) * 1.6; c = col[None] * (0.55 + 0.45 * flow[:, None]) + 0.42 * (flow[:, None] ** 4); s._vp(X_, Y_, c * (1 - mute), b * br * 1.5, 1.15); return d, L
    def k_threefalls(s, cfg, u, tau, t):
        """Resistance as water: level, over the edge near 0, and down. The strict test is where it reaches the floor. One stream lands at -11; run it back warm and it leaves the floor at +14. The truth lies between, and 0 is inside."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r, g, n = s.rnd, s.gau, s.N; xT = lambda c: 1262 - 15.2 * c; fl = 736.0; al_ = w('lined', 1.5, -0.2); top = [322.0, 264.0, 206.0]; flo = [736.0, 700.0, 664.0]; dxl = [0.0, 74.0 * (1 - al_), 150.0 * (1 - al_)]; hue = [s.VTL, s.VAM, s.VIC]; land = [-11, -30, -37]; edge = [-1.5, -6.5, -1.5]
        # painted: the hall, the ice cliff, the dark floor
        n1 = s._vn(960, 540, 170, 51, 5, 1.2); n2 = s._vn(960, 540, 46, 52, 5, 0.45); inx = np.clip((X - 1000) / 60, 0, 1) * np.clip((1918 - X) / 40 + 0.4, 0, 1); s._vb += (np.exp(-((X - 1450) / 420) ** 2 - ((Y - 470) / 330) ** 2) * (0.2 + 0.8 * n1))[..., None] * np.array([0.03, 0.09, 0.14], 'float32')
        for i in (2, 1, 0):
            xe = xT(edge[i]) - 5 + dxl[i]; tp = top[i] + 10; prof = xe + 10 * (n2 - 0.5) + 0.05 * np.clip(Y - tp, 0, None) * (n1 - 0.6); ins = np.clip((prof - X) / 2, 0, 1) * np.clip((Y - tp) / 2, 0, 1) * np.clip((flo[i] - Y) / 2, 0, 1) * inx; lit = (0.24 + 0.85 * np.exp(-(Y - tp).clip(0) / 90)) * (0.35 + 0.9 * n2) + 0.5 * np.exp(-((prof - X) / 16).clip(0)) * (0.3 + 0.7 * n2) + 0.8 * np.exp(-((Y - tp) / 5) ** 2); s._vb = s._vb * (1 - ins[..., None] * 0.92) + (ins * lit)[..., None] * (np.array([0.10, 0.27, 0.38], 'float32') * (0.95 - 0.22 * i) + hue[i] * 0.03)
        strict = w('strict', 0.9, -0.2); gr = np.clip((Y - 634) / 34, 0, 1) * np.clip((X - 990) / 190, 0, 1) ** 1.3; s._vb = s._vb * (1 - gr[..., None] * 0.75 * (Y > 654)[..., None]) + (gr * (0.05 + 0.10 * strict + 0.22 * strict * np.exp(-((Y - 736) / 26) ** 2)) * (0.4 + 0.9 * s._vn(960, 540, 30, 53, 4, 7.0)))[..., None] * s.VIC
        start = float(np.clip((tau - 0.35) / 1.6, 0, 1)); dark = w('shown', 0.9, -0.1); cues = [('m11', -0.55), ('m30', -0.55), ('m37', -0.65)]; warm = w('warming', 0.7, -0.4); wback = w('warming', T['plus'] - T['warming'] + 1.2, 0.2); mid = w('truth', 1.6, 0.0); lone = w('cooling', 0.9, -0.9) * (1 - 0.0)
        for i in (2, 1, 0):
            xe, xl = xT(edge[i]) + dxl[i], xT(land[i]) + dxl[i]; q = np.linspace(0, 1, 90); px = np.r_[np.linspace(1005, xe - 14, 40), xe - 14 + (xl - xe + 14) * (1.18 * q - 0.18 * q ** 2.4)]; yy = top[i] + (flo[i] - top[i]) * q ** (2.0 if i else 1.7); pts = np.c_[px, np.r_[np.full(40, top[i]), yy]]; L0 = (xe - 14 - 1005); LL = np.hypot(*np.diff(pts, axis=0).T).sum(); fe = L0 / LL
            crp = float(np.clip((tau - 2.4 - 0.5 * i) / (T['reach'] - 2.0), 0, 1)); hold = fe * start + (1 - fe) * ((0.17 + 0.03 * i) * w('fall', 1.5, -0.7) + 0.26 * crp + 0.012 * math.sin(2.1 * t + 2 * i) * crp); c_, lg = cues[i]; hitT = T[c_] + lg; e = float(np.clip((tau - hitT + 1.0) / 1.0, 0, 1)); hold += (1 - hold) * e ** 1.7; dm = (dark * 0.62 + 0.45 * lone * (1 - dark)) if i else 0.0; b = 0.85 * min(1, tau / 1.0); s._vfall(hue[i], pts, 34, t, min(hold, 1.0), b * (1 - 0.35 * (i == 0) * warm), 60 + i, dm)
            if tau < hitT - 0.4 and tau > 2.0:                       # the end of the stream breaks into drops that never land
                dl = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; tx, ty_ = np.interp(hold * dl[-1], dl, pts[:, 0]), np.interp(hold * dl[-1], dl, pts[:, 1]); k = np.arange(90) + 90 * i; ag = (r[k, 0] + t * (0.5 + 0.3 * r[k, 1])) % 1; s._vp(tx + (r[k, 2] - 0.5) * 34 + 40 * ag * (0.4 + i * 0.5), ty_ + 150 * ag ** 1.7, hue[i] * 0.5 + 0.5, 4.5 * (1 - ag) ** 1.6 * w('notzero', 0.8, -0.6), 1.6)
            a = float(np.clip((tau - hitT) / 0.25, 0, 1)); hot = math.exp(-max(tau - hitT, 0) * 1.6) * (tau > hitT); al = a * (1 - dm)
            if a > 0:
                for z in range(3): ph = (0.45 * t + z / 3) % 1; aa = np.linspace(0, 6.283, 220); s._vp(xl + 8 + (14 + 62 * ph) * np.cos(aa), flo[i] + (4 + 15 * ph) * np.sin(aa), hue[i], 1.6 * al * (1 - ph) * min(1, ph * 5), 1.2)
                k = np.arange(320) + 320 * i; ph = (r[k, 0] + t * (0.8 + 0.5 * r[k, 1])) % 1; s._vp(xl + 8 + (r[k, 2] - 0.5) * 80 * ph, flo[i] - (34 + 26 * r[k, 3]) * 4 * ph * (1 - ph) * r[k, 4], hue[i] * 0.4 + 0.6, 2.2 * al * (1 - ph), 1.2); s._vglow(xl + 6, flo[i] - 4, hue[i], 0.30 * al + 1.1 * hot, 34); s._vline([(xl, flo[i] + 12), (xl, 762)], hue[i], 1.2 * al, 1.0); s._vlab(xl, 766, '−%d' % -land[i] + (' °C' if 0 else ''), hue[i] * (1 - 0.4 * dm), a, 44)
        s._vlab(1690, 98, 'COOLING →', s.VWH, max(w('starting', 0.6) * (1 - w('warming', 0.35, -0.75)), 0.0), 40); s._vlab(1690, 98 + 0.001, '← WARMING', s.VCR * 0.5 + s.VAM * 0.5, w('warming', 0.35, -0.35) * (1 - mid), 40); s._vlab(1160, 142, 'RESISTANCE', s.VIC, w('starting', 0.6, 0.2) * (1 - w('m11', 0.4, -1.5))); s._vlab(1196, 672, 'ZERO RESISTANCE', s.VWH, strict * (1 - warm), 38); s._vlab(1455, 826, 'SHAPES DRAWN; ONLY THE TEMPERATURES ARE REPORTED', s.VIC * 0.85, w('starting', 0.8, 0.3), 28)
        if 0 < strict < 1 or tau < T['m11']:                       # the strict test: a light runs along the floor, looking for water
            q = (tau - T['strict'] + 0.1) / (T['m11'] - T['strict'] - 0.6); gx_ = 1040 + 840 * (0.5 - 0.5 * math.cos(2 * math.pi * q)) if q > 0 else 0; ga = float(np.clip(q * 8, 0, 1) * np.clip((1 - q) * 6, 0, 1)); s._vglow(gx_, 736, s.VWH, 1.1 * ga, 15); s._vglow(gx_, 736, s.VIC, 0.35 * ga, 70); xq = np.linspace(1030, 1890, 1100); s._vp(xq, 736 + 0 * xq, s.VIC, 1.5 * strict * (0.35 + np.exp(-((xq - gx_) / 170) ** 2)), 1.3)
        # warming: the same lab, run backwards; it leaves the floor at +14
        x11, x14 = xT(-11), xT(14); wc = s.VCR * 0.55 + s.VAM * 0.45
        if wback > 0.01:
            xs = x11 + (x14 - x11) * min(1, wback); s._vline([(x11, fl), (xs, fl)], wc, 3.0 * (1 - 0.5 * mid), 2.2); s._vglow(xs, fl, wc, 1.0 * (1 - mid), 16); up = w('p14', 1.0, -0.35); q = np.linspace(0, 1, 60); pts = np.c_[x14 - 16 * q ** 2, fl - 190 * q ** 1.3]
            if up > 0.01: yy = np.arange(0, up, 0.0035); s._vp(np.interp(yy, q, pts[:, 0]), np.interp(yy, q, pts[:, 1]), wc, 5.0 * (1 - yy) ** 0.8 * (0.6 + 0.4 * np.sin(30 * yy - 7 * t)), 2.6); s._vglow(x14, fl, wc, 0.5 * up, 26)
            s._vline([(x14, fl + 12), (x14, 762)], wc, 1.2 * up, 1.0); s._vlab(x14 + 6, 766, '+14', wc, w('p14', 0.4, -0.75), 44)
        if mid > 0.01:
            q = np.linspace(x14, x11, 900); pw = np.sin(np.pi * np.clip((q - x14) / (x11 - x14), 0, 1)) ** 0.35; pu = 0.8 + 0.2 * math.sin(2.4 * t); s._vp(q, fl + 0 * q, s.VWH, 3.0 * mid * pw, 1.6); s._vp(q[::6], fl + 0 * q[::6], s.VTL * 0.5 + s.VAM * 0.5, 62 * mid * pw[::6] * pu, 9.0); s._vglow((x11 + x14) / 2, fl, s.VAM * 0.6 + s.VTL * 0.4, 0.22 * mid * pu, 120); la_ = w('between', 0.6, -0.4) * (1 - w('freezing', 0.5, -0.6)); s._vlab((x11 + x14) / 2 - 16, 622, 'LIKELY', s.VWH, la_, 36); s._vlab((x11 + x14) / 2 - 16, 664, 'SOMEWHERE HERE', s.VWH, la_, 36)
        z0 = w('freezing', 0.6, -0.2); x0 = xT(0)
        if z0 > 0: s._vline([(x0, fl - 84 * z0), (x0, 762)], s.VWH, 3.0 * z0, 1.5); s._vglow(x0, fl, s.VWH, 1.4 * z0, 14); s._vlab(x0, 766, '0', s.VWH, z0, 48); s._vlab(x0, 598, 'POSSIBLE', s.VWH, w('possible', 0.5), 40)
        s._vlab(1762, 300, 'NOT SHOWN', s.VCR, w('shown', 0.5), 40); [s._vline([(1762 + 12 * j_, 352), (xT(land[j_ + 1]) + (-8 if j_ == 0 else 6), flo[j_ + 1] - 26)], s.VCR, 1.6 * w('shown', 0.6, 0.1), 1.2, upto=w('shown', 0.6, 0.1), dash=12) for j_ in (0, 1)]
        Xg = 1000 + 920 * r[:, 0]; Yg = 690 - (r[:, 1] * 520 + 9 * t * (0.4 + r[:, 2])) % 520; s._vbase(Xg, Yg, s.VIC, (r[:, 3] < 0.07) * (0.3 + 1.5 * r[:, 4] ** 3) * np.clip((Xg - 1000) / 80, 0, 1), 0.9 + 0.8 * r[:, 4] ** 4)
        return s._vend(cfg, u, tau)
    def _vtwocages(s):
        """Two closed cages that share a six-sided face: 24 corners (for scandium, above) and 30 (for lanthanum, below, the larger). Shapes simplified; the two counts are right."""
        if 'two' not in s._V:
            def cage(n):
                P = np.random.RandomState(3).normal(0, 1, (n, 3)); P /= np.linalg.norm(P, axis=1)[:, None]
                for it in range(4000): D = P[:, None] - P[None]; d = np.linalg.norm(D, axis=2) + np.eye(n); P = P + 0.02 * (D / d[..., None] ** 3).sum(1); P /= np.linalg.norm(P, axis=1)[:, None]
                T_ = []
                for a in range(n):
                    for b in range(a):
                        for c in range(b):
                            N = np.cross(P[b] - P[a], P[c] - P[a]); l = np.linalg.norm(N); N = N / max(l, 1e-9); h = N @ P[a]
                            if h < 0: N, h = -N, -h
                            if (P @ N <= h + 1e-7).all(): T_.append((a, b, c, N))
                V_ = np.array([q[3] for q in T_]); E_ = [(i, j) for i in range(len(T_)) for j in range(i) if len(set(T_[i][:3]) & set(T_[j][:3])) == 2]; dg = [sum(k in q[:3] for q in T_) for k in range(n)]; k = dg.index(6); ax = P[k]; e1 = np.cross(ax, [0.3, 0.5, 0.8]); e1 /= np.linalg.norm(e1); R = np.stack([e1, ax, np.cross(e1, ax)]); return V_ @ R.T, E_, [i for i, q in enumerate(T_) if k in q[:3]]
            A, EA, hA = cage(14); B, EB, hB = cage(17); B = B * 1.24; A = A * np.array([1, -1, 1]); gA, gB = A[hA, 1].mean(), B[hB, 1].mean(); A = A + np.array([0, gB - gA, 0]); aA = np.arctan2(A[hA, 2], A[hA, 0]); best = None
            for th in np.linspace(0, math.pi / 3, 61):
                c, s_ = math.cos(th), math.sin(th); Q = A @ np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]]).T; D = np.linalg.norm(Q[hA][:, None] - B[hB][None], axis=2); m = D.argmin(1)
                if best is None or D.min(1).sum() < best[0]: best = (D.min(1).sum(), Q, m)
            A = best[1]
            for i, m in zip(hA, best[2]): B[hB[m]] = A[i] = (A[i] + B[hB[m]]) / 2
            z0 = (B[:, 1].min() + A[:, 1].max()) / 2; assert len(A) == 24 and len(B) == 30 and len(set(best[2])) == 6; sh = np.array([0, z0, 0]); s._V['two'] = (A - sh, EA, B - sh, EB, gB - gA - z0, -z0)
        return s._V['two']
    def _vgem(s, c, k, rot, ior=2.42, wire=0.0, tilt=0.0, tint=(0.04, 0.02, 0.01), edge=0.3):
        """A whole cut stone, seen from the side, table up; c is its middle."""
        a = s._vanvil((0, 0, 0), (0, 1, 0), 1.0, rot, cul=0.02, slope=43, table=0.9); M = np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]]); h = 0.55; N = a['pl'][:, :3]; d = (a['pl'][:, 3] - N @ np.array([0, h, 0])) * k; N = N @ M.T; return dict(pl=np.c_[N, d + N @ np.asarray(c)], ior=ior, ab=[q / k for q in tint], c=np.asarray(c), r=1.12 * k, edge=edge, fog=0.0)
    def k_cutgem(s, cfg, u, tau, t):
        """One upright scale of temperature. The old record is a bar across it; three lights clear the bar. A drawing by computer fills into three real stones, and one still shines after nine months. Then the claim itself: a great rough stone at 25, cut down facet by facet until a small clean gem stands above -3, still alight."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r, g, n = s.rnd, s.gau, s.N; yT = lambda c: 480 - 10.0 * c; hue = [s.VTL, s.VIC, s.VAM]; env = s._venv(t, 0.85)
        n1 = s._vn(960, 540, 190, 61, 5, 0.8); s._vb += (np.exp(-((X - 500) / 480) ** 2 - ((Y - 490) / 380) ** 2) * (0.2 + 0.8 * n1))[..., None] * np.array([0.03, 0.09, 0.13], 'float32')
        A = w('record', 0.8, -0.6); mid = w('predicted', 0.9, -0.7); c3 = w('claim', 1.0, -0.5); sc = A * (1 - 0.9 * mid * (1 - c3)); lv = 1 - mid
        # the yardstick: a rod of ice with marks every five degrees
        yy = np.arange(yT(27), yT(-27), 0.8); s._vp(128 + 0 * yy, yy, s.VIC, 1.3 * sc, 1.1); s._vp(140 + 0 * yy, yy, s.VIC, 0.6 * sc, 1.0); s._vp(np.full(len(yy) // 6, 134), yy[:len(yy) // 6 * 6:6], s.VIC, 5 * sc, 5.0)
        for c in range(-25, 26, 5): s._vline([(140, yT(c)), (152 + 10 * (c == 0), yT(c))], s.VWH, 1.6 * sc, 1.1)
        s._vlab(222, yT(0) - 22, '0 °C', s.VWH, sc ** 2, 38); rec = w('m23', 0.6, -0.8); yb = yT(-23); xb = np.arange(150, 150 + 770 * rec, 0.7); s._vp(xb, yb + 0 * xb, s.VCR, 2.6 * sc, 1.3); s._vp(xb[::6], yb + 0 * xb[::6], s.VCR, 26 * sc, 5.0); s._vlab(278, yb + 12, 'OLD RECORD', s.VCR, rec * sc ** 2, 36); s._vlab(278, yb + 54, '−23 °C', s.VCR, rec * sc ** 2, 44); sl_ = 1 - w('yard', 0.7, -0.2); sp_ = w('starting', 0.5, -0.35) * sl_; s._vlab(820, yb + 12, 'ALSO A STARTING', s.VCR, sp_); s._vlab(820, yb + 52, 'POINT (MY READING)', s.VCR, sp_)
        old = min(1.0, tau / 0.9) * (1 - w('yard', 0.8, -0.3))
        if old > 0.01:                                             # the old record itself, still between its diamonds, lit where the bar crosses
            s._vcam((0, 0.3, -8), (0, 0, 0), 1500, (530, 440 + (yb - 440) * w('record', 1.6, -0.5))); q = float(s._vcm[14]); s._vray((530 - 200, q - 300, 530 + 200, min(866, q + 300)), stones=[s._vanvil((0, 0.05, 0), (0, 1, 0), 1.0, 0.3 + 0.12 * t, slope=52), s._vanvil((0, -0.05, 0), (0, -1, 0), 1.0, 0.1 + 0.12 * t, slope=52)], balls=[[0, 0, 0, 0.07, *s.VWH, 2.6, 0.5, 0]], lights=[[0, 0, 0, 1.3, 1.1, 0.9, 1.3]], env=env, a=old); s._vglow(530, q, s.VWH, 0.45 * old, 40)
        # three lights clear the bar
        if lv > 0.01:
            for i, (x1, T_) in enumerate(((440, -3), (645, -3), (850, -6))):
                tj = T['yard'] - 0.10 + 0.40 * i; f = float(np.clip((tau - tj) / 1.35, 0, 1)); a = float(np.clip((tau - T['yard'] + 0.5) / 0.5, 0, 1)) * lv
                if a <= 0: continue
                q = np.linspace(0, 1, 80); x0 = x1 - 110; px = x0 + 110 * q; y1 = yT(T_); py = (yb + 46) + (y1 - yb - 46) * q - 4 * 150 * q * (1 - q); s._vline(np.c_[px, py], hue[i], 1.6 * a * f * (1 - 0.85 * w('beat', 0.5, -0.35 + 0.12 * i)), 1.2, upto=ease(f)); e = float(ease(f)); bx, by = x0 + 110 * e, (yb + 46) + (y1 - yb - 46) * e - 600 * e * (1 - e); s._vglow(bx, by, s.VWH, 1.8 * a, 7); s._vglow(bx, by, hue[i], 0.55 * a, 34); d = w('beat', 0.5, -0.35 + 0.12 * i) * lv
                if i < 2: s._vlab(x1, y1 - 80, 'ABOVE −3', hue[i], d, 35); s._vline([(x1 - 40, y1), (x1 + 40, y1)], hue[i], 1.8 * d, 1.2)
                else: s._vp(np.full(140, x1), np.linspace(yT(-6), yT(-15), 140), hue[i], 3.2 * d, 1.8); s._vline([(x1 - 24, yT(-15)), (x1 + 24, yT(-15))], hue[i], 1.8 * d, 1.2); s._vlab(x1, y1 - 80, '−6 TO −15', hue[i], d, 34)
        # predicted by computer: a drawing in light; made three times over
        B = mid * (1 - c3)
        if B > 0.01:
            mk = w('made', 1.6, -0.2); xs = [205, 490, 775]; f = 1000; bl = 1 - w('one', 1.0, 0.0); nine = np.clip((tau - T['one'] - 0.9) / (T['later'] - T['one'] - 1.1), 0, 1) * 9; focus = w('one', 1.2, -0.1)
            for i in range(3):
                sp = 1.0 if i == 1 else mk; x = 490 + (xs[i] - 490) * sp; a_ = B * (1 if i == 1 else mk * (1 - 0.86 * focus)); k_ = 1.0 + 0.22 * focus * (i == 1); s._vcam((0, 1.35, -8), (0, 0, 0), f, (x, 470)); gem = s._vgem((0, 0, 0), k_, 0.35 * t + i, tilt=0.0); fill = float(np.clip(mk * 1.4 - 0.2 * i, 0, 1))
                if fill > 0.02 and a_ > 0.02 and (i == 1 or sp > 0.98 or abs(x - 490) > 150): s._vray((x - 140 - 24 * (i == 1) * focus, 300, x + 140 + 24 * (i == 1) * focus, 650), stones=[gem], balls=[[0, -0.05, 0, 0.13, *(hue[i] * 0.6 + 0.4), 2.2 * fill, 0.3, 0]], lights=[[0, 0, 0, *(hue[i] * 1.2), 1.2]], env=env, a=fill * a_); s._vglow(x, 480, hue[i], (0.16 + 0.10 * math.sin(1.7 * t) * focus) * fill * a_, 90)
                if fill < 0.99 or i == 1:        # its drawing: the edges of the same stone
                    N, V_ = gem['pl'], []; ang = np.arange(9) / 8 * 2 * math.pi + 0.35 * t + i; hp = 0.98 * math.tan(math.radians(43)) - 0.55; ring = lambda R_, y_: np.stack(s._vat(np.c_[k_ * R_ * np.cos(ang), np.full(9, k_ * y_), k_ * R_ * np.sin(ang)])[:2], 1); g1, g2, tb = ring(1.0, hp), ring(1.0, hp + 0.05), ring(0.58, hp + 0.355); ti = np.stack(s._vat((0, -0.55 * k_, 0))[:2], 1)[0]; dr = w('predicted', 1.6, -0.6); b_ = 2.0 * (1 - 0.95 * fill) * a_ * dr
                    if b_ > 0.01:
                        for e_ in (g1, g2, tb): s._vline(e_, s.VTL, b_, 1.0, upto=dr)
                        for j in range(8): s._vline([ti, g1[j]], s.VTL, b_ * 0.8, 1.0, upto=dr); s._vline([g2[j], tb[j]], s.VTL, b_ * 0.8, 1.0, upto=dr)
            s._vlab(490, 700, 'PREDICTED BY COMPUTER, 2024', s.VTL, w('computer', 0.5, -0.1) * B * (1 - w('made', 0.4, -0.2)), 36); s._vlab(490, 700, 'MADE BY THREE TEAMS', s.VWH, w('made', 0.5, 0.35) * B * bl, 38)
            for k in range(9):                                      # nine months: nine lights round the one that was kept
                a = float(np.clip(nine - k, 0, 1)) * B; th = -math.pi / 2 + k / 9 * 2 * math.pi; x, y = 490 + 238 * math.cos(th), 482 + 218 * math.sin(th); o = np.linspace(0, 6.283, 90); s._vp(x + 13 * np.cos(o), y + 13 * np.sin(o), s.VAM, 0.9 * focus * B, 1.0)
                if a > 0: s._vglow(x, y, s.VAM, 1.5 * a, 7); s._vglow(x, y, s.VAM, 0.30 * a, 28)
            s._vlab(490, 776, 'STILL SUPERCONDUCTING AFTER 9 MONTHS', s.VAM, w('nine', 0.6, 0.2) * B, 36)
        # the claim: a rough stone, cut
        if c3 > 0.004:
            cut = float(np.clip((tau - T['published'] + 0.1) / (T['m3'] - T['published'] - 0.5), 0, 1)); nib = w('smaller', 1.6, 0.0) * 0.10; q = min(1.0, nib + 0.9 * cut); kk = 1.0; rs = np.random.RandomState(23); G = s._vgem((0, 0, 0), 0.86, 0.3 * t, tilt=0.16); N = G['pl'][:, :3]; rot = 0.3 * t; nr = 26
            order = rs.permutation(len(N)) / len(N); far = 1.9; p_ = np.clip((q * 1.35 - 0.35 * order) , 0, 1); d1 = G['pl'][:, 3] + (far - G['pl'][:, 3]) * (1 - ease(p_)) ** 1.0
            Rn = rs.normal(0, 1, (nr, 3)); Rn /= np.linalg.norm(Rn, axis=1)[:, None]; Mr = np.array([[math.cos(rot), 0, math.sin(rot)], [0, 1, 0], [-math.sin(rot), 0, math.cos(rot)]]); Rd = 1.36 + 0.22 * rs.rand(nr); Rn = Rn @ Mr.T; stone = dict(pl=np.concatenate([np.c_[N, d1], np.c_[Rn, Rd]]), ior=2.42 - 0.75 * (1 - q), ab=[0.10 + 0.20 * (1 - q), 0.05 + 0.24 * (1 - q), 0.04 + 0.34 * (1 - q)], c=np.zeros(3), r=2.2, edge=0.55 - 0.2 * q, fog=0.42 * (1 - q) ** 1.5)
            down = ease(float(np.clip((tau - T['published']) / (T['m3'] - T['published'] - 0.4), 0, 1))); up = w('draft', 1.0, -0.3); yc = 440 + (yT(25) + 112 - 440) * up; yc = yc + (yT(-3) - 62 - yc) * down; f = 1000; s._vcam((0, 1.1, -8), (0, 0, 0), f, (616, yc)); liv = w('survived', 0.7, -0.3); L = 0.45 + 1.0 * q + 1.0 * liv; hw = 215 - 80 * q
            s._vray((616 - hw, max(112, yc - hw), 616 + hw, min(866, yc + hw)), stones=[stone], balls=[[0, 0, 0, 0.15, *(s.VTL * 0.5 + 0.5), 2.4 * (0.75 + 0.4 * liv), 0.3, 0]], lights=[[0, 0, 0, *(s.VTL * L), 1.0]], env=env, a=c3); s._vglow(616, yc, s.VTL, c3 * (0.10 + 0.34 * liv * (0.85 + 0.15 * math.sin(3 * t))), 110)
            lead = w('draft', 0.6, 0.2) * (1 - w('published', 0.5, -0.1)); y25 = yT(25); s._vline([(152, y25), (400, y25)], s.VCR, 1.4 * lead, 1.1, dash=12); s._vlab(274, y25 + 14, 'FIRST DRAFT', s.VCR, w('draft', 0.4) * (1 - 0.35 * down), 36); s._vlab(250, y25 + 56, '25 °C', s.VCR, w('t25', 0.45, -1.2) * (1 - 0.35 * down), 50)
            l3 = w('above', 0.6, -0.2); y3 = yT(-3); s._vline([(152, y3), (676, y3)], s.VTL, 2.0 * l3, 1.2, upto=l3); s._vlab(832, y3 - 76, 'IN PRINT', s.VTL, w('published', 0.5), 36); s._vlab(832, y3 - 34, 'ABOVE −3 °C', s.VTL, w('m3', 0.45, -1.1), 42)
            # chips
            m = 900; k = np.arange(m); born = T['published'] + (T['m3'] - T['published'] - 0.6) * r[k, 0]; age = tau - born; on = (age > 0) & (age < 1.5); a1 = 6.283 * r[k, 1]; x = 616 + np.cos(a1) * (110 + 90 * age); y = (440 + (yT(-3) - 62 - 440) * r[k, 0]) + np.sin(a1) * 100 + 330 * age ** 2; s._vp(x, y, s.VWH * 0.7 + s.VTL * 0.3, on * 4.0 * np.clip(1 - age / 1.5, 0, 1) * (0.3 + r[k, 2]), 1.0 + 1.2 * r[k, 3])
        s._vbase(60 + 890 * r[:, 0], 850 - (r[:, 1] * 720 + 10 * t * (0.4 + r[:, 2])) % 720, s.VIC, (r[:, 3] < 0.06) * (0.3 + 1.6 * r[:, 4] ** 3), 0.9 + 0.8 * r[:, 4] ** 4); return s._vend(cfg, u, tau)
    def _vearth(s, cx, cy, R, t, band):
        """The Earth with a quarter lifted out, painted; the band is where the pressure is that of the samples."""
        X, Y = s._V['X'], s._V['Y']; x, y = (X - cx) / R, (cy - Y) / R; rr = np.hypot(x, y); ins = np.clip((1 - rr) * R / 2 + 0.5, 0, 1); z = np.sqrt(np.clip(1 - rr * rr, 0, 1)); L = np.array([-0.5, 0.62, 0.6]); L /= np.linalg.norm(L); lit = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
        nz = s._vn(1920, 540, 150, 71, 6, 1.0); lon = np.arctan2(x, np.maximum(z, 1e-3)) + 0.10 * t; lat = np.arcsin(np.clip(y, -1, 1)); mp = lambda a, sx, sy: cv2.remap(a, ((lon * sx) % 1900).astype('float32'), ((lat / math.pi + 0.5) * sy).astype('float32'), cv2.INTER_LINEAR); ld = np.clip((mp(nz, 330, 520) - 0.53) * 9, 0, 1); cl = np.clip((mp(s._vn(1920, 540, 90, 72, 6, 2.6), 330, 520) - 0.55) * 3.2, 0, 1); sea = np.array([0.03, 0.14, 0.26], 'float32'); gnd = np.array([0.13, 0.26, 0.17], 'float32'); srf = sea * (1 - ld[..., None]) + gnd * ld[..., None]; srf = srf * (1 - cl[..., None]) + 0.62 * cl[..., None]; rgb = srf * (0.06 + 1.35 * lit[..., None]) + (np.clip(1 - z, 0, 1) ** 3 * (0.3 + lit))[..., None] * s.VIC * 0.35
        # the cut: two faces meeting at the centre, opening to the right and the front
        c1 = (x > 0) & (np.abs(y) < 9) & (y > -0.0 - 0.42 * x) & (y < 1); up = y > 0.36 * x; q = np.where(up, np.hypot(x / 0.62 * 1.0, y - 0.0), 0); face1 = (x > 0) & (x < 0.62 * np.sqrt(np.clip(1 - y * y, 0, 1))) & (y > 0); d1 = np.hypot(x / 0.62, y); face2 = (x > 0) & (y <= 0) & (y > -0.40 * np.sqrt(np.clip(1 - x * x, 0, 1))); d2 = np.hypot(x, y / 0.40); face3 = (x > 0) & (y > 0) & ~face1 & (rr < 1); 
        hole = (x > 0) & (rr < 1) & ((y > 0) | face2); nn = s._vn(960, 540, 24, 73, 4, 1.0)
        def lay(d):
            c = np.zeros(d.shape + (3,), 'float32'); st = [(0.0, (1.0, 0.86, 0.55)), (0.19, (1.0, 0.78, 0.42)), (0.195, (0.92, 0.50, 0.20)), (0.545, (0.66, 0.24, 0.10)), (0.55, (0.36, 0.12, 0.08)), (0.985, (0.16, 0.07, 0.07)), (1.0, (0.2, 0.2, 0.18))]
            for j in range(3): c[..., j] = np.interp(d, [q_[0] for q_ in st], [q_[1][j] for q_ in st])
            g_ = np.exp(-((d - 0.3965) / 0.0725) ** 8) * band; return c * (0.62 + 0.5 * nn)[..., None] * (1 - 0.55 * band * (1 - g_))[..., None] + g_[..., None] * np.array([0.9, 0.95, 0.9], 'float32') * 0.75
        f1, f2 = lay(d1) * 0.82, lay(d2) * 1.05; wall = np.where(y[..., None] > 0, f1, f2); fold = face1 | face2; rgb = np.where((hole & fold)[..., None], wall, rgb); back = hole & ~fold; rgb = np.where(back[..., None], np.array([0.02, 0.035, 0.05], 'float32') * 0 + s._vb, rgb); al = ins * np.where(back, 0, 1); return rgb * al[..., None], al
    def k_letgo(s, cfg, u, tau, t):
        """The pressure, found inside the Earth; the same pressure between two diamonds; let go, and the crystal comes apart. A sample lying on a hair. A magnetic field that should be pushed aside, and has not been seen to be. Three crystals that do not agree."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r, g, n = s.rnd, s.gau, s.N; cx, cy = 1450.0, 470.0; ex0, ey0 = 1356.0, 506.0; env = s._venv(t, 0.75); n1 = s._vn(960, 540, 190, 65, 5, 0.9); s._vb += (np.exp(-((X - 1450) / 430) ** 2 - ((Y - 480) / 370) ** 2) * (0.2 + 0.8 * n1))[..., None] * np.array([0.03, 0.09, 0.13], 'float32')
        dive = w('earth', 0.75, -1.08); A = min(1.0, tau / 0.9) * (1 - w('earth', 0.24, -0.62)); br_ = math.exp(-((tau - T['earth'] + 0.42) / 0.20) ** 2); half = w('half', 0.8, -0.2)
        if A > 0.01:
            R = 262 * (1 + 2.6 * dive ** 2); ex, ey = ex0 + (cx - ex0) * dive - 90 * dive, ey0 + (cy - ey0) * dive; rgb, al = s._vearth(ex, ey, R, t, half); al = al * np.clip((X - 960) / 90, 0, 1); rgb = rgb * np.clip((X - 960) / 90, 0, 1)[..., None]; s._vb = s._vb * (1 - al[..., None] * A) + rgb * A; s._vglow(ex, ey, s.VAM, 0.25 * A, 60 * (1 + dive))
            la = 1 - dive; s._vline([(ex + 0.62 * 0.3965 * R * 0.80, ey - 0.3965 * R * 0.6), (1650, 344)], s.VWH, 1.8 * half * la, 1.3, upto=half); s._vlab(1712, 122, 'THE SAMPLES:', s.VWH, half * la, 36); s._vlab(1712, 164, '51% TO 75%', s.VWH, half * la, 50); s._vlab(1712, 226, 'OF THE CENTRE’S', s.VWH, half * la, 36); s._vlab(1712, 268, 'PRESSURE', s.VWH, half * la, 36); s._vlab(1712, 792, 'BAND: APPROXIMATE', s.VIC, half * la, 32); s._vline([(ex, ey), (1150, 790)], s.VAM, 1.3 * w('earth', 0.4, -1.75) * la, 1.2); s._vlab(1160, 796, 'THE CENTRE', s.VAM, w('earth', 0.4, -1.75) * la, 36)
        s._vglow(cx, cy, s.VAM * 0.7 + 0.3, 0.75 * br_, 90); s._vglow(cx, cy, s.VAM, 0.22 * br_, 260)
        D_ = w('earth', 0.24, -0.46) * (1 - w('samples', 0.6, -0.8))
        if D_ > 0.01:
            op = float(np.clip((tau - T['letgo'] - 0.10) / 1.5, 0, 1)); op = 1 - (1 - op) ** 3; fall = np.clip(tau - T['falls'] + 0.95, 0, None); gap = 0.16 + 0.62 * op; s._vcam((0, 0.5, -8), (0, 0, 0), 1900, (cx, cy)); st = [s._vanvil((0, gap, 0), (0, 1, 0), 1.35, 0.2 + 0.08 * t, slope=52, cul=0.20), s._vanvil((0, -gap, 0), (0, -1, 0), 1.35, 0.35 + 0.08 * t, slope=52, cul=0.20)]; B, Rr = [], []; pos = []; rs = np.random.RandomState(4)
            for i in range(-2, 3):
                for j in range(-1, 2):
                    for k in range(-1, 2):
                        p = np.array([i, j * 0.8, k]) * 0.105 * (1 + 0.25 * op); big = (i + j + k) % 2 == 0; v_ = rs.normal(0, 1, 3) * (0.42, 0.30, 0.42) + p * 2.2; p = p + v_ * 0.75 * (1 - math.exp(-1.5 * fall)) * 1.0 - np.array([0, 0.10 * fall ** 2, 0]) + rs.normal(0, 1, 3) * 0.012 * op * math.sin(40 * t) * (fall < 0.3); pos.append(p); glow = 0.55 * (1 - op * 0.75) * math.exp(-1.1 * fall); c = (s.VAM if (i + k) % 2 else s.VTL) if big else s.VWH; B.append([*p, 0.050 if big else 0.030, *(c * 0.9), 0.08 + glow, 0.8, 0.2])
            if fall < 0.02: Rr = [[*pos[a_], *pos[b_], 0.010, 0.5, 0.7, 0.85, 0.5, 0.4, 0.2, 0] for a_ in range(45) for b_ in range(a_) if np.linalg.norm(pos[a_] - pos[b_]) < 0.135 * (1 + 0.25 * op)]
            s._vray((1040, 130, 1860, 866), balls=B, rods=Rr, stones=st, lights=[[0, 0, 0, *(s.VAM * 1.1 * (1 - op)), 1.2]], env=env, a=D_, soft=70); s._vglow(cx, cy, s.VAM, 0.22 * D_ * (1 - op), 90); s._vlab(1712, 446, 'LET GO', s.VCR, w('letgo', 0.3) * D_ * (1 - w('falls', 0.4, -0.75)), 46)
        # a hair
        Hh = w('samples', 0.8, -0.45) * (1 - w('nobody', 0.6, -0.5))
        if Hh > 0.01:
            an = -0.42; hy, hx = np.mgrid[88:868, 1000:1920].astype('float32'); dx, dy = hx + 0.5 - cx, hy + 0.5 - 480; a_ = dx * math.cos(an) + dy * math.sin(an) + 78 * (1 - Hh) + 5 * tau; b_ = -dx * math.sin(an) + dy * math.cos(an); W_ = 158.0; v = b_ / W_; in_ = np.clip((1 - np.abs(v)) * W_ + 0.5, 0, 1); z = np.sqrt(np.clip(1 - v * v, 0, 1)); ph = np.arcsin(np.clip(v, -1, 1))
            tx = lambda im, sx, sy: cv2.remap(im, ((a_ + 700) * sx).astype('float32'), ((ph + 1.6) * sy).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); big = tx(s._vn(960, 540, 60, 81, 4, 1.0), 0.6, 160); fine = tx(s._vn(1920, 540, 5, 82, 3, 9.0), 1.0, 165); sa = a_ + 30 * (big - 0.5) + 30 * np.cos(ph) + 7 * np.sin(ph * 5.3 + 0.02 * a_); cel = sa / 58.0; saw = cel % 1; lip = np.exp(-saw / 0.045); shd = np.exp(-(1 - saw) / 0.10); li = np.clip(-0.60 * v + 0.80 * z, 0, 1)
            sh = 0.05 + 0.66 * li ** 1.7 * (0.55 + 0.45 * saw) * (0.90 + 0.18 * fine) * (1 - 0.35 * shd) + 0.42 * lip * (0.15 + li ** 1.5) + 0.60 * np.exp(-((v + 0.44 + 0.03 * (big - 0.5)) / 0.12) ** 2) * (0.70 + 0.35 * fine) * (0.55 + 0.45 * saw); rim = np.clip(np.abs(v) - 0.86, 0, 1) / 0.14 * (v > 0); fade = np.clip((hx - 1004) / 90, 0, 1) * np.clip((hy - 90) / 60, 0, 1); al = in_ * fade; out = np.dstack([(sh[..., None] * np.array([0.72, 0.38, 0.19], 'float32') + (0.5 * rim ** 2)[..., None] * s.VIC * 0.6) * al[..., None], al]).astype('float32'); s._vlay(out, 1000, 88, 1, Hh)
            k_ = 2 * W_ * 0.02 / 0.07 / 2; s._vcam((0, 1.6, -8), (0, 0, 0), 1000, (cx - 8, 470)); rr = k_ / 125.0; pl = [(0, 1, 0, 0.05), (0, -1, 0, 0.05)] + [(math.cos(q), 0, math.sin(q), rr * (0.86 + 0.14 * math.sin(3.7 * i + 1))) for i, q in enumerate(np.arange(11) / 11 * 2 * math.pi)]; drop = w('samples', 0.7, 0.0); tl = 0.62; M = np.array([[1, 0, 0], [0, math.cos(tl), math.sin(tl)], [0, -math.sin(tl), math.cos(tl)]]); pl = np.array(pl); N = pl[:, :3] @ M.T; y_ = 1.4 * (1 - drop); s._vray((cx - 150, 330, cx + 150, 620), stones=[dict(pl=np.c_[N, pl[:, 3] + N[:, 1] * y_], ior=1.7, ab=(1.2, 0.1, 0.25), c=(0, y_, 0), r=rr * 1.1 + 0.1, edge=1.6, fog=0.0)], balls=[[0, y_ - 0.03, 0.02, 0.13, *(s.VTL * 0.9), 1.6, 0.6, 0]], env=s._venv(t, 2.4, 0.2), a=Hh * min(1, drop * 3)); s._vglow(cx - 8, 470, s.VTL, (0.40 + 0.12 * math.sin(4 * t)) * Hh * drop, 38); o_ = np.linspace(0, 6.283, 420); s._vp(cx - 8 + 74 * np.cos(o_), 470 + 66 * np.sin(o_), s.VTL, 2.4 * Hh * drop, 1.5)
            s._vlab(1642, 786, 'A HAIR: ABOUT 0.07 MM', s.VAM, w('hair', 0.5, -0.8) * Hh, 36); s._vlab(1222, 146, 'A SAMPLE:', s.VTL, drop * Hh, 36); s._vlab(1222, 190, 'HUNDREDTHS OF A MM', s.VTL, drop * Hh, 34); s._vline([(1262, 238), (1408, 432)], s.VTL, 2.4 * drop * Hh, 1.4)
        # the field: lines go straight through; the bending is only a drawing of what should be seen
        F_ = w('nobody', 0.8, -0.1) * (1 - w('labs', 0.6, -0.5))
        if F_ > 0.01:
            a0 = 92.0; ps = w('pushing', 1.3, -0.1); s._vcam((0, 0.7, -8), (0, 0, 0), 1000, (cx, 480)); s._vray((cx - 110, 370, cx + 110, 590), balls=[[0, 0, 0, 0.72, 0.50, 0.55, 0.60, 0.05, 1.0, 0.45]], env=s._venv(t, 0.8, lamps=0), a=F_); q = np.linspace(-1, 1, 260)
            for j in range(-6, 6):
                x0 = (j + 0.5) * 56.0; yy = 490 + 310 * q; s._vline(np.c_[np.full(260, cx + x0), yy], s.VIC, 1.5 * F_ * (1 - 0.55 * ps), 1.1); fy = 160 + ((r[j * 9 + 60:j * 9 + 69, 0] * 620 + 80 * t) % 620); s._vp(np.full(9, cx + x0), 960 - fy, s.VIC * 0.6 + 0.4, 7 * F_ * (1 - 0.55 * ps), 1.9)
                if ps > 0.01 and abs(j) <= 6:
                    sg = 1 if j >= 0 else -1; b0 = abs(x0); dv = 310 * q; rho = np.sqrt(b0 ** 2 + (a0 + 12) ** 2 * np.exp(-((dv + 10) / 118) ** 2)); s._vline(np.c_[cx + sg * (b0 + (rho - b0) * ps), 490 + dv], s.VCR, 2.4 * F_ * ps, 1.3, dash=11)
            s._vlab(cx, 108, 'NOT YET SHOWN', s.VCR, w('signature', 0.5, -1.0) * F_, 46); s._vlab(cx, 812, 'DASHED: WHAT SHOULD HAPPEN', s.VCR, w('pushing', 0.5, 0.2) * F_)
        # three labs, three answers
        G_ = w('labs', 0.8, -0.1)
        if G_ > 0.01:
            for i, (xc, nm) in enumerate(((1155, 'SIX-SIDED'), (1450, 'CUBIC'), (1745, 'BOTH'))):
                a = G_ * float(np.clip((tau - T['labs'] - 0.25 - 0.55 * i) / 0.6, 0, 1))
                if a < 0.01: continue
                def cry(kind, k_, off, ph):
                    P, big = [], []
                    if kind: P = [np.array([x, y, z], float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]; big = [1 if (sum(abs(p)) % 2 == 0) else 0 for p in P]; lim = 1.05; P = [p * 0.95 for p in P]
                    else: P = [np.array([math.cos(q) * R_, y, math.sin(q) * R_]) for y in (-0.8, 0.8) for R_ in (1.15,) for q in np.arange(6) * math.pi / 3] + [np.array([0, y, 0]) for y in (-0.8, 0.8)] + [np.array([math.cos(q) * 0.66, 0, math.sin(q) * 0.66]) for q in np.arange(6) * math.pi / 3 + math.pi / 6]; big = [0] * 12 + [1, 1] + [0] * 6; lim = 1.17
                    M = np.array([[math.cos(ph), 0, math.sin(ph)], [0, 1, 0], [-math.sin(ph), 0, math.cos(ph)]]); Q = [M @ p * k_ + off for p in P]; B = [[*q, (0.20 if b_ else 0.10) * k_, *((s.VTL if kind else s.VAM) if b_ else s.VWH * 0.9), 0.22, 0.8, 0.15] for q, b_ in zip(Q, big)]; R_ = [[*Q[a1], *Q[b1], 0.028 * k_, 0.45, 0.65, 0.8, 0.12, 0.4, 0.2, 0] for a1 in range(len(P)) for b1 in range(a1) if (np.linalg.norm(P[a1] - P[b1]) < lim if kind else (abs(P[a1][1] - P[b1][1]) < 0.01 and abs(np.hypot(P[a1][0], P[a1][2]) - 1.15) < 0.01 and np.linalg.norm(P[a1] - P[b1]) < lim) or (abs(P[a1][1] - P[b1][1]) > 1.5 and np.linalg.norm((P[a1] - P[b1])[[0, 2]]) < 0.01))]; return B, R_
                ph = 0.45 * t + 0.4; s._vcam((0, 2.6, -8), (0, 0, 0), 800, (xc, 470))
                if i < 2: B, R_ = cry(i, 1.06, np.zeros(3), ph)
                else: B, R_ = cry(0, 0.76, np.array([0, 1.08, 0]), ph); B2, R2 = cry(1, 0.76, np.array([0, -1.14, 0]), ph); B += B2; R_ += R2
                s._vray((xc - 146, 232, xc + 146, 712), balls=B, rods=R_, env=s._venv(t, 0.9, lamps=0), a=a); s._vlab(xc, 724, nm, s.VWH, a, 40); s._vlab(xc, 176, 'LAB %s' % 'ABC'[i], s.VIC, a, 42)
            s._vlab(cx, 790, 'SIMPLIFIED DRAWINGS', s.VIC, G_)
        s._vbase(1010 + 900 * r[:, 0], 850 - (r[:, 1] * 740 + 9 * t * (0.4 + r[:, 2])) % 740, s.VIC, (r[:, 3] < 0.06) * (0.3 + 1.6 * r[:, 4] ** 3) * np.clip(r[:, 0] * 8, 0, 1), 0.9 + 0.8 * r[:, 4] ** 4); return s._vend(cfg, u, tau)
    def k_thaw(s, cfg, u, tau, t):
        """A frozen valley by night, its power lines dark; two great diamonds stand tip to tip in the lake and the one light is between them. Two more pairs light up far off: three labs. The dashed lines of the missing proof come and go. Every mast shows an empty lamp. The light runs about inside the stones and is thrown back. Then the frost lets go of everything, and the stones close on the light."""
        s._v0(cfg, tau); w = lambda k, d=0.8, l=0.0: s._vw(k, tau, d, l); T = s._vT; X, Y = s._V['X'], s._V['Y']; r, g, n = s.rnd, s.gau, s.N; ux = 1668.0; uy = 500.0; hz = 610.0; thaw = w('cold', 2.0, -0.1); press = w('pressure', 0.9, -0.1); hit = tau - T['end'] + 0.35; frost = 1 - thaw; A = min(1.0, tau / 1.2)
        # the valley: sky, three lines of hills in snow, a line of dark masts
        n1 = s._vn(960, 540, 210, 91, 5, 2.4); sk = np.clip((hz - Y) / 4, 0, 1) * np.exp(-np.clip(hz - Y, 0, None) / 105) * np.clip((Y - 440) / 90, 0, 1); s._vb += (sk * (0.35 + 0.8 * n1))[..., None] * (np.array([0.06, 0.15, 0.23], 'float32') * frost + np.array([0.17, 0.12, 0.10], 'float32') * thaw) * 1.3; xs = np.arange(960) * 2 + 1.0
        for j, (h0, am, cell, sd, lum) in enumerate(((560, 62, 210, 92, 0.42), (584, 40, 120, 93, 0.62), (606, 22, 80, 94, 0.9))):
            pr = s._vn(960, 8, cell, sd, 6)[3]; top = h0 - am * (pr - 0.35) * 1.7; ins = np.clip((Y - top[None, :]) / 2, 0, 1) * np.clip((hz + 6 - Y) / 4, 0, 1); dpt = np.clip(Y - top[None, :], 0, None); nn = s._vn(960, 540, 34, 95 + j, 5, 0.8); sl = np.gradient(cv2.GaussianBlur(top.astype('float32').reshape(1, -1), (0, 0), 3)[0]); lit = np.clip(0.55 - 0.55 * sl, 0.1, 1.3)[None, :]
            sn = np.clip((nn - 0.30 - 0.9 * thaw + 0.25 * np.exp(-dpt / 14)) * 4, 0, 1); c = sn[..., None] * np.array([0.34, 0.46, 0.56], 'float32') * lit[..., None] + (1 - sn[..., None]) * np.array([0.03, 0.075, 0.075], 'float32') * (0.6 + 0.8 * nn[..., None]); s._vb = s._vb * (1 - ins[..., None]) + ins[..., None] * c * lum * 0.62
        mast = [(150, 74), (372, 66), (580, 59), (775, 53)]; mc = np.array([0.42, 0.52, 0.60], 'float32')
        for i, (x, h) in enumerate(mast):
            b = hz + 2; k_ = h / 74; s._vline([(x - 9 * k_, b), (x, b - h)], mc, 1.0, 1.0); s._vline([(x + 9 * k_, b), (x, b - h)], mc, 1.0, 1.0); s._vline([(x - 17 * k_, b - h * 0.80), (x + 17 * k_, b - h * 0.80)], mc, 1.0, 1.0); s._vline([(x - 12 * k_, b - h * 0.95), (x + 12 * k_, b - h * 0.95)], mc, 0.9, 1.0)
            if i + 1 < len(mast):
                x2, h2 = mast[i + 1]; q = np.linspace(0, 1, 30); k2 = h2 / 74
                for sg in (-1, 1): s._vline(np.c_[x + 17 * k_ * sg + (x2 + 17 * k2 * sg - x - 17 * k_ * sg) * q, b - h * 0.8 + (h * 0.8 - h2 * 0.8) * q + 22 * k_ * 4 * q * (1 - q)], mc, 0.42, 0.9)
        # empty lamps on the masts: nothing has reached them
        em = w('reach', 0.5, -0.1); o = np.linspace(0, 6.283, 110)
        if em > 0.01:
            for i, (x, h) in enumerate(mast): e_ = float(np.clip((tau - T['reach'] - 0.16 * i) / 0.3, 0, 1)); q = 9 + 10 * h / 74; bl = 1 + 2.2 * math.exp(-max(tau - T['reach'] - 0.16 * i, 0) * 2.2); s._vp(x + q * np.cos(o), hz - h - q - 1 + q * np.sin(o), s.VWH, 1.7 * e_ * bl * (1 - 0.35 * thaw), 1.2)
        # the lake, frozen, then open
        zm = 1.0 + 0.30 * (1 - ease(np.clip(tau / 8.5, 0, 1))); f = 1500.0 * zm; D = 9.0; cam_y = 0.62; hz2 = uy + (hz - 2 - uy) * zm; s._vcam((0, cam_y, -D), (0, cam_y, 0), f, (ux, hz2)); ty = cam_y + (hz - 2 - uy) / 1500.0 * D; fy = -0.48; beat = 0.5 + 0.5 * math.sin(2.1 * t); swell = math.exp(-max(tau - T['four'], 0) * 0.55) * (tau > T['four'])
        hot = (0.60 + 0.14 * beat + 0.75 * swell) * (1 - 0.15 * press); rip = 0.015 + 0.10 * thaw + 0.40 * math.exp(-max(hit, 0) * 0.8) * (hit > 0); sq = 0.034 * (1 - press) - 0.010 * press; sh = 0.012 * math.sin(75 * hit) * math.exp(-hit * 5) if hit > 0 else 0.0
        fl = [1, fy, rip, t, 0.05 + 0.02 * thaw, 0.105 - 0.03 * thaw, 0.145 - 0.05 * thaw, 26, 1.25 * frost + 0.06]; lights = [[0, ty, 0, *(s.VAM * 1.25 * hot * (1 - 0.6 * press)), 0.75]]; env = s._venv(t * 0.6, 0.86 - 0.08 * press, 0.8 * thaw); rt = 0.115 * t
        def pair(x, z, a_, k=1.17): 
            o_ = [s._vanvil((x + sh * (z == 0), ty + 0.022 + sq, z), (0, 1, 0), k, a_ + rt, slope=59, cul=0.13), s._vanvil((x + sh * (z == 0), ty - 0.022 - sq * 0.4, z), (0, -1, 0), k, a_ + 0.15 + rt, slope=59, cul=0.13)]
            for q in o_: q['fog'] = 0.13 * frost; q['edge'] = 0.26 + 0.75 * frost
            return o_
        main = pair(0, 0, 0.2); sp = [[sh, ty, 0, 0.040 - 0.012 * press, *(s.VAM * 0.7 + 0.3), 2.2 + 2.0 * hot, 0.3, 0]]; seam = 1452 if zm < 1.12 else 1400
        far = []                                                    # the other two labs, far out on the lake
        for i, (xp, c_, zz) in enumerate(((1196, s.VTL, 14.5), (930, s.VIC, 14.5))):
            on = w('three', 0.7, -0.25 + 0.5 * i); sc_ = 1500.0 / (D + zz); far.append((xp, c_, zz, on, sc_))
        s._vray((0, 612, seam, 868), balls=sp, stones=[main[1]], lights=lights, env=env, floor=fl, step=2, spp=1, a=A)
        for xp, c_, zz, on, sc_ in far:
            if on < 0.004: continue
            s._vcam((0, cam_y, -D), (0, cam_y, 0), 1500.0, (ux, hz - 2)); xw = (xp - ux) / sc_; st = pair(xw, zz, xp * 0.01); s._vray((xp - 104, 400, xp + 104, 792), balls=[[xw, ty, zz, 0.075, *(c_ * 0.6 + 0.4), 3.0, 0.3, 0]], stones=st, lights=[[xw, ty, zz, *(c_ * 1.4), 0.75]], env=env, floor=fl, a=A * on * (1 - 0.62 * press), foot=110); yy = hz - 2 - (ty - cam_y) * sc_; s._vglow(xp, yy, c_, 0.60 * on * (1 - 0.8 * press) * (0.85 + 0.15 * math.sin(2 * t + xp)), 24); s._vglow(xp, yy, s.VWH, 1.2 * on * (1 - 0.8 * press), 5)
        s._vcam((0, cam_y, -D), (0, cam_y, 0), f, (ux, hz2)); s._vray((seam, 60, 1920, 868), balls=sp, stones=main, lights=lights, env=env, floor=fl, spp=2, a=A, soft=60)
        s._vglow(ux, uy, s.VAM, (0.50 * hot + 0.55 * press) * A, 46 - 10 * press); s._vglow(ux, uy, s.VWH, (1.1 * hot + 0.8 * press) * A, 9); s._vglow(ux, uy, s.VAM, 0.07 * hot * A * (1 - press), 210)
        # frost on the stones: fine glitter that clings, then slides off
        wall = lambda h: (25.0 + 0.598 * np.minimum(np.abs(h), 305.0)) * zm; k = np.arange(2600) + 2000; hh = (8 + 300 * r[k, 0] ** 0.7) * np.where(r[k, 1] < 0.5, 1, -1); vx = (2 * r[k, 2] - 1); age = np.clip(tau - T['cold'] - 0.9 * r[k, 3] + 0.1, 0, None); tw = 0.35 + 1.5 * np.clip(np.sin(1.7 * t + 40 * r[k, 4] + rt * 30 * vx), 0, 1) ** 8
        gy = uy - hh * zm + 260 * age ** 2; s._vp(ux + vx * wall(hh) * 0.96 + 14 * age * vx, gy, s.VWH, 2.6 * A * tw * np.clip(1 - age / 1.1, 0, 1) * (gy < 846), 1.1 + 0.8 * r[k, 4] ** 3)
        # the missing proof: dashed lines of a field that ought to bend round the main pair
        ms = w('missing', 0.7, -0.25) * (1 - w('reach', 0.7, -0.6))
        if ms > 0.01:
            q = np.linspace(-1, 1, 160)
            for j in (0, 1): 
                for sg in (-1, 1): s._vline(np.c_[ux + sg * np.sqrt((34 + 34 * j) ** 2 + 74 ** 2 * np.exp(-(q * 1.5) ** 2)), uy + 150 * q + 14 * math.sin(0.0)], s.VCR, 5.5 * ms, 2.0, dash=12)
        # nothing leaves: the light runs from wall to wall inside the stones and back to where it began
        esc = w('nothing', 0.5, -0.35) * (1 - w('cold', 0.9, 0.0))
        if esc > 0.01:
            go = tau - T['nothing'] + 0.35
            for j in range(10):
                up = 1 if j % 2 else -1; sd = 1 if (j // 2) % 2 else -1; b0 = 62 + 17 * (j // 2); hs = [3, b0, b0 + 78, b0 + 150, b0 + 78, b0, 3]; xs_ = [0, sd, -sd, sd, -sd, sd, 0]; q = np.array([[ux + x * 0.95 * float(wall(h)), uy - up * h * zm] for x, h in zip(xs_, np.minimum(hs, 300))]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; hd = (go * 430 + 97 * j) % d[-1]; tl = hd - np.linspace(0, 150, 150); on = tl > 0; tl = np.clip(tl, 0, None); s._vp(np.interp(tl, d, q[:, 0]), np.interp(tl, d, q[:, 1]), s.VAM * 0.75 + 0.25, 15.0 * esc * on * np.linspace(1, 0, 150) ** 1.3, 1.8)
                s._vglow(np.interp(hd, d, q[:, 0]), np.interp(hd, d, q[:, 1]), s.VWH, 1.5 * esc, 5)
                for m_ in range(1, 6):
                    fl_ = math.exp(-max(hd - d[m_], 0) / 45) * (hd >= d[m_])
                    if fl_ > 0.03: s._vglow(q[m_, 0], q[m_, 1], s.VWH, 1.5 * fl_ * esc, 9); s._vglow(q[m_, 0], q[m_, 1], s.VAM, 0.35 * fl_ * esc, 30)
        # the weight: rings close in on the light from outside
        if press > 0.01:
            a = np.linspace(0, 6.283, 900)
            for j in range(3): ph = float(np.clip((tau - T['pressure'] - 0.22 * j + 0.1) / 0.75, 0, 1)); s._vp(ux + (250 * (1 - ph) ** 1.4 + 12) * np.cos(a), uy + (250 * (1 - ph) ** 1.4 + 12) * np.sin(a), s.VWH, 5.5 * ph * (1 - ph) * 2.2, 2.2)
            for sg in (-1, 1):                                      # and it stays on: strain light standing in both tips
                for j in range(6): rr = 36 + 34 * j; aa = np.linspace(-0.50, 0.50, 170); s._vp(ux + rr * np.sin(aa), uy + sg * rr * np.cos(aa), s.VIC * 0.6 + s.VWH * 0.4, 3.4 * press * (0.55 + 0.45 * math.sin(3 * t - j)) * (1 - j / 7) * np.cos(aa * 2.8), 2.2)
        s._vlab(1060, 762, 'THE COLD', s.VIC, w('cold', 0.4, -0.1) * (1 - w('hard', 0.7, -0.5)), 58); s._vlab(1060, 762.01, 'THE PRESSURE', s.VAM, w('pressure', 0.4, 0.0), 58)
        # snow, then meltwater light: the grains that travel
        vy = (16 + 34 * r[:, 2]); Xg = (r[:, 0] * 2000 + 30 * np.sin(0.4 * t + 6.28 * r[:, 3]) + 9 * t) % 2000 - 40; Yg = 440 + (r[:, 1] * 420 + vy * t) % 420; b = (r[:, 4] < 0.16) * (0.4 + 2.2 * r[:, 3] ** 3) * (1 - 0.95 * thaw) * np.clip((Yg - 440) / 70, 0, 1); s._vbase(Xg, Yg, s.VWH, b * A, 0.9 + 1.0 * r[:, 3] ** 4)
        return s._vend(cfg, u, tau)
    # <<< new_kinds_epic1230.py
    # >>> new_kinds_idea84.py
    # ---- Idea 84 (30 Dec 2026), "titles between versions": seven pictures made for it, painted on a small canvas of their own (sheets of paper that really cover what is behind them),
    # then handed over as grains. Places are pixels; every entry has c [960, 540], R 540.
    class _K84:
        T = {}; SCR = ImageDraw.Draw(Image.new('L', (8, 8)))
        ICE = np.array([0.50, 0.78, 1.0], 'float32'); AMB = np.array([1.0, 0.70, 0.32], 'float32'); VIO = np.array([0.80, 0.62, 1.0], 'float32'); TEA = np.array([0.32, 0.92, 0.80], 'float32'); INK = np.array([0.90, 0.97, 0.95], 'float32'); COR = np.array([1.0, 0.50, 0.36], 'float32')
        PAP = np.array([0.105, 0.165, 0.180], 'float32'); K8 = 2.4
        def __init__(k, s, cfg, u, tau, t, box):
            k.s, k.cfg, k.tau, k.t, k.cue = s, cfg, tau, t, cfg['T']; k.x0, k.y0, k.x1, k.y1 = box; k.W, k.H = k.x1 - k.x0, k.y1 - k.y0; k.D = tau / max(u, 1e-6)
            k.C = np.zeros((k.H, k.W, 3), 'float32'); k.G = np.zeros((270, 480, 3), 'float32'); s.lab = []; s.lsz = 28; s.lmap = {}; k.dust = None; k.th = bool(cfg.get('thumb'))
        # -- time
        def w(k, key, dur=0.8, lag=0.0): return float(ease((k.tau - k.cue[key] - lag) / dur))
        def land(k, key, dur=0.8): return float(ease((k.tau - k.cue[key] + dur) / dur))              # finishes on the word
        def pulse(k, key, up=0.25, down=1.2): q = k.tau - k.cue[key]; return float(np.clip((q + up) / up, 0, 1) * np.exp(-max(0.0, q) / down))
        @staticmethod
        def sp(x): x = np.clip(x, 0, 1); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
        # -- textures
        def font(k, sz): return k.s.serif(sz)
        def noise(k, w, h, cell, seed):
            key = ('n', w, h, cell, seed)
            if key not in k.T:
                rs = np.random.RandomState(seed); a = np.zeros((h, w), 'float32')
                for o in range(3): c = max(1.0, cell / 2 ** o); a += cv2.resize(rs.rand(int(h / c) + 2, int(w / c) + 2).astype('float32'), (w, h), interpolation=cv2.INTER_CUBIC) * 0.5 ** o
                k.T[key] = a / 1.75
            return k.T[key]
        def mask(k, w, h, draw):
            im = Image.new('L', (w * 2, h * 2), 0); draw(ImageDraw.Draw(im), 2); return np.asarray(im.resize((w, h), Image.LANCZOS), 'float32') / 255
        def sheet(k, key, w, h, draw=None, ink=None, tone=1.0, seed=1, col=None, rad=6):
            """A sheet of paper with ink on it: fibres, a lit edge, light falling off downwards. Kept once made."""
            if key not in k.T:
                m = k.mask(w, h, lambda d, z: d.rounded_rectangle([1 * z, 1 * z, (w - 1) * z, (h - 1) * z], radius=rad * z, fill=255)); e = m - k.mask(w, h, lambda d, z: d.rounded_rectangle([3 * z, 3 * z, (w - 3) * z, (h - 3) * z], radius=rad * z, fill=255))
                yy = np.linspace(0, 1, h, dtype='float32')[:, None]; xx = np.linspace(0, 1, w, dtype='float32')[None]; f = (1.18 - 0.42 * yy - 0.10 * xx) * (0.90 + 0.20 * k.noise(w, h, 9, seed)) * (0.93 + 0.14 * k.noise(w, h, 120, seed + 1))
                rgb = (k.PAP if col is None else np.asarray(col, 'float32'))[None, None] * (f * tone)[..., None] + np.clip(e, 0, 1)[..., None] * np.array([0.16, 0.24, 0.25], 'float32')
                if draw: q = k.mask(w, h, draw)[..., None]; rgb = rgb + q * (k.INK if ink is None else np.asarray(ink, 'float32'))
                k.T[key] = np.dstack([rgb * m[..., None], m]).astype('float32')
            return k.T[key]
        def text(k, txt, sz, col=None, b=1.5):
            """Words alone, ready to be laid on something."""
            key = ('t', txt, sz)
            if key not in k.T: f = k.font(sz * 2); w = int(k.SCR.textlength(txt, font=f) / 2) + 12; h = int(sz * 1.45); k.T[key] = k.mask(w, h, lambda d, z: d.text((6 * z, 0), txt, font=f, fill=255))
            m = k.T[key]; return m, (k.INK if col is None else np.asarray(col, 'float32')) * b
        @staticmethod
        def body(rs, x, y, w, rows, lh, th=3.2, last=0.6):
            """Lines of small print, as word-long dashes."""
            out = []
            for r_ in range(rows):
                q = 0.0; end = last if r_ == rows - 1 else 1.0
                while q < end - 0.03: l = rs.uniform(0.05, 0.17); e_ = min(end, q + l); out.append((x + q * w, y + r_ * lh, x + e_ * w, y + r_ * lh + th)); q = e_ + 0.022
            return out
        # -- laying things down
        def q3(k, x, y, w, h, yaw=0.0, pit=0.0, rol=0.0, z=1.0, D=1500.0):
            P = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], 'float32') * z; P = P @ rot_z(rol).T @ rot_x(pit).T @ rot_y(yaw).T; f = D / (D + P[:, 2]); return np.stack([x + P[:, 0] * f, y + P[:, 1] * f], 1).astype('float32')
        def _bb(k, q, pad=2): a = np.floor(q.min(0)).astype(int) - pad; b = np.ceil(q.max(0)).astype(int) + pad; return max(a[0], k.x0), max(a[1], k.y0), min(b[0], k.x1), min(b[1], k.y1)
        def put(k, tex, q, gain=1.0, a=1.0):
            """Lays a sheet on four corners. It covers what is under it."""
            if a < 0.004: return
            x0, y0, x1, y1 = k._bb(q)
            if x1 <= x0 or y1 <= y0: return
            h, w = tex.shape[:2]; M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'float32'), (q - np.array([x0, y0], 'float32')).astype('float32')); o = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
            c = k.C[y0 - k.y0:y1 - k.y0, x0 - k.x0:x1 - k.x0]; g = np.asarray(gain, 'float32') * a; c *= 1 - o[..., 3:4] * a; c += o[..., :3] * g
        def ink(k, m, col, q, a=1.0):
            """Adds light through a mask laid on four corners."""
            if a < 0.004: return
            x0, y0, x1, y1 = k._bb(q)
            if x1 <= x0 or y1 <= y0: return
            h, w = m.shape[:2]; M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'float32'), (q - np.array([x0, y0], 'float32')).astype('float32')); o = cv2.warpPerspective(m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); k.C[y0 - k.y0:y1 - k.y0, x0 - k.x0:x1 - k.x0] += o[..., None] * (np.asarray(col, 'float32') * a)
        def words(k, txt, sz, x, y, col=None, b=1.5, a=1.0, z=1.0, rol=0.0, left=False, upto=1.0):
            """Serif words centred on x, y (or starting at x), at scale z; upto writes them from left to right."""
            m, c = k.text(txt, sz, col, b); h, w = m.shape; cx = x + (w * z / 2 - 6 * z if left else 0)
            if upto < 1: m = m * np.clip((upto * (w + 30) - np.arange(w)) / 30, 0, 1).astype('float32')[None]
            k.ink(m, c, k.q3(cx, y, w, h, rol=rol, z=z), a); return w * z
        def shade(k, q, a=0.6, grow=1.12, dx=10, dy=16):
            """A soft shadow under a sheet."""
            if 'sh' not in k.T: m = np.zeros((96, 96), 'float32'); m[16:80, 16:80] = 1; k.T['sh'] = cv2.GaussianBlur(m, (0, 0), 7)
            c = q.mean(0); q = (q - c) * 1.5 * grow / 1.12 + c + np.array([dx, dy], 'float32'); x0, y0, x1, y1 = k._bb(q)
            if x1 <= x0 or y1 <= y0: return
            M = cv2.getPerspectiveTransform(np.array([[0, 0], [96, 0], [96, 96], [0, 96]], 'float32'), (q - np.array([x0, y0], 'float32')).astype('float32')); k.C[y0 - k.y0:y1 - k.y0, x0 - k.x0:x1 - k.x0] *= 1 - a * cv2.warpPerspective(k.T['sh'], M, (x1 - x0, y1 - y0))[..., None]
        def glow(k, x, y, col, b, sig, sy=None):
            """Soft light, gathered at quarter size and added at the end."""
            if b < 0.002: return
            sy = sy or sig; ex = np.exp(-((np.arange(480) * 4 + 2 - x) / sig) ** 2 / 2); ey = np.exp(-((np.arange(270) * 4 + 2 - y) / sy) ** 2 / 2); k.G += ((ey[:, None] * ex[None])[..., None] * (np.asarray(col) * b)).astype('float32')
        def cone(k, x, y0, y1, w0, w1, col, b):
            """Light falling from above onto a pool."""
            if b < 0.002: return
            Y = (np.arange(270) * 4 + 2)[:, None]; X = (np.arange(480) * 4 + 2)[None]; f = np.clip((Y - y0) / (y1 - y0), 0, 1); w = w0 + (w1 - w0) * f; m = np.exp(-np.abs((X - x) / w) ** 3.2) * (0.42 - 0.26 * f) * (Y >= y0) * np.clip((y1 + 30 - Y) / 60, 0, 1); k.G += (m[..., None] * (np.asarray(col) * b)).astype('float32'); k.glow(x, y1, col, 0.42 * b, w1 * 0.72, w1 * 0.16)
        # -- many small flat things, drawn sharp in one go
        def lay(k): return np.zeros((k.H, k.W, 4), 'uint8')
        def poly(k, L, P, col, a=1.0): P = np.round((np.asarray(P, 'float32') - (k.x0, k.y0)) * 16).astype('int32'); c = np.clip(np.asarray(col, 'float32') / k.K8 * 255, 0, 255) * a; cv2.fillConvexPoly(L, P, (float(c[0]), float(c[1]), float(c[2]), 255.0 * a), cv2.LINE_AA, 4)
        def rect(k, L, x0, y0, x1, y1, col, a=1.0): k.poly(L, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a)
        def line(k, L, P, col, th=2, a=1.0): P = np.round((np.asarray(P, 'float32') - (k.x0, k.y0)) * 16).astype('int32'); c = np.clip(np.asarray(col, 'float32') / k.K8 * 255, 0, 255) * a; cv2.polylines(L, [P.reshape(-1, 1, 2)], False, (float(c[0]), float(c[1]), float(c[2]), 255.0 * a), th, cv2.LINE_AA, 4)
        def comp(k, L, a=1.0): m = L[..., 3:].astype('float32') * (a / 255); k.C *= 1 - m; k.C += L[..., :3].astype('float32') * (k.K8 / 255 * a)
        def wax(k, p, r, a=1.0, broken=0.0):
            """A seal of coral wax; broken = 0 to 1 pulls its halves apart."""
            an = np.linspace(0, 2 * math.pi, 60, endpoint=False); R_ = r * (1 + 0.05 * np.sin(5 * an + 1) + 0.03 * np.sin(9 * an)); L = k.lay(); a = a * (1 - max(0.0, broken * 1.6 - 0.6))
            for hf in ((0, 1) if broken > 0 else (2,)):
                sg = -1 if hf == 0 else 1; dx, dy, ro = (0, 0, 0) if hf == 2 else (sg * r * 1.3 * broken, r * 1.8 * broken ** 2, sg * 0.9 * broken); c_, s_ = math.cos(ro), math.sin(ro)
                def cut(rr, ox=0.0, oy=0.0):
                    x, y = rr * np.cos(an) + ox, rr * np.sin(an) + oy
                    if hf < 2: j = 0.10 * r * np.sin(y / r * 7); x = np.where(sg * x < 0, j, x)
                    return np.stack([p[0] + dx + x * c_ - y * s_, p[1] + dy + x * s_ + y * c_], 1)
                k.poly(L, cut(R_), np.array([0.62, 0.20, 0.13]), a); k.poly(L, cut(R_ * 0.93, -0.03 * r, -0.04 * r), np.array([1.05, 0.38, 0.25]), a); k.poly(L, cut(np.full(60, r * 0.66)), np.array([0.70, 0.23, 0.15]), a); k.poly(L, cut(np.full(60, r * 0.58), 0.03 * r, 0.04 * r), np.array([0.92, 0.32, 0.21]), a)
            k.comp(L)
        def envparts(k):
            """Back, pocket and flap of a cream envelope, 460 by 270, with the folds shadowing each other."""
            if 'env' not in k.T:
                w, h = 460, 270; C_ = np.array([0.48, 0.355, 0.215], 'float32'); gr = (0.86 + 0.28 * k.noise(w, h, 7, 401)) * (0.90 + 0.20 * k.noise(w, h, 90, 402)); pm = lambda P: k.mask(w, h, lambda d, z: d.polygon([(a_ * z, b_ * z) for a_, b_ in P], fill=255)); full = k.mask(w, h, lambda d, z: d.rounded_rectangle([0, 0, w * z - 1, h * z - 1], radius=7 * z, fill=255)); soft = lambda m, g_, dy: np.roll(cv2.GaussianBlur(m, (0, 0), g_), dy, 0)
                lin = 0.5 + 0.5 * np.sin((np.arange(w)[None] + np.arange(h)[:, None]) * 0.42); back = np.array([0.10, 0.13, 0.15], 'float32') * (0.7 + 0.6 * lin)[..., None] * gr[..., None]; k.T['env'] = {'back': np.dstack([back * full[..., None], full]).astype('float32')}
                lf, rf, bf = pm([(0, 0), (238, 148), (0, h)]), pm([(w, 0), (w - 238, 148), (w, h)]), pm([(0, h), (w / 2 - 14, 118), (w / 2 + 14, 118), (w, h)]); L = np.zeros((h, w), 'float32'); A = np.zeros((h, w), 'float32'); yy = np.linspace(0, 1, h)[:, None]
                for m, g_ in ((lf, 0.80), (rf, 0.90), (bf, 1.08)): L = L * (1 - 0.55 * np.clip(soft(m, 6, -4) - m, 0, 1)); ed = np.clip(m - soft(m, 1.6, 2), 0, 1); L = L * (1 - m) + m * (g_ * (1.05 - 0.25 * yy) + 0.55 * ed); A = np.maximum(A, m)
                A = A * full; k.T['env']['pocket'] = np.dstack([C_[None, None] * (L * gr * A)[..., None], A]).astype('float32'); fh = 176; fm = pm([(0, 0), (w, 0), (w / 2 + 20, fh - 6), (w / 2, fh), (w / 2 - 20, fh - 6)]) * full; ed = np.clip(fm - soft(fm, 2.0, -2), 0, 1); FL = (1.12 - 0.16 * np.linspace(0, 1, h)[:, None]) + 0.45 * ed
                k.T['env']['flap'] = np.dstack([C_[None, None] * (FL * gr * fm)[..., None], fm]).astype('float32')[:fh + 4]; k.T['env']['lining'] = np.dstack([np.array([0.12, 0.155, 0.175], 'float32')[None, None] * ((0.7 + 0.6 * lin) * gr * fm)[..., None], fm]).astype('float32')[:fh + 4]
            return k.T['env']
        def envelope(k, x, y, z, op, a=1.0, g=1.0, inside=None, light=0.0):
            """op 0 = shut, 1 = open; inside() draws what is in it, between back and pocket."""
            if a <= 0.004: return
            E_ = k.envparts(); W_, H_ = 460 * z, 270 * z; q = np.array([[x - W_ / 2, y - H_ / 2], [x + W_ / 2, y - H_ / 2], [x + W_ / 2, y + H_ / 2], [x - W_ / 2, y + H_ / 2]], 'float32'); k.shade(q, 0.6 * a, dx=12 * z, dy=22 * z); c = math.cos(math.pi * op); fd = 180 * z * c; inn = 14 * z * (1 - abs(c)); fq = np.array([[x - W_ / 2, y - H_ / 2], [x + W_ / 2, y - H_ / 2], [x + W_ / 2 + inn, y - H_ / 2 + fd], [x - W_ / 2 - inn, y - H_ / 2 + fd]], 'float32')
            if c < -0.02: k.put(E_['lining'], fq, g * (1 + 1.6 * light), a)
            k.put(E_['back'], q, g * (1 + 2.5 * light), a)
            if light > 0: k.glow(x, y - H_ / 2 + 18 * z, k.s.WARM, 0.42 * light * a, 170 * z, 44 * z)
            if inside: inside()
            k.put(E_['pocket'], q, g, a)
            if c > 0.02: sq = fq.copy(); k.shade(np.array([[x - 0.36 * W_, y - H_ / 2], [x + 0.36 * W_, y - H_ / 2], [x + 30 * z, y - H_ / 2 + fd], [x - 30 * z, y - H_ / 2 + fd]], 'float32'), 0.45 * a * c, dx=0, dy=9 * z); k.put(E_['flap'], fq, g * (0.75 + 0.25 * c), a)
        def seal(k, x, y, z, a=1.0, g=1.0, broken=0.0):
            """Wax with a key pressed into it, lit from the upper left. broken = 0 to 1: it cracks, then its halves drop."""
            if a <= 0.004: return
            if 'seal' not in k.T:
                n = 200; yy, xx = np.mgrid[0:n, 0:n].astype('float32') - n / 2; rr = np.hypot(xx, yy); th = np.arctan2(yy, xx); R_ = 76 + 5 * np.sin(3 * th + 0.6) + 4 * np.sin(5 * th + 2) + 2 * np.sin(11 * th); m = np.clip(R_ - rr + 0.5, 0, 1); hgt = 16 * np.sqrt(np.clip(1 - np.clip((rr - R_ + 16) / 16, 0, 1) ** 2, 0, 1)); hgt -= 7 * np.clip((57 - rr) / 5, 0, 1)
                ky = k.mask(n, n, lambda d, z_: [d.ellipse([54 * z_, 80 * z_, 94 * z_, 120 * z_], outline=255, width=9 * z_), d.rectangle([92 * z_, 95 * z_, 146 * z_, 105 * z_], fill=255), d.rectangle([124 * z_, 100 * z_, 132 * z_, 119 * z_], fill=255), d.rectangle([138 * z_, 100 * z_, 146 * z_, 123 * z_], fill=255)]); hgt = cv2.GaussianBlur(hgt + 6 * ky + 1.6 * k.noise(n, n, 22, 77), (0, 0), 1.3); gx, gy = np.gradient(hgt)[1], np.gradient(hgt)[0]; nz_ = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); Lx, Ly, Lz = -0.52, -0.60, 0.61; df = np.clip((-gx * Lx - gy * Ly + Lz) * nz_, 0, 1); sp = np.clip((-gx * -0.29 - gy * -0.33 + 0.90) * nz_, 0, 1) ** 40
                rgb = np.array([0.98, 0.20, 0.13], 'float32')[None, None] * (0.12 + 0.95 * df ** 1.3)[..., None] + np.array([1.0, 0.80, 0.68], 'float32')[None, None] * (0.40 * sp)[..., None]; jag = 7 * np.sin(yy / 9.0) + 5 * np.sin(yy / 4.1 + 1) + 3 * np.sin(yy / 17.0); hl = np.clip(jag - xx + 0.5, 0, 1); ed = np.exp(-((xx - jag) / 2.2) ** 2)[..., None] * 0.5
                k.T['seal'] = [np.dstack([rgb * mm[..., None], mm]).astype('float32') for mm in (m, m * hl, m * (1 - hl))]; k.T['seal'][1][..., :3] *= 1 - ed; k.T['seal'][2][..., :3] *= 1 - ed
            S_ = k.T['seal']; sz = 200 * 0.62 * z; b = broken
            if b <= 0: q = k.q3(x, y, sz, sz); k.shade(k.q3(x, y, sz * 0.7, sz * 0.7), 0.55 * a, dx=4 * z, dy=7 * z); k.put(S_[0], q, g, a); return
            f = max(0.0, b - 0.22) / 0.78; gap = min(1.0, b / 0.12)
            for sg, tx in ((-1, S_[1]), (1, S_[2])): k.put(tx, k.q3(x + sg * (3.5 * gap + 120 * f) * z, y + (430 * f ** 2 - 60 * f * (1 - f)) * z, sz, sz, rol=sg * (0.05 * gap + 1.7 * f), yaw=sg * 0.9 * f), g, a * float(np.clip((1 - b) / 0.25, 0, 1)))
            rs = np.random.RandomState(8); L = k.lay()
            for q_ in rs.uniform(-1, 1, (16, 3)): cx, cy = x + (q_[0] * 10 + q_[0] * 150 * f) * z, y + (q_[1] * 52 + (380 * f ** 2 - 90 * f * abs(q_[2]))) * z; r_ = (2 + 2.5 * abs(q_[2])) * z; k.poly(L, [(cx - r_, cy), (cx, cy - r_), (cx + r_, cy + r_ * 0.3), (cx, cy + r_)], np.array([0.85, 0.22, 0.14]) * g, a * gap * float(np.clip((1 - b) / 0.3, 0, 1)))
            k.comp(L)
        def pats(k, n, seed, words=5):
            """Word lengths for n made-up titles in two versions; no real title is drawn."""
            key = ('p', n, seed, words)
            if key not in k.T: rs = np.random.RandomState(seed); q = rs.uniform(0.5, 1.6, (n, 2, words)); q /= q.sum(2, keepdims=True); k.T[key] = q
            return k.T[key]
        def slip(k, L, x, y, w, h, col, pat, inkc, a=1.0, skew=0.0):
            """One title as a strip of paper with a few words on it, its left end at x."""
            k.poly(L, [(x, y - h / 2 - skew), (x + w, y - h / 2 + skew), (x + w, y + h / 2 + skew), (x, y + h / 2 - skew)], col, a)
            if inkc is None or w < 14: return
            q = x + 5; W_ = w - 10; g = 0.035 * W_; th = max(1.1, h * 0.13)
            for f in pat: e = q + f * (W_ - g * (len(pat) - 1)); sy = skew * (2 * ((q + e) / 2 - x) / w - 1); k.rect(L, q, y - th + sy, e, y + th + sy, inkc, a); q = e + g
        def lab(k, x, y, txt, col, a=1.0, size=None):
            k.s.lab.append(((x - 960) / 540, (540 - y) / 540, 0.0, txt, np.clip(np.asarray(col, 'float32') * 1.0, 0, 1), float(a)))
            if size: k.s.lmap[txt] = size
        def end(k, fade=0.45, last=False):
            s = k.s; f = 1.0 if last else float(np.clip((k.D - k.tau) / fade, 0, 1)); s.lab = [] if k.th else [q[:5] + (q[5] * f,) for q in s.lab]
            if k.G.any(): g = cv2.resize(k.G, (1920, 1080), interpolation=cv2.INTER_LINEAR)[k.y0:k.y1, k.x0:k.x1]; k.C += g * (0.97 + 0.06 * k.noise(k.W, k.H, 2, 5))[..., None]
            Y = np.arange(k.y0, k.y1, dtype='float32') + 0.5; X = np.arange(k.x0, k.x1, dtype='float32') + 0.5; ed = np.ones(k.W, 'float32')
            if k.x0 > 0: ed *= np.clip((X - k.x0) / 46, 0, 1)
            if k.x1 < 1920: ed *= np.clip((k.x1 - X) / 46, 0, 1)
            up = np.clip((Y - k.y0) / 40, 0, 1) if k.y0 > 0 else 1.0; C = k.C * ((np.clip((872 - Y) / 40, 0, 1) * up)[:, None] * ed[None] * f)[..., None]; j, i = np.nonzero(C.sum(2) > 0.012); x, y = X[i], Y[j]; C = C[j, i]
            if k.th: a_, b_, z_ = k.cfg.get('fit', [960, 600, 0.8]); x = 1480 + (x - a_) * z_; y = 560 + (y - b_) * z_; C = C * z_ ** 2; P2 = np.stack([(x - 1480) / 330, (560 - y) / 330, 0 * x], 1); s.more = (P2.astype('float32'), C.astype('float32'), np.full(len(x), 0.6, 'float32'))
            else: s.more = (np.stack([(x - 960) / 540, (540 - y) / 540, 0 * x], 1).astype('float32'), C.astype('float32'), np.full(len(x), 0.5, 'float32'))
            n, r, g_, P, Cb, Sb = s.base(); m = 2600; dx0, dy0, dx1, dy1 = k.dust or (k.x0, max(k.y0, 120), k.x1, 850); t = k.t; q = r[:m]; px = dx0 + ((q[:, 0] + t * 0.004 * (0.4 + q[:, 2])) % 1) * (dx1 - dx0); py = dy0 + ((q[:, 1] + t * 0.006 * (0.3 + q[:, 3])) % 1) * (dy1 - dy0)
            side = np.clip(np.minimum(px - dx0, dx1 - px) / 90, 0, 1) * np.clip(np.minimum(py - dy0, dy1 - py) / 90, 0, 1); P[:m, 0] = (px - 960) / 540; P[:m, 1] = (540 - py) / 540; Cb[:m] = (s.acc * 0.4 + s.WARM * 0.3)[None] * (0.55 * side * (0.25 + q[:, 4] ** 3 * 1.6) * (0.7 + 0.3 * np.sin(t * 1.3 + q[:, 2] * 40)) * (0 if k.th else f))[:, None]; Sb[:m] = 0.65 + 0.7 * q[:, 4] ** 4
            return P, Cb, Sb, 0.0, 0.0

    def k_retitle(s, cfg, u, tau, t):
        """The top of one paper. Its big title loses its biggest word letter by letter, a smaller claim is set in its place, and the sheet stays lit; then the view pulls back to a hall of papers, and a light counts along them."""
        if cfg.get('thumb'): u, tau = 0.5, float(cfg['thumb'])
        K = s._K84(s, cfg, u, tau, t, (0, 340, 1920, 880)); w = K.w; rs = np.random.RandomState(3); back = K.w('normal', 2.6, -0.2); cnt = float(np.clip((tau - K.cue['counted'] + 0.5) / 1.5, 0, 1)); PW, PH = 1240, 900
        if K.th: back = 0.0
        blank = K.sheet('s1hall', 220, 300, lambda d, z: [d.rectangle([v * z for v in b], fill=q) for b, q in [((22, 26, 22 + 150, 38), 230), ((22, 46, 22 + 96, 58), 230)] + [(b, 80) for b in K.body(np.random.RandomState(5), 22, 84, 176, 19, 10.5, 3)]], tone=1.15)
        page = K.sheet('s1page', PW, PH, lambda d, z: [d.rectangle([v * z for v in b], fill=q) for b, q in [((PW / 2 - 210, 326, PW / 2 - 20, 335), 120), ((PW / 2 + 10, 326, PW / 2 + 190, 335), 120)] + [(b, 74) for b in K.body(np.random.RandomState(6), 110, 376, 480, 24, 21, 6) + K.body(np.random.RandomState(8), 650, 376, 480, 24, 21, 6)]], tone=1.0)
        # the hall: rows of sheets standing on a dark floor, far ones first
        z1 = 1 - 0.82 * back; yc = 372 + PH * 0.5 * z1 + 60 * back + 90 * (1 - back) * 0; hall = float(np.clip((back - 0.25) / 0.6, 0, 1))
        cs = K.cue['counted'] - 0.75; hop = lambda n_: float(np.clip((tau - cs - 0.21 * n_) / 0.42, 0, 1)); FR = [0]
        if hall > 0:
            for row in range(12, -1, -1):
                f = 1 / (1 + 0.27 * row); sp_ = 1 + 1.6 * (1 - back); yb = 398 + 424 * f + 18 * (1 - back); sz = 0.70 * f * sp_; pitch = 262 * f * sp_; m = int(1100 / pitch) + 1
                for c in range(-m, m + 1):
                    if row == 0 and c == 0: continue
                    x = 960 + (c + (0.5 if row % 2 else 0)) * pitch; h = 300 * sz
                    if x < -120 or x > 2040: continue
                    n_ = c + 3 if row == 0 else 3.0 + 0.45 * row + 1.6 * (x / 1920); hp = hop(n_) if n_ >= 0 else 0; up = math.sin(math.pi * hp); lit = float(ease(hp * 2)) if hp > 0 else 0; g = (0.10 + 0.95 * f ** 1.5) * hall * (1 + 0.35 * lit) * min(1, max(0, hall * 1.8 - 0.05 * row)); q = K.q3(x, yb - h / 2 - 46 * f * up, 220 * sz, h, yaw=0.14 * math.sin(c * 2.1 + row), pit=-0.06 - 0.25 * up); K.shade(q, 0.5 * hall * f, dy=8); K.put(blank, q, (np.ones(3, 'float32') + s.WARM * 0.5 * lit) * g, min(1.0, hall * 1.5))
                    if row == 0 and hp > 0 and 0 <= c + 3 < 7: K.words(str(c + 4), 96, x, yb - h * 0.44 - 46 * up, s.WARM, 1.5, min(1.0, hp * 3))
        yaw = 0.05 * math.sin(0.35 * t) * (1 - back); pit = -0.30 * (1 - back) - 0.10 * back; x = 960; ztop = 1.0 - 0.02 * math.cos(0.3 * t); Z = z1 * ztop
        if back > 0: Z = z1 * (1 - back) + (220 * 0.82 / PW) * back; yb = 792; yc = (372 + PH * 0.5 * Z) * (1 - back) + (yb - PH * Z / 2 * 0.98) * back
        q = K.q3(x, yc, PW, PH, yaw=yaw, pit=pit, z=Z, D=1900)
        surv = w('surv', 0.9) ; sw_ = float(np.clip((back - 0.50) / 0.16, 0, 1)); K.shade(q, 0.55 * back); K.put(page, q, (np.array([1, 1, 1], 'float32') * (1.0 + 0.25 * surv * (1 - back) + 0.5 * back)) * (1 - 0.0) + s.WARM * 0.22 * surv, 1 - sw_)
        if sw_ > 0: q2 = K.q3(x, 822 - 105 - (1 - back) * 260 - 46 * math.sin(math.pi * hop(3)), 220 * 0.70, 300 * 0.70, z=1 + 2.6 * (1 - back)); K.shade(q2, 0.5 * sw_); K.put(blank, q2, np.array([1.0, 1.0, 1.0], 'float32') + s.WARM * 0.7, sw_)
        if hop(3) > 0: K.words('4', 96, x, 822 - 210 * 0.44 - 46 * math.sin(math.pi * hop(3)), s.WARM, 1.5, min(1.0, hop(3) * 3))
        M = cv2.getPerspectiveTransform(np.array([[0, 0], [PW, 0], [PW, PH], [0, PH]], 'float32'), q.astype('float32')); at = lambda px, py: cv2.perspectiveTransform(np.array([[[px, py]]], 'float32'), M)[0, 0]
        def set_(txt, sz, px, py, z, a, col=None, b=1.45, upto=1.0, letters=None):       # words set on the page, in the page's own places
            m, c = K.text(txt, sz, col, b); h_, w_ = m.shape; a = a * (1 - float(np.clip((back - 0.34) / 0.2, 0, 1)))
            if upto < 1: m = m * np.clip((upto * (w_ + 40) - np.arange(w_)) / 40, 0, 1).astype('float32')[None]
            quad = cv2.perspectiveTransform(np.array([[[px + a_ * w_ * z / 2, py + b_ * h_ * z / 2] for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 'float32'), M)[0]; K.ink(m, c, quad, a)
        # before the story: a title nobody can read yet, only its place and its light
        fc = K.pulse('ftitle', 0.4, 2.2); nm = 1 - w('draft', 0.6, -0.3); chg = w('changed', 0.9, -0.25)
        if nm > 0.01:
            L = []
            for ln, (y_, ws_, ws2) in enumerate([(92, (0.24, 0.12, 0.34, 0.22), (0.18, 0.30, 0.12)), (188, (0.30, 0.18, 0.26), (0.26, 0.14))]):
                W1 = 900 * (sum(ws_) + 0.03 * 3) ; px = PW / 2 - W1 / 2 * (1 - 0.34 * chg)
                for i_, ww in enumerate(ws_): e = px + 900 * ww * (1 - 0.34 * chg); qd = cv2.perspectiveTransform(np.array([[[px, y_ - 22], [e, y_ - 22], [e, y_ + 22], [px, y_ + 22]]], 'float32'), M)[0]; K.ink(np.ones((8, 8), 'float32'), K.INK * (0.42 + 0.7 * fc * 0.8 + 0.35 * K.pulse('claim', 0.3, 1.0)) * (1 - chg) + s.WARM * 0.8 * chg * 0.8, qd, nm * min(1.0, tau / 0.8)); px = e + 900 * 0.03
        # the draft: letters stand, then the big word lets go
        rm = 'Room-temperature'; fz = 108; f_ = K.font(fz * 2); xs = [K_ / 2 for K_ in (K.SCR.textlength(rm[:i], font=f_) for i in range(len(rm) + 1))]; x00 = PW / 2 - xs[-1] / 2; drop = K.cue['printed']; pr = w('evid', 0.6, -0.2); shr = w('shrank', 1.1, -0.35)
        if tau > K.cue['draft'] and back < 1:
            for i, ch in enumerate(rm):
                on = float(ease((tau - K.cue['room'] + 0.25 - 0.045 * i) / 0.35)); d_ = tau - drop - 0.05 - 0.05 * ((i * 7) % 16); fall = max(0.0, d_); sd = math.sin(i * 12.9)
                if on <= 0 or ch == ' ' or fall > 1.9: continue
                m, c = K.text(ch, fz, None, 1.3); h_, w_ = m.shape; px = x00 + (xs[i] + xs[i + 1]) / 2 ; p = at(px, 92); zf = float(np.linalg.norm(at(px + 50, 92) - at(px - 50, 92)) / 100); swing = 26 * math.sin(3.1 * fall + sd * 3) * min(1, fall * 2)
                K.ink(m, c * (1 - 0.55 * min(1, fall)) + K.AMB * 0.25 * min(1, fall), K.q3(p[0] + swing + sd * 40 * fall, p[1] + 60 * fall + 205 * fall ** 2 + (1 - on) * -14, w_, h_, rol=sd * 1.5 * fall, yaw=1.1 * math.sin(2.3 * fall * (1 + abs(sd))), z=zf), on * float(np.clip((1.9 - fall) / 0.5, 0, 1)))
            so = w('sup', 0.8, -0.2); ev = w('evid', 0.7, -0.25); ab = float(np.clip((tau - K.cue['above'] + 0.15) / (K.cue['c3'] - K.cue['above']), 0, 1)); zz = 1 - 0.30 * shr
            if back < 0.98 or True:
                zk = 1 - 0.24 * shr; zs = (1 - (1 - 72 / 108) * ev) * zk; wS = K.SCR.textlength('superconductivity', font=K.font(144)) / 2; wE = K.SCR.textlength('Evidence for', font=K.font(144)) / 2; set_('superconductivity', 108, PW / 2 + (wE / 2 + 8) * ev * zk, 228 - 122 * ev + 12 * shr, zs, so, b=1.3, upto=so)
                set_('Evidence for', 72, PW / 2 - (wS / 2 + 8) * zk, 106 + 12 * shr, zk, ev, b=1.3, col=K.TEA * 0.6 + K.INK * 0.5, upto=ev)
                set_('above about \u22123 \u00b0C', 72, PW / 2, 206 - 10 * shr, zk, min(1.0, ab * 3), b=1.3, col=K.TEA * 0.6 + K.INK * 0.5, upto=ab)
        g1 = at(PW / 2, 150); big = w('sup', 0.8) * (1 - w('evid', 0.8)); K.glow(g1[0], g1[1], K.INK, (0.05 + 0.10 * big + 0.08 * surv) * (1 - back), 420 - 120 * shr, 90)
        if back > 0: K.glow(960, 700, s.WARM, 0.10 * back, 120, 110)
        no = 1 - w('normal', 0.5, -0.3); dr = w('draft', 0.5, -0.1) * (1 - w('printed', 0.4, -0.1)); K.lab(200, 420, 'DRAFT,', K.AMB, dr, 32); K.lab(200, 458, 'LAST YEAR', K.AMB, dr, 32); ip = w('printed', 0.5, 0.3) * no; K.lab(200, 420, 'IN PRINT', K.TEA, ip, 32); K.lab(1740, 806, 'PARAPHRASED', K.INK * 0.72, w('room', 0.6) * no, 24)
        return K.end()

    def k_shelved(s, cfg, u, tau, t):
        """Every version kept: one paper opens into its versions and its first and last stand side by side. Then the archive itself: a thousand papers on ten shelves; the 565 revised ones come forward as thicker spines, the 133 with a new title turn warm, and the revised ones close ranks so their share can be seen."""
        K = s._K84(s, cfg, u, tau, t, (980, 90, 1920, 880)); w = K.w; go = w('took', 0.9, -0.35); X0 = 1440
        if go < 1:
            keep = w('keeps', 1.3, -0.7); side = w('beside', 1.0, -0.7); N = 4; order = list(range(N))
            for v in range(N):                                   # 0 = the first version, at the back
                tw = [(0.62, 0.30, 0.55), (0.70, 0.22, 0.42), (0.50, 0.34, 0.36), (0.36, 0.52, 0.62)][v]
                tex = K.sheet(('s2v', v), 380, 500, lambda d, z, v=v, tw=tw: [d.rectangle([q * z for q in b], fill=g) for b, g in [((36, 40, 36 + 308 * tw[0], 60), 255), ((36 + 308 * tw[0] + 14, 40, min(344, 36 + 308 * (tw[0] + tw[1])), 60), 255)] + ([((36, 74, 36 + 308 * tw[2], 94), 255)] if tw[2] else []) + [(b, 72) for b in K.body(np.random.RandomState(20 + v), 36, 128, 308, 21, 16, 5)]], ink=K.INK * 1.2, tone=1.0 + 0.10 * v)
                off = v - 1.5; end = v in (0, N - 1); x = X0 + off * 118 * keep * (1 - side) + side * (0 if not end else (-222 if v == 0 else 222)); y = 500 + off * 46 * keep * (1 - side); sz = (0.80 + 0.055 * v * keep) * (1 - side) + 0.98 * side; yaw = -0.42 * keep * (1 - side) - 0.10 * side * (-1 if v else 1) + 0.03 * math.sin(0.6 * t + v)
                a = min(1.0, tau / 0.7) * (1 if end else 1 - min(1, side * 1.8)); sc = 1 - 0.75 * go; q = K.q3(x + go * (1500 - x) * 0.4, y - go * 60, 380, 500, yaw=yaw, pit=-0.06, z=sz * sc); K.shade(q, 0.55 * a * (1 - go), dx=-14); hi = (K.pulse('ftitle', 0.4, 1.4) if v == 0 else K.pulse('last', 0.6, 1.4) if v == N - 1 else 0); K.put(tex, q, 1.0 + 0.55 * hi, a * (1 - go) ** 1.5)
            K.lab(X0 - 222, 178, 'FIRST TITLE', K.INK, w('beside', 0.6) * (1 - w('took', 0.4, -0.4)), 32); K.lab(X0 + 222, 178, 'LAST TITLE', K.INK, w('last', 0.4, -0.3) * (1 - w('took', 0.4, -0.4)), 32); K.glow(X0, 480, K.TEA, 0.05 * (1 - go), 330, 260)
        if go > 0:
            if 's2o' not in K.T: rs = np.random.RandomState(84); o = rs.permutation(1000); rev = np.zeros(1000, bool); rev[o[:565]] = True; new = np.zeros(1000, bool); new[o[:133]] = True; K.T['s2o'] = (rev, new, rs.uniform(0, 1, (1000, 3)))
            rev, new, rn = K.T['s2o']; fill = float(np.clip((tau - K.cue['took'] + 0.1) / (K.cue['thou'] - K.cue['took']), 0, 1)) * 1000; rv = float(np.clip((tau - K.cue['five'] + 0.2) / (K.cue['s65'] - K.cue['five']), 0, 1)); nw = float(np.clip((tau - K.cue['of'] - 0.6) / (K.cue['t133'] - K.cue['of'] - 0.4), 0, 1)); cl = w('about', 1.7, -0.5)
            SX, SY, PX, PY = 1046, 226, 8.2, 64; L = K.lay()
            for r_ in range(10): y = SY + r_ * PY; K.rect(L, SX - 12, y + 1, SX + 832, y + 5, np.array([0.20, 0.32, 0.33]) * (0.4 + 0.6 * go)); K.rect(L, SX - 12, y + 5, SX + 832, y + 9, np.array([0.05, 0.09, 0.10]) * go)
            kk = {}; a1 = [i for i in range(1000) if new[i]]; a2 = [i for i in range(1000) if rev[i] and not new[i]]
            for j, i in enumerate(a1 + a2): kk[i] = j
            rr = (np.cumsum(rev) - 1) / 565; nn = np.cumsum(new) - 1
            for i in range(1000):
                ap = np.clip((fill - i) / 14, 0, 1)
                if ap <= 0: continue
                r_, c = divmod(i, 100); x = SX + c * PX; y = SY + r_ * PY; h = 38 + 13 * rn[i, 0]; a = float(ap); base = np.array([0.20, 0.32, 0.36]) * (0.75 + 0.5 * rn[i, 1]); wd = 3.0
                if rev[i]:
                    g = float(np.clip((rv - rr[i] * 0.86) / 0.12, 0, 1)); wd = 3.0 + 3.0 * g; base = base * (1 - g) + np.array([0.20, 0.50, 0.49]) * (0.75 + 0.45 * rn[i, 1]) * g; flash = g * (1 - g) * 4; base = base + flash * 0.4
                    if new[i]: q = float(np.clip(nw * 133 * 1.02 - nn[i], 0, 1)); base = base * (1 - q) + np.array([1.45, 0.86, 0.34]) * (0.8 + 0.4 * rn[i, 1]) * q; y -= 8 * math.sin(math.pi * q / 2) * (1 - cl); h += 3 * q
                    if cl > 0: j = kk[i]; e = float(ease(np.clip(cl * 1.5 - 0.5 * (j / 565), 0, 1))); cc, rw = divmod(j, 10); xe = SX + 6 + cc * 14.4; ye = SY + rw * PY; x = x + (xe - x) * e; y = y + (ye - y) * e - 26 * math.sin(math.pi * e); wd += 3.6 * e
                else: base = base * (1 - 0.62 * rv); a *= 1 - min(1.0, cl * 1.8)
                if a <= 0.01: continue
                y0 = y - h * (0.6 + 0.4 * a) if fill < 1000 and rv == 0 else y - h; K.rect(L, x, y0, x + wd, y, base, a)
                if rev[i] and wd > 4.2: K.rect(L, x + wd * 0.46, y0 + 2, x + wd * 0.46 + 1.1, y - 1, base * 0.35, a * min(1, (wd - 4.2) / 1.5)); K.rect(L, x + 0.8, y0 + 5, x + wd * 0.40, y0 + 9, base * 1.5 + 0.15, a)
            K.comp(L, min(1.0, go * 1.3)); K.glow(SX + 410, 500, K.TEA, 0.035, 380, 300); fx = SX + (fill % 100) * PX; K.glow(fx, SY + int(fill // 100) * PY - 25, s.WARM, 0.5 * (0 < fill < 999), 26, 30); K.glow(SX + 100, 510, K.AMB, 0.10 * cl, 110, 280)
            n1 = int(round(fill)); n2 = int(round(565 * rv)); n3 = int(round(133 * nw)); a0 = w('took', 0.5, 0.2); K.lab(1176, 112, '{:,} PAPERS'.format(n1), K.INK, a0 * (1 - cl), 34); K.lab(1444, 112, '%d REVISED' % n2, K.TEA, w('five', 0.4) * (1 - cl), 34); K.lab(1730, 112, '%d NEW TITLES' % n3, K.AMB, w('of', 0.4, 0.4) * (1 - cl), 34)
            K.lab(1180, 112, '133 NEW TITLES ', K.AMB, w('about', 0.5, 0.9), 34); K.lab(1600, 112, '432 KEPT THEIR TITLE', K.TEA, w('about', 0.5, 1.1), 32)
        return K.end()

    def k_wordmask(s, cfg, u, tau, t):
        """Two word lists cut like stencils, light coming through each word as it is said, while the 133 changed titles drift behind them. Then the count: 8 strips fade and gather under WEAKER, 8 brighten and gather under STRONGER, and the other 117 gather in one grey block, though the words on them do change. Last, a light of its own reads them one by one."""
        gone0 = float(ease((tau - cfg['T']['eight'] + 0.85) / 0.8)); K = s._K84(s, cfg, u, tau, t, (0, 60, 1920, 880)); w = K.w; gone = gone0; LS = [('STRONG WORDS', ['first', 'optimal', 'universal'], K.AMB, 545, 'strong'), ('HEDGES', ['towards', 'evidence', 'possible'], K.ICE, 1375, 'hedges')]; p1 = K.pats(133, 11)
        if 's3o' not in K.T: rs = np.random.RandomState(9); o = rs.permutation(133); K.T['s3o'] = (o[:8].tolist(), o[8:16].tolist(), sorted(o[16:].tolist()), rs.uniform(0, 1, (133, 3)))
        dn, up, rest, rn = K.T['s3o']; L = K.lay(); wk = w('eight', 1.0, 0.0); st = w('eight2', 0.8, -0.1); ga = float(np.clip((tau - K.cue['hund'] + 0.15) / 1.7, 0, 1)); ch = float(np.clip((tau - K.cue['lists'] - 0.2) / 1.9, 0, 1)); rd = float(np.clip((tau - K.cue['read'] + 0.45) / 1.95, 0, 1)); inn = min(1.0, tau / 0.7)
        for i in range(133):
            r_, c = divmod(i, 7); dx = 40 + ((i * 263.0 + rn[i, 0] * 90) % 1840); dy = 120 + ((rn[i, 1] * 760 - t * (14 + 16 * rn[i, 2])) % 760); gx, gy = 420 + (i % 5) * 108, 202 + (i // 5) * 24.0; e = float(ease(np.clip(gone * 1.5 - 0.5 * rn[i, 2], 0, 1))); x = dx + (gx - dx) * e; y = dy + (gy - dy) * e; h = 21.0 - 4 * e; W_ = 96.0; a = inn * (0.42 * float(np.clip(min(dy - 120, 860 - dy) / 70, 0, 1)) * (1 - e) + e); base = K.PAP * 1.9; ik = np.array([0.42, 0.56, 0.58]); g = 0.0; lit = 0.0
            if i in dn: j = dn.index(i); g = float(ease(np.clip(wk * 1.4 - 0.05 * j, 0, 1))); base = base * (1 - g) + K.ICE * 0.20 * g; ik = ik * (1 - g) + K.ICE * 0.42 * g; tx, ty = 60, 206 + 26 * j
            elif i in up: j = up.index(i); g = float(ease(np.clip(st * 1.4 - 0.05 * j, 0, 1))); base = base * (1 - g) + K.AMB * 0.85 * g; ik = ik * (1 - g) + K.INK * 1.9 * g; tx, ty = 250, 206 + 26 * j
            else:
                j = rest.index(i); g = float(ease(np.clip(ga * 1.35 - 0.35 * j / 117, 0, 1))); base = base * (1 - 0.45 * g); ik = ik * (1 - 0.30 * g); tx, ty = 420 + (j % 5) * 108, 206 + 26 * (j // 5); q = float(ease(np.clip(ch * 1.7 - 0.7 * rn[i, 2], 0, 1))); lit = float(np.clip((rd * 1.2 - j / 117) / 0.08, 0, 1)); base = base * (1 - 0.7 * lit) + s.WARM * 0.20 * lit; ik = ik * (1 - lit) + K.INK * 1.15 * lit + 0.35 * 4 * q * (1 - q)
            pt = p1[i, 0] if i in dn or i in up else p1[i, 0] * (1 - q) + p1[i, 1] * q; x = x + (tx - x) * g; y = y + (ty - y) * g - 40 * math.sin(math.pi * g) * (i in dn or i in up); 
            if e < 1 and gone > 0: K.poly(L, [(x, y - h / 2), (x + W_, y - h / 2), (x + W_, y + h / 2), (x, y + h / 2)], base, a)
            K.slip(L, x, y, W_, h, base, pt, ik, a)
            if i in up and g > 0: K.glow(x + 48, y, K.AMB, 0.10 * g, 60, 22)
            if 0 < lit < 1: K.glow(x + 48, y, s.WARM, 0.45 * lit * (1 - lit) * 4, 60, 24)
        K.comp(L); K.lab(108, 146, '8 WEAKER', K.ICE, w('weaker', 0.4, -0.2), 28); K.lab(298, 146, '8 STRONGER', K.AMB, w('stronger', 0.4, -0.2), 28); K.lab(690, 146, '117 DID NOT MOVE', K.INK * 0.86, w('hund', 0.5, 0.3), 32)
        if gone < 1:
            for j, (nm, ws, col, x, cue) in enumerate(LS):
                sg = -1 if j == 0 else 1; a = float(ease((tau - 0.15 - 0.25 * j) / 1.0)); tex = K.sheet(('s3w', j), 620, 590, lambda d, z: [d.ellipse([(44 + 59 * i) * z, 24 * z, (60 + 59 * i) * z, 40 * z], fill=70) for i in range(10)], tone=1.0, seed=31 + j, rad=12); xx = x + sg * 560 * (1 - a) + sg * 1250 * gone ** 1.6; yaw = -0.14 * sg - 0.25 * sg * (1 - a) + 0.03 * math.sin(0.5 * t + j); q = K.q3(xx, 512, 620, 590, yaw=yaw); K.shade(q, 0.6 * a); K.put(tex, q, 1.0 + 0.25 * w(cue, 0.5), a); M = cv2.getPerspectiveTransform(np.array([[0, 0], [620, 0], [620, 590], [0, 590]], 'float32'), q)
                for i, wd in enumerate(ws):
                    on = w(wd, 0.35, -0.12); m, c = K.text(wd, 96, None, 1.0); h_, w_ = m.shape; yy = 178 + 152 * i; qd = cv2.perspectiveTransform(np.array([[[310 - w_ / 2, yy - h_ / 2], [310 + w_ / 2, yy - h_ / 2], [310 + w_ / 2, yy + h_ / 2], [310 - w_ / 2, yy + h_ / 2]]], 'float32'), M)[0]; K.ink(m, np.asarray(col) * (0.13 + 1.5 * on) + K.INK * 0.35 * on, qd, a); K.glow(xx, qd.mean(0)[1], col, 0.15 * on * (1 - gone), 220, 56)
                    f = tau - K.cue[wd]
                    if 0 < f < 1.6 and gone == 0:                 # light falls through the cut word onto the titles behind and below
                        K.glow(xx + sg * -60, 512 + (yy - 295) + 90 * f, col, 0.10 * (1 - f / 1.6), 260, 70)
                K.lab(xx, 156, nm, col, w(cue, 0.4, -0.1) * (1 - gone * 2.5), 34)
        return K.end()

    def k_sealedorder(s, cfg, u, tau, t):
        """A pair of titles read blind. Tagged FIRST and LATER, one looks bigger than it is; the tags go, two places A and B light up, a coin falls, and the cards, face down, change over and settle. Nothing on them says which came first; the one slip that does goes under wax. The rule is written out. Then two pairs in the narrator's own words, each going the other way."""
        K = s._K84(s, cfg, u, tau, t, (980, 40, 1920, 880)); w = K.w; X0 = 1440; ex = w('ex1', 0.8, 1.25); ru = w('rule', 0.9, -0.5); tl = 1 - ex; lift = w('ex1', 1.2, 0.0)
        if tl > 0:
            tag = 1 - w('expect', 0.6, 0.75); pa, pb = w('a', 0.45, -0.15), w('b', 0.45, -0.15); cd = w('coin', 0.5, 0.25); mv = w('coin', 1.25, 0.35); ang = math.pi * mv; turned = float(np.clip(min((tau - K.cue['coin'] + 0.3) / 0.45, (K.cue['order'] + 1.05 - tau) / 0.45), 0, 1)); bias = w('first', 0.5) * tag; lets = w('order', 0.4, 0.75); sc = 1 - 0.34 * ru + 0.10 * lift * ru; cy = 400 - 100 * ru
            for j, (sg, pl) in enumerate(((-1, pa), (1, pb))):        # the two places
                xx, yy = X0 + sg * 205 * (1 - 0.2 * ru), cy + 172 * sc + 88 * (1 - ru) + 44 * ru; on = pl * tl
                if on > 0 and lets < 1: K.glow(xx, 664, K.TEA, 0.16 * on * (1 - ru), 130, 34)
                K.words('AB'[j], 92, xx, (650 if ru == 0 else 650 + (cy + 62 - 650) * ru), K.TEA * 0.7 + K.INK * 0.4, 1.5 * (1 + 0.5 * K.pulse('ab'[j], 0.15, 0.5)), on, z=1 - 0.2 * ru) if ru < 0.02 else None
            for j in sorted((0, 1), key=lambda j: -(math.sin(ang) * (1 if j else -1))):
                bars = ((0.92, 0.62, 0.40), (0.66, 0.88, 0.40))[j]; front = K.sheet(('s4f2', j), 330, 380, lambda d, z, b_=bars: [d.rectangle([34 * z, (70 + 42 * i) * z, (34 + 262 * v) * z, (91 + 42 * i) * z], fill=235) for i, v in enumerate(b_)], ink=K.INK * 1.25, seed=40, tone=1.15, rad=10); back = K.sheet('s4b2', 330, 380, lambda d, z: [d.rounded_rectangle([22 * z, 22 * z, 308 * z, 358 * z], radius=8 * z, outline=70, width=3 * z)], seed=44, tone=0.95, rad=10); sg = -1 if j == 0 else 1
                depth = math.sin(ang) * sg; x = X0 + sg * 205 * math.cos(ang) * (1 - 0.2 * ru); y = cy - 24 * depth + 5 * math.sin(0.9 * t + j) * (1 - lets); z = (1 + 0.12 * depth) * sc; a = min(1.0, max(0.0, (tau - 0.1) / 0.6)); fy = math.pi * turned; fc = abs(math.cos(fy)); q = K.q3(x, y, 330 * max(0.03, fc), 380, yaw=0.06 * sg * math.cos(ang), pit=-0.05, z=z * (1 + (0.12 if j == 0 else -0.10) * bias)); K.shade(q, 0.55 * a * tl); K.put(front if fy < math.pi / 2 else back, q, (1.0 + 0.2 * depth) * np.ones(3, 'float32') + bias * ((s.WARM * 0.8) if j == 0 else -np.array([0.4, 0.34, 0.28], 'float32')), a * tl)
                if tag > 0: c_ = q.mean(0); K.words(('FIRST', 'LATER')[j], 54, x, y + 100 * z, (K.AMB if j == 0 else K.ICE) * 0.8 + K.INK * 0.3, 1.5, a * tag, z=1 + (0.12 if j == 0 else -0.10) * bias)
            if ru > 0:                                            # once the rule is up, the letters ride on the cards' feet
                for j, sg in enumerate((-1, 1)): K.words('AB'[j], 92, X0 + sg * 164, 650 + (cy + 104 * sc - 650) * ru, K.TEA * 0.7 + K.INK * 0.4, 1.5, tl, z=1 - 0.28 * ru)
            cn = float(np.clip((tau - K.cue['coin'] + 0.95) / 1.35, 0, 1))      # the coin lands on its word
            if 0 < cn and tau < K.cue['key'] + 0.2:
                up_ = 4 * cn * (1 - cn); yc = 690 - 560 * up_; ph = 11 * math.pi * cn; e = abs(math.cos(ph)) if cn < 1 else 0.34; r_ = 46; a = min(1, cn * 8) * (1 - w('key', 0.4, -0.3)); an = np.linspace(0, 2 * math.pi, 56, endpoint=False); L = K.lay(); shp = lambda R_, dy: np.stack([X0 + R_ * np.cos(an), yc + dy + R_ * max(0.06, e) * np.sin(an)], 1); th = 9 * (1 - e) + 2
                for d_ in np.linspace(th, 0, 6): K.poly(L, shp(r_, d_), np.array([0.50, 0.33, 0.12]), a)
                K.poly(L, shp(r_, 0), np.array([0.95, 0.66, 0.28]) * (0.7 + 0.5 * e), a); K.poly(L, shp(r_ * 0.84, 0), np.array([0.62, 0.41, 0.16]) * (0.6 + 0.6 * e), a); K.poly(L, shp(r_ * 0.40, 0), np.array([1.0, 0.72, 0.36]) * (0.6 + 0.5 * e), a); K.comp(L); K.glow(X0, yc, K.AMB, 0.20 * a, 70)
            ky = w('key', 0.6, -0.4)
            if ky > 0:
                sl = w('key', 0.75, 0.45); cz = w('sight', 0.55, -0.60); out = w('rule', 0.9, -0.5); ex_, ey = X0 + (1786 - X0) * out, 738 + 14 * out; z = 0.62 - 0.22 * out; g = (1 - 0.35 * out)
                K.envelope(ex_, ey, z, 1 - cz, ky * tl, g, (lambda: (K.put(K.sheet('s4k2', 330, 170, None, tone=2.2, seed=47, col=(0.22, 0.165, 0.10)), K.q3(ex_, ey - 165 * (1 - sl) * z / 0.62 - 6, 330, 170, z=z), 1.0, ky * tl), K.words('first is B', 78, ex_, ey - 165 * (1 - sl) * z / 0.62 - 26 * z, s.WARM, 1.2, ky * tl, z=z))) if sl < 1 else None)
                if tau > K.cue['sight'] - 0.12: f = float(ease((tau - K.cue['sight'] + 0.12) / 0.16)); K.seal(ex_, ey + 30 * z, z * (1.8 - 0.8 * f), f * tl, g)
            if ru > 0:
                q = K.q3(X0 - 60, 640, 640, 300, pit=-0.06); K.shade(q, 0.5 * ru * tl); K.put(K.sheet('s4r', 640, 300, None, tone=1.05, seed=52, rad=8), q, 1.0, ru * tl); rows = [('one', 'A claims more', K.TEA), ('other', 'B claims more', K.TEA), ('subj', 'a different subject', K.VIO), ('same', 'the same claim, other words', K.INK)]
                for i, (cu, tx, col) in enumerate(rows): on = w(cu, 0.7, -0.15); y = 534 + 68 * i; L = K.lay(); cir = lambda R_: [(1108 + R_ * math.cos(a_), y + R_ * math.sin(a_)) for a_ in np.linspace(0, 6.283, 28)]; K.poly(L, cir(15), np.array([0.4, 0.55, 0.56]), ru * tl); K.poly(L, cir(12), K.PAP * 0.8 * (1 - on) + np.asarray(col) * 1.1 * on, ru * tl); K.comp(L); K.words(tx, 42, 1146, y - 6, np.asarray(col) * 0.5 + K.INK * 0.5, 0.9 + 0.6 * math.exp(-max(0, tau - K.cue[cu]) / 2), tl * min(1, on * 3), left=True, upto=on); K.glow(1108, y, col, 0.25 * K.pulse(cu, 0.2, 0.9) * tl, 40)
        if ex > 0:
            PAIRS = [('ex1', 1.25, 'factor', 'poly', 'became', 'method', ['Factors a 100-bit', 'encryption number', 'in polynomial time'], ['A description', 'of the method'], 298, 1.0, 0.62), ('ex2', 0.75, 'power', 'strat', 'became2', 'simu', ['The power', 'of a strategy'], ['An ordinary', 'computer can', 'simulate it'], 640, 0.62, 1.0)]
            for j, (c0, lg, c1, c2, c3, c4, A, B, y, za, zb) in enumerate(PAIRS):
                on = w(c0, 0.8, lg); rgt = w(c3, 0.7, -0.15)
                if on <= 0: continue
                for side, (ln, z, a, c_a, c_b) in enumerate(((A, za, on, K.cue[c1], K.cue[c2]), (B, zb, rgt, K.cue[c3] + 0.2, K.cue[c4]))):
                    if a <= 0: continue
                    big = z > 0.8; H_ = 290 if big else 196; W_ = 492 if big else 366; x = (1000 + W_ / 2) if side == 0 else (1884 - W_ / 2); tex = K.sheet(('s4e2', big), W_, H_, None, tone=1.35 if big else 0.95, seed=60 + big, rad=8); q = K.q3(x - 30 * (1 - a) * (1 if side else -1), y, W_, H_, yaw=(-0.05 if side else 0.05), pit=-0.04, rol=0.008 * math.sin(0.5 * t + j + side)); K.shade(q, 0.5 * a); K.put(tex, q, 1.0, a); K.glow(x, y, s.WARM if big else K.ICE, (0.08 if big else 0.03) * a, 200 if big else 130, 110 if big else 70); f = float(np.clip((tau - c_a + 0.25) / max(0.6, c_b - c_a), 0, 1)) * len(ln); sz = 50 if big else 44; lh = 74 if big else 62
                    for i, l_ in enumerate(ln): K.words(l_, sz, x, y + (i - (len(ln) - 1) / 2) * lh - 6, None, 1.4 if big else 1.1, a, upto=float(np.clip(f - i, 0, 1)))
            K.lab(1246, 104, 'FIRST TITLE', K.AMB, ex, 30); K.lab(1700, 104, 'LATER TITLE', K.ICE, w('became', 0.5), 30); K.lab(1440, 806, 'PARAPHRASED, NOT THE REAL TITLES', K.INK * 0.75, w('factor', 0.6), 26)
        return K.end()

    def k_openkey(s, cfg, u, tau, t):
        """The wax cracks and 133 pairs come out of the envelope into four groups, one strip each: 39 narrow, 30 widen, 30 slide to another subject, 34 only change their words. Then the 39 and the 30 stand up as two columns, and six rounds of 69 coin tosses are stacked beside them under one line at 39."""
        K = s._K84(s, cfg, u, tau, t, (0, 60, 1920, 880)); w = K.w; br = float(np.clip((tau - K.cue['opened'] + 0.1) / 1.1, 0, 1)); out = w('vs', 0.9, -0.3); toss = w('toss', 1.0, -0.45); p1 = K.pats(133, 77, 4)
        GR = [(39, 'p39', 'less', 80, 548, K.ICE, 'CLAIMS LESS'), (30, 'p30', 'more', 540, 548, K.AMB, 'CLAIMS MORE'), (30, 'm30', 'moved', 1000, 548, K.VIO, 'SUBJECT MOVED'), (34, 'l34', 'words', 1460, 548, K.TEA, 'SAME CLAIM')]; ex, ey = 1420, 390; env = 1 - w('p39', 1.0, 1.0); BY = 792; RH = 14.4; LY = BY - 13 * RH
        if env > 0:
            a = env * min(1.0, tau / 0.5); op = w('opened', 0.7, 0.30); K.glow(ex, ey + 150, s.WARM, 0.05 * a, 380, 90); K.envelope(ex, ey, 1.12, op, a, 1.0, None, light=op); K.seal(ex, ey + 34, 1.12, a, 1.0, br)
        fr = K.lay()
        if toss > 0: K.rect(fr, 74, 548, 326, BY + 8, K.PAP * 0.62, toss)
        K.comp(fr); i0 = 0
        for gi, (n, cu, ce, gx, gy, col, nm) in enumerate(GR):
            c0 = K.cue[cu] + (0.0 if gi else 0.1); c1 = K.cue[ce] + (0.0 if gi else -0.9); f = float(np.clip((tau - c0 + 0.1) / max(0.5, c1 - c0 - 0.5), 0, 1)); act = w(ce, 0.9, -0.55); fade = max(0.0, 1 - 2.2 * out) if gi > 1 else 1.0; L = K.lay()
            for j in range(n if fade > 0 else 0):
                i = i0 + j; q = float(np.clip(f * (n + 5) / 5 - j / 5, 0, 1))
                if q <= 0: continue
                e = float(ease(q)); cc, rr = j % 3, j // 3; tx, ty = gx + cc * 134, gy + rr * 21.5; vs = float(ease(np.clip(out * 1.6 - 0.6 * j / n, 0, 1))) if gi < 2 else 0; tx += 460 * vs; x = ex - 60 + (tx - ex + 60) * e; y = ey - 130 + (ty - ey + 130) * e - 90 * math.sin(math.pi * e); W_ = 104.0; h = 14.5; m_ = float(ease(np.clip(act * 1.7 - 0.7 * j / n, 0, 1))); pt = p1[i, 0]; cl = K.PAP * 2.0 * (1 - 0.8 * e) + np.asarray(col) * 0.41 * e
                if gi == 0: W_ -= 40 * m_
                elif gi == 1: W_ = 82 + 40 * m_
                elif gi == 2: x += 16 * m_ * (1 if rr % 2 else -1) + 8
                else: pt = p1[i, 0] * (1 - m_) + p1[i, 1] * m_
                if gi < 2 and toss > 0: g = float(ease(np.clip(toss * 1.5 - 0.5 * j / n, 0, 1))); x += (88 + 122 * gi + cc * 36 - x) * g; y += (BY - 5 - rr * RH - y) * g; W_ += (31 - W_) * g; h += (10 - h) * g; cl = cl * (1 - g) + np.asarray(col) * 0.72 * g
                K.slip(L, x, y, W_, h, cl, pt, K.INK * 1.15 if W_ > 45 else None, fade, skew=9 * math.sin(math.pi * e) * math.sin(j * 5))
            k_ = int(round(n * float(np.clip(f * 1.02, 0, 1)))); al = w(cu, 0.4) * (fade ** 2 if gi > 1 else 1) * (1 - w('toss', 0.4, -0.35)); gx += 460 * float(ease(np.clip(out * 1.6 - 0.3, 0, 1))) if gi < 2 else 0; K.lab(gx + 40, gy - 74, '%d' % k_, col, al, 48); K.lab(gx + 220, gy - 60, nm, col, al * w(ce, 0.5, -0.6), 28); i0 += n; K.comp(L)
            if al > 0: K.glow(gx + 200, gy + 120, col, 0.05 * act * fade * (1 - toss), 170, 120)
        K.lab(1390, 424, 'WIDTH: HOW MUCH IS CLAIMED, NOT TO SCALE', K.INK * 0.75, w('same', 0.5, 0.5) * (1 - w('vs', 0.4, -0.3)), 26)
        if toss > 0:
            HD = [33, 36, 31, 41, 35, 34]; L = K.lay(); SIL = np.array([0.74, 0.80, 0.82], 'float32'); DRK = np.array([0.17, 0.24, 0.26], 'float32'); hit = w('in6', 0.5, -0.3)
            for b_, hd in enumerate(HD):
                bx = 394 + b_ * 250; st = K.cue['toss'] + 0.35 + (0 if b_ == 0 else 1.35 + 0.28 * b_); f = float(np.clip((tau - st) / (1.5 if b_ == 0 else 1.0), 0, 1)); win = hit * (hd >= 39); oth = 1 - 0.45 * hit * (hd < 39)
                if f <= 0: continue
                nh = nt = 0; K.rect(L, bx - 14, 548, bx + 224, BY + 8, K.PAP * (0.62 + 0.35 * win), min(1.0, f * 4))
                if 's5t%d' % b_ not in K.T: K.T['s5t%d' % b_] = np.random.RandomState(500 + b_).permutation(np.r_[np.ones(hd), np.zeros(69 - hd)])
                for j, v in enumerate(K.T['s5t%d' % b_]):
                    q = float(np.clip(f * (69 + 14) / 14 - j / 14, 0, 1)); hh = nh if v else nt; nh += int(v); nt += int(1 - v)
                    if q <= 0: continue
                    e = q * q; cc, rr = hh % 3, hh // 3; x = bx + (0 if v else 112) + cc * 34; y = BY - 5 - rr * RH - 150 * (1 - e); y = max(y, 560); ho = max(1.2, 10 * abs(math.cos(8 * (1 - e)))); cl = (SIL if v else DRK * 1.4) * oth * (1 + 0.5 * win * v); over = v and hh >= 38 and q >= 1; cl = K.AMB * 1.5 + 0.2 if over else cl; K.rect(L, x, y - ho / 2, x + 29, y + ho / 2, cl, min(1.0, q * 3))
                K.lab(bx + 48, 494, '%d' % int(round(hd * min(1.0, f * 1.02))), K.INK if hd < 39 else K.INK * (1 - win) + K.AMB * win, min(1, f * 4) * oth, 46); K.lab(bx + 150, 510, 'HEADS', K.INK * 0.8, min(1, f * 4) * oth, 24)
                if win: K.glow(bx + 104, 690, K.AMB, 0.12 * win, 140, 110)
            lo = w('toss', 0.7, 0.2); K.line(L, [(74, LY), (74 + (1852 - 74) * lo, LY)], K.AMB * 1.9, 4, min(1.0, lo * 3)); K.comp(L); K.glow(960, LY, K.AMB, 0.05 * lo, 700, 14); K.lab(364, LY - 50, '39 ', K.AMB, lo, 36); K.lab(136, 494, '39', K.ICE, toss ** 3, 46); K.lab(260, 494, '30', K.AMB * 0.95, toss ** 3, 46)
            K.lab(1470, 432, 'AN ILLUSTRATION: SIX ROUNDS OF 69 TOSSES', K.INK * 0.82, w('toss', 0.5, 0.3), 28); K.lab(200, 808, 'THE 69 PAIRS', K.INK * 0.9, toss, 26); K.lab(1128, 806, 'ABOUT ONE TIME IN SIX', K.AMB, hit, 32)
        return K.end()

    def k_dryingline(s, cfg, u, tau, t):
        """The famous title's sheet blows away: it was not the rule. A hundred revised papers are pegged on five lines and stir in the draught, sorted as the reader found them: 7 smaller, 5 bigger, 5 moved, 6 the same claim in new words, 77 unchanged. First titles drop one on another, each stamped a draft. Then one lamp, and one reader going through pair after pair."""
        K = s._K84(s, cfg, u, tau, t, (984, 0, 1920, 880)); w = K.w; ct = w('catch', 0.9, -0.2); big = w('first', 0.9, -0.6) * (1 - ct); lines = 1 - 0.74 * big; end = w('field', 1.2, -0.3); CRM = np.array([0.265, 0.205, 0.130], 'float32')
        if 's6o' not in K.T: rs = np.random.RandomState(12); o = rs.permutation(100); kd = np.zeros(100, int); kd[o[:7]] = 1; kd[o[7:12]] = 2; kd[o[12:17]] = 3; kd[o[17:23]] = 4; K.T['s6o'] = (kd, rs.uniform(0, 1, (100, 3)))
        kd, rn = K.T['s6o']; sm = [0, w('seven', 1.0, -0.2), w('five', 0.9, -0.2), w('four', 0.7, -0.2), w('four', 0.7, 0.3)]; COL = [None, K.ICE * 0.46, K.AMB * 0.50, K.VIO * 0.42, K.TEA * 0.46]
        def print_(kc, v):                                        # one hung print, curled a little: the curl is in its light
            key = ('s6t', kc, v)
            if key not in K.T:
                W_, H_ = 72, 160; r2 = np.random.RandomState(300 + v); tw = r2.uniform(0.6, 1.0, 2); tx = K.sheet(('s6raw', kc, v), W_, H_, lambda d, z: [d.rectangle([q_ * z for q_ in b], fill=g) for b, g in [((9, 14, 9 + 54 * tw[0], 23), 255), ((9, 28, 9 + 54 * tw[1] * 0.7, 37), 255)] + [(b, 100) for b in K.body(r2, 9, 52, 54, 11, 9, 3)]], ink=K.INK * 1.0, col=CRM if kc == 0 else COL[kc], tone=1.25, seed=200 + v, rad=2).copy(); xx = np.linspace(0, 1, W_)[None, :, None]; yy = np.linspace(0, 1, H_)[:, None, None]; tx[..., :3] *= (0.72 + 0.55 * np.sin(math.pi * (0.22 + 0.62 * xx + 0.10 * math.sin(v)))) * (1.08 - 0.30 * yy + 0.20 * np.exp(-((yy - 0.97) / 0.05) ** 2)); K.T[key] = tx.astype('float32')
            return K.T[key]
        sag = lambda x, r_: 16 * (1 - ((x - 1440) / 420) ** 2) + 3 * math.sin(0.7 * t + r_); g0 = lines * (1 - 0.88 * ct); K.glow(1700, 90, np.array([1.0, 0.66, 0.34]), 0.17 * (1 - ct) * (1 - 0.5 * big), 210, 260); hung = K.cue['rule'] - 0.75
        gust = lambda x: 0.16 * math.exp(-((((t * 0.28 + 0.2) % 1.6) * 1100 + 800 - x) / 220) ** 2) + 0.5 * math.exp(-((tau - K.cue['rule'] - 0.1) / 0.5) ** 2) * 0.4
        for r_ in range(5):
            y0 = 178 + r_ * 128; xs = np.linspace(996, 1890, 30); L = K.lay(); K.line(L, [(x, y0 + sag(x, r_) + 1) for x in xs], np.array([0.42, 0.38, 0.30]) * g0, 2); K.comp(L); PG = K.lay()
            for c in range(20):
                i = r_ * 20 + c; ap = float(ease((tau - hung - 0.022 * (i * 37 % 100)) / 0.6))
                if ap <= 0: continue
                x = 1034 + c * 42.8; y = y0 + sag(x, r_); q = sm[kd[i]]; sc = 1 - 0.40 * K.sp(q) if kd[i] == 1 else 1 + 0.34 * K.sp(q) if kd[i] == 2 else 1.0; W_, H_ = 37 * sc, 84 * sc; sw = 0.05 * math.sin(1.3 * t + rn[i, 0] * 6 + c * 0.35) + gust(x) * (0.7 + 0.6 * rn[i, 1]) - 0.5 * (1 - ap); wd = W_ * (1 - 0.16 * abs(math.sin(0.8 * t + rn[i, 2] * 6))); bow = 0.35 * sw; ax, ay = math.sin(sw), math.cos(sw); bx_, by_ = math.sin(sw + bow), math.cos(sw + bow); yy = y + 3 - 60 * (1 - ap)
                quad = np.array([[x - wd / 2 * ay, yy + wd / 2 * ax * 0.3], [x + wd / 2 * ay, yy - wd / 2 * ax * 0.3], [x + wd / 2 * ay + H_ * bx_, yy + H_ * by_], [x - wd / 2 * ay + H_ * bx_, yy + H_ * by_]], 'float32'); lg = g0 * (1 - 0.42 * sm[4] * (kd[i] == 0)) * (0.85 + 0.35 * (x - 1000) / 900) * (1 + 0.8 * (bx_)) ; v = i % 6; K.shade(quad, 0.35 * ap * g0, dx=-5, dy=7); K.put(print_(0, v), quad, lg, ap)
                if kd[i] and q > 0: K.put(print_(kd[i], v), quad, lg * 1.15, ap * q); K.glow(quad.mean(0)[0], quad.mean(0)[1], COL[kd[i]], 0.20 * q * lines * (1 - ct), 34, 46)
                K.rect(PG, x - 3, yy - 9, x + 3, yy + 9, np.array([0.62, 0.42, 0.20]) * g0, ap); K.rect(PG, x + 0.6, yy - 8, x + 1.6, yy + 8, np.array([0.28, 0.18, 0.09]) * g0, ap)
            K.comp(PG)
        lo = (1 - w('first', 0.4, -0.7)); K.lab(1120, 116, '7 SMALLER', K.ICE, w('smaller', 0.4, -0.6) * lo, 32); K.lab(1352, 116, '5 BIGGER', K.AMB, w('bigger', 0.4, -0.5) * lo, 32); K.lab(1674, 116, 'ABOUT 1 IN 4 CHANGE', K.INK, w('four', 0.4, 0.2) * lo, 32)
        fam = 1 - float(np.clip((tau - K.cue['rule'] - 0.1) / 1.3, 0, 1))      # the famous one, first held up, then taken by the draught
        if tau < K.cue['rule'] + 1.4:
            g = 1 - fam; a = min(1.0, max(0.0, (tau - 0.2) / 0.6)); x = 1440 + 900 * g ** 1.8; y = 470 - 260 * g ** 1.4 + 6 * math.sin(1.2 * t); q = K.q3(x, y, 620, 420, yaw=0.10 * math.sin(0.8 * t) + 1.0 * g, pit=-0.1 - 0.5 * g, rol=-0.02 + 0.55 * g, z=0.92 - 0.2 * g); K.shade(q, 0.55 * a); K.put(K.sheet('s6fam', 620, 420, lambda d, z: [d.rectangle([v * z for v in b], fill=80) for b in K.body(np.random.RandomState(61), 60, 240, 500, 7, 22, 6)], tone=1.3, seed=62, col=CRM), q, 1.0, a); M = cv2.getPerspectiveTransform(np.array([[0, 0], [620, 0], [620, 420], [0, 420]], 'float32'), q)
            sh = w('famous', 1.0, 1.4)
            for txt, py in (('Evidence for superconductivity', 92), ('above about \u22123 \u00b0C', 156)): m, c = K.text(txt, 50, None, 1.35); h_, w_ = m.shape; zz = 0.78 * (1.0 - 0.14 * sh); K.ink(m, c, cv2.perspectiveTransform(np.array([[[310 + a_ * w_ * zz / 2, py + b_ * h_ * zz / 2 - 6 * sh * (py > 100)] for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 'float32'), M)[0], a)
            K.lab(1440, 716, 'PARAPHRASED', K.INK * 0.72, w('famous', 0.4) * (1 - w('rule', 0.3, -0.1)), 24)
        if big > 0:
            PW, PH = 470, 600; page = K.sheet('s6p2', PW, PH, lambda d, z: [d.rectangle([q * z for q in b], fill=60) for b in K.body(np.random.RandomState(70), 44, 270, 382, 14, 21, 6)], tone=1.5, seed=71, col=CRM); T0 = [K.cue['first'] - 0.55] + [K.cue['counts'] - 0.1 + 0.95 * k_ for k_ in range(6)]
            for j, t0 in enumerate(T0):
                f = float(np.clip((tau - t0) / 0.55, 0, 1))
                if f <= 0 or (j + 1 < len(T0) and tau > T0[j + 1] + 1.6 and j + 2 < len(T0)): continue
                e = 1 - (1 - f) ** 3; ro = 0.0 if j == 0 else 0.075 * math.sin(j * 2.3); x = 1440 + (0 if j == 0 else 22 * math.sin(j * 4.1)); y = 478 + (0 if j == 0 else 12 * math.cos(j * 3.3)) - (0 if j == 0 else 880 * (1 - e)); z = (0.35 + 0.65 * e) if j == 0 else 1.0; q = K.q3(x, y, PW, PH, yaw=0.05 * math.sin(0.6 * t) * (j == 0) + 0.35 * (1 - e), pit=-0.5 * (1 - e) * (j > 0), rol=ro, z=z); a = big * min(1.0, f * 3); K.shade(q, 0.55 * a); K.put(page, q, 1.0, a); M = cv2.getPerspectiveTransform(np.array([[0, 0], [PW, 0], [PW, PH], [0, PH]], 'float32'), q)
                def on_(tx, sz, px, py, col, b, al, rol=0.0, zz=1.0):
                    m, c = K.text(tx, sz, col, b); h_, w_ = m.shape; R_ = rot_z(rol)[:2, :2]; pt = np.array([[-w_, -h_], [w_, -h_], [w_, h_], [-w_, h_]], 'float32') / 2 * zz @ R_.T + (px, py); K.ink(m, c, cv2.perspectiveTransform(pt[None].astype('float32'), M)[0], al)
                tk = lambda lg: w('first', 0.6, lg) if j == 0 else 1.0; on_('A first', 78, PW / 2, 90, None, 1.3, a * tk(-0.1)); on_('title', 78, PW / 2, 176, None, 1.3, a * tk(0.2)); ts = K.cue['draft'] if j == 0 else t0 + 0.55; st = float(ease((tau - ts + 0.1) / 0.24)); zz = 1.8 - 0.8 * st
                if st > 0:
                    sr = -0.20 + 0.05 * math.sin(j * 5); on_('DRAFT', 104, PW / 2, 428, K.COR, 1.5, a * st, sr, zz); K.glow(x, y + 130, K.COR, 0.12 * st * a * (1 + 1.6 * math.exp(-max(0, tau - ts) / 0.3)), 150, 70); pp = np.array([(-195, -72), (195, -72), (195, 72), (-195, 72), (-195, -72)], 'float32') * zz @ rot_z(sr)[:2, :2].T + (PW / 2, 434); L = K.lay(); K.line(L, cv2.perspectiveTransform(pp[None].astype('float32'), M)[0], K.COR * 1.6, 7, st * a); K.comp(L)
        if ct > 0:
            sm_ = 1 - 0.36 * end; gs = w('guess', 0.7, 0.0) * (1 - w('field', 0.8, -0.2)); K.cone(1440, -120, 690, 24, 300 * sm_, s.WARM, 0.9 * ct * (1 + 0.03 * math.sin(3 * t))); tq = tau - K.cue['catch'] - 0.6; stop = K.cue['guess'] - 0.5; PER = 1.15; lim = int((stop - K.cue['catch'] - 0.6) / PER); n_ = int(np.clip(tq / PER, 0, lim)); ph = float(np.clip(tq / PER - n_, 0, 1)) if n_ < lim else 0.62
            pile = K.lay()
            for k_ in range(min(n_, 9)): yy = 742 - 5 * k_; dx = 6 * math.sin(k_ * 3.1); [K.poly(pile, [(1440 + sg * 86 * sm_ - 60 + dx, yy), (1440 + sg * 86 * sm_ + 60 + dx, yy), (1440 + sg * 86 * sm_ + 48 + dx, yy - 16), (1440 + sg * 86 * sm_ - 48 + dx, yy - 16)], CRM * 2.0 * (0.7 + 0.05 * k_), ct * (1 - end)) for sg in (-1, 1)]
            K.comp(pile); pr = K.pats(12, 8, 3)
            for who, off in (((n_, 0.0),) if n_ >= lim or ph < 0.72 else ((n_ + 1, 1.0), (n_, 2.0))):
                for j, sg in enumerate((-1, 1)):
                    z = 0.86 * sm_; e = 0.0; a = ct
                    if off == 1.0: e = float(ease((ph - 0.72) / 0.28)); dy, z, a = -70 * (1 - e), z * (0.9 + 0.1 * e), ct * e
                    elif off == 2.0: e = float(ease((ph - 0.72) / 0.28)); dy, z, a = 250 * e, z * (1 - 0.55 * e), ct * (1 - e ** 2)
                    else: dy = 0
                    q = K.q3(1440 + sg * 150 * z, 540 + 40 * end + dy, 270, 330, yaw=0.12 * sg, pit=0.10 + 0.9 * e * (off == 2.0), z=z); pw = pr[(who * 2 + j) % 12]; tex = K.sheet(('s6cc', who % 6, j), 270, 330, lambda d, z_, pw=pw: [d.rectangle([30 * z_, (40 + 34 * i) * z_, (30 + 210 * v) * z_, (56 + 34 * i) * z_], fill=220) for i, v in enumerate((0.55 + 0.9 * pw[0, 0], 0.35 + 0.9 * pw[1, 0], 0.2 + 0.8 * pw[0, 1]))], ink=K.INK * 1.2, tone=1.35, seed=80 + j, rad=8, col=CRM); K.shade(q, 0.6 * a); K.put(tex, q, 1.0, a); c_ = q.mean(0); K.words('AB'[j], 110, c_[0], c_[1] + 55 * z, K.INK, 1.2, a * (1 - 0.6 * gs * j), z=z)
                    if off == 0 and n_ < lim: rp = float(np.clip((ph / 0.72) * 2 - j, 0, 1)); rl = float(np.clip(min(rp, 1 - rp) * 6, 0, 1)); K.glow(c_[0] - 90 * z + 180 * z * ((rp * 3) % 1), c_[1] - (120 - 34 * int(rp * 2.99)) * z, s.WARM, 0.55 * rl * ct, 52, 26)
                    if j and gs > 0: K.words('later?', 62, c_[0], c_[1] + 112 * z, K.ICE, 1.6, gs * (0.75 + 0.25 * math.sin(5 * t)), z=z, rol=-0.06)
            K.lab(1440, 800, 'ONE READER: THE AI', s.WARM, w('reader', 0.4, -0.3) * (1 - w('field', 0.4, -0.3)), 34); K.lab(1440, 800, 'ONE FIELD, THREE WEEKS OF PAPERS', s.WARM, w('field', 0.5), 34)
        return K.end()

    def k_secondlight(s, cfg, u, tau, t):
        """Seven sealed guesses in the order they were tested: held, failed, failed, held; held, failed, held. Then 133 pairs in two loose piles: one light has read them, and a second, only faint, is still to come. The pairs, the key and the labels are laid open, and one pair is turned to the viewer."""
        K = s._K84(s, cfg, u, tau, t, (0, 0, 1000, 880)); w = K.w; tb = w('next', 0.9, -0.4); ev = w('every', 0.9, -0.4); so = w('sort', 0.8, -0.3); CRM = np.array([0.265, 0.205, 0.130], 'float32')
        if tb < 1:
            for i in range(7):
                a = min(1.0, max(0.0, (tau - 0.10 - 0.06 * i) / 0.35)) * (1 - tb); ok = i in (0, 3, 4, 6); on = float(ease((tau - K.cue['four'] - 0.16 * i) / 0.45)); r_, c = (0, i) if i < 4 else (1, i - 4); x = 170 + c * 220; y = 372 + 250 * r_ - 12 * on * ok; g = 1 + 0.25 * on * ok - 0.45 * on * (not ok); K.envelope(x, y, 0.40, 0.0, a, g); L = K.lay()
                if ok: K.line(L, [(x - 28, y + 4), (x - 6, y + 28), (x + 36, y - 24)], K.TEA * 2.0, 9, a * on)
                else: K.line(L, [(x - 21, y - 18), (x + 21, y + 24)], K.COR * 1.1, 6, a * on); K.line(L, [(x + 21, y - 18), (x - 21, y + 24)], K.COR * 1.1, 6, a * on)
                K.comp(L); K.glow(x, y, K.TEA, 0.20 * on * ok * a, 90, 60)
            al = w('four', 0.4, -0.3) * (1 - tb); K.lab(390, 180, '7 GUESSES, WRITTEN FIRST', K.INK * 0.85, al, 30); K.lab(164, 262, 'FIRST LOOK', K.INK * 0.7, al, 26); K.lab(172, 512, 'SECOND LOOK', K.INK * 0.7, al, 26)
        if tb > 0:
            fl = 1 - 0.55 * K.pulse('nothing', 0.8, 0.7); one = tb * fl * (1 - 0.35 * ev); two = w('second', 1.0, -0.2) * (0.34 + 0.08 * math.sin(2.6 * t)); off = 1 - so; K.cone(320, -120, 690, 20, 220, K.TEA, 0.85 * one * off); K.cone(690, -120, 690, 20, 220, s.WARM, two * off * (1 - 0.4 * ev))
            up = w('pairs', 1.5, -1.5); L = K.lay(); st = tb * (1 - ev); sy = 744; n = 133 * up; rj = K.pats(133, 5, 4)
            for i in range(int(math.ceil(n))):
                f = min(1.0, n - i); y = sy - i * 1.95 - 60 * (1 - f)
                for j, x0 in enumerate((362, 648)): dx = 34 * (rj[i, j, 0] - 0.25) + 7 * math.sin(i * 0.11 + j); hw = 104 + 14 * (rj[i, j, 1] - 0.25); lf = (0.62 + 0.5 * (rj[i, j, 2] / 0.4)) * (0.45 + 0.55 * i / 133); K.rect(L, x0 - hw + dx, y - 1.5, x0 + hw + dx, y, (CRM * 1.9 + (K.TEA * 0.26 * one if j == 0 else s.WARM * 0.05)) * lf, st * f)
            if n >= 1:
                yt = sy - n * 1.95
                for j, x0 in enumerate((362, 648)):
                    dx = 7 * math.sin(n * 0.11 + j); K.poly(L, [(x0 - 108 + dx, yt), (x0 + 108 + dx, yt), (x0 + 84 + dx, yt - 46), (x0 - 84 + dx, yt - 46)], CRM * 2.2 + (K.TEA * 0.2 * one if j == 0 else 0), st)
                    for b_, (v, yy) in enumerate(((1.0, 36), (0.6, 24))): K.rect(L, x0 - 70 + dx, yt - yy - 4, x0 - 70 + 130 * v * (0.8 if j else 1) + dx, yt - yy + 2, K.INK * 1.3, st)
            K.comp(L)
            if n >= 1: K.words('A', 54, 362, 600, K.INK, 1.3, st * up); K.words('B', 54, 648, 600, K.INK, 1.3, st * up)
            K.lab(505, 806, '133 PAIRS', K.INK, w('pairs', 0.5, -0.6) * (1 - ev), 34); K.lab(226, 772, 'FIRST READER: THE AI', K.TEA, tb * (1 - ev), 28); K.lab(784, 772, 'SECOND READER: NEXT', s.WARM * 0.85, w('second', 0.5) * (1 - ev), 28)
        if ev > 0:
            tr = [('PAIRS', 'every', 200, K.INK), ('KEY', 'key', 500, K.AMB), ('LABELS', 'labels', 800, K.TEA)]; hid = 1 - so
            for j, (nm, cu, x, col) in enumerate(tr):
                a = w(cu, 0.6, -0.3) * hid
                if a <= 0: continue
                y = 480 + 40 * (1 - a) + 4 * math.sin(0.9 * t + j); W_, H_ = 256, 330; tex = K.sheet('s7card', W_, H_, None, tone=1.45, seed=91, col=CRM)
                if j == 0:
                    for v in range(3): q = K.q3(x + (v - 1) * 16, y + (1 - v) * 14, 220, 310, yaw=0.10, rol=0.05 * (v - 1)); K.shade(q, 0.4 * a); K.put(K.sheet('s7a2', 220, 310, lambda d, z: [d.rectangle([q_ * z for q_ in b], fill=220) for b in ((26, 50, 180, 66), (26, 78, 130, 94), (26, 200, 160, 216), (26, 228, 176, 244))] + [d.line([22 * z, 146 * z, 198 * z, 146 * z], fill=90, width=3)], ink=K.INK * 1.1, tone=1.45, seed=90, col=CRM), q, 0.8 + 0.15 * v, a)
                else:
                    q = K.q3(x, y, W_, H_, yaw=-0.05 * (j - 1)); K.shade(q, 0.4 * a); K.put(tex, q, 1.0, a); rows = ['1 \u00b7 first is B', '2 \u00b7 first is B', '3 \u00b7 first is A'] if j == 1 else ['1 \u00b7 D', '2 \u00b7 A', '3 \u00b7 B', '4 \u00b7 B', '5 \u00b7 B']
                    if j == 1:
                        for i, r_ in enumerate(rows): K.words(r_, 34, x - 102, y - 124 + 56 * i, K.AMB * 0.5 + K.INK * 0.5, 1.35, a, left=True)
                        L = K.lay(); [K.rect(L, x - 100, y + 46 + 40 * i, x + 90 - 20 * (i % 2), y + 54 + 40 * i, K.INK * (0.55 - 0.15 * i), a) for i in range(3)]; K.comp(L)
                    else:
                        for i, r_ in enumerate(rows): c_ = {'D': K.VIO, 'A': K.TEA, 'B': K.TEA}[r_[-1]]; K.words(r_, 40, x - 62, y - 128 + 56 * i, np.asarray(c_) * 0.5 + K.INK * 0.5, 1.35, a, left=True)
                K.glow(x, y, col, 0.07 * a, 130, 150); K.lab(x, 676, nm, col, a, 34)
        if so > 0:
            for j, sg in enumerate((-1, 1)): z = 0.7 + 0.3 * K.sp(so); q = K.q3(500 + sg * 205, 460, 350, 440, yaw=0.10 * sg + 0.03 * math.sin(0.7 * t + j), pit=-0.04, z=z); tex = K.sheet(('s7f2', j), 350, 440, lambda d, z_, j=j: [d.rectangle([38 * z_, (60 + 44 * i) * z_, (38 + 274 * v) * z_, (82 + 44 * i) * z_], fill=235) for i, v in enumerate(((0.9, 0.7, 0.4), (0.7, 0.92, 0.38))[j])], ink=K.INK * 1.25, tone=1.45, seed=95 + j, rad=10, col=CRM); K.shade(q, 0.55 * so); K.put(tex, q, 1.0, so); c_ = q.mean(0); K.words('AB'[j], 150, c_[0], c_[1] + 95, K.TEA * 0.6 + K.INK * 0.4, 1.4, so, z=z)
            K.glow(500, 470, s.WARM, 0.06 * so, 320, 200); K.lab(500, 760, 'WHICH CLAIMS MORE?', K.INK, w('you', 0.4, -0.5), 38)
        return K.end(last=True)
    # <<< new_kinds_idea84.py
    # >>> new_kinds_epic1227r.py
    # ---- Epic result of 27 Dec 2026, remade 30 Dec: "a new law for quantum entropy". Eight pictures made for it on a sheet of light of their own.
    # The one idea they share: A LAW IS A ROD OF LIGHT. Ice = the old law of 1973, gold = the physicists', violet = the AI's, teal = the classical laws, coral = conditions and penalties.
    # Places are pixels (1920 x 1080); every entry has c [960, 540], R 540.
    class _E27:
        T = {}; N8 = None
        ICE = np.array([0.66, 0.86, 1.0], 'float32'); GOLD = np.array([1.0, 0.70, 0.28], 'float32'); VIO = np.array([0.62, 0.42, 1.0], 'float32'); COR = np.array([1.0, 0.42, 0.30], 'float32'); TEA = np.array([0.22, 0.92, 0.74], 'float32'); WHT = np.array([0.95, 0.97, 1.0], 'float32')
        LICE = np.array([0.80, 0.92, 1.0]); LGOLD = np.array([1.0, 0.80, 0.46]); LVIO = np.array([0.80, 0.70, 1.0]); LCOR = np.array([1.0, 0.62, 0.50]); LTEA = np.array([0.45, 0.95, 0.82]); LGRY = np.array([0.62, 0.70, 0.76])
        def __init__(k, s, cfg, u, tau, t, box=(0, 40, 1920, 880)):
            k.s, k.cfg, k.tau, k.t, k.cue = s, cfg, tau, t, cfg['T']; k.box = box; k.D = tau / max(u, 1e-6); k.th = bool(cfg.get('thumb')); k.ef = 70
            k.C = np.zeros((1080, 1920, 3), 'float32'); k.G = np.zeros((135, 240, 3), 'float32'); s.lab = []; s.lsz = 28; s.lmap = {}; k.b0 = None; k.sx = None
            if k.N8 is None: yy, xx = np.mgrid[0:135, 0:240].astype('float32'); type(k).N8 = (xx * 8 + 4, yy * 8 + 4)
        # -- time
        def w(k, key, dur=0.8, lag=0.0): return float(ease((k.tau - (k.cue[key] if isinstance(key, str) else key) - lag) / dur))      # starts on the word
        def to(k, key, dur=0.8, lag=0.0): return float(ease((k.tau - (k.cue[key] if isinstance(key, str) else key) - lag + dur) / dur))      # is there on the word
        def ping(k, key, up=0.15, down=0.9): q = k.tau - (k.cue[key] if isinstance(key, str) else key); return float(np.clip((q + up) / up, 0, 1) * np.exp(-max(0.0, q) / down))
        @staticmethod
        def sp(x): x = np.clip(x, 0, 1); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
        @staticmethod
        def mix(a, b, f): return a + (b - a) * f
        # -- camera: place, height of the horizon on the screen, focal length
        def cam(k, x, y, z, cx, hz, f): k.cm = (x, y, z, cx, hz, f)
        def px(k, P):
            P = np.atleast_2d(np.asarray(P, 'float32')); x, y, z, cx, hz, f = k.cm; d = np.maximum(P[:, 2] - z, 0.05); return np.stack([cx + f * (P[:, 0] - x) / d, hz - f * (P[:, 1] - y) / d], 1), f / d
        # -- soft light, kept on a coarse sheet
        def glow(k, x, y, col, b, sx, sy=None):
            if b < 0.002: return
            sy = sy or sx; X, Y = k.N8; i0, i1 = [int(np.clip((x + q * 3.2 * sx) / 8, 0, 240)) for q in (-1, 1)]; j0, j1 = [int(np.clip((y + q * 3.2 * sy) / 8, 0, 135)) for q in (-1, 1)]; i1 += 1; j1 += 1; g = np.exp(-((X[j0:j1, i0:i1] - x) / sx) ** 2 / 2 - ((Y[j0:j1, i0:i1] - y) / sy) ** 2 / 2); k.G[j0:j1, i0:i1] += np.clip(g - 0.006, 0, 1)[..., None] * (np.asarray(col, 'float32') * b)
        def seg8(k, a, b, col, br, sig):                       # soft light all along a line
            if br < 0.002: return
            X, Y = k.N8; a = np.asarray(a, 'float32'); d = np.asarray(b, 'float32') - a; L2 = max(1e-3, float(d @ d)); f = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L2, 0, 1); r2 = (X - a[0] - f * d[0]) ** 2 + (Y - a[1] - f * d[1]) ** 2; k.G += np.clip(np.exp(-r2 / (2 * sig * sig)) - 0.006, 0, 1)[..., None] * (np.asarray(col, 'float32') * br)
        # -- fine grains, added straight to the sheet
        def dots(k, x, y, col, b=1.0, S=1.0):
            x = np.ascontiguousarray(np.atleast_1d(np.asarray(x, 'float32'))); m = len(x); y = np.ascontiguousarray(np.broadcast_to(np.asarray(y, 'float32'), (m,))); S = np.ascontiguousarray(np.broadcast_to(np.asarray(S, 'float32'), (m,))); col = np.asarray(col, 'float32'); c = np.ascontiguousarray(((col if col.ndim == 2 else col[None]) * np.broadcast_to(np.asarray(b, 'float32'), (m,))[:, None]).astype('float32')); LIB.splat(fp(k.C), W, H, m, fp(x), fp(y), fp(S), fp(c))
        def line(k, pts, col, b=1.0, S=1.0, upto=1.0, frm=0.0, dash=0.0, taper=0.0, run=None):
            """An even line through pixel places. b = its brightness at the middle; run = (place 0 to 1, width, extra) of a pulse travelling along it."""
            p = np.asarray(pts, 'float32'); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; L = d[-1]
            if L < 1 or upto <= frm: return
            st = 0.6 * max(S, 0.8); m = max(2, int(L / st)); f = (np.arange(m) + 0.5) / m; x = np.interp(f * L, d, p[:, 0]); y = np.interp(f * L, d, p[:, 1]); a = np.clip((upto - f) * L / 4, 0, 1) * np.clip((f - frm) * L / 4 + (frm <= 0), 0, 1)
            if dash: a = a * np.clip((np.abs((f * L / dash) % 2 - 1) - 0.42) * 6, 0, 1)
            if taper: a = a * np.clip(np.minimum(f, 1 - f) / taper, 0, 1)
            if run is not None: a = a * (1 + run[2] * np.exp(-((f - run[0]) / run[1]) ** 2))
            on = a > 0.004; k.dots(x[on], y[on], col, a[on] * b * st * 2.5066 * S, S)
        # -- the rod: a glass tube with a line of light in it
        def rod(k, a, b, r, col, lit=1.0, glass=0.35, f0=0.0, f1=1.0, halo=1.0, shine=None, al=1.0, caps=True):
            """a, b = its ends; r = its half width; f0 to f1 = the stretch that is lit; shine = (place, width, extra)."""
            if al < 0.004: return
            a = np.asarray(a, 'float32'); b = np.asarray(b, 'float32'); d = b - a; L = max(1.0, float(np.hypot(*d))); n = d / L; q = r * 4.5 + 3; x0, x1 = int(max(0, min(a[0], b[0]) - q)), int(min(1920, max(a[0], b[0]) + q + 1)); y0, y1 = int(max(0, min(a[1], b[1]) - q)), int(min(900, max(a[1], b[1]) + q + 1))
            if x1 <= x0 or y1 <= y0: return
            Y, X = np.mgrid[y0:y1, x0:x1].astype('float32'); X += 0.5; Y += 0.5; s_ = (X - a[0]) * n[0] + (Y - a[1]) * n[1]; v = -(X - a[0]) * n[1] + (Y - a[1]) * n[0]; o = np.maximum(np.maximum(-s_, s_ - L), 0); D_ = np.sqrt(v * v + o * o) / r; f = s_ / L; col = np.asarray(col, 'float32')
            on = np.clip((f1 * L - s_) / (1.2 * r) + 0.5, 0, 1) * np.clip((s_ - f0 * L) / (1.2 * r) + 0.5, 0, 1) if f1 > f0 else 0 * f
            if shine is not None: on = on * (1 + shine[2] * np.exp(-((f - shine[0]) / shine[1]) ** 2))
            aa = max(0.8 / r, 0.05); ins = np.clip((1 - D_) / aa + 0.5, 0, 1); rim = ins * np.clip((D_ - 0.62) / 0.38, 0, 1) ** 2; hi = np.exp(-((v / r + 0.45) / 0.16) ** 2) * ins * (o < 1)
            core = np.exp(-(D_ / 0.36) ** 2); body = np.exp(-(D_ / 0.95) ** 2) * 0.55 + np.exp(-D_ / 1.15) * 0.16 * np.clip((4.4 - D_) / 1.5, 0, 1)
            out = (col[None, None] * ((body * 1.15 + rim * 0.25) * on * lit + (rim * 0.9 + 0.07 * ins) * glass)[..., None] + (col * 0.35 + 0.65)[None, None] * ((core * 1.5) * on * lit + hi * (0.55 * glass))[..., None])
            if caps: cp_ = ins * (np.exp(-((s_ - 1.4 * r) / (0.35 * r)) ** 2) + np.exp(-((L - s_ - 1.4 * r) / (0.35 * r)) ** 2)); out = out + (col * 0.5 + 0.3)[None, None] * (cp_ * 0.30 * glass / 0.35)[..., None]
            k.C[y0:y1, x0:x1] += out * al
            if halo > 0 and lit > 0 and f1 > f0: A_, B_ = a + d * f0, a + d * f1; k.seg8(A_, B_, col, 0.16 * lit * halo * al, 26 + 2.2 * r); k.seg8(A_, B_, col, 0.055 * lit * halo * al, 80 + 4 * r)
        # -- the orb: one quantum system, a ball of glass with slow light in it
        def orb(k, x, y, r, col, lit=1.0, al=1.0, ph=0.0, blur=0.0, cover=0.72, still=0.0, rimc=None):
            """lit = the light inside; blur = 0 to 1, how uncertain it looks; still = 0 to 1, the light inside stops moving."""
            if al < 0.004 or r < 1.2: return
            if r < 7: k.dots([x], [y], col, 1.5 * lit * al * 6.28 * (0.5 * r) ** 2, 0.5 * r); return
            q = r * (1.12 + 0.5 * blur) + 2; x0, x1, y0, y1 = int(max(0, x - q)), int(min(1920, x + q + 1)), int(max(0, y - q)), int(min(900, y + q + 1))
            if x1 <= x0 or y1 <= y0: return
            Y, X = np.mgrid[y0:y1, x0:x1].astype('float32'); X = (X + 0.5 - x) / r; Y = (Y + 0.5 - y) / r; d2 = X * X + Y * Y; d = np.sqrt(d2)
            if blur > 0: d = d * (1 + 0.10 * blur * np.sin(3 * np.arctan2(Y, X) + 2.1 * k.t + ph)); d2 = d * d
            aa = 1.0 / r + 0.45 * blur; ins = np.clip((1 - d) / aa + 0.5, 0, 1); z = np.sqrt(np.clip(1 - d2, 0, 1)); nz = k.noise(512, 512, 90, 11); tt = k.t * (1 - still) + 3.0 * still
            u1 = ((X * (0.55 + 0.3 * z) * 150 + 256 + 26 * tt + 170 * ph) % 512).astype(int); v1 = ((Y * (0.55 + 0.3 * z) * 150 + 256 + 40 * np.sin(0.3 * tt + ph)) % 512).astype(int); u2 = ((X * 210 - 19 * tt + 90 * ph + 100) % 512).astype(int); v2 = ((Y * 210 + 13 * tt + 300) % 512).astype(int)
            sw = np.clip(1.9 * nz[v1, u1] * nz[v2, u2] * 1.7 - 0.25, 0, 1.6) * (1 - 0.45 * blur) + 0.3 * blur; col = np.asarray(col, 'float32'); rc = col * 0.55 + 0.35 if rimc is None else rimc
            fr_ = np.clip(d, 0, 1) ** 5 * ins; lo = np.clip(Y * 0.75 + X * 0.35 + 0.1, 0, 1) * z ** 0.6; hl = np.exp(-(((X + 0.38) * 0.9 + (Y + 0.46) * 0.5) / 0.20) ** 2 - ((-(X + 0.38) * 0.5 + (Y + 0.46) * 0.9) / 0.11) ** 2)
            out = col[None, None] * ((0.04 + 0.95 * lit * sw * z ** 0.8 * (0.35 + 0.65 * np.clip(d / 0.75, 0, 1) ** 2) + 0.12 * lit * np.exp(-(d / 0.5) ** 2) + 0.42 * lo * (0.35 + 0.65 * lit)) * ins)[..., None] + rc[None, None] * (0.62 * fr_ * (0.45 + 0.55 * lit) * (1 - 0.7 * blur))[..., None] + 0.95 * ((1 - 0.8 * blur) * hl * ins)[..., None]
            c = k.C[y0:y1, x0:x1]; c *= 1 - (cover * al * ins)[..., None]; c += out * al
            k.glow(x, y, col, 0.20 * lit * al, r * 1.5)
        def noise(k, w, h, cell, seed):                         # cloudy texture that repeats without a seam, 0 to 1
            key = ('n', w, h, cell, seed)
            if key not in k.T:
                rs = np.random.RandomState(seed); a = np.zeros((h, w), 'float32'); tot = 0
                for o in range(4):
                    c = max(2, int(round(w / (cell / 2 ** o)))); r_ = max(2, int(round(h / (cell / 2 ** o)))); g = rs.rand(r_, c).astype('float32'); g = np.pad(g, 3, mode='wrap'); G_ = cv2.resize(g, ((c + 6) * w // c, (r_ + 6) * h // r_), interpolation=cv2.INTER_CUBIC); ox, oy = 3 * w // c, 3 * h // r_; a += G_[oy:oy + h, ox:ox + w] * 0.55 ** o; tot += 0.55 ** o
                k.T[key] = np.clip((a / tot - 0.5) * 2.1 + 0.5, 0, 1)
            return k.T[key]
        # -- flat things: a texture (light already times cover, cover) laid on four corners
        def mask(k, w, h, draw): im = Image.new('L', (w * 2, h * 2), 0); draw(ImageDraw.Draw(im), 2); return np.asarray(im.resize((w, h), Image.LANCZOS), 'float32') / 255
        def put(k, tex, q, gain=1.0, al=1.0, cover=1.0):
            if al < 0.004: return
            q = np.asarray(q, 'float32'); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (1920, 900))
            if x1 <= x0 or y1 <= y0: return
            h, w = tex.shape[:2]; M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'float32'), (q - np.array([x0, y0], 'float32')).astype('float32')); o = cv2.warpPerspective(tex, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR); c = k.C[y0:y1, x0:x1]; c *= 1 - o[..., 3:4] * (al * cover); c += o[..., :3] * (np.asarray(gain, 'float32') * al)
        def sheet(k, key, w, h, rows, seed=1, tint=(0.10, 0.17, 0.21), inkc=(0.62, 0.86, 0.95), cover=0.80, title=True):
            """A page of proof on glass: short lines of marks, a lit rim."""
            key = ('s', key, w, h, rows, seed)
            if key not in k.T:
                rs = np.random.RandomState(seed); m = k.mask(w, h, lambda d, z: d.rounded_rectangle([z, z, (w - 1) * z, (h - 1) * z], radius=5 * z, fill=255)); e = m - k.mask(w, h, lambda d, z: d.rounded_rectangle([3.4 * z, 3.4 * z, (w - 3.4) * z, (h - 3.4) * z], radius=4 * z, fill=255)); L = []; mg = w * 0.13; lh = (h * 0.86) / rows
                for r_ in range(rows):
                    q = mg + (rs.randint(0, 3) * w * 0.05 if r_ else 0); y = h * 0.07 + r_ * lh; end = w - mg - rs.rand() * w * 0.28
                    while q < end: l = rs.uniform(0.05, 0.20) * w; L.append((q, y, min(end, q + l), y + max(1.6, lh * 0.30))); q += l + 0.035 * w
                ink = k.mask(w, h, lambda d, z: [d.rounded_rectangle([a * z, b * z, max(a + 1, c_) * z, d_ * z], radius=z, fill=255) for a, b, c_, d_ in L]); yy = np.linspace(0, 1, h, dtype='float32')[:, None]
                rgb = np.asarray(tint, 'float32')[None, None] * ((1.25 - 0.6 * yy) * (0.85 + 0.3 * k.noise(512, 512, 60, 4)[:h, :w] if h <= 512 and w <= 512 else 1.0))[..., None] + np.clip(e, 0, 1)[..., None] * np.array([0.34, 0.48, 0.54], 'float32') + ink[..., None] * np.asarray(inkc, 'float32') * 0.75; k.T[key] = np.dstack([rgb * m[..., None], m * cover]).astype('float32')
            return k.T[key]
        def text(k, txt, sz):                                  # words as a mask, to be laid into the picture itself
            key = ('t', txt, sz)
            if key not in k.T: f = k.s.serif(sz * 2); w = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(txt, font=f) / 2) + 10; h = int(sz * 1.5); k.T[key] = k.mask(w, h, lambda d, z: d.text((5 * z, 0), txt, font=f, fill=255))
            return k.T[key]
        def ink(k, txt, x, y, sz, col, b=1.0):
            if b < 0.004: return
            m = k.text(txt, sz); h, w = m.shape; k.put(np.dstack([m[..., None] * np.asarray(col, 'float32'), m * 0]).astype('float32'), [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], b)
        def dim(k, a): k.C *= a; k.G *= a; k.s.lab = [q[:5] + (q[5] * a,) for q in k.s.lab]
        def lab(k, x, y, txt, col, a=1.0, size=None):          # x = its middle, y = its top
            k.s.lab.append(((x - 960) / 540, (540 - y) / 540, 0.0, txt, np.clip(np.asarray(col, 'float32'), 0, 1), float(np.clip(a, 0, 1))))
            if size: k.s.lmap[txt] = size
        def base(k, x, y, col, b, S=1.0):                       # the grains that travel on into the next picture
            m = min(len(x), k.s.N); k.b0 = (x[:m], y[:m], (np.broadcast_to(np.asarray(col, 'float32'), (len(x), 3)) * np.broadcast_to(np.asarray(b, 'float32'), (len(x),))[:, None])[:m], np.broadcast_to(np.asarray(S, 'float32'), (len(x),))[:m])
        def end(k, fade=0.45):
            """Hands the sheet over as grains. It fades out above the caption band, at the sides of its box, and in the last moments of the scene."""
            s = k.s; f = 1.0 if (k.th or not fade) else float(np.clip((k.D - k.tau) / fade, 0, 1)); x0, y0, x1, y1 = k.box; s.lab = [] if k.th else [q[:5] + (q[5] * f,) for q in s.lab]
            Y = np.arange(1080, dtype='float32') + 0.5; X = np.arange(1920, dtype='float32') + 0.5; ey = np.clip((872 - Y) / 44, 0, 1) * np.clip((Y - y0) / 50, 0, 1); ey = np.ones(1080, 'float32') if k.th else ey; ex = (np.clip((X - x0) / k.ef, 0, 1) ** 1.5 if x0 > 0 else 1.0) * (np.clip((x1 - X) / 70, 0, 1) if x1 < 1920 else 1.0) * np.ones(1920, 'float32'); C = k.C[:880] * (ey[:880, None] * ex[None] * f)[..., None]; j, i = np.nonzero(C.sum(2) > 0.010); Cp = C[j, i]; xp, yp = X[i], Y[j]
            Xg, Yg = k.N8; Gg = k.G * (np.interp(Yg, Y, ey) * np.interp(Xg, X, ex) * f)[..., None]; on = Gg.sum(2) > 0.0015; xg, yg, cg = Xg[on], Yg[on], Gg[on] * 64.0
            x = np.r_[xp, xg]; y = np.r_[yp, yg]; c = np.concatenate([Cp, cg]).astype('float32'); S_ = np.r_[np.full(len(xp), 0.5, 'float32'), np.full(len(xg), 5.6 / 1.32, 'float32')]
            n, r, g_, P, Cb, Sb = s.base(); q = k.b0
            if k.th:                                            # the little picture beside the words on the thumbnail: 'fit' = the middle of what it shows, and its size
                a_, b_, z_ = k.cfg.get('fit', [960, 600, 0.8]); x = 1480 + (x - a_) * z_; y = 560 + (y - b_) * z_; c = c * z_ ** 2; S_ = np.r_[np.full(len(xp), 0.62, 'float32'), np.full(len(xg), 5.6 * z_ / 1.04, 'float32')]; s.more = (np.stack([(x - 1480) / 330, (560 - y) / 330, 0 * x], 1).astype('float32'), c, S_); return P, Cb, Sb, 0.0, 0.0
            s.more = (np.stack([(x - 960) / 540, (540 - y) / 540, 0 * x], 1).astype('float32'), c, S_)
            if q is not None: m = len(q[0]); P[:m, 0] = (q[0] - 960) / 540; P[:m, 1] = (540 - q[1]) / 540; Cb[:m] = q[2] * (np.interp(q[1], Y, ey) * np.interp(q[0], X, ex) * f)[:, None]; Sb[:m] = q[3] / 1.32
            return P, Cb, Sb, 0.0, 0.0
        def motes(k, x0, y0, x1, y1, col, b=0.5, m=1600):      # quiet dust in the air of a picture
            r = k.s.rnd[:m]; t = k.t; x = x0 + ((r[:, 0] + t * 0.004 * (0.4 + r[:, 2])) % 1) * (x1 - x0); y = y0 + ((r[:, 1] - t * 0.006 * (0.3 + r[:, 3])) % 1) * (y1 - y0); e = np.clip(np.minimum(x - x0, x1 - x) / 90, 0, 1) * np.clip(np.minimum(y - y0, y1 - y) / 80, 0, 1); k.base(x, y, col, b * 1.5 * e * (0.25 + 1.6 * r[:, 4] ** 3) * (0.7 + 0.3 * np.sin(1.3 * t + 40 * r[:, 2])), 0.7 + 0.8 * r[:, 4] ** 4)

    def _e27pages(s, k, n, hit, g=1.0, al=1.0, rail=1.9):
        """Pages of proof leaning on the old law: no two quite alike in width, height, tilt and shade. hit = when each one comes to rest."""
        rs = np.random.RandomState(27); tau = k.tau
        for j in range(n):
            v = rs.uniform(-1, 1, 7); X = (j - (n - 1) / 2) * 0.56 + 0.05 * v[0]; hw = 0.205 + 0.032 * v[1]; FZ = -1.0 + 0.17 * v[2]; full = math.atan2(-FZ, rail); L = rail / math.cos(full) + 0.20 + 0.15 * v[3]; slip = 0.035 * v[4]; q = tau - hit[j]; a0 = -0.10 - 0.025 * (1 + v[5])
            e = np.clip((q + 0.75) / 0.75, 0, 1) ** 2.2; bn = 0.035 * math.exp(-max(0, q) * 5) * abs(math.sin(max(0, q) * 13)) if q > 0 else 0; an = a0 + (full - a0) * e - bn; up = float(ease((tau + 0.6 - 0.09 * abs(j - (n - 1) / 2)) / 0.9)) if hit[j] > 0 else 1.0; y1, z1 = L * math.cos(an), FZ + L * math.sin(an); rise = (1 - up) * -0.8
            Q, _ = k.px([(X + slip - hw, y1 + rise, z1), (X + slip + hw, y1 + rise, z1), (X + hw, rise, FZ), (X - hw, rise, FZ)]); near = math.exp(-((an - full) / 0.12) ** 2); fl = math.exp(-max(0, q) / 0.35) * (q > 0); tint = [(0.10, 0.17, 0.21), (0.08, 0.15, 0.22), (0.12, 0.18, 0.19), (0.11, 0.14, 0.23)][j % 4]
            k.put(k.sheet('pf%d' % (j % 4), 120, 420, (24, 19, 27, 22, 17)[j % 5], seed=20 + j, tint=tint), Q, ((0.62 + 0.55 * near) + 0.8 * fl) * g * (1 + 0.16 * v[6]), up * al, 0.85); ct, _ = k.px([(X, rail + 0.02, 0.0)]); k.glow(ct[0, 0], ct[0, 1], k.ICE, (0.13 * near + 0.45 * fl) * al, 26 + 20 * fl); fx, _ = k.px([(X, 0, FZ)]); k.glow(fx[0, 0], fx[0, 1], k.ICE, 0.07 * near * al, 40, 9)

    def k_onerail(s, cfg, u, tau, t):
        """Every proof leans on one law: pages of proof tip over one after another and come to rest on a single rod of light (1973). A second rod is let go by its strings and hangs free; then a third."""
        k = s._E27(s, cfg, u, tau, t, (0, 326, 1920, 880)); T = k.cue; mix = k.mix; back = k.to('company', 2.0, 0.4); k.cam(0.25 * math.sin(0.12 * t) + mix(-0.5, 0.0, back), 2.6, mix(-6.7, -8.5, back), 960, mix(430, 482, back), 1000)
        n, RY = (9 if k.th else 19), 1.9; hl_ = 2.95 if k.th else 5.75
        if k.th: k.cam(0, 2.9, -6.5, 960, 300, 1040)
        hit = 1.0 + (np.random.RandomState(5).permutation(n) + 0.5) / n * (T['law'] - 1.0) - (99 if k.th else 0)
        # the floor, wet with the light of the law
        k.glow(960, 800, k.ICE, 0 if k.th else 0.06 + 0.05 * k.to('law', 1.5), 640, 40)
        A, B = k.px([(-hl_, RY, 0.03), (hl_, RY, 0.03)])[0]; held = float(np.mean(np.clip((tau - hit) / 0.3, 0, 1))); one = k.ping('law', 0.3, 1.2) + 0.7 * k.ping('y73', 0.3, 1.0)
        k.rod(A, B, 9.5 * 7.6 / -k.cm[2] * (1.2 if k.th else 1), k.ICE, 0.45 + 0.75 * held + 0.55 * one, shine=((0.13 * t) % 1.3 - 0.15, 0.05, 0.5))
        s._e27pages(k, n, hit, 1 - 0.42 * back * (not k.th))
        k.line([A, B], k.ICE * 0.4 + 0.6, 0.55 * (0.4 + 0.6 * held), 1.6)                                   # the law still shows through the glass
        k.lab(960, k.px([(0, RY, 0)])[0][0, 1] - 92, 'ONE LAW, 1973', k.LICE, k.to('y73', 0.4) * (1 - k.w('company', 0.6, -0.5)), 34); k.lab(1772, B[1] - 16, '1973', k.LICE, k.w('company', 0.8), 34)
        # the new law on its strings, and the letting go
        go = [T['strings'] - 0.15 + 0.32 * j for j in range(4)]; come = k.sp((tau - T['company'] + 0.5) / 1.5) if tau > T['company'] - 0.5 else 0.0; free = np.mean([np.clip((tau - g) / 0.25, 0, 1) for g in go]); ga = float(np.clip((tau - T['company'] + 0.5) / 0.7, 0, 1)); NY = 2.72 + 0.32 * float(ease((tau - go[3]) / 0.7)) + 0.03 * math.sin(1.1 * t) - 0.9 * (1 - come)
        a1, b1 = k.px([(-5.3, NY, 0.6), (-0.45, NY, 0.6)] if not k.th else [(-2.95, 3.02, 0), (-0.16, 3.02, 0)])[0]
        if ga > 0:
            for j, g in enumerate(go):
                px_ = a1 + (b1 - a1) * (0.10 + 0.267 * j); q = tau - g; gy = k.px([(0, 0, 0.6)])[0][0, 1]; m = np.linspace(0, 1, 60)
                if q < 0: xs = px_[0] + 2.0 * np.sin(m * 9 + 3 * t + j) * np.sin(np.pi * m); ys = px_[1] + 8 + (gy - px_[1] - 8) * m; k.line(np.c_[xs, ys], k.COR * 0.8 + 0.2, 1.5 * ga, 1.7)
                elif q < 1.1: drop = 520 * q * q; curl = min(1.0, q * 3); xs = px_[0] + (30 * curl * np.sin(m * 11 + 9 * q)) * (1 - m) ** 0.7; ys = px_[1] + 8 + (gy - px_[1] - 8) * (m + (1 - m) * min(1, drop / 330)); k.line(np.c_[xs, ys], k.COR * 0.8 + 0.2, 1.7 * (1 - q / 1.1), 1.7); k.glow(px_[0], px_[1], k.WHT, 0.5 * math.exp(-q / 0.12), 20)
            k.rod(a1, b1, 9, k.GOLD, 0.75 + 0.5 * free + 0.6 * k.ping('att', 0.2, 0.7), al=ga, shine=((0.17 * t + 0.4) % 1.3 - 0.15, 0.08, 0.5))
        tw = k.to('twice', 0.25); fill = float(ease((tau - T['twice'] + 0.1) / (T['apart'] - T['twice'] - 0.1))); vy = 3.04 + 0.03 * math.sin(1.1 * t + 2); a2, b2 = k.px([(0.45, vy, 0.6), (5.3, vy, 0.6)] if not k.th else [(0.16, 3.02, 0), (2.95, 3.02, 0)])[0]
        if tw > 0: k.rod(a2, b2, 9, k.VIO, 1.3, f1=fill, al=tw, shine=((0.17 * t) % 1.3 - 0.15, 0.08, 0.5)); hx = a2 + (b2 - a2) * fill; k.glow(hx[0], hx[1], k.WHT, 0.5 * tw * (1 - k.w('apart', 0.5)), 26)
        # who found them: three lights for the three physicists, one for the AI
        for j in range(0 if k.th else 3):
            q = np.clip((tau - T['three'] + 0.75 - 0.18 * j) / 0.75, 0, 1); p = a1 + (b1 - a1) * (0.36 + 0.14 * j)
            if q > 0: k.orb(p[0], p[1] - 34 - 5 * (1 - q) - 60 * (1 - k.sp(q)), 25, k.GOLD, 1.5, q, ph=j)
        q = np.clip((tau - T['ai'] + 0.6) / 0.7, 0, 1); p = a2 + (b2 - a2) * 0.5
        if q > 0: k.orb(p[0], p[1] - 34 - 60 * (1 - k.sp(q)), 25, k.VIO, 1.7, q, ph=5)
        k.lab((a1[0] + b1[0]) / 2, a1[1] + 24, 'THREE PHYSICISTS', k.LGOLD, k.to('three', 0.4)); k.lab((a2[0] + b2[0]) / 2, a2[1] + 24, 'AN AI', k.LVIO, k.to('ai', 0.4))
        k.motes(0, 340, 1920, 850, k.ICE * 0.6, 0.5); return k.end()

    def k_morecompany(s, cfg, u, tau, t):
        """What A shares, seen as strands of light. With B and C together it is never less than with B alone: C comes back three times, and the strands never get fewer. Then a tangle is pulled straight into one rod, the old law, and every other general rule grows out of it."""
        k = s._E27(s, cfg, u, tau, t, (0, 60, 1000, 880)); T = k.cue; mix = k.mix; away = k.w('quantum', 1.2, -0.3); PA, PB, PC0 = np.array([205., 390.]), np.array([640., 262.]), np.array([720., 560.])
        # three visits of C after "more company": how many strands it adds (2, 0, 4 on the drawing; never fewer than none)
        vis = [(-9, 3), (T['more'] - 0.1, 2), (T['cannot'] - 0.1, 0), (T['fewer'] - 0.2, 4)]; cur = max(j for j, v in enumerate(vis) if tau >= v[0]); add = vis[cur][1]; q = tau - vis[cur][0]
        cin = (float(np.clip((tau - T['c'] + 0.3) / 0.5, 0, 1)) if cur == 0 else k.sp(q / 0.7)); only = k.to('alone', 0.5) * (1 - k.w('more', 0.3, -0.2)); cin_ = cin * (1 - only) if cur == 0 else cin * (1.0 if cur == 3 else 1 - float(ease((tau - vis[cur + 1][0] + 0.35) / 0.35)))
        PC = PC0 + np.array([190., 60.]) * (1 - cin_) + np.array([5 * math.sin(0.9 * t), 6 * math.cos(0.7 * t)]); PB = PB + np.array([5 * math.cos(0.8 * t), 5 * math.sin(0.6 * t)]); PA = PA + np.array([4 * math.sin(0.5 * t), 5 * math.cos(0.9 * t)])
        g = 1 - away
        op = float(ease((tau - 0.1) / 0.9)) * (1 - k.w('take', 0.9, 0.3))                                   # the old law itself, as the last picture left it
        if op > 0.004: k.rod((90, 440), (920, 440), 11, k.ICE, 1.1 + 0.9 * k.ping('strong', 0.3, 0.9), al=op, shine=((0.22 * tau + 0.1) % 1.3 - 0.15, 0.08, 0.9)); k.glow(505, 470, k.ICE, 0.06 * op, 420, 60); k.lab(505, 366, '1973', k.LICE, op, 44)
        if g > 0.004:
            la, lb, lc = k.to('a', 0.35), k.to('b', 0.35), k.to('c', 0.35); sb = k.to('what', 0.3) * 0.25 + 0.75 * k.to('both', 0.7, 0.3); both = k.to('both', 0.6, 0.4) * (1 - only) if cur == 0 else cin_
            def strands(P, Q, m, on, seed, col):
                for j in range(m):
                    a = float(np.clip(on * m - j, 0, 1))
                    if a <= 0: continue
                    d = Q - P; nrm = np.array([-d[1], d[0]]) / np.hypot(*d); b_ = (j - (m - 1) / 2) * 21 + 5 * math.sin(1.1 * t + j * 1.7 + seed); f = np.linspace(0, 1, 50)[:, None]; pts = P + d * f + nrm * (4 * f * (1 - f)) * b_ * 1.35; r0 = 0.15; k.line(pts, col, 0.85 * a * g, 1.5, upto=1.0, taper=0.06, run=((0.33 * t + 0.29 * j + seed) % 1.25 - 0.1, 0.045, 2.6))
            strands(PA, PB, 6, sb, 0.0, k.ICE); cc = vis[cur][1]; strands(PA, PC, cc, cin_ * (k.to('both', 0.9, 0.9) if cur == 0 else float(np.clip((q - 0.35) / 0.4, 0, 1))), 0.4, k.VIO * 0.5 + 0.5)
            # B and C taken together: one soft skin round both
            if both > 0.02:
                m_ = (PB + PC) / 2; d = PC - PB; an = math.atan2(d[1], d[0]); th = np.linspace(0, 2 * np.pi, 160); LL, rr = np.hypot(*d) / 2, 104; xs = np.where(np.cos(th) > 0, LL, -LL) + rr * np.cos(th); ys = rr * np.sin(th); pts = np.c_[m_[0] + xs * math.cos(an) - ys * math.sin(an), m_[1] + xs * math.sin(an) + ys * math.cos(an)]; k.line(np.r_[pts, pts[:1]], k.WHT, 0.42 * both * g, 1.3, dash=9); k.seg8(PB, PC, k.VIO, 0.13 * both * g, 70)
            k.orb(PA[0], PA[1], 84, k.TEA * 0.3 + k.ICE * 0.7, 0.55 + 0.5 * k.ping('a'), la * g, ph=0.0); k.orb(PB[0], PB[1], 66, k.ICE, 0.55 + 0.5 * k.ping('b'), lb * g, ph=1.7); k.orb(PC[0], PC[1], 66, k.VIO * 0.6 + k.ICE * 0.4, 0.55 + 0.5 * k.ping('c'), lc * g * float(np.clip(cin_ * 1.6, 0, 1)), ph=3.1)
            k.ink('A', PA[0], PA[1] + 4, 62, k.WHT, 1.7 * la * g); k.ink('B', PB[0], PB[1] + 4, 52, k.WHT, 1.7 * lb * g); k.ink('C', PC[0], PC[1] + 4, 52, k.WHT, 1.7 * lc * g * float(np.clip(cin_ * 1.6, 0, 1)))
            # the two amounts, one above the other: the upper is never the shorter
            U = 78.0; x0 = 120; top = 6 * sb + (cc * (k.to('bothe', 0.6) if cur == 0 else float(ease((q - 0.35) / 0.5)))); ga = k.to('both', 0.4) * g; gb = k.to('than', 0.4) * g; y1, y2 = 712, 806
            k.rod((x0, y1), (x0 + U * 10, y1), 8, k.VIO * 0.5 + k.ICE * 0.5, 1.1, glass=0.28, f1=top / 10.0, al=ga); k.rod((x0, y2), (x0 + U * 10, y2), 8, k.ICE, 1.1, glass=0.28, f1=0.6 * k.to('alone', 0.7, 0.3), al=gb)
            nv = k.to('never', 0.4) * g; stop = 0.5 + 0.8 * k.ping('never', 0.2, 1.0) + 1.0 * k.ping('fewer', 0.2, 0.9) + 0.7 * k.ping('cannot', 0.2, 0.7); k.line([(x0 + U * 6, y1 - 30), (x0 + U * 6, y2 + 22)], k.COR * 0.5 + 0.5, stop * max(nv * k.to('than', 0.3), gb), 1.6, dash=8)
            k.lab(x0 + 176, y1 - 48, 'A WITH B AND C TOGETHER', k.LVIO, ga, 25); k.lab(x0 + 105, y2 - 48, 'A WITH B ALONE', k.LICE, gb, 25); k.lab(x0 + U * 6 + 175, y2 - 18, 'NEVER LESS THAN THIS', k.LCOR, k.to('alonee', 0.4, 0.3) * g, 25)
            k.lab(785, 118, 'STRANDS: A DRAWING, NOT A COUNT', k.LGRY, k.to('both', 0.6, 1.0) * g, 20)
        # hard to prove: a tangle, pulled straight into one line
        if away > 0:
            pull = float(ease((tau - T['hard'] - 0.45) / (T['prove'] - T['hard'] + 0.25))); f = np.linspace(0, 1, 900); rs = np.random.RandomState(12); x = 90 + 830 * f; y = np.full_like(f, 440.0); tx = np.zeros_like(f); ty = np.zeros_like(f); z = np.zeros_like(f)
            for h in range(3, 17): a, b, c = rs.normal(0, 1, 3) / h ** 0.55; w_ = 2 * np.pi * h * f; ph = rs.rand(3) * 6.28; v = 0.25 * t * (1 if h % 2 else -1); tx += a * np.sin(w_ + ph[0] + v); ty += b * np.sin(w_ + ph[1] - v); z += c * np.sin(w_ + ph[2])
            env = np.clip(np.minimum(f, 1 - f) / 0.12, 0, 1); q1 = (1 - pull); X = mix(x, 505 + tx * 118, q1 * env); Y_ = y + ty * 118 * env * q1; br = (0.75 + 0.35 * np.clip(z, -1.5, 1.5) * q1); ap = away * (1 - k.w('prove', 0.4))
            if ap > 0.01:
                p = np.c_[X, Y_].astype('float32'); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = int(d[-1] / 0.9); e = (np.arange(m) + 0.5) / m * d[-1]; k.dots(np.interp(e, d, p[:, 0]), np.interp(e, d, p[:, 1]), k.ICE, np.interp(e, d, br) * ap * 3.6, 1.7); k.glow(505, 440, k.ICE, 0.16 * ap * q1 + 0.03, 210, 150)
            done = k.to('prove', 0.35, 0.1)
            if done > 0: k.rod((90, 440), (920, 440), 11, k.ICE, 1.25 + 1.0 * k.ping('prove', 0.2, 0.8), al=done, shine=((0.17 * t) % 1.3 - 0.15, 0.07, 0.6)); k.lab(505 + 145 * k.to('every', 0.8), 372 - 246 * k.to('every', 0.8), 'I(A;BC) ≥ I(A;B)', k.LICE, k.to('prove', 0.5, 0.4), 40)
            # the other general rules, all growing out of it
            for j in range(26):
                up = 1 if j % 2 else -1; f0 = (j + 0.5) / 26; st = T['every'] + 0.2 + (T['it2'] - T['every'] - 0.6) * ((j * 7) % 26) / 26; gq = float(ease((tau - st) / 1.0))
                if gq <= 0: continue
                xa = 120 + 770 * f0; ln = (140 + 120 * ((j * 5) % 7) / 6) * (1.0 if up > 0 else 0.80); xb = xa + (f0 - 0.5) * 210 + 16 * math.sin(j * 2.1); m = np.linspace(0, 1, 40); xs = xa + (xb - xa) * m ** 1.6 + 5 * np.sin(0.8 * t + j + 3 * m) * m; ys = 440 + up * (12 + ln * (m - 0.12 * np.sin(np.pi * m))); k.line(np.c_[xs, ys], k.ICE * 0.8 + k.TEA * 0.2, 0.62, 1.25, upto=gq); e_ = int(gq * 39); k.dots([xs[e_]], [ys[e_]], k.ICE, 210, 3.6); k.glow(xs[e_], ys[e_], k.ICE, 0.10, 16)
            k.lab(505, 806, 'EVERY OTHER GENERAL RULE ANYONE KNEW', k.LICE, k.to('followed', 0.5), 25)
        k.motes(20, 130, 980, 850, k.ICE * 0.7, 0.5); return k.end()

    def k_tethered(s, cfg, u, tau, t):
        """The hunt for more laws. For ordinary information rods rise and float free, one (1998) and then without end. For quantum information a rod rises and is caught by its strings: three, one for each condition. Behind it a whole field of them, every one tied down, and one empty outline out of reach."""
        k = s._E27(s, cfg, u, tau, t, (880, 50, 1920, 880)); k.ef = 230; T = k.cue; mix = k.mix; CX = 1440; far = k.to('inf2', 1.6, 1.0); gone = 1 - k.w('inf2', 0.9, -0.5); k.cam(0.12 * math.sin(0.15 * t), mix(2.2, 5.6, far), mix(0.0, -3.6, far), CX, mix(440, 262, far), 900)
        qn = k.to('quantum', 1.2, 0.5); gr = np.array([0.35, 0.55, 0.8]); hz = k.cm[4]; k.glow(CX, hz + 6, gr, 0.05, 420, 22); k.glow(CX, 800, gr, 0.07, 520, 70)
        for zz in (4, 5, 6.5, 9, 13, 20, 34): a, b = k.px([(-9, 0, zz), (9, 0, zz)])[0]; k.line([a, b], gr, 0.10 * min(1, 9 / zz), 1.0, taper=0.2)
        # the hunt: three lamps searching the dark plain, until one of them finds something
        hu = k.to('ordinary', 0.6, 0.3) * (1 - k.w('one', 0.8, 0.0))
        for j in range(3):
            if hu <= 0: break
            zz = 6.0 + 2.2 * j + 0.9 * math.sin(0.9 * tau + 2 * j); xx = (2.3 - 0.25 * j) * math.sin(0.75 * tau + 2.1 * j) * (1 - (0.85 * k.to('one', 1.4) if j == 0 else 0)) - 0.6 * k.to('one', 1.4) * (j == 0); p_, q_ = k.px([(xx, 0, zz), (xx, 0.42, zz)]); k.glow(p_[0, 0], p_[0, 1], k.WHT * 0.5 + k.ICE * 0.5, 0.17 * hu, 0.75 * q_[0], 0.20 * q_[0]); k.orb(p_[1, 0], p_[1, 1], 0.10 * q_[0], k.WHT * 0.6 + k.s.WARM * 0.4, 1.4, hu, ph=j)
        # ordinary information: free rods, then no end of them
        if gone > 0.01:
            sc = mix(1.0, 0.40, qn); ox, oy = mix(1420, 1590, qn), mix(560, 262, qn); al = gone * mix(1.0, 0.62, qn); many = float(np.clip((tau - T['inf'] + 0.1) / (T['many'] - T['inf'] + 0.5), 0, 1)) * 34
            for j in range(33, -1, -1):
                on = k.sp((tau - T['one'] - 0.2) / 1.7) if j == 0 else float(np.clip(many - j + 1, 0, 1)); f = 0.90 ** j; dx = 270 * (1 - f) * sc
                if on <= 0: continue
                y = oy + ((-430 * (1 - f) ** 0.85) + (1 - on) * (250 if j == 0 else 14) + 5 * math.sin(0.9 * t + j)) * sc; hw = 285 * f * sc; k.rod((ox - hw + dx, y), (ox + hw + dx, y), max(1.6, 11 * f * sc), k.TEA, (1.15 if j == 0 else 0.95) * (0.4 + 0.6 * f), al=al * min(1, on * 2), halo=1.0 if j < 6 else 0.4 if j < 14 else 0)
            k.lab(ox, oy + 30, '1998', k.LTEA, k.to('y98', 0.5) * (1 - k.w('quantum', 0.5, -0.2)), 40); k.lab(1640, 290, 'ORDINARY INFORMATION', k.LTEA, k.to('quantum', 0.8, 1.6) * gone, 25); k.lab(CX, 800, 'ORDINARY INFORMATION', k.LTEA, k.to('ordinary', 0.6, 0.4) * (1 - k.w('quantum', 0.5, -0.2)), 25)
        # quantum: the rod of 2004 rises, and its three strings stop it
        def tied(x, z, hw, y, al, strings, lit, pull=0.0, main=False, seed=0.0):
            bob = 0.035 * math.sin(0.9 * t + seed) + pull; a, b = k.px([(x - hw, y + bob, z), (x + hw, y + bob, z)])[0]; sc = k.px([(x, 0, z)])[1][0] / 150.0
            for j, fx in enumerate(strings):
                w_ = lit[j] if isinstance(lit, list) else lit; pt = a + (b - a) * (fx + 1) / 2; pg = k.px([(x + fx * hw * 1.12, 0, z - 0.25)])[0][0]; m = np.linspace(0, 1, 40); sag = (0.0 if pull >= 0 else 1) + 0.6; xs = pt[0] + (pg[0] - pt[0]) * m + sag * 3 * sc * np.sin(np.pi * m) * math.sin(1.3 * t + j + seed); ys = pt[1] + 7 * sc + (pg[1] - pt[1] - 7 * sc) * m
                k.line(np.c_[xs, ys], k.COR * 0.75 + 0.25, (0.65 + 1.1 * w_) * al, max(0.9, 1.7 * sc)); r_ = 9 * sc
                if r_ > 1.2: k.line([(pg[0], pg[1] - 2.2 * r_), (pg[0], pg[1] + 0.6 * r_)], k.WHT, (0.7 + 1.2 * w_) * al, max(1.0, 0.42 * r_)); k.glow(pg[0], pg[1], k.COR, (0.10 + 0.5 * w_) * al, 26 * sc + 8, 9 * sc + 5)
            k.rod(a, b, max(1.5, 11 * sc), k.COR, (1.1 if main else 0.85) * mix(1, 0.75, float(np.clip(z / 30, 0, 1))), al=al, halo=1.0 if main and z < 12 else 0.25 if z < 24 else 0); return a, b
        strain = 0.10 * k.to('law', 0.7, 0.4) * (0.7 + 0.3 * math.sin(5 * t)) + 0.05 * k.w('stayed', 0.6)
        if far > 0:
            rs = np.random.RandomState(9); R = [(z, rs) for z in (10.6, 15.6, 23.5, 37.0, 62.0)]
            for q, (z, _) in list(enumerate(R))[::-1]:
                nx = (2, 3, 4, 6, 8)[q]; wd = (1.15, 1.2, 1.3, 1.45, 1.9)[q]
                for i in range(nx): x = (i - (nx - 1) / 2) * (4.1, 3.9, 4.0, 4.4, 5.6)[q] + 0.25 * math.sin(3 * q + i); on = float(ease((tau - T['inf2'] - 0.25 - 0.34 * q - 0.07 * i) / 0.9)); on > 0 and tied(x, z, wd, 1.9 * k.sp(on), min(1, 1.6 * on) * (0.22 + 0.75 * math.exp(-z / 24)), ((-0.8, 0.8), (0.0,), (-0.85, 0.1, 0.8), (-0.55,), (-0.3, 0.75))[(2 * q + 3 * i) % 5], 0.9 * k.ping('every', 0.2, 1.3) + 0.55 * k.to('condl', 0.5), strain, seed=q * 1.3 + i * 2.1)
        rise = k.sp((tau - T['found'] - 0.1) / (T['strings'] - T['found'] + 0.15)); al = k.to('found', 0.4, 0.4); jerk = 0.12 * math.exp(-max(0, tau - T['strings'] - 0.1) * 3) * math.sin(max(0, tau - T['strings'] - 0.1) * 17) if tau > T['strings'] + 0.1 else 0
        if al > 0: lit = [k.to(T['three'] + 0.15 + 0.5 * j, 0.3) for j in range(3)]; a, b = tied(0, 6.0, 1.75, 2.05 * rise, al, (-0.85, 0.0, 0.85), lit, jerk + strain, True); m_ = (a + b) / 2; k.lab(mix(m_[0], a[0] - 62, far), m_[1] - mix(66, 22, far), '2004', k.LCOR, k.to('y04', 0.5), 40); k.lab(CX, 802, 'THREE CONDITIONS', k.LCOR, k.to('cond', 0.5) * (1 - k.w('inf2', 0.4, -0.4)), 28); k.lab(CX, 820, 'EVERY ONE TIED DOWN BY CONDITIONS', k.LCOR, k.to('condl', 0.5), 25)
        k.lab(1090, 392, '2011', k.LCOR, k.to('y11', 0.5), 34)
        # the law nobody could reach: an empty outline
        gh = k.to('law', 0.7, 0.4)
        if gh > 0:
            y = 176 - 14 * k.w('stayed', 1.2) + 4 * math.sin(0.8 * t); x0, x1, r = 1170, 1710, 13; th = np.linspace(-np.pi / 2, np.pi / 2, 14); P = np.r_[[(x0, y - r)], [(x1, y - r)], np.c_[x1 + r * np.cos(th), y + r * np.sin(th)], [(x1, y + r)], [(x0, y + r)], np.c_[x0 - r * np.cos(th), y - r * np.sin(th)]]; k.line(P, k.WHT, 0.95 * gh, 1.5, dash=11); k.seg8((x0, y), (x1, y), k.WHT, 0.06 * gh, 40); k.lab(CX, y + 28, 'A LAW FOR EVERY STATE', k.WHT, gh, 28)
        k.motes(980, 60, 1910, 850, k.ICE * 0.6, 0.5); return k.end()

    def k_fivetwentyeight(s, cfg, u, tau, t):
        """Two finds, a week apart. Left: three lights bring one page; five systems light up (and more behind them: 'from five up'); a gold law is written through the five. Right: 222 notes arrive, number 220 steps out, and its violet law is threaded through 28 systems. The proof written for a computer stays with an unlit cursor."""
        k = s._E27(s, cfg, u, tau, t, (0, 60, 1920, 880)); T = k.cue; mix = k.mix; wk = k.to('week', 1.4, 0.3)
        # ---- the physicists: large at first, then small at the left
        def L(x, y): return np.array([mix(x, 96 + (x - 150) * 0.475, wk), mix(y, 660 + (y - 640) * 0.60, wk)])
        z = mix(1.0, 0.52, wk); a5 = 1.0
        nm = [('berta', 'BERTA', 1290), ('fan', 'FANIZZA', 1470), ('fra', 'FRASER', 1650)]; pg = k.sp((tau - T['post'] + 0.2) / 1.0); down_ = k.to('five', 0.9, 0.1); off = 1 - k.w('laws', 0.8, 0.6)
        if off > 0.01:
            for j, (c, n_, x) in enumerate(nm):
                q = float(np.clip((tau - T['three'] + 0.3 - 0.16 * j) / 0.6, 0, 1)); k.orb(x, 380 - 70 * (1 - k.sp(q)), 37, k.GOLD, 0.9 + 0.7 * k.ping(c), q * off, ph=j); k.lab(x, 436, n_, k.LGOLD, k.to(c, 0.3, 0.1) * off * (1 - k.w('five', 0.5, -0.2)), 25)
        # the outline nobody could reach, from the last picture: this December it fills, a third with each name
        em = float(ease((tau - 0.25) / 0.8)) * (1 - k.w('five', 0.7, -0.5))
        if em > 0:
            y = 792 + 3 * math.sin(0.8 * t); x0, x1, rr = 1235, 1705, 13; th = np.linspace(-np.pi / 2, np.pi / 2, 14); PP = np.r_[[(x0, y - rr)], [(x1, y - rr)], np.c_[x1 + rr * np.cos(th), y + rr * np.sin(th)], [(x1, y + rr)], [(x0, y + rr)], np.c_[x0 - rr * np.cos(th), y - rr * np.sin(th)]]; fl = (0.04 + 0.96 * (k.to('berta', 0.5, 0.35) + k.to('fan', 0.5, 0.35) + k.to('fra', 0.5, 0.35)) / 3) * k.to('dec', 0.6, 0.3); k.line(PP, k.WHT, 0.95 * em, 1.5, dash=11); fl > 0.01 and k.rod((x0, y), (x1, y), 9, k.GOLD, 0.9 + 0.8 * k.ping('post', 0.2, 0.7), f1=fl, al=em, glass=0.1); k.glow(1470, y, k.WHT, 0.05 * em, 300, 40)
        if pg > 0:                                              # one page comes from the three, and goes down to the five
            q = float(np.clip((tau - T['post'] + 0.2) / 0.5, 0, 1)); x, y = 1470, mix(606, 646, down_); w_, h_ = 184 * pg, 240 * pg; k.put(k.sheet('ph', 240, 312, 14, seed=3, tint=(0.24, 0.17, 0.07), inkc=(1.0, 0.82, 0.5)), [(x - w_ / 2, y - h_ / 2), (x + w_ / 2, y - h_ / 2), (x + w_ / 2, y + h_ / 2), (x - w_ / 2, y + h_ / 2)], 1.0 + 0.8 * k.ping('post', 0.1, 0.5), q * (1 - down_)); k.glow(x, y, k.GOLD, 0.12 * q * (1 - down_), 110, 120)
        X5 = [230 + 195 * i for i in range(5)]; lawp = float(ease((tau - T['write'] + 0.1) / (T['down'] - T['write'] + 0.75))); ys = [640, 612, 648, 618, 642]
        for i in range(9):                                     # five, and then "up": six, seven ... smaller and fainter
            st = T['five'] - 0.35 + (0.13 * i if i < 5 else 0.80 + 0.14 * (i - 5)); q = k.sp((tau - st) / 0.6); e = float(np.clip((tau - st) / 0.35, 0, 1))
            if e <= 0: continue
            if i < 5: x, y = L(X5[i], ys[i] + 5 * math.sin(0.8 * t + i)); k.orb(x, y, 62 * z * q, k.GOLD, 0.62, e, ph=i * 1.3)
            else: f = 0.80 ** (i - 4); x = 1010 + 195 * (1 - 0.8 ** (i - 4)) / 0.2 * 0.82; k.orb(x, 640 - 6 * (i - 4), 62 * f * q, k.ICE, 0.5, e * 0.62 * f * (1 - wk) * (1 - 0.6 * k.w('write', 0.6)), ph=i * 1.3)
        k.lab(*(L(620, 712) + [0, 0]), 'FIVE SYSTEMS', k.LGOLD, k.to('up', 0.4) * wk, 25); k.lab(620, 516, 'FROM FIVE SYSTEMS UP', k.LGOLD, k.to('up', 0.4) * (1 - k.w('write', 0.5, -0.3)), 25)
        # the old law beneath, and laws it does not contain above it
        o = k.to('laws', 0.7, 0.4); old_a, old_b = L(150, 800), L(1770 if wk == 0 else mix(1770, 1090, wk), 800); k.rod(old_a, old_b, 9 * mix(1, 0.7, wk), k.ICE, 1.0 + 0.7 * k.ping('old', 0.2, 0.8), al=o); k.lab(1660, 744, 'THE OLD LAW', k.LICE, k.to('old', 0.5) * (1 - wk), 25)
        ms = k.to('laws', 0.8, 0.8) * (1 - k.w('write', 0.7, -0.2))
        for j in range(5):                                      # "laws the old one misses": several, faint
            y = 774 - 14 * j; ms > 0 and k.line([(230 + 40 * j, y), (1420 - 40 * j, y)], k.GOLD, 1.0 * ms * float(np.clip((tau - T['laws'] - 0.15 * j) / 0.4, 0, 1)), 1.5, taper=0.1)
        if lawp > 0:                                            # one of them is written down, right through the five
            P5 = np.array([L(150, 660)] + [L(X5[i], ys[i] + 5 * math.sin(0.8 * t + i)) for i in range(5)] + [L(1090, 625)]); m = np.linspace(0, 6, 220); from_ = np.arange(7); xs = np.interp(m, from_, P5[:, 0]); ys_ = np.interp(m, from_, P5[:, 1]) - 30 * z * np.sin(np.pi * m); pts = np.c_[xs, ys_]; k.line(pts, k.GOLD, 2.2, 3.4 * mix(1, 0.75, wk), upto=lawp); k.line(pts, k.WHT, 1.4, 1.3, upto=lawp, run=((0.16 * t) % 1.2 - 0.1, 0.04, 1.5)); e_ = pts[int(lawp * 219)]; pen = 1 - k.w('down', 0.5, 0.8); k.glow(e_[0], e_[1], k.GOLD, 0.7 * pen, 24); k.dots([e_[0]], [e_[1]], k.WHT, 900 * pen, 5.0); k.seg8(P5[0], P5[-1], k.GOLD, 0.06 * lawp, 60)
        # about a week goes by: seven small lights, one after another
        we = 1 - k.w('batch', 0.8, 0.2)
        for j in range(7):
            q = float(np.clip((tau - T['week'] + 0.35 - 0.17 * j) / 0.3, 0, 1)); q * we > 0 and (k.dots([1000 + 120 * j], [560], k.WHT, 330 * q * we, 5.5), k.glow(1000 + 120 * j, 560, k.WHT, 0.22 * q * we, 24))
        k.lab(1360, 596, 'ABOUT A WEEK', k.WHT, k.to('week', 0.4, 0.4) * we, 25)
        # ---- the AI: 222 notes, all of them drawn, six rows of 37
        n = 222; i = np.arange(n); cx, cy = i % 37, i // 37; gx, gy = 900 + 25.6 * cx, 330 + 80.0 * cy; t0, t1 = T['batch'] - 0.2, T['twe']; st = t0 + (t1 - t0 - 0.55) * i / n; q = np.clip((tau - st) / 0.55, 0, 1); hold = 1 - k.w('t28', 0.8, -1.2); pick = k.to('num', 0.7, 0.2); ME = 219
        if tau > t0 and hold > 0.004:
            tex = k.sheet('nt', 24, 64, 8, seed=8, tint=(0.13, 0.11, 0.24), inkc=(0.66, 0.62, 1.0)); mdim = mix(1.0, 0.30, pick) * hold
            for j in np.nonzero(q > 0)[0]:
                if j == ME and pick > 0: continue
                e = k.sp(q[j]); x = gx[j] + 260 * (1 - e) + 0; y = gy[j] - 190 * (1 - e) + 1.5 * math.sin(1.1 * t + 0.5 * cx[j] + cy[j]); fl = math.exp(-max(0, tau - st[j] - 0.45) / 0.3) * (q[j] > 0.8); k.put(tex, [(x - 10, y - 32), (x + 10, y - 32), (x + 10, y + 32), (x - 10, y + 32)], (1.25 + 1.2 * fl) * mdim, min(1, 2 * q[j]) * hold)
            k.glow(1370, 530, k.VIO, 0.05 * float(q.mean()) * hold, 380, 200); k.lab(1370, 822, '222 NOTES', k.LVIO, k.to('twe', 0.4) * (1 - pick), 30)
        # number 220 steps out of its place, grows, and opens
        opn = k.w('holds', 0.6, 0.55); cardA = pick * (1 - opn)
        if pick > 0 and cardA > 0.004:
            e = pick * pick * (3 - 2 * pick); x, y = mix(gx[ME], 1370, e), mix(gy[ME], 545, e) - 60 * math.sin(np.pi * e); h_ = mix(64, 400, e); w_ = mix(20, 280, e); k.put(k.sheet('n220', 280, 400, 13, seed=31, tint=(0.17, 0.13, 0.34), inkc=(0.55, 0.50, 0.95), cover=0.92), [(x - w_ / 2, y - h_ / 2), (x + w_ / 2, y - h_ / 2), (x + w_ / 2, y + h_ / 2), (x - w_ / 2, y + h_ / 2)], 0.8 + 0.5 * opn, cardA); k.glow(x, y, k.VIO, 0.20 * e * cardA, 200, 230); tn = k.to('num', 0.6, 0.75) * cardA; k.C[max(0, int(y - 80)):int(y + 80), int(x - 136):int(x + 136)] *= 1 - 0.75 * tn; k.ink('220', x, y, 130, k.WHT, 2.4 * tn)
        # what it holds: another law, which the thread then takes up
        rl = k.w('holds', 0.6, 0.7) * (1 - k.w('t28', 0.7, 0.0))
        if rl > 0: hw = 60 + 340 * k.sp((tau - T['holds'] - 0.7) / 0.9); k.rod((1370 - hw, 545), (1370 + hw, 545), 13, k.VIO, 1.5, al=rl, shine=((0.5 * tau) % 1.3 - 0.15, 0.08, 0.8)); k.lab(1370, 584, 'ANOTHER SUCH LAW', k.LVIO, k.w('holds', 0.4, 1.1) * rl, 28)
        # 28 systems on one violet thread, 4 rows of 7; later they move up to make room for the proof
        up = k.to('proof', 1.0, 0.4); m28 = float(ease((tau - T['t28'] + 0.2) / (T['sys'] - T['t28'] + 0.2))) * 28; th = k.to('t28', 0.6, -0.1); idx = np.arange(28); r_, c_ = idx // 7, idx % 7; c_ = np.where(r_ % 2, 6 - c_, c_); px_ = 948 + 141 * c_; py_ = mix(345, 322, up) + mix(138, 76, up) * r_; rad = mix(43, 27, up)
        if th > 0:
            px_ = px_ + 3 * np.sin(0.8 * t + idx); py_ = py_ + 3 * np.cos(0.7 * t + 1.3 * idx); P = np.c_[px_, py_]; prog = float(np.clip(m28 / 28, 0, 1))
            k.line(P, k.VIO, 2.0 * th, 3.2, upto=prog); k.line(P, k.WHT, 1.1 * th, 1.2, upto=prog, run=((0.10 * t) % 1.15 - 0.07, 0.02, 2.0)); k.glow(1370, float(py_.mean()), k.VIO, 0.07 * th, 420, 170)
            for j in range(28):
                e = float(np.clip(m28 - j, 0, 1)); e > 0 and k.orb(px_[j], py_[j], rad * k.sp(e), k.VIO * 0.7 + k.ICE * 0.3, 0.8 + 0.8 * math.exp(-max(0, m28 - j - 1) / 2.5), e, ph=0.9 * j)
            k.lab(1370, 812, '28 SYSTEMS', k.LVIO, k.to('sys', 0.4) * (1 - k.w('proof', 0.4, -0.3)), 28)
        # the proof written for a computer: ruled lines, each with an empty place for a tick; a cursor that is never set going
        if up > 0:
            no = k.w('not_', 0.7); x0, y0, x1, y1 = 948, 646, 1794, 822; k.put(k.sheet('code', 480, 100, 1, seed=1, tint=(0.05, 0.07, 0.10), inkc=(0, 0, 0), cover=0.75), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.0, up); rs = np.random.RandomState(4)
            for r in range(5):
                y = y0 + 26 + 31 * r; x = x0 + 74 + 26 * (0, 1, 2, 2, 1)[r]; wr = float(np.clip((tau - T['proof'] - 0.1 - 0.22 * r) / 0.5, 0, 1)); th_ = np.linspace(0, 2 * np.pi, 24); k.line(np.c_[x0 + 34 + 8 * np.cos(th_), y + 8 * np.sin(th_)], k.ICE, 0.75 * wr * up, 1.2); end = x + wr * 640
                while x < x0 + 590 - 70 * (r % 3):
                    l = rs.uniform(24, 92); xe = min(x + l, end); xe > x + 3 and k.rod((x, y), (xe, y), 3.0, k.VIO * 0.6 + k.ICE * 0.4, 0.30 * mix(1, 0.55, no), halo=0, al=up, caps=False); x += l + 14
            cur = k.to('comp', 0.4) * up; bl = 0.55 + 0.45 * math.cos(2 * np.pi * 1.1 * t) if no < 0.5 else 0.18; k.line([(x0 + 14, y0 + 16), (x0 + 14, y0 + 37)], k.WHT, 1.8 * cur * bl, 2.0)
            k.lab(1370, 608, 'WRITTEN FOR A COMPUTER TO CHECK', k.LICE, k.to('check', 0.5), 25); k.lab(1668, 720, 'NOT RUN HERE', k.LCOR, k.to('not_', 0.4, 0.5), 25)
        k.motes(0, 300, 1920, 850, k.ICE * 0.6, 0.5); return k.end()

    def k_nocopy(s, cfg, u, tau, t):
        """A plain tile copies itself; a quantum state sent at the same trick breaks up on a wall. The gold path goes round one side of the wall and closes the state inside a larger one, where nothing is left uncertain. The violet path sets the state beside its mirror image and joins a spare half of each, 24 times; what they lack as copies runs down into a penalty."""
        k = s._E27(s, cfg, u, tau, t, (0, 60, 1000, 880)); T = k.cue; mix = k.mix; rs = np.random.RandomState(6); 
        p1 = 1 - k.w('quantum', 0.6, -0.4); p2 = k.to('quantum', 0.7, 0.1); p3 = k.to('ai', 0.9, 0.2); _ = 0
        # the plain copy
        if p1 > 0.004:
            def tile(x, y, a, g):
                h = 104; k.put(k.sheet('tl', 208, 208, 1, seed=2, tint=(0.05, 0.22, 0.19), inkc=(0, 0, 0), cover=0.85), [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], g, a); bits = np.random.RandomState(3).rand(5, 5) < 0.5
                for j in range(25): xx, yy = x - 72 + 36 * (j % 5), y - 72 + 36 * (j // 5); k.dots([xx], [yy], k.TEA, (900 if bits[j // 5, j % 5] else 60) * a * g, 7.0)
                k.glow(x, y, k.TEA, 0.14 * a * g, 130)
            e = k.sp((tau - T['make']) / 0.75); a = k.to('classical', 0.6, 0.2) * p1; e > 0 and tile(mix(270, 730, e), 440, a, 1.0 + 0.8 * k.ping('copy', 0.2, 0.5)); tile(270, 440, a, 1.0 + 0.5 * k.ping('make'))
            k.lab(270, 578, 'ORIGINAL', k.LTEA, k.to('one', 0.5) * p1, 25); k.lab(730, 578, 'COPY', k.LTEA, k.to('copy', 0.3) * p1, 25)
        # the wall: a slab of cold glass on a dark floor, seen from above; it stands from the first word to the last
        sml = k.to('ai', 1.4, 1.0); wsc = mix(1.0, 0.80, sml); k.cam(0, 6.0, -3.0, 510, 40, 800); sh = lambda P: (np.asarray(P, 'float32') - [500, 470]) * wsc + [500, mix(470, 445, sml)]; fl3 = lambda P: sh(k.px(np.array([(x, 0, z) for x, z in P], 'float32'))[0])
        def wall(a, hit=0.0):
            if a < 0.004: return
            E0, E1, H_ = np.array([-0.95, 4.2]), np.array([0.95, 9.0]), 2.15; nr = np.array([0.36, -0.14]); q3 = lambda e, h, o=0.0: (e[0] + nr[0] * o, h, e[1] + nr[1] * o); pj = lambda L: sh(k.px(L)[0]); F = pj([q3(E0, H_, 1), q3(E1, H_, 1), q3(E1, 0, 1), q3(E0, 0, 1)]); Tp = pj([q3(E0, H_), q3(E1, H_), q3(E1, H_, 1), q3(E0, H_, 1)]); En = pj([q3(E0, H_), q3(E0, H_, 1), q3(E0, 0, 1), q3(E0, 0)]); g = k.sheet('wl', 480, 300, 1, seed=2, tint=(0.16, 0.24, 0.33), inkc=(0, 0, 0), cover=0.62); k.put(g, F, 0.75 + hit, a); k.put(g, En, 1.0 + 1.6 * hit, a); k.put(g, Tp, 1.7, a)
            for q in (F, Tp, En): k.line(np.r_[q, q[:1]], k.ICE, 0.45 * a, 1.2)
            ft = fl3([E0, E1]); k.seg8(ft[0], ft[1], k.ICE, 0.10 * a, 26); k.seg8((F[0] + F[3]) / 2, (F[1] + F[2]) / 2, k.ICE, (0.04 + 0.30 * hit) * a, 70)
        def smooth(P, m=240):
            f = np.linspace(0, len(P) - 1, m); q = np.stack([np.interp(f, np.arange(len(P)), P[:, c]) for c in (0, 1)], 1); o = np.stack([cv2.GaussianBlur(np.pad(q[:, c], 60, mode='reflect', reflect_type='odd')[None].astype('float32'), (0, 0), 15)[0, 60:-60] for c in (0, 1)], 1); o[0], o[-1] = P[0], P[-1]; return o
        gone1 = k.w('classical', 0.7, -0.3) * (1 - p2); wa = k.to('why', 0.5) * (1 - 0.82 * gone1) if tau < T['quantum'] + 0.8 else 1.0
        fine = smooth(fl3([(-3.3, 6.5), (-2.75, 4.5), (-1.7, 3.55), (-0.5, 3.45), (1.1, 3.95), (2.5, 5.0), (2.75, 6.2)])); vine = smooth(np.array([(262., 505.), (285, 420), (350, 335), (450, 292), (570, 288), (660, 325), (712, 410), (732, 505)])); bump = k.ping('cannot', 0.1, 0.55); go = float(ease((tau - T['go'] + 0.1) / (T['purd'] - T['go'] + 0.1))); home = np.array([228., 420.]); RS = 78
        sph = 1 - p3; al = p2 * (1 - p3)
        # the copy that did not work: it slides out, meets the wall, and goes to dust
        k.line(fine, k.GOLD, mix(1.4, 0.55, max(p3, k.w('larger', 0.8))) * (go > 0), 2.4, upto=go, run=((0.4 * t) % 1.2 - 0.1, 0.04, 1.5))
        vg = float(ease((tau - T['beside'] + 0.2) / (T['image'] - T['beside'] + 0.1))) if p3 > 0 else 0.0; vg > 0 and k.line(vine, k.VIO, 1.6, 2.4, upto=vg, run=((0.4 * t + 0.5) % 1.2 - 0.1, 0.04, 1.5))
        wall(wa, hit=0.55 * bump)
        if p2 > 0 and sph > 0.004:
            tr = float(np.clip((tau - T['quantum'] - 0.3) / (T['cannot'] - T['quantum'] - 0.25), 0, 1)); sx_ = 415 - RS
            if tr > 0 and tau < T['cannot'] + 0.05: k.orb(mix(home[0], sx_, tr ** 1.5), home[1], RS, k.VIO * 0.3 + k.ICE * 0.7, 0.6, 0.55 * al * min(1, tr * 2), ph=2.0, blur=0.5)
            q = tau - T['cannot'] - 0.05
            if 0 <= q < 2.2: r = s.rnd[:5200]; an = r[:, 0] * 6.283; rd = RS * np.sqrt(r[:, 1]); vx = -30 - 190 * r[:, 2]; vy = (r[:, 3] - 0.5) * 420; f = 1 - math.exp(-q * 1.8); xx = np.minimum(sx_ + rd * np.cos(an) + vx * f * (0.4 + r[:, 4]), 418); yy = home[1] + rd * np.sin(an) + vy * f + 130 * q * q * r[:, 4]; k.dots(xx, yy, k.ICE * 0.8 + k.VIO * 0.2, 3.2 * al * max(0, 1 - q / 2.2) ** 1.5, 0.95)
            # round the near end of the wall, and into the larger system
            fp_ = fine[int(np.clip(go, 0, 1) * 239)]; big = k.sp((tau - T['larger'] + 0.2) / 1.0); calm = float(ease((tau - T['nothing'] + 0.1) / (T['unc'] - T['nothing']))); blur = 0.75 * (1 - calm); lift = mix(home[1] - fine[0][1], -118, go); pos = np.array([mix(home[0], fp_[0], min(1, go * 6)), fp_[1] + lift]); cxy = np.array([758., 398.])
            k.glow(fp_[0], fp_[1], k.ICE, 0.12 * al, 70, 12)
            if big > 0: R_ = 186 * big; a_ = sph * min(1, big * 1.4); k.glow(cxy[0], cxy[1], k.GOLD, 0.16 * a_, 190); w_ = 0.5 * T['nothing'] + 0.5 * min(tau - T['nothing'], 0) + 2.4 + 0.25 * calm; part = 68 * np.array([math.cos(w_), math.sin(w_)]); pos = mix(pos, cxy - part, min(1, big)); k.orb(cxy[0] + part[0], cxy[1] + part[1], 60 * big, k.GOLD, 0.7, a_, ph=4.0, blur=blur, still=calm); k.orb(pos[0], pos[1], mix(RS, 60, min(1, big)), k.VIO * 0.3 + k.ICE * 0.7, 0.75, sph, ph=0.0, blur=blur, still=calm); k.orb(cxy[0], cxy[1], R_, k.GOLD, 0.10 + 0.10 * calm, a_ * 0.9, ph=1, cover=0.0, still=calm); th = np.linspace(0, 6.2832, 200); k.line(np.c_[cxy[0] + R_ * np.cos(th), cxy[1] + R_ * np.sin(th)], k.GOLD, (0.7 + 1.0 * calm) * a_, 1.8)
            else: k.orb(pos[0], pos[1], RS, k.VIO * 0.3 + k.ICE * 0.7, 0.75, al, ph=0.0, blur=0.75)
            k.lab(home[0] - 10, 520, 'A QUANTUM STATE', k.LICE, k.to('quantum', 0.5, 0.7) * al * (1 - k.w('go', 0.4, -0.2)), 25); k.lab(758, 604, 'A LARGER SYSTEM', k.LGOLD, k.to('larger', 0.5, 0.6) * sph, 25); k.lab(758, 638, 'NOTHING UNCERTAIN', k.LGOLD, k.to('unc', 0.4) * sph, 25)
        # the other way: the state, its mirror image, and between them 24 joined halves going round the far end
        if p3 > 0:
            law = k.to('its', 1.0, 0.7); SL, SR = np.array([170., 440.]), np.array([820., 440.]); mir = k.sp((tau - T['beside'] + 0.1) / 1.4); C4 = np.array([(-62, -78), (44, -40), (-30, 30), (56, 92)], 'float32') * 0.92; R4 = [37, 29, 43, 25]; cs, cm = k.VIO * 0.35 + k.ICE * 0.65, k.VIO * 0.85 + k.WHT * 0.15; drift = np.array([3 * math.sin(0.7 * t), 4 * math.cos(0.8 * t)])
            # near-copies: the dashed rings are what a true copy would be; what fills them falls a little short
            nc = k.to('near', 0.5, 0.15) * (1 - k.w('beside', 0.5, -0.35))
            if nc > 0:
                gp = k.sp((tau - T['near'] + 0.35) / 1.2); S0 = mix(SL, SR, gp); th = np.linspace(0, 6.2832, 70)
                for i in range(4): p_ = S0 + C4[i]; k.line(np.c_[p_[0] + (R4[i] + 3) * np.cos(th), p_[1] + (R4[i] + 3) * np.sin(th)], k.COR, 1.1 * nc, 1.4, dash=6); k.orb(p_[0] + 5 * math.sin(2.1 * i + 1.6 * t), p_[1] + 5 * math.cos(1.7 * i + 1.3 * t), R4[i] * 0.80, cs, 0.6, 0.75 * nc, ph=i * 1.1, blur=0.35)
                k.lab(815, 566, 'NEAR-COPY', k.LCOR, k.to('neard', 0.5, -0.0 + 0.9) * nc, 25)
            for sd, S0, a, cl in ((1, SL, p3, cs), (-1, vine[int(np.clip(mir, 0, 1) * 239)] * [1, 1] if 0 < mir < 0.97 else SR, min(1.0, mir * 1.6), cm)):
                if a <= 0: continue
                if sd < 0: S0 = mix(SL, SR, float(np.clip(mir, 0, 1))) + np.array([0, -190 * math.sin(np.pi * float(np.clip(mir, 0, 1)))])
                sxx = 1 if sd > 0 else mix(1, -1, float(np.clip(mir, 0, 1))); Q = S0 + C4 * np.array([sxx, 1]) + drift * [sd, 1]
                for i, j in ((0, 1), (0, 2), (2, 3), (1, 3), (1, 2)): k.line([Q[i], Q[j]], cl, 0.55 * a, 1.4, run=((0.4 * t + 0.2 * i) % 1.3 - 0.15, 0.08, 2))
                for i in range(4): k.orb(Q[i, 0], Q[i, 1], R4[i], cl, 0.75, a, ph=i * 1.1)
            k.lab(178, 566, 'THE STATE', k.LICE, k.to('sets', 0.5, 0.4), 25); k.lab(834, 566, 'ITS MIRROR IMAGE', k.LVIO, k.to('image', 0.4), 25)
            jn = np.array([float(np.clip((tau - T['joins'] + 0.35 - 0.055 * j) / 0.75, 0, 1)) for j in range(24)]); lack = k.to('fall', 0.8, 0.5); r0 = 19; even = lambda A_, B_: (lambda th_, d_: np.interp((np.arange(12) + 0.0) / 11 * d_[-1], d_, th_))(*(lambda th_: (th_, np.r_[0, np.cumsum(np.hypot(np.diff(A_ * np.cos(th_)), np.diff(B_ * np.sin(th_))))]))(np.linspace(np.pi * 0.90, np.pi * 0.10, 400))); a1_, a2_ = even(262, 128), even(318, 184); bx = np.r_[495 + 262 * np.cos(a1_), 495 + 318 * np.cos(a2_)]; by = np.r_[372 - 128 * np.sin(a1_), 372 - 184 * np.sin(a2_)]
            if jn[0] > 0:
                yy, xx = np.mgrid[-30:31, -30:31].astype('float32'); dd = np.hypot(xx, yy); disc = np.clip(r0 - dd + 0.5, 0, 1); z_ = np.sqrt(np.clip(1 - (dd / r0) ** 2, 0, 1)); hl = np.exp(-((xx + 6) / 4.2) ** 2 - ((yy + 8) / 3.0) ** 2); shp = disc * (0.20 + 0.66 * (1 - z_) ** 1.3 + 0.38 * np.clip(yy / r0, 0, 1))
                for j in range(24):
                    e = jn[j]
                    if e <= 0: continue
                    gxx, gyy = bx[j], by[j]; ee = 1 - (1 - e) ** 3; m_ = math.exp(-max(0, tau - (T['joins'] + 0.4 + 0.055 * j)) / 0.35) if e >= 1 else 0
                    for sd, S0, cl in ((-1, SL, cs), (1, SR, cm)):
                        half = np.clip(0.5 + sd * xx, 0, 1); xi, yi = int(mix(S0[0], gxx, ee) + sd * 9 * (1 - e)), int(mix(S0[1], gyy, ee)); k.C[yi - 30:yi + 31, xi - 30:xi + 31] *= 1 - (0.7 * disc * half * min(1, 2 * e))[..., None]; k.C[yi - 30:yi + 31, xi - 30:xi + 31] += (shp * half * (1.1 + 1.6 * m_) * min(1, 2 * e))[..., None] * cl * 1.35 + (hl * half * disc * 0.8 * min(1, 2 * e))[..., None]
                    e >= 1 and k.line([(int(gxx) + 0.5, gyy - r0), (int(gxx) + 0.5, gyy + r0)], k.WHT, 0.8 * m_ + 0.15, 1.0)
                    if lack > 0: th = np.linspace(0, 6.2832, 60); k.line(np.c_[gxx + 25 * np.cos(th), gyy + 25 * np.sin(th)], k.COR, (0.75 + 0.6 * k.ping('fall', 0.2, 1.0)) * lack, 1.2, dash=5)
            jl = k.to('spare', 0.5); k.lab(495, 126, 'HOW THEY JOIN: A DRAWING, NOT THE PROOF', k.LGRY, jl * (1 - k.w('t24', 0.4, -0.5)), 20); k.lab(495, 126, '24 SPARES', k.LVIO, k.to('sys', 0.4, -0.4), 25)
            # the law it makes: the classical rod of 1998, and, on the word, the penalty joined on
            if law > 0:
                xa, xm, xb, yl = 110, 560, 880, 744; cl_ = k.to('cl', 0.8, 0.3); pn = k.to('pen', 0.4); k.rod((xa, yl), (xm, yl), 11, k.TEA, 1.2 + 0.7 * k.ping('y98', 0.3, 0.8), al=cl_, f1=max(0.02, cl_)); k.rod((xm + 26, yl), (xb, yl), 11, k.COR, 1.2 + 0.6 * k.ping('copies', 0.3, 1.0), al=pn, f1=0.14 * k.to('pen', 0.3, 0.3) + 0.86 * float(ease((tau - T['far']) / (T['copies'] - T['far'] - 0.2))))
                k.lab((xa + xm) / 2, yl + 26, 'THE CLASSICAL LAW, 1998', k.LTEA, k.to('y98', 1.6), 25); k.lab((xm + 26 + xb) / 2, yl + 26, '+ PENALTY', k.LCOR, k.to('pen', 0.4, 0.2), 25)
                if tau > T['far']:                               # what each of the 24 lacks runs down into the penalty
                    m = 1800; r = s.rnd[8000:8000 + m]; j = (r[:, 0] * 24).astype(int); st = T['far'] + r[:, 1] * (T['copies'] - T['far'] - 0.6); f = np.clip((tau - st) / 1.0, 0, 1); xs = bx[j] + 25 * np.cos(r[:, 2] * 6.28); ys = by[j] + 25 * np.sin(r[:, 2] * 6.28); xe = xm + 50 + 250 * r[:, 3]; k.dots(mix(xs, xe, f ** 1.3), mix(ys, yl, f ** 2.0), k.COR, 8.0 * (f > 0) * (f < 1) * np.clip(np.sin(np.pi * f), 0, 1) ** 0.5, 1.2)
        k.motes(20, 130, 980, 850, k.ICE * 0.7, 0.5); return k.end()

    def k_roombelow(s, cfg, u, tau, t):
        """A floor at zero, the classical law, and the empty room beneath it that the old law alone allows, down to -0.2. The scale is true. Then twenty thousand real values, one grain for one random quantum state, from the check's own run: all of them come to rest on the floor or above it."""
        k = s._E27(s, cfg, u, tau, t, (900, 50, 1920, 880)); T = k.cue; mix = k.mix
        if 'st' not in k.T:
            V = np.load('/tmp/recap/eps/epic1227r.states.npy'); v = np.where((V[:, 0] < 1e-9) | (V[:, 1] < 1e-9), 0.0, V[:, 0] / np.maximum(V[:, 1], 1e-9)); k.T['st'] = v.astype('float32'); k.T['hist'] = np.histogram(v[v > 0], np.arange(0, 2.05, 0.1))[0]      # the 20,000 values on the scale where the four single entropies add up to 1; states whose true value is 0 (rounding of 1e-15, or no entropy at all) lie on the floor
        out = k.w('doq', 2.2, 0.2); inn = k.w('notone', 1.3, 0.1); U = math.exp(mix(mix(math.log(1250), math.log(285), out), math.log(1250), inn)); Y0 = mix(mix(470, 752, out), 470, inn); xl, xr = 1046, 1836; Yv = lambda v: Y0 - U * v
        intro = k.to('room', 1.0, 0.2); opn = k.to('two', 3.0); lo = -0.2 * opn; yb = Yv(lo); shown = k.w('shows', 0.6, -0.4); dp = mix(58, 24, out * (1 - inn))
        # the room: a box seen from the front, its back wall a little smaller; only its front edge is on the scale
        if shown > 0 and yb - Y0 > 3:
            A = [(xl, Y0), (xr, Y0), (xr, yb), (xl, yb)]; ins_ = min(dp, 0.32 * (yb - Y0)); Bk = [(xl + dp * 1.5, Y0 + ins_ * 0.7), (xr - dp * 1.5, Y0 + ins_ * 0.7), (xr - dp * 1.5, yb - ins_), (xl + dp * 1.5, yb - ins_)]; wallg = k.sheet('rm', 480, 200, 1, seed=2, tint=(0.05, 0.085, 0.15), inkc=(0, 0, 0), cover=0.0); room = k.to('so2', 0.8, 0.5); qg = 0.10 * k.w('whether', 0.8) * (0.6 + 0.4 * math.sin(2.2 * t))
            for q, g in ((Bk, 0.7), ([A[3], A[2], Bk[2], Bk[3]], 1.3), ([A[0], Bk[0], Bk[3], A[3]], 0.9), ([Bk[1], A[1], A[2], Bk[2]], 0.9)): k.put(wallg, q, g * (0.8 + 0.9 * room * 0.5 + 3 * qg), shown)
            for i in range(4): k.line([A[i], Bk[i]], k.ICE, 0.30 * shown, 1.1); k.line([Bk[i], Bk[(i + 1) % 4]], k.ICE, 0.30 * shown, 1.1)
            for x in (xl, xr): k.line([(x, Y0), (x, yb)], k.ICE, 0.45 * shown, 1.2)
            k.glow((xl + xr) / 2, (Y0 + yb) / 2, k.ICE, (0.03 + 0.05 * room + qg * 0.5) * shown, 330, max(20, (yb - Y0) * 0.35)); k.rod((xl, yb), (xr, yb), 8, k.ICE, 1.0 + 0.7 * k.ping('two', 0.2, 0.8), al=shown); k.lab(988, yb - 18, '−0.2' if opn > 0.995 else '−%.2f' % abs(lo), k.LICE, shown * float(np.clip((yb - Y0 - 40) / 12, 0, 1)), 32)
            big = 1 - out + inn; k.lab(1441, yb + 18, 'THE OLD LAW STOPS IT ONLY HERE', k.LICE, k.to('fall', 0.5, 0.5) * (1 - k.w('scale', 0.35, -0.1)), 25); k.lab(1441, (Y0 + yb) / 2 - 16, 'ALLOWED BY THE OLD LAW ALONE', k.LICE, k.to('so2', 0.6, 0.4) * float(np.clip(big, 0, 1)) * (1 - k.w('whether', 0.5, -0.2)), 28); k.lab(1441, (Y0 + yb) / 2 - 16, 'CAN ANY STATE GET IN? STILL OPEN', k.WHT, k.to('can', 0.6), 28)
        # the floor
        clas = k.to('yard', 0.8, 0.2); held = 0.55 + 0.45 * k.to('never', 0.6) - 0.35 * k.w('shows', 1.0) + 0.45 * k.to('doq', 1.0, 0.6); k.rod((xl, Y0), (xr, Y0), 10, k.TEA, held + 1.1 * k.ping('zero', 0.2, 0.7) + 1.0 * k.ping('zero2', 0.2, 1.0), f1=max(0.0, intro), glass=0.35, al=intro); k.lab(1000, Y0 - 20, '0', k.LTEA, intro, 34)
        k.lab(1441, Y0 + 20, 'THE CLASSICAL LAW, 1998', k.LTEA, clas * (1 - k.w('comp', 0.5, -0.6)), 25)
        # the two results themselves: out of reach of this check
        nr = k.to('i', 0.8, 0.4) * (1 - k.w('so', 0.9, 0.0))
        for j, c_ in enumerate((k.GOLD, k.VIO)): nr > 0 and k.rod((1090 + 370 * j, 330), (1420 + 370 * j, 330), 10, c_, 1.2 * (1 - 0.4 * k.w('either', 0.6)), al=nr, shine=((0.2 * t + 0.3 * j) % 1.3 - 0.15, 0.08, 0.6))
        # the four systems it is about
        f4 = 1 - k.w('clas', 0.8, 1.2)
        for j in range(4):
            q = float(np.clip((tau - T['four'] + 0.25 - 0.17 * j) / 0.5, 0, 1)); x = 1201 + 160 * j; q > 0 and f4 > 0 and (k.orb(x, 296 + 5 * math.sin(0.9 * t + j), 58 * k.sp(q), k.TEA * 0.4 + k.ICE * 0.6, 0.6, q * f4, ph=1.4 * j), k.ink('ABCD'[j], x, 300 + 5 * math.sin(0.9 * t + j), 46, k.WHT, 1.7 * q * f4))
        # what is said about the four: their entropies, alone and in pairs, are gathered into one quantity
        if f4 > 0:
            gat = k.w('clas', 1.6, 0.4)
            for n_, (i, j) in enumerate(((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))):
                on = k.to('foure', 0.5, 0.4 + 0.45 * n_) * f4 * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(1.5 * tau - 1.05 * n_)) ** 3 * 1.6); xa, xb = 1201 + 160 * i, 1201 + 160 * j; hgt = 46 + 34 * (j - i); m = np.linspace(0, 1, 50); on > 0.01 and k.line(np.c_[xa + (xb - xa) * m, 246 - hgt * np.sin(np.pi * m)], k.ICE, 1.0 * on, 1.4, taper=0.05, run=((0.5 * t + 0.17 * n_) % 1.2 - 0.1, 0.07, 2))
            if gat > 0: rr_ = s.rnd[12000:14600]; ff = np.clip(gat * 1.7 - 0.7 * rr_[:, 1], 0, 1); jj = (rr_[:, 0] * 4).astype(int); xx = 1201 + 160 * jj + 50 * (rr_[:, 2] - 0.5) * 2 * np.sqrt(rr_[:, 3]); yy = 296 + 50 * (rr_[:, 4] - 0.5) * 2; k.dots(mix(xx, 1441, ff ** 1.5), mix(yy, 190, ff), k.ICE, 5.0 * (ff > 0) * (1 - ff ** 6) * f4 ** 0.3, 1.2)
        # does the old law already contain it? its cold light goes along under the floor, asking
        ask = k.to('does', 0.7, 0.2) * (1 - k.w('clas', 0.8, 0.2))
        if ask > 0: gx = xl + (xr - xl) * (0.5 - 0.5 * math.cos(1.5 * (tau - T['does']))); k.glow(gx, Y0 + 66, k.ICE, 0.34 * ask, 110, 24); k.line([(xl + 20, Y0 + 62), (xr - 20, Y0 + 62)], k.ICE, 0.5 * ask, 1.4, dash=8, run=((gx - xl) / (xr - xl), 0.09, 3)); k.lab(1441, Y0 + 84, 'DOES THE OLD LAW ALREADY SAY THIS?', k.LICE, ask, 25)
        # the quantity: a pearl that sinks to the floor; on paper, the old law lets it through to the bottom
        pa = k.to('quant', 0.6, 0.2) * (1 - k.w('doq', 0.6, -0.4)); fall = float(ease((tau - T['never'] + 0.2) / (T['zero'] - T['never'] - 0.1)))
        if pa > 0: y = mix(190, Y0 - 32, fall ** 1.4) - 10 * abs(math.sin(max(0, tau - T['zero'] + 0.1) * 7)) * math.exp(-max(0, tau - T['zero'] + 0.1) * 3) * (fall >= 1); y = y if shown <= 0 else mix(y, yb - 30, float(np.clip(opn * 1.6, 0, 1)) if opn > 0 else 0); k.orb(1441, y, 23, k.WHT * 0.7 + k.ICE * 0.3, 1.1, pa, ph=2, cover=0.9); k.lab(1441 + 180, y - 15, 'A CERTAIN QUANTITY', k.WHT, pa * (1 - k.w('comp', 0.5, 0.0)), 25); k.line([(1441, 120), (1441, y - 28)], k.ICE, 0.30 * pa * (1 - k.w('comp', 0.5, -0.4)), 1.0, dash=7)
        # the search for the worst case: feelers push down under the floor, three lamps go along with them
        se = k.to('comp', 0.5, 0.3) * (1 - k.w('two', 0.8, 0.0))
        if se > 0:
            deep = max(0.2 * opn * U - 4, 118 * float(ease((tau - T['comp']) / 2.6)) * (1 - k.w('shows', 1.8)))
            for j in range(64):
                x0 = xl + 26 + (xr - xl - 52) * ((j * 0.618) % 1); ph = (0.46 * tau + j * 0.377) % 1; L_ = max(18.0 if opn <= 0 else 2.0, deep * (0.35 + 0.65 * ((j * 7) % 13) / 12)); m = np.linspace(0, 1, 26); xs = x0 + 17 * np.sin(5 * m + j + 0.9 * tau) * m; ys = Y0 + 10 + (L_ - 14) * m; e_ = min(1, ph * 1.7); fa_ = 1 - max(0, ph - 0.6) / 0.4; k.line(np.c_[xs, ys], k.WHT * 0.55 + k.COR * 0.45, 0.60 * se * fa_, 1.15, upto=e_); k.dots([np.interp(e_, m, xs)], [np.interp(e_, m, ys)], k.WHT, 150 * se * fa_, 2.8)
            for j in range(3): xs = (xl + xr) / 2 + 330 * math.sin(1.1 * tau + 2.1 * j); ys = Y0 + max(26, deep * (0.62 + 0.24 * math.sin(1.7 * tau + 1.3 * j))); lp_ = se * (1 - k.w('fall', 0.7, 0.2)); k.glow(xs, ys, k.WHT, 0.26 * lp_, 52, 34); k.orb(xs, ys, 11, k.WHT * 0.6 + s.WARM * 0.4, 1.4, lp_, ph=j)
            k.lab(1441, Y0 - 122, 'SEARCH FOR THE WORST CASE', k.LCOR, k.to('worst', 0.5) * se * (1 - k.to('fall', 0.6, 0.6)), 25)
        # the scale: at the worst case found, A 0.2, B 0.2, C 0.3, D 0.3 add up to 1
        sc = k.to('scale', 0.5, 0.3) * (1 - k.w('doq', 0.6, -0.3))
        if sc > 0:
            x = 1146.0; W_ = 590
            for j, (n_, v) in enumerate((('A', 0.2), ('B', 0.2), ('C', 0.3), ('D', 0.3))): q = k.sp((tau - T['fourent'] + 0.2 - 0.32 * j) / 0.6) if tau > T['fourent'] - 0.2 + 0.32 * j else 0; q > 0 and k.rod((x + 6, 790), (x + 6 + (W_ * v - 12) * q, 790), 9, k.mix(k.ICE, k.VIO, 0.25 * j), 1.0, al=sc); k.lab(x + W_ * v / 2, 742, n_, k.WHT, min(1, q) * sc, 26); x += W_ * v
            k.lab(1800, 774, '= 1', k.WHT, k.to('one', 0.3) * sc, 32); k.lab(1441, 812, 'THE FOUR ENTROPIES ADD UP TO 1', k.LICE, k.to('add', 0.5) * sc, 25)
        # twenty thousand states, one grain each
        v = k.T['st']; n = len(v); r = s.rnd[:n]; g_ = s.gau[:n]; st = T['tried'] - 0.1 + (T['ones'] - T['tried'] + 0.3) * r[:, 1]; q = np.clip((tau - st) / 0.9, 0, 1); x = xl + 14 + (xr - xl - 28) * r[:, 0]; onf = v < 0.012; y = Yv(v) - np.where(onf, 13 + 9 * r[:, 2] ** 2 * (0.5 + 0.5 * inn), 11) - 2.0 * np.sin(1.1 * t + 20 * r[:, 3]) * ~onf; yy = y - (1 - q) ** 1.6 * (140 + 520 * r[:, 4]); yy = np.maximum(yy, 70 - 30 * (y < 70)); fr_ = np.clip((yy - 62) / 40, 0, 1); star = r[:, 4] > 0.965; tw = 0.75 + 0.35 * np.sin(1.6 * t + 40 * r[:, 3]); b = (q > 0) * np.minimum(1, q * 3) * fr_ * mix(5.4, 6.2, inn) * (0.45 + 0.9 * r[:, 4] ** 2) * tw * np.where(star, 5.0, 1.0); zz = np.clip(v / 1.2, 0, 1)[:, None]; col = k.TEA * 0.35 + k.WHT * 0.65; cc = (col[None] * (1 - zz) + (k.VIO * 0.75 + k.ICE * 0.25)[None] * zz); cc = np.where(star[:, None], cc * 0.4 + 0.6, cc); ping = np.where(onf, 1 + 1.6 * k.ping('zero2', 0.3, 1.0), 1.0); k.base(np.r_[x, np.zeros(s.N - n)], np.r_[yy, np.zeros(s.N - n)], np.r_[cc, np.zeros((s.N - n, 3))], np.r_[b * ping, np.zeros(s.N - n)], np.r_[mix(0.95, 1.3, inn) * np.where(star, 1.9, 1.0), np.ones(s.N - n)])
        if tau > T['tried'] - 0.2:                               # light where many of them gather (counted in steps of 0.1), and a short tail behind each one that is falling
            full_ = k.to('ones', 1.6, 0.6)
            for b_, h_ in enumerate(k.T['hist']):
                yc = Yv(0.1 * b_ + 0.05); yc > 60 and k.glow(1441, yc, k.mix(k.TEA * 0.4 + k.ICE * 0.6, k.VIO, min(1, b_ / 9)), 0.17 * h_ / 1700 * full_, 270, max(20, 0.062 * U))
            fa = (q > 0) & (q < 1) & (yy > 80)
            if fa.any():
                for d_ in np.arange(0.5, 4.6, 0.5): k.dots(x[fa], np.maximum(yy[fa] - d_ * 6.0 * (1 - q[fa]) ** 0.6, 62), cc[fa].astype('float32'), b[fa] * (0.36 - 0.07 * d_), 0.95)
        cnt = int(round(20000 * float((q >= 0.999).mean()))) if tau > T['tried'] else 0; k.lab(1441, 78, 'ONE GRAIN = ONE RANDOM STATE', k.WHT, k.to('thou', 0.5) * (1 - k.w('whether', 0.5)), 25); k.lab(1441, Y0 + U * 0.2 + 24, 'BELOW ZERO: 0 OF 20,000', k.LTEA, k.to('zero2', 0.4) , 30)
        return k.end()

    def k_threecatches(s, cfg, u, tau, t):
        """Three stops. A doorway neither law has gone through. All 222 notes under a reader's lamp, ten of them marked, number 220 not named. The violet law on a bench, struck with a test example, and holding. Then the first picture again: every proof still leaning on the old law."""
        k = s._E27(s, cfg, u, tau, t, (0, 60, 1010, 880)); T = k.cue; mix = k.mix; a1 = 1 - k.w('firm', 0.6, -0.3); a2 = k.to('firm', 0.7, 0.4) * (1 - k.w('sep', 0.6, -0.2)); a3 = k.to('sep', 0.7, 0.5) * (1 - k.w('nothing', 0.4, -0.65)); a4 = k.to('nothing', 0.5, 0.25)
        if a1 > 0.004:                                         # the doorway: tall, empty, and both laws still on this side of it
            q = k.to('neither', 0.8, 0.2) * a1; fr = k.w('been', 0.6); X0, X1, Yt, Yb = 600, 850, 190, 760; pr = [(X0, Yb), (X0, Yt + 125)] + [((X0 + X1) / 2 - 125 * math.cos(th), Yt + 125 - 125 * math.sin(th)) for th in np.linspace(0, np.pi, 40)] + [(X1, Yb)]; k.line(pr, k.WHT, (0.9 + 0.5 * fr) * a1, 2.6, upto=k.to('neither', 1.0, 0.2)); k.line([((x - 725) * 0.86 + 725, (y - 760) * 0.94 + 760) for x, y in pr], k.ICE, 0.5 * a1, 1.3, upto=k.to('neither', 1.0, 0.4)); k.glow(725, 470, k.ICE, 0.09 * q, 90, 210); k.glow(725, 775, k.ICE, 0.16 * q, 190, 18)
            for j, (c_, y) in enumerate(((k.GOLD, 420), (k.VIO, 560))): e = k.sp((tau - T['neither'] + 0.5 - 0.15 * j) / 1.3); xx = mix(-420, 0, e) + 12 * math.sin(0.8 * t + 2 * j) + 26 * k.ping('been', 0.3, 0.5); k.rod((130 + xx, y), (530 + xx, y), 11, c_, 1.25, al=a1, shine=((0.2 * t + 0.4 * j) % 1.3 - 0.15, 0.08, 0.6))
            k.lab(725, 792, 'PEER REVIEW', k.WHT, k.to('review', 0.5) * a1, 28); k.lab(330, 612, 'NEITHER HAS BEEN THROUGH IT', k.LGRY, k.to('been', 0.5, 0.6) * a1, 25)
        if a2 > 0.004:                                         # 222 notes, six rows of 37, all drawn; ten get a mark
            n = 222; i = np.arange(n); cx, cy = i % 37, i // 37; gx, gy = 72 + 23.6 * cx, 232 + 86 * cy; ME = 219; rs = np.random.RandomState(14); pool = np.array([j for j in range(200)]); ten = np.sort(rs.choice(pool, 10, replace=False)); tex = k.sheet('nt', 24, 64, 8, seed=8, tint=(0.13, 0.11, 0.24), inkc=(0.66, 0.62, 1.0)); ctex = k.sheet('nc', 24, 64, 8, seed=8, tint=(0.36, 0.10, 0.07), inkc=(1.0, 0.62, 0.5)); sweep = (tau - T['reviewed'] + 0.2) / (T['notes'] - T['reviewed'] + 0.3); lx = mix(20, 980, float(np.clip(sweep, 0, 1))); lamp = float(np.clip(sweep * 6, 0, 1) * np.clip((1.12 - sweep) * 5, 0, 1)); math2 = (tau - T['says']) / (T['checks'] - T['says']); lx2 = mix(20, 980, float(np.clip(math2, 0, 1))); lamp2 = float(np.clip(math2 * 6, 0, 1) * np.clip((1.12 - math2) * 5, 0, 1)); me = k.to('name', 0.6, 0.5)
            nmark = np.clip((tau - T['listed'] + 0.1 - np.arange(10) * 0.075) / 0.25, 0, 1)
            for j in range(n):
                hit = np.nonzero(ten == j)[0]; m = float(nmark[hit[0]]) if len(hit) else 0.0; x, y = gx[j], gy[j] - 9 * k.sp(m) * (m > 0); g = 0.75 + 1.3 * lamp * math.exp(-((x - lx) / 60) ** 2) + 0.55 * (x < lx) * (1 - k.to('listed', 0.6)); g *= 1 - 0.45 * k.to('listed', 0.6) * (m == 0) * (1 - 0.6 * lamp2 * math.exp(-((x - lx2) / 90) ** 2)); Q = [(x - 9.5, y - 34), (x + 9.5, y - 34), (x + 9.5, y + 34), (x - 9.5, y + 34)]
                if j == ME and me > 0: continue
                k.put(ctex if m > 0.5 else tex, Q, (g if m == 0 else 1.0 + 1.6 * math.exp(-max(0, tau - T['listed'] - hit[0] * 0.075) / 0.4)) if m <= 0.5 else 1.5, a2); m > 0.5 and k.glow(x, y, k.COR, 0.16 * a2, 26, 40)
            k.glow(lx, 450, k.WHT, 0.20 * lamp * a2, 50, 230); k.glow(lx2, 450, k.TEA, 0.20 * lamp2 * a2, 90, 230)
            if me > 0: e = me; x, y = gx[ME], mix(gy[ME], gy[ME] - 6, e); h_, w_ = mix(34, 46, e), mix(9.5, 34, e); k.put(k.sheet('n220s', 140, 190, 9, seed=31, tint=(0.17, 0.13, 0.34), inkc=(0.55, 0.50, 0.95), cover=0.95), [(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], 1.0, a2); k.C[int(y - 18):int(y + 18), int(x - 31):int(x + 31)] *= 1 - 0.7 * e * a2; k.ink('220', x, y, 30, k.WHT, 2.4 * e * a2); k.glow(x, y, k.VIO, 0.22 * e * a2, 60); k.lab(760, y + 62, 'NOT NAMED IN THE REPORT READ', k.LVIO, k.to('this', 0.4) * a2, 25)
            k.lab(470, 142, 'ALL 222 NOTES', k.LVIO, k.to('notes', 0.6) * a2 * (1 - k.w('listed', 0.4)), 28); k.lab(470, 142, 'TEN MARKED  (WHICH TEN: PLACES MADE UP)', k.LCOR, k.to('prove', 0.8) * a2, 25)
        if a3 > 0.004:                                         # the violet law on two rests; a test example falls on it, it gives, and it holds
            y0 = 540; hitT = T['tested'] + 0.35; q = tau - hitT; amp = 46 * math.exp(-max(0, q) * 2.6) * math.cos(max(0, q) * 9) if q > 0 else 0; q2 = tau - T['breaks'] + 0.15; amp2 = 44 * math.exp(-max(0, q2) * 3.6) * math.cos(max(0, q2) * 9) if q2 > 0 else 0; m = np.linspace(0, 1, 120); sag = (amp + amp2) * np.sin(np.pi * m); xs = 120 + 780 * m; ys = y0 + sag; firm_ = k.w('breaksit', 0.5, -0.1); k.line(np.c_[xs, ys], k.VIO, (2.3 + 1.0 * firm_) * a3, 6.5); k.line(np.c_[xs, ys], k.WHT, 1.6 * a3, 2.2); k.seg8((120, y0), (900, y0), k.VIO, 0.16 * a3, 48)
            for x in (150, 870): k.rod((x, y0 + 22), (x, 742), 9, k.ICE, 0.35, halo=0, al=a3); k.glow(x, 752, k.ICE, 0.12 * a3, 70, 12)
            # the example: a small cluster of systems, let fall
            ex = k.to('example', 0.5) if False else k.to('tested', 0.5, 0.1); hB = 330
            for (qq, st) in ((q, hitT), (q2, T['breaks'] - 0.15)):
                if qq is q2 and tau < T['found']: continue
                if qq is q and tau >= T['found']: continue
                if qq < 0: f = np.clip(1 + qq / 0.5, 0, 1); yy_ = mix(y0 - 48 - hB, y0 - 48, f * f)
                else: b_ = 1.05; yy_ = y0 - 48 + (amp if qq is q else amp2) - (abs(math.sin(min(qq, 1.4) * np.pi / 0.7)) * 120 * math.exp(-qq * 2.1) if qq < 1.4 else 0)
                for i, (dx, dy, r_) in enumerate(((-34, 4, 25), (8, -36, 21), (38, 10, 24))): k.orb(510 + dx, yy_ + dy, r_, k.WHT * 0.5 + k.TEA * 0.5, 0.8, ex * a3, ph=i)
                0 <= qq < 0.7 and k.glow(510, y0, k.WHT, 0.8 * math.exp(-qq / 0.15) * a3, 60, 34)
            aid = k.to('helped', 0.5, 0.2); k.orb(250, 250, 30, k.WHT * 0.55 + k.ICE * 0.45, 0.8, k.to('audit', 0.5) * a3, ph=3); k.orb(330, 250, 30, k.TEA, 0.9, aid * a3, ph=5); k.lab(290, 296, 'OUTSIDE AUDIT + AI', k.LICE, aid * a3, 25)
            for x_, on in ((250, k.to('audit', 0.6, 0.3)), (330, aid)): k.line([(x_, 282), (x_ + (150 if x_ == 250 else 110), y0 - 130)], k.ICE, 0.0 * on * a3, 1.0)
            k.lab(510, 612, 'NOTHING FOUND THAT BREAKS IT', k.LVIO, k.to('breaks', 0.4) * a3, 28); k.lab(510, 770, 'ONE EXAMPLE TESTED. NOT A CHECK OF THE WHOLE PROOF', k.LGRY, k.to('note', 0.5) * a3, 22)
        if a4 > 0:                                              # what the first picture showed, untouched: every proof still leans on the old law; the new ones shine above it and nothing leans on them yet
            k.cam(0.12 * math.sin(0.15 * t), 2.6, -8.5, 500, 512, 660); A, B = k.px([(-5.75, 1.9, 0.03), (5.75, 1.9, 0.03)])[0]
            for j, c_ in enumerate((k.GOLD, k.VIO)): x0 = 120 + 400 * j; y = 366 + 3 * math.sin(0.8 * t + 2 * j); k.rod((x0, y), (x0 + 360, y), 8, c_, 0.85, al=a4)
            k.glow(500, 748, k.ICE, 0.07 * a4, 380, 20); k.rod(A, B, 9, k.ICE, 1.25, al=a4, shine=((0.2 * t) % 1.3 - 0.15, 0.06, 0.5)); s._e27pages(k, 19, np.full(19, -99.0), 1.0, a4); k.line([A, B], k.ICE * 0.4 + 0.6, 0.55 * a4, 1.6); k.lab(500, 786, 'NOTHING PRACTICAL CHANGES YET', k.LICE, k.to('yet', 0.8) * a4, 25)
        k.motes(20, 130, 980, 850, k.ICE * 0.7, 0.5); return k.end()

    def k_borderland(s, cfg, u, tau, t):
        """A map in the dark with one lit border, the law of 1973. While the score is read: one rod becomes three; two routes go round the ends of one wall, an onlooker's light on one of them, an empty seat; the light shrinks to a small patch. Then 53 marks, one for each year, run round the border, and two new stretches of border are drawn inside it, with a pen still going."""
        k = s._E27(s, cfg, u, tau, t, (0, 250, 1920, 880)); T = k.cue; mix = k.mix; rise = k.to('years', 3.0, 1.2); k.cam(0.5 * math.sin(0.10 * t), mix(5.0, 6.4, rise), mix(-6.0, -5.2, rise), mix(960, 1010, rise), mix(352, 250, rise), 900)
        if 'map' not in k.T:                                   # hills, valleys and height lines, lit from the left; made once
            h = 0.62 * k.noise(2048, 1024, 620, 31) + 0.27 * k.noise(2048, 1024, 210, 32) + 0.11 * k.noise(2048, 1024, 70, 33); gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.6)); sh = np.clip(0.55 - 95 * gx + 55 * gy, 0.05, 1.7); q = np.abs((h * 17) % 1 - 0.5); mag = np.hypot(gx, gy) * 17; ln = np.clip(1 - (0.5 - q) / np.maximum(mag * 1.1, 1e-3), 0, 1) * np.clip(mag * 30, 0, 1); c = np.array([0.055, 0.12, 0.15], 'float32') * (1 - h[..., None]) + np.array([0.15, 0.17, 0.27], 'float32') * h[..., None]; rgb = c * sh[..., None] + ln[..., None] * np.array([0.10, 0.17, 0.20], 'float32'); k.T['map'] = np.dstack([rgb, np.ones_like(h)]).astype('float32')
        Pv = np.array([(-10.4, 11.0), (-8.0, 7.2), (-2.6, 5.7), (4.4, 5.9), (9.2, 7.8), (10.8, 11.6), (7.4, 15.8), (0.6, 17.4), (-6.8, 15.6)], 'float32'); g3 = lambda P, y=0.0: np.c_[P[:, 0], np.full(len(P), y), P[:, 1]]; scr, sc = k.px(g3(Pv))
        Z0, Z1, XW = 1.6, 30.0, 27.0; quad = k.px([(-XW, 0, Z1), (XW, 0, Z1), (XW, 0, Z0), (-XW, 0, Z0)])[0]; k.put(k.T['map'], quad, 1.0, 1.0, 0.0)
        # what is lit: inside the border; at "reach", only a small patch; then all of it again
        big = np.zeros((880, 1920), 'float32'); cv2.fillPoly(big, [np.round(scr).astype(np.int32)], 1.0); big = cv2.resize(cv2.GaussianBlur(cv2.resize(big, (480, 220), interpolation=cv2.INTER_AREA), (0, 0), 7), (1920, 880)); reach = k.to('reach', 0.8, 0.5) * (1 - k.w('years', 1.5, -0.3)); YY, XX = np.mgrid[0:880, 0:1920].astype('float32'); c0, z0 = k.px([(0, 0, 8.6)]); patch = np.clip(1.25 - np.hypot((XX - c0[0, 0]) / (1.55 * z0[0]), (YY - c0[0, 1]) / 40), 0, 1) ** 0.6; inside = big * mix(1.0, 0.03, reach) + 2.6 * patch * reach; hz = np.clip((np.arange(880, dtype='float32') - quad[0, 1]) / 90, 0, 1)[:, None]; k.C[:880] *= ((0.42 * (1 - 0.70 * reach) + (1.75 - 0.75 * k.to('now', 1.0, 0.4)) * inside) * hz)[..., None]
        # the border of 1973
        n9 = len(Pv); yrs = float(ease((tau - T['years'] + 0.1) / (T['map'] - T['years'] - 0.1))) if tau < T['map'] else 1.0; one = k.ping('border', 0.5, 1.4) + 0.7 * k.ping('had', 0.3, 0.8); bl = 0.66 * (1 - 0.62 * reach) + 0.22 * k.to('had', 0.8, 0.3) - 0.05 * k.to('now', 0.8, 0.3) + 0.5 * one
        for i in range(n9): a, b = scr[i], scr[(i + 1) % n9]; k.rod(a, b, 0.095 * (sc[i] + sc[(i + 1) % n9]) / 2, k.ICE, bl, halo=0.7, caps=False)
        for i in range(n9): k.dots([scr[i, 0]], [scr[i, 1]], k.ICE, 60 * bl, 3.4)
        # 53 marks, one for each year from 1973 to 2026, once round
        if tau > T['years'] - 0.4:
            seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[Pv, Pv[:1]], axis=0).T))]; f = (np.arange(53) + 0.5) / 53 * seg[-1]; loop = np.r_[Pv, Pv[:1]]; f = (f + seg[2]) % seg[-1]; mx, mz = np.interp(f, seg, loop[:, 0]), np.interp(f, seg, loop[:, 1]); cc = Pv.mean(0); ox, oz = mx - cc[0], mz - cc[1]; L_ = np.hypot(ox, oz); base_ = np.c_[mx + ox / L_ * 0.35, mz + oz / L_ * 0.35]; A, sA = k.px(g3(base_)); B, _ = k.px(g3(base_, 0.55)); on = np.clip(yrs * 54 - np.arange(53), 0, 1)
            for j in range(53): on[j] > 0 and k.line([A[j], mix(A[j], B[j], k.sp(on[j]))], k.ICE * 0.6 + k.s.WARM * 0.4, (1.0 + 1.6 * math.exp(-max(0, yrs * 54 - j - 1) / 3) * (yrs < 1)) * (1 - 0.55 * k.to('now', 0.8)), max(1.2, 0.030 * sA[j]))
            nyr = 1973 + int(round(53 * yrs)); k.lab(1640, 470, '53 YEARS, ONE MARK EACH', k.LICE, k.to('years', 0.5, 0.6) * (1 - k.w('now', 0.5, -0.4)), 25); k.lab(1640, 420, '1973' if yrs <= 0 else str(nyr), k.LICE, k.to('years', 0.4) * (1 - k.w('now', 0.5, -0.4)), 44)
        # one law becomes a family: three rods standing in the air over the map
        fam = 1 - k.w('proof', 0.6, -0.2)
        if fam > 0:
            q1 = k.to('one', 0.6) * fam; k.rod((1482, 456), (1812, 456), 10, k.ICE, 1.25 + 0.5 * k.ping('one'), al=q1, halo=0.8)
            for j, c_ in enumerate((k.GOLD, k.VIO)): e = k.sp((tau - T['one'] - 0.75 - 0.35 * j) / 0.8); e > 0 and k.rod((1482, 456 - 62 * (j + 1) * e), (1812, 456 - 62 * (j + 1) * e), 8, c_, 0.85, halo=0.6, al=fam * min(1, 2 * e))
            k.lab(1647, 484, 'ONE LAW, THEN A FAMILY', k.WHT, k.to('family', 0.6) * fam, 25)
        # two routes past one wall
        wl = k.to('routes', 0.8, 0.2) * (1 - k.w('reach', 0.7, -0.4))
        if wl > 0:
            h_ = 1.55 * k.sp(wl) if wl < 1 else 1.55; wx, wz = 2.7, 11.2; F = k.px([(-wx, h_, wz), (wx, h_, wz), (wx, 0, wz), (-wx, 0, wz)])[0]; Tp = k.px([(-wx, h_, wz + 0.5), (wx, h_, wz + 0.5), (wx, h_, wz), (-wx, h_, wz)])[0]
            go = float(ease((tau - T['routes'] - 0.1) / (T['wall'] - T['routes'] + 0.2))); th = np.linspace(0, 1, 90); paths = []
            for sg, c_ in ((-1, k.GOLD), (1, k.VIO)): xw = sg * (0.5 + 3.4 * np.sin(np.pi * np.clip(th, 0, 1)) ** 0.8); zw = 7.6 + 6.6 * th; paths.append((k.px(np.c_[xw, 0 * th, zw])[0], c_))
            far_ = 45                                          # the far half of each route goes behind the wall, so it is drawn first
            for p, c_ in paths: k.line(p, c_, 2.0 * wl, 3.4, upto=go, frm=0.5)
            g_ = k.sheet('wl2', 480, 160, 1, seed=2, tint=(0.17, 0.25, 0.34), inkc=(0, 0, 0), cover=0.80); k.put(g_, F, 0.95, wl); k.put(g_, Tp, 1.7, wl); k.line(np.r_[F, F[:1]], k.ICE, 0.5 * wl, 1.3)
            for p, c_ in paths: k.line(p, c_, 2.2 * wl, 3.8, upto=min(go, 0.5)); e_ = p[int(go * 89)]; k.glow(e_[0], e_[1], c_, 0.5 * wl, 22); k.dots([e_[0]], [e_[1]], k.WHT, 260 * wl, 4.0)
            ey = k.to('eyes', 0.6, 0.2) * wl; p_ = paths[1][0][46]; ey > 0 and (k.orb(p_[0] + 120, p_[1] - 84 - 30 * (1 - k.sp(ey)), 25, k.WHT * 0.7 + k.ICE * 0.3, 1.0, ey, ph=2), k.glow(p_[0] + 16, p_[1], k.WHT, 0.30 * ey, 80, 24), k.lab(p_[0] + 250, p_[1] - 98, 'OUTSIDE EYES', k.WHT, ey, 25))
            nr = k.to('noref', 0.5) * wl; th2 = np.linspace(0, 6.2832, 80); cx_, cy_ = 960, F[0, 1] - 46; nr > 0 and (k.line(np.c_[cx_ + 27 * np.cos(th2), cy_ + 27 * np.sin(th2)], k.COR, 1.0 * nr, 1.6, dash=7), k.lab(cx_ - 150, cy_ - 14, 'NO REFEREE YET', k.LCOR, nr, 25))
        reach > 0.01 and (k.glow(c0[0, 0], c0[0, 1], k.s.WARM, 0.16 * reach, 120, 30), k.orb(c0[0, 0], c0[0, 1] - 74, 17, k.s.WARM, 1.5, reach, ph=1), k.lab(c0[0, 0] + 330, c0[0, 1] - 16, 'REACH: A SMALL PATCH', k.LGOLD, reach, 25))
        # more border: two new stretches inside the old one, and a pen that has not finished
        nw = k.to('now', 0.8, 0.4)
        if nw > 0:
            def on_edge(i, f): return Pv[i] * (1 - f) + Pv[(i + 1) % n9] * f
            for (i0, f0, i1, f1, c_, key, lag, r_) in ((8, 0.45, 1, 0.55, k.GOLD, 'now', 0.0, 1.0), (3, 0.42, 5, 0.45, k.VIO, 'now', 0.75, 1.0)):
                a, b = k.px(g3(np.array([on_edge(i0, f0), on_edge(i1, f1)])))[0]; e = float(ease((tau - T[key] - lag + 0.1) / 1.3)); e > 0 and (k.rod(a, b, 0.105 * 78, c_, 0.90 + 0.5 * math.exp(-max(0, tau - T[key] - lag - 1.2) / 0.6) * (e >= 1), f1=e, glass=0.2, halo=1.5, caps=False), k.glow(*(a + (b - a) * e), k.WHT, 0.55 * (e < 1), 26))
            e = 0.62 * float(ease((tau - T['more'] + 0.2) / (T['draw'] - T['more'] + 0.5))); a, b = k.px(g3(np.array([on_edge(6, 0.25), on_edge(8, 0.30)])))[0]; e > 0 and (k.line([a, b], k.WHT, 1.7, 2.2, upto=e, dash=11), k.glow(*(a + (b - a) * e), k.WHT, 0.55, 24), k.dots(*[[v] for v in (a + (b - a) * e)], k.WHT, 300, 4.0))
            k.lab(212, 628, 'THE PHYSICISTS', k.LGOLD, k.to('more', 0.6, 0.2), 25); k.lab(1760, 628, 'THE AI', k.LVIO, k.to('more', 0.6, 0.6), 25); k.lab(1690, 440, 'BORDERS: AN ILLUSTRATION', k.LGRY, k.to('more', 0.6), 20)
        k.lab(scr[2, 0] + 330, scr[2, 1] + 18, 'THE LAW OF 1973', k.LICE, k.to('size', 0.6) * (1 - k.w('proof', 0.5, -0.3)) + k.to('had', 0.5) , 25)
        k.motes(0, 430, 1920, 850, k.ICE * 0.6, 0.5); return k.end(0)
    # <<< new_kinds_epic1227r.py
    # >>> new_kinds_idea87.py
    # ---- Idea 87, "What authors say they fixed" (30 Dec 2026). Seven pictures of their own, on real-looking paper and woven cloth under a lamp.
    # What they share: a repair you can SEE. Coral = the error, gold = what the author wrote and stitched, ice = the checker (a lens). Papers are cream and carry dark print; notes are dark cards with gold ink.
    # Places are pixels (1920 x 1080); every entry has c [960, 540], R 540.
    class _K87(_E27):
        from PIL import ImageFont as IF_
        T = {}; N8 = None; SCR = ImageDraw.Draw(Image.new('L', (8, 8)))
        LM = '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-%s.otf'
        GO = np.array([1.0, 0.70, 0.27], 'float32'); CO = np.array([1.0, 0.36, 0.24], 'float32'); CD = np.array([1.25, 0.16, 0.05], 'float32'); IC = np.array([0.55, 0.84, 1.0], 'float32'); TE = np.array([0.26, 0.86, 0.74], 'float32'); GR = np.array([0.50, 0.62, 0.68], 'float32')
        LGO = np.array([1.0, 0.82, 0.48]); LCO = np.array([1.0, 0.62, 0.50]); LIC = np.array([0.72, 0.90, 1.0]); LTE = np.array([0.45, 0.95, 0.82]); LGR = np.array([0.66, 0.74, 0.78]); LWH = np.array([0.90, 0.95, 0.96])
        # -- places
        @staticmethod
        def q3(x, y, w, h, yaw=0.0, pit=0.0, rol=0.0, z=1.0, D=1600.0):
            P = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], 'float32') * z; P = P @ rot_z(rol).T @ rot_x(pit).T @ rot_y(yaw).T; f = D / (D + P[:, 2]); return np.stack([x + P[:, 0] * f, y + P[:, 1] * f], 1).astype('float32')
        @staticmethod
        def hom(w, h, q): return cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'float32'), np.asarray(q, 'float32'))
        @staticmethod
        def at(M, P): return cv2.perspectiveTransform(np.asarray(P, 'float32').reshape(1, -1, 2), M)[0]
        def sub(k, M, x, y, w, h): return k.at(M, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        def key(k, K):                                          # a place that moves from key to key: rows of (seconds, values...), eased
            K = np.asarray(K, 'float32'); i = int(np.clip(np.searchsorted(K[:, 0], k.tau) - 1, 0, len(K) - 2)); f = float(ease((k.tau - K[i, 0]) / max(1e-3, K[i + 1, 0] - K[i, 0]))); return K[i, 1:] * (1 - f) + K[i + 1, 1:] * f
        # -- surfaces
        def font(k, f, sz):
            sz = int(round(sz)); key = ('fo', f, sz)
            if key not in k.T: k.T[key] = k.s.serif(sz) if f == 'serif' else k.IF_.truetype('/tmp/fonts/Allura.ttf' if f == 'hand' else k.LM % {'r': 'regular', 'i': 'italic', 'b': 'bold'}[f], sz)
            return k.T[key]
        def row(k, d, z, x, y, runs, sz, fill=255):               # runs of (font, words) on one baseline; gives back where it ends
            for f, tx in runs: F_ = k.font(f, sz * z); d.text((x * z, y * z), tx, font=F_, fill=fill, anchor='ls', stroke_width=1 if f in 'ri' else 0, stroke_fill=fill); x += d.textlength(tx, font=F_) / z
            return x
        def wid(k, runs, sz):
            key = ('wi', tuple(runs), sz)
            if key not in k.T: k.T[key] = sum(k.SCR.textlength(tx, font=k.font(f, sz)) for f, tx in runs)
            return k.T[key]
        @staticmethod
        def print_(d, z, rs, x, y, w, rows, lh, th=3.4, last=0.6, fill=190):          # small print, as word-long dashes
            for r_ in range(rows):
                q = 0.0; end = last if r_ == rows - 1 else 1.0
                while q < end - 0.03: l = rs.uniform(0.04, 0.15); e_ = min(end, q + l); d.rounded_rectangle([(x + q * w) * z, (y + r_ * lh) * z, (x + e_ * w) * z, (y + r_ * lh + th) * z], radius=th * z / 2, fill=fill); q = e_ + 0.018
        def paper(k, key, w, h, draw, seed=1, tone=1.0, col=(0.40, 0.330, 0.235)):
            """A sheet of cream paper with dark print. Kept once made."""
            key = ('pp', key)
            if key not in k.T:
                m = k.mask(w, h, lambda d, z: d.rounded_rectangle([z, z, (w - 1) * z, (h - 1) * z], radius=4 * z, fill=255)); nz = cv2.resize(k.noise(512, 512, 14, seed), (w, h)); nb = cv2.resize(k.noise(512, 512, 200, seed + 1), (w, h)); yy = np.linspace(0, 1, h, dtype='float32')[:, None]; L = (1.10 - 0.24 * yy) * (0.93 + 0.14 * nz) * (0.86 + 0.28 * nb)
                e = m - k.mask(w, h, lambda d, z: d.rounded_rectangle([3 * z, 3 * z, (w - 3) * z, (h - 3) * z], radius=3 * z, fill=255)); L = L * tone + 0.35 * np.clip(e, 0, 1); ink = k.mask(w, h, draw) if draw else 0 * m; k.T[key] = np.dstack([np.asarray(col, 'float32')[None, None] * (L * m * (1 - 0.97 * ink))[..., None], m]).astype('float32')
            return k.T[key]
        def card(k, key, w, h, hole=False):
            """A dark card with a fine gold edge: the author's note."""
            key = ('cd', key, w, h)
            if key not in k.T:
                m = k.mask(w, h, lambda d, z: d.rounded_rectangle([z, z, (w - 1) * z, (h - 1) * z], radius=9 * z, fill=255)); e = np.clip(m - k.mask(w, h, lambda d, z: d.rounded_rectangle([3.2 * z, 3.2 * z, (w - 3.2) * z, (h - 3.2) * z], radius=7 * z, fill=255)), 0, 1); nz = cv2.resize(k.noise(512, 512, 30, 9), (w, h)); yy = np.linspace(0, 1, h, dtype='float32')[:, None]
                k.T[key] = np.dstack([(np.array([0.035, 0.065, 0.080], 'float32')[None, None] * ((1.3 - 0.5 * yy) * (0.8 + 0.4 * nz))[..., None] + e[..., None] * k.GO * 0.55) * m[..., None], m * 0.96]).astype('float32')
            return k.T[key]
        def shade(k, q, a=0.6, dx=8, dy=16, grow=1.0):
            if a < 0.01: return
            if 'sh' not in k.T: m = np.zeros((96, 96), 'float32'); m[16:80, 16:80] = 1; k.T['sh'] = cv2.GaussianBlur(m, (0, 0), 6)
            c = q.mean(0); q = ((q - c) * 1.5 * grow + c + np.array([dx, dy], 'float32')).astype('float32'); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), (1920, 900))
            if x1 <= x0 or y1 <= y0: return
            M = cv2.getPerspectiveTransform(np.array([[0, 0], [96, 0], [96, 96], [0, 96]], 'float32'), q - np.array([x0, y0], 'float32')); k.C[y0:y1, x0:x1] *= 1 - a * cv2.warpPerspective(k.T['sh'], M, (int(x1 - x0), int(y1 - y0)))[..., None]
        def lay(k, m, q, col, b=1.0, dark=0.0):
            """A mask laid on four corners: takes light away (dark, for ink) and adds light of a colour."""
            if b < 0.004 and dark < 0.004: return
            q = np.asarray(q, 'float32'); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (1920, 900))
            if x1 <= x0 or y1 <= y0: return
            h, w = m.shape[:2]; M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'float32'), q - np.array([x0, y0], 'float32')); o = cv2.warpPerspective(m, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)[..., None]; c = k.C[y0:y1, x0:x1]
            if dark: c *= 1 - np.clip(o * dark, 0, 1)
            if b: c += o * (np.asarray(col, 'float32') * b)
        def type_(k, runs, sz, bold=0):                          # words as a mask, with 0.4 sz of room above the baseline and below it
            key = ('ty', tuple(runs), sz, bold)
            if key not in k.T: w = int(k.wid(runs, sz * 2) / 2) + 24; h = int(sz * 1.7); k.T[key] = k.mask(w, h, (lambda d, z: k.row(d, z, 12, sz * 1.15, runs, sz)) if not bold else (lambda d, z: d.text((12 * z, sz * 1.15 * z), runs[0][1], font=k.font(runs[0][0], sz * z), fill=255, anchor='ls', stroke_width=int(bold * z), stroke_fill=255)))
            return k.T[key]
        def set_(k, M, runs, sz, x, y, col, b=1.0, dark=0.0, upto=1.0, bold=0, z=1.0):
            """Words set on a sheet: x and y (the baseline) in the sheet's own places; M carries them to the screen. upto writes them from left to right."""
            m = k.type_(runs, sz, bold); h, w = m.shape
            if upto <= 0: return
            if upto < 1: m = m * np.clip((upto * (w + 30) - np.arange(w)) / 30, 0, 1).astype('float32')[None]
            cx, cy = x - 12 + w / 2, y - sz * 1.15 + h / 2; k.lay(m, k.sub(M, cx - w * z / 2, cy - h * z / 2, w * z, h * z), col, b, dark)
        def chip(k, M, x, y, w, h, a, col=(0.13, 0.018, 0.010)):    # a dark red tile under something wrong, so the coral on it burns
            if a > 0.01: q = k.sub(M, x, y, w, h); k.fill(q, col, 0.88 * a); k.line(np.concatenate([q, q[:1]]), k.CO, 0.8 * a, 1.5)
        # -- light
        def segs(k, A, B, col, b=1.0, S=1.0):                   # many short strokes at once; b may be one per stroke
            A = np.asarray(A, 'float32').reshape(-1, 2); B = np.asarray(B, 'float32').reshape(-1, 2)
            if not len(A): return
            L = np.hypot(*(B - A).T); st = 0.6 * max(S, 0.8); m = max(2, int(L.max() / st) + 1); f = ((np.arange(m) + 0.5) / m)[None, :, None]; P = (A[:, None] * (1 - f) + B[:, None] * f).reshape(-1, 2); bb = np.repeat(np.broadcast_to(np.asarray(b, 'float32'), (len(A),)) * (L / m), m); on = bb > 0.002; k.dots(P[on, 0], P[on, 1], col, bb[on] * 2.5066 * S, S)
        def lamp(k, field):                                     # the light in the room: a soft field over all that is drawn so far
            k.C[:896] *= cv2.resize(field.astype('float32'), (1920, 1080), interpolation=cv2.INTER_LINEAR)[:896, :, None]
        def pool(k, x, y, sx, sy): X, Y = k.N8; return np.exp(-((X - x) / sx) ** 2 / 2 - ((Y - y) / sy) ** 2 / 2)
        def fill(k, P, col, a=1.0):
            P = np.asarray(P, 'float32'); x0, y0 = np.maximum(np.floor(P.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int) + 3, (1920, 900))
            if x1 <= x0 or y1 <= y0 or a < 0.004: return
            m = np.zeros((y1 - y0, x1 - x0), 'uint8'); cv2.fillPoly(m, [np.round((P - (x0, y0)) * 16).astype('int32')], 255, cv2.LINE_AA, 4); m = (m.astype('float32') * (a / 255))[..., None]; c = k.C[y0:y1, x0:x1]; c *= 1 - m; c += m * np.asarray(col, 'float32')
        def lens(k, x, y, r, al=1.0, mag=1.5, lit=1.0, col=None):
            """The checker: a round lens held over the page. What is under it is larger and better lit."""
            if al < 0.01: return
            col = k.IC if col is None else col; R_ = r * 1.35; x0, x1, y0, y1 = int(max(0, x - R_)), int(min(1920, x + R_ + 1)), int(max(0, y - R_)), int(min(896, y + R_ + 1))
            if x1 <= x0 or y1 <= y0: return
            Y, X = np.mgrid[y0:y1, x0:x1].astype('float32'); dx, dy = X + 0.5 - x, Y + 0.5 - y; d = np.sqrt(dx * dx + dy * dy) / r; sh = np.clip(1.28 - np.sqrt((dx - 10) ** 2 + (dy - 20) ** 2) / r, 0, 1) * np.clip((d - 0.9) * 8, 0, 1); ins = np.clip((1 - d) * r + 0.5, 0, 1); g = mag - (mag - 1) * 0.55 * np.clip(d, 0, 1) ** 4; src = cv2.remap(k.C, x + dx / g - 0.5, y + dy / g - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); c = k.C[y0:y1, x0:x1].copy()
            rim = np.exp(-((d - 1.0) * r / 4.6) ** 2); an = np.arctan2(dy, dx); hi = np.exp(-((d - 0.90) / 0.035) ** 2) * np.clip(np.cos(an + 2.3), 0, 1) ** 6; out = c * (1 - 0.65 * sh * al)[..., None]; o2 = src * (0.92 + 0.16 * lit) + col * (0.004 + 0.05 * lit * np.clip(d, 0, 1) ** 4)[..., None]; out = out * (1 - ins * al)[..., None] + o2 * (ins * al)[..., None] + (col * 0.6 + 0.35)[None, None] * ((rim * 0.95 + hi * 0.55) * al)[..., None]; k.C[y0:y1, x0:x1] = out; k.glow(x, y, col, 0.035 * al * lit, r * 1.3)
        def pen(k, x, y, al=1.0, an=-0.95, L=330):
            """A nib with its holder, its point at x, y."""
            if al < 0.01: return
            c, s_ = math.cos(an), math.sin(an); R2 = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c); nib = [R2(0, 0), R2(26, -9), R2(58, -11), R2(74, -7), R2(74, 7), R2(58, 11), R2(26, 9)]; k.fill([(a + 10, b + 16) for a, b in nib], (0, 0, 0), 0.45 * al)
            hold = [R2(68, -9), R2(120, -13), R2(L, -8), R2(L, 8), R2(120, 13), R2(68, 9)]; k.fill([(a + 14, b + 22) for a, b in hold], (0, 0, 0), 0.35 * al); k.fill(hold, (0.06, 0.13, 0.15), al); k.line([R2(76, -5), R2(120, -8), R2(L - 6, -4)], k.IC, 0.55 * al, 1.6, taper=0.1); k.fill(nib, (0.72, 0.47, 0.17), al); k.fill([R2(0, 0), R2(26, -9), R2(58, -11), R2(74, -7), R2(74, -2), R2(20, -1)], (1.25, 0.92, 0.45), al); k.line([R2(3, 0), R2(40, 0)], (0, 0, 0), 0.1, 1.0); k.fill([R2(40, -2.6), R2(45, 0), R2(40, 2.6), R2(35, 0)], (0.05, 0.03, 0.01), al); k.glow(x, y, k.GO, 0.16 * al, 34)
        # -- the repair: a patch of paper stitched in with gold thread
        def patch(k, M, x, y, w, h, v, st, draw=None, z0=0.35, seed=5, gap=17.0, th=1.5, tint=(0.36, 0.42, 0.36)):
            """v = 0 to 1, the patch comes down; st = 0 to 1, it is sewn in. x, y, w, h in the sheet's own places."""
            if v <= 0.01: return None
            e = k.sp(v); zz = 1 + z0 * (1 - e); lift = 60 * (1 - e); q = k.sub(M, x - w * (zz - 1) / 2, y - h * (zz - 1) / 2 - lift, w * zz, h * zz); k.shade(q, 0.55 * min(1, v * 2), 3 + 14 * (1 - e), 5 + 30 * (1 - e)); a = min(1.0, v * 3); k.put(k.paper(('patch', w, h, seed), int(w), int(h), draw, seed=seed, col=tint), q, 1.12, a)
            if st > 0:
                per = 2 * (w + h); n = int(per / gap); s_ = (np.arange(n) + 0.5) / n * per; e_ = 7.0; A, B = [], []
                for q_ in s_:
                    if q_ < w: p, nr = (x + q_, y), (0.35, -1)
                    elif q_ < w + h: p, nr = (x + w, y + q_ - w), (1, 0.35)
                    elif q_ < 2 * w + h: p, nr = (x + w - (q_ - w - h), y + h), (-0.35, 1)
                    else: p, nr = (x, y + h - (q_ - 2 * w - h)), (-1, -0.35)
                    A.append((p[0] - nr[0] * e_, p[1] - nr[1] * e_)); B.append((p[0] + nr[0] * e_, p[1] + nr[1] * e_))
                A, B = k.at(M, A), k.at(M, B); f = np.clip(st * (n + 2) - np.arange(n), 0, 1); B_ = A + (B - A) * f[:, None]; k.segs(A + (2, 3), B_ + (2, 3), (0, 0, 0), 0.0); k.segs(A, B_, k.GO, 1.5 * (f > 0) * (1 + 1.5 * np.exp(-((np.arange(n) - st * (n + 2) + 2) / 2.0) ** 2) * (st < 1)), th); c = q.mean(0); k.glow(c[0], c[1], k.GO, 0.13 * st, 0.36 * np.ptp(q[:, 0]) + 20, 0.5 * np.ptp(q[:, 1]) + 16)
                j = min(n - 1, int(st * (n + 1)))
                if st < 1: return B[j]
            return None
        def script(k, txt, sz, x, y, b=1.0, upto=1.0, col=None, rol=0.0, bold=1, left=True, z=1.0):
            """Handwriting in light, straight on the screen, starting at x with its baseline at y. Gives back where the pen is."""
            m = k.type_([('hand', txt)], sz, bold); h, w = m.shape; c, s_ = math.cos(rol), math.sin(rol); x = x if left else x - (w - 24) * z / 2; M = np.array([[z * c, -z * s_, x], [z * s_, z * c, y], [0, 0, 1]], 'float32'); k.set_(M, [('hand', txt)], sz, 0, 0, k.GO if col is None else col, 1.35 * b, 0.0, upto, bold); u_ = np.clip(upto, 0, 1) * (w - 24); return x + z * c * u_, y + z * s_ * u_ - 6 * math.sin(k.tau * 23) * (upto < 1)
        def cloth(k, x0, y0, w, h, n, al=1.0, gain=1.0, drop=1.0, ph=0.0, gold=(), mend=(), mr=0.0, fr=16, col=(0.20, 0.33, 0.35), folds=3.2, sway=3.0, seed=3, gw=None, rake=None):
            """Woven cloth hung from its top edge: n upright threads across w. gold = (which thread, share of its length, brightness)."""
            if al < 0.01: return
            X0, X1, Y0, Y1 = int(max(0, x0 - 12)), int(min(1920, x0 + w + 13)), int(max(0, y0)), int(min(896, y0 + h + fr + 1)); Y, X = np.mgrid[Y0:Y1, X0:X1].astype('float32'); Y += 0.5; X += 0.5; t = k.t; v = np.clip((Y - y0) / h, 0, 1.2); dis = lambda y_, v_: sway * v_ * np.sin(0.55 * t + 0.011 * y_ + ph); u = (X - x0 + dis(Y, v)) / w * n; i = np.floor(u); f = u - i; i = i.astype(int); ok = (i >= 0) & (i < n); i = np.clip(i, 0, n - 1); p = w / n
            rs = np.random.RandomState(seed); J = (rs.uniform(0.80, 1.20, n) if w / n > 3 else rs.uniform(0.45, 1.35, n)).astype('float32'); Ln = (h + fr * rs.uniform(0.1, 1, n)).astype('float32'); st = rs.uniform(0, 1, n).astype('float32'); d_ = ease(np.clip(drop * 1.7 - 0.7 * st, 0, 1)).astype('float32'); edge = np.clip(y0 + (Ln * d_)[i] - Y, 0, 1); dep = 0.85 if p > 3.5 else 0.5; prof = 1 - dep * np.abs(2 * f - 1.15) ** 2; wy = max(4.4, min(9.0, p * 1.35)); wf = 0.80 + 0.20 * np.cos(np.pi * (Y / wy + (i % 2))); wf = np.where(Y > y0 + h, 0.9, wf)
            fo = 0.70 + 0.30 * np.sin(X * 6.2832 * folds / w + 0.9 * np.sin(0.009 * Y + ph) + 0.30 * t + ph) + 0.10 * np.sin(X * 6.2832 * folds * 2.3 / w + ph * 2); L = np.clip(prof, 0.12, 1) * wf * fo * J[i]
            if rake: L = L * (1 + rake[2] * np.exp(-((X + 0.35 * (Y - y0) - rake[0]) / rake[1]) ** 2))
            for mx, my, mw, mh, *m1 in mend:                         # a mend in the cloth's own colour: the weave turns, and nothing else
                mr = m1[0] if m1 else mr
                a_ = np.clip(np.minimum(np.minimum(X - mx, mx + mw - X), np.minimum(Y - my, my + mh - Y)) / 1.5, 0, 1) * mr; g_ = (Y / p) % 1.0; L2 = (1 - 0.8 * np.abs(2 * g_ - 1) ** 2) * (0.82 + 0.18 * np.cos(np.pi * (X / wy + np.floor(Y / p) % 2))) * fo * 1.12; ed = np.exp(-(np.minimum(np.minimum(np.abs(X - mx), np.abs(X - mx - mw)) + 99 * ((Y < my) | (Y > my + mh)), np.minimum(np.abs(Y - my), np.abs(Y - my - mh)) + 99 * ((X < mx) | (X > mx + mw))) / 1.6) ** 2) * ((X + Y) % 13 < 8); L = L * (1 - a_) + L2 * a_ + 0.95 * ed * mr
            m = (ok * edge * al)[..., None]; c = k.C[Y0:Y1, X0:X1]; c *= 1 - m; c += m * (np.asarray(col, 'float32')[None, None] * (L * gain)[..., None])
            for i0, share, b in gold:
                if b <= 0.01 or share < 0.02: continue
                yy = np.linspace(y0 + 1, y0 + h * share, 60); vv = (yy - y0) / h; xx = x0 + (i0 + 0.5) / n * w - dis(yy, vv); gs = gw or max(1.25, 0.34 * p); f_ = 0.88 + 0.12 * np.sin(xx * 6.2832 * folds / w + 0.9 * np.sin(0.009 * yy + ph) + 0.30 * t + ph); k.line(np.stack([xx, yy], 1), k.GO, 1.55 * b * al * float(f_.mean()), gs); k.glow(float(xx.mean()), float(yy.mean()), k.GO, 0.20 * b * al, 16, max(12.0, 0.30 * h * share))
        def done(k, x0=80, y0=140, x1=1840, y1=850, col=None, b=0.45, last=False): k.motes(x0, y0, x1, y1, k.s.acc * 0.4 + k.s.WARM * 0.3 if col is None else col, b); return k.end(0 if last else 0.45)

    def k_realerr(s, cfg, u, tau, t):
        """Errors that were planted are found at once; a real one is on the page and the lens passes over it. Then the author's pen strikes it, a patch is sewn in, a note is left; and the back of the note becomes a tally of 45."""
        if cfg.get('thumb'): u, tau = 0.5, float(cfg['thumb'])
        k = s._K87(s, cfg, u, tau, t, (0, 350, 1920, 880)); PW, PH = 1300, 560; Q = lambda dx: np.array([(372 + dx, 384), (1548 + dx, 384), (1716 + dx * 1.1, 884), (204 + dx * 1.1, 884)], 'float32'); eq = [(90, '2 + 2 = ', '4', '5'), (530, '7 < ', '9', '3'), (840, '3 × 3 = ', '9', '6')]
        def p1(d, z):
            k.print_(d, z, np.random.RandomState(4), 100, 60, 1100, 2, 34, 9)
            for x, a_, b_, c_ in eq: k.row(d, z, x, 262, [('r', a_)], 84)
            k.print_(d, z, np.random.RandomState(5), 100, 340, 1100, 6, 36, 9)
        LEM = [('b', 'Lemma 2.  '), ('i', '(a + b)² = ')]; BAD, NEW = [('i', 'a² + b²')], [('i', 'a² + 2ab + b²')]; lx = 100 + k.wid(LEM, 52)
        def p2(d, z):
            k.print_(d, z, np.random.RandomState(14), 100, 46, 1100, 1, 34, 9, 1.0); k.row(d, z, 100, 148, [('b', 'Lemma 1.  '), ('i', 'a(b + c) = ab + ac')], 52); k.print_(d, z, np.random.RandomState(15), 100, 188, 1100, 1, 34, 9, 0.8); k.row(d, z, 100, 292, LEM, 52); k.print_(d, z, np.random.RandomState(17), 100, 344, 1100, 1, 34, 9, 0.7); k.row(d, z, 100, 442, [('b', 'Lemma 3.  '), ('i', '(ab)c = a(bc)')], 52); k.print_(d, z, np.random.RandomState(19), 100, 484, 1100, 2, 34, 9)
        sw = k.to('real', 0.9, 0.35); pg1, pg2 = k.paper('s1a', PW, PH, p1, 11), k.paper('s1b', PW, PH, p2, 12); fl = k.w('how', 0.75, -0.35); lit = 1 - 0.75 * fl
        if sw < 1:
            q = Q(-1900 * sw); M = k.hom(PW, PH, q); k.shade(q, 0.6); k.put(pg1, q)
            for j, (x, a_, b_, c_) in enumerate(eq):
                xx = x + k.wid([('r', a_)], 84); pl = float(np.clip((tau - (k.cue['plant'] - 0.55 + 0.27 * j)) / 0.42, 0, 1)); k.set_(M, [('r', b_)], 84, xx, 262, k.CO, 0, 0.9 * (1 - min(1, pl * 3)))
                if pl > 0: dz = 1 - k.sp(pl); k.chip(M, xx - 13, 262 - 130 * dz - 74, 70, 92, min(1, pl * 3)); k.set_(M, [('b', c_)], 84, xx - 2, 262 - 130 * dz, k.CO, 1.9 * min(1, pl * 3), 0, z=1 + 0.3 * dz); cc_ = k.at(M, [(xx + 20, 236 - 130 * dz)])[0]; k.glow(cc_[0], cc_[1], k.CO, 0.10 * pl, 46)
        if sw > 0:
            q = Q(1900 * (1 - sw)); M = k.hom(PW, PH, q); k.shade(q, 0.6); k.put(pg2, q); pt = k.w('paper', 0.75, -0.62); stc = k.w('paper', 0.95, -0.05); k.set_(M, BAD, 52, lx, 292, k.CO, 0, 0.9)
            sk = k.w('fix', 0.45, -0.25)
            if sk > 0: A = k.at(M, [(lx - 8, 280)])[0]; B = k.at(M, [(lx + k.wid(BAD, 52) + 10, 272)])[0]; k.set_(M, BAD, 52, lx, 292, k.CD, 0.8 * sk); k.line([A, B], k.CO, 2.2, 3.2, upto=sk)
            nd = k.patch(M, lx - 14, 236, k.wid(NEW, 52) + 34, 76, pt, stc, lambda d, z: k.row(d, z, 16, 56, NEW, 52), seed=21, th=2.0)
        # the lens
        E_ = []; M1 = k.hom(PW, PH, Q(0)); c_ = k.cue
        for x, a_, b_, cc in eq: E_.append(k.at(M1, [(x + k.wid([('r', a_ + '0')], 84) - 22, 236)])[0])
        ln = lambda x, y: k.at(M1, [(x, y)])[0]; a, b = ln(120, 128), ln(1180, 128); d, e = ln(120, 412), ln(1180, 412); f1, g1, h1, i1, j1 = ln(1030, 128), ln(1090, 150), ln(1075, 215), ln(1010, 300), ln(1060, 330)
        x, y = k.key([(0, *a), (0.6, *a), (2.5, *b), (3.0, *d), (4.6, *e), (5.6, 1650, 560), (c_['easyf'] - 0.15, 1650, 560), (c_['easyf'] + 0.05, *E_[0]), (c_['easyf'] + 0.24, *E_[0]), (c_['easyf'] + 0.42, *E_[1]), (c_['easyf'] + 0.56, *E_[1]), (c_['easyf'] + 0.74, *E_[2]), (9.2, *E_[2]), (10.0, 1600, 520), (10.7, *f1), (11.5, *g1), (12.2, *h1), (12.9, *i1), (13.5, *j1), (14.4, 1840, 640), (21, 1850, 640)])
        seen = 1 - k.w('who', 1.2, 0.2); la = min(1.0, tau / 0.5) * (1 - k.w('some', 0.5, -0.1))
        for j in range(3):
            fd = float(np.clip((tau - (c_['easyf'] + 0.05 + 0.32 * j)) / 0.22, 0, 1)) * (1 - min(1, sw * 5))
            if fd > 0: an = np.linspace(-1.9, -1.9 + 6.3 * fd, 60); kx = k.at(M1, [(eq[j][0] + k.wid([('r', eq[j][1] + '0')], 84) - 22, 236)])[0]; k.line(np.stack([kx[0] + 52 * np.cos(an), kx[1] + 47 * np.sin(an)], 1), k.IC, 1.7, 2.4); k.glow(kx[0], kx[1], k.IC, 0.16 * fd, 50)
        k.lens(x, y, 96, la, lit=0.35 + 0.65 * seen, mag=1.5 - 0.42 * sw)
        qm = k.w('who', 0.6, -0.2) * (1 - k.w('some', 0.4, -0.3))      # on the real page nothing is ringed: the page carries no mark, and the lens can only ask
        if qm > 0: k.fill([(x + 62 * math.cos(v), y + 62 * math.sin(v)) for v in np.linspace(0, 6.283, 48)], (0.02, 0.05, 0.065), 0.72 * qm); k.ink('?', x, y - 4, 96, k.IC * 0.7 + 0.3, 1.5 * qm)
        if not k.th: k.lab(1500, 344, 'FORMULAS: MADE UP FOR THE PICTURE', k.LGR, k.w('plant', 0.5, -0.3) * (1 - k.w('how', 0.4, -0.4)), 24)
        # the author's pen and the note
        ps = k.w('some', 0.8); pw = 1 - k.w('how', 0.4, -0.5)
        if ps > 0 and pw > 0 and sw >= 1:
            A = k.at(M, [(lx - 8, 280)])[0]; B = k.at(M, [(lx + k.wid(BAD, 52) + 10, 272)])[0]; px, py = k.key([(c_['some'], 1900, 330), (c_['fix'] - 0.3, *A), (c_['fix'] + 0.2, *B), (c_['fix'] + 0.7, B[0] + 150, B[1] - 60), (c_['paper'] + 0.6, B[0] + 170, B[1] - 40), (c_['leave'] + 0.1, 1130, 730), (c_['how'] - 0.3, 1500, 725)])
        nt = k.w('leave', 0.6, -0.5); nx, ny = k.mix(1340, 960, fl), k.mix(728, 640, fl); W2, H2 = k.mix(590, 1180, fl), k.mix(128, 400, fl); hf = abs(math.cos(math.pi * fl))
        k.lamp((0.62 * (0.62 if k.th else 1) + 0.22 * k.pool(x, y, 380, 240) * la + 0.38 * k.pool(960, 600, 620, 300)) * lit)
        if nt > 0:
            e_ = k.sp(nt); q = k.q3(nx, ny + 190 * (1 - e_), W2, max(6.0, H2 * hf), rol=-0.02 * (1 - fl)); k.shade(q, 0.6 * nt); k.put(k.card('s1n', 590, 200), q, 1 + 0.5 * fl, min(1, nt * 2)); k.glow(nx, ny, k.GO, 0.10 * nt, W2 * 0.36, 90)
            wr = k.w('leave', 0.95, 0.0); end_ = None
            if fl < 0.5: end_ = k.script('I fixed an error here', 68, nx - 254, ny + 22, 1.0 * (1 - 2 * fl), wr, rol=-0.02)
            else:
                tl = float(np.clip((tau - c_['how'] - 0.38) / (c_['countede'] - c_['how'] - 0.42), 0, 1)) * 45; i = np.arange(45); g_ = i // 5; r_ = i % 5; X = nx - 4 * 116 + g_ * 116 + (r_ - 1.5) * 19; jt = s.rnd[:45]; f = np.clip(tl - i, 0, 1); A = np.stack([X + 5 * jt[:, 0] + 4, ny - 78 + 10 * jt[:, 1]], 1); B = np.stack([X + 5 * jt[:, 2] - 4, ny + 78 + 10 * jt[:, 3]], 1); cr = r_ == 4; gx = nx - 4 * 116 + g_ * 116; A[cr] = np.stack([gx - 46, ny + 42 + 8 * jt[:, 1]], 1)[cr]; B[cr] = np.stack([gx + 46, ny - 46 + 8 * jt[:, 2]], 1)[cr]; k.segs(A, A + (B - A) * f[:, None], k.GO, 1.5 * (f > 0), 3.0)
        if ps > 0 and pw > 0 and sw >= 1:
            if nt > 0 and end_ is not None and 0 < wr < 1: px, py = end_
            k.pen(px, py, min(1, ps * 2) * pw)
        if k.th: k.box = (715, 350, 1665, 880); k.C *= 1.0; k.G *= 0.7
        return k.done(120, 380, 1800, 850)

    def k_commentbox(s, cfg, u, tau, t):
        """Two versions of one paper side by side, a small comment box under each. The second box opens wide: housekeeping is typed in it and fades, then the author writes, and the note lights the error in the old version and the sewn fix in the new one."""
        k = s._K87(s, cfg, u, tau, t, (985, 60, 1920, 880)); k.ef = 26; PW, PH = 430, 520; LEM = [('i', '(a + b)² =')]; BAD, NEW = [('i', 'a² + b²')], [('i', 'a² + 2ab + b²')]
        def pg(d, z, sd, tail):
            rs = np.random.RandomState(31); d.rounded_rectangle([60 * z, 40 * z, 370 * z, 54 * z], radius=4 * z, fill=235); d.rounded_rectangle([110 * z, 66 * z, 320 * z, 80 * z], radius=4 * z, fill=235); k.print_(d, z, rs, 40, 112, 350, 4, 18, 6); k.row(d, z, 40, 236, [('b', 'Lemma 2.')], 44); k.row(d, z, 40, 296, LEM, 50); k.print_(d, z, rs, 40, 410, 350, 5, 18, 6)
        pp = k.paper('s2p', PW, PH, lambda d, z: pg(d, z, 1, None), 33); c = k.cue; v2 = k.to('version', 1.2); ap = min(1.0, tau / 0.9); old, new, lab_ = k.w('old', 0.7), k.w('neww', 0.7), k.w('author', 0.75, -0.35); wide = k.w('most', 0.9, -0.4)
        x1, x2 = k.mix(1430, 1218, v2), k.mix(1430, 1668, v2); zz = 0.92; cy = k.mix(410, 386, wide); br = 0.012 * math.sin(0.5 * t); bx = [None, None]
        for j, (x, a, yaw) in enumerate(((x1, ap, 0.10), (x2, min(1, v2 * 4), -0.10))):
            if a <= 0: continue
            q = k.q3(x, cy + 4 * math.sin(0.7 * t + j), PW, PH, yaw=yaw * v2 + br, z=zz); M = k.hom(PW, PH, q); k.shade(q, 0.6 * a); foc = 1 + (0.30 * old * (1 - new) - 0.25 * new * (1 - lab_)) * (1 if j == 0 else -1); k.put(pp, q, foc, a); by = 360
            if j == 0: k.set_(M, BAD, 50, 52, by, k.CO, 0, 0.9 * a * (1 - old)); k.chip(M, 36, by - 48, k.wid(BAD, 50) + 32, 68, old); k.set_(M, BAD, 50, 52, by, k.CO, 1.75 * old, 0)
            if j == 0 and old > 0:
                A = k.at(M, [(46, by + 34), (52 + k.wid(BAD, 50) + 6, by + 34)]); w_ = np.linspace(0, 1, 60); P = A[0] * (1 - w_[:, None]) + A[1] * w_[:, None]; P[:, 1] += 4 * np.sin(w_ * 50); k.line(P, k.CO, 1.9, 2.0, upto=old); k.glow(*k.at(M, [(140, by - 12)])[0], k.CO, 0.20 * old * (1 - 0.4 * new), 90, 46); bx[0] = k.at(M, [(150, by + 42)])[0]
            if j == 1: k.patch(M, 34, by - 50, k.wid(NEW, 50) + 34, 72, min(1.0, v2 * 1.2), k.w('fix', 1.0, -0.55), None, seed=35, gap=15, th=1.7); k.set_(M, NEW, 50, 50, by, k.CO, 0, 0.95, k.w('neww', 0.95, 0.05)); bx[1] = k.at(M, [(170, by + 30)])[0]
            k.lab(x, k.mix(116, 88, wide), 'VERSION %d' % (j + 1), k.LCO if (j == 0 and old > 0.5) else (k.LTE if (j == 1 and new > 0.5) else k.LWH), a * float(np.clip(v2 * 2.5 - 1.5, 0, 1)), 30)
            # its small comment box
            sb = k.w('small', 0.8, 0.12 * j) * (1 - (k.w('most', 0.6, -0.3)))
            if sb > 0:
                yb = 696; e_ = k.sp(sb); q = k.q3(x, yb, 370 * e_, 84); k.put(k.card('s2s', 370, 84), q, 1.2, min(1, sb * 2)); k.glow(x, yb, k.GO, 0.08 * sb, 150, 40); fi = k.w('fills', 0.9, 0.1)
                if j == 0 or True:
                    n_ = 26; f = np.arange(n_ * 5) / (n_ * 5); P = np.stack([x - 150 + 250 * f, yb + 6 - 10 * np.sin(f * 60 + j) * (0.6 + 0.4 * np.sin(f * 23 + j)) - 3 * np.sin(f * 131)], 1); k.line(P, k.GO, 1.0 * sb, 1.5, upto=fi); cx = x - 150 + 250 * fi
                    k.line([(cx + 6, yb - 20), (cx + 6, yb + 20)], k.GO, 1.1 * sb * (0.5 + 0.5 * (math.sin(tau * 6) > 0)), 1.4)
        # the box, opened wide
        if wide > 0:
            e_ = k.sp(wide); q = k.q3(k.mix(x2, 1443, wide), k.mix(696, 742, wide), k.mix(370, 860, e_), k.mix(84, 176, e_)); k.shade(q, 0.5 * wide); k.put(k.card('s2w', 860, 176), q, 1.2, min(1, wide * 2)); hk = 1 - k.w('but', 0.6, -0.1); k.lab(1443, 666, 'THE COMMENT BOX OF VERSION 2' if False else 'COMMENT BOX', k.LGO, wide, 24)
            I_ = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'float32'); xs = 1052
            for key, tx in (('p12', '12 pages, '), ('f3', '3 figures, '), ('acc', 'accepted somewhere')):
                up = k.w(key, 0.8, -0.05); k.set_(I_, [('r', tx)], 46, xs, 757, k.GR + 0.15, 1.0 * hk, 0, up); xs += k.wid([('r', tx)], 46)
            up = float(np.clip((tau - c['two'] + 0.05) / (c['twoe'] - c['two'] - 0.1), 0, 1))
            if up > 0: pe = k.script('version 2 corrects an error in a lemma', 64, 1443, 770, 1.0 + 0.35 * k.ping('label'), up, left=False, bold=1); k.glow(1443, 745, k.GO, 0.10 * up + 0.14 * lab_, 330, 50); 
            if lab_ > 0:                                        # the note points at both: what was wrong, and what mended it
                for j, bz in enumerate(((1190, 654), (1690, 654))):
                    p0 = np.array(bz); p1 = bx[j]; f = np.linspace(0, 1, 60)[:, None]; mid = (p0 + p1) / 2 + np.array([24 if j == 0 else -24, 0]); P = p0 * (1 - f) ** 2 + 2 * mid * f * (1 - f) + p1 * f ** 2; k.line(P, k.GO, 1.5, 1.9, upto=lab_, run=(((tau * 0.6) % 1.3), 0.09, 1.4)); 
                    if lab_ > 0.9: k.dots([p1[0]], [p1[1]], k.GO, 120.0, 4.2)
            if 0 < up < 1: k.pen(pe[0], pe[1], 1.0, L=240)
        k.lamp(0.72 + 0.45 * k.pool(1443, 420, 520, 380))
        return k.done(1010, 130, 1880, 850)

    def k_threefields(s, cfg, u, tau, t):
        """Three terraces of 1,500 stalks each, one stalk for one paper. The revised ones stand up (847, 827, 738), 52 come into ear where the wording rule marks them, a light reads them, 45 turn gold and seven fold and are set aside."""
        k = s._K87(s, cfg, u, tau, t, (0, 60, 990, 880)); c = k.cue; NC, NR = 75, 20; N = NC * NR; REV = (847, 827, 738); MK = (24, 4, 24); AD = (21, 3, 21); NM = ('QUANTUM PHYSICS', 'MACHINE LEARNING', 'MATHEMATICS (COMBINATORICS)'); TOP = (186, 384, 582)
        if 's3' not in k.T:
            rs = np.random.RandomState(87); D = []
            for j in range(3):
                ro = np.repeat(np.arange(NR), NC); co = np.tile(np.arange(NC), NR); d = ro / (NR - 1.0); x = 500 + (co - (NC - 1) / 2 + rs.uniform(-0.38, 0.38, N)) * (10.7 + 1.25 * d); yb = 86 * d + rs.uniform(-1.5, 1.5, N); rk = rs.permutation(N); rev = rk < REV[j]; ok = np.nonzero(rev & (ro > 1) & (ro < NR - 1) & (co > 3) & (co < NC - 4))[0]
                pick = []; lo_, hi_ = x[ok].min(), x[ok].max(); sl = (hi_ - lo_) / MK[j]          # the marked ones stand far enough apart to be counted
                for v in range(MK[j]): goal = lo_ + (v + 0.5 + rs.uniform(-0.20, 0.20)) * sl; cand = ok[np.abs(x[ok] - goal) < 7]; pick.append(int(rs.choice(cand)) if len(cand) else int(ok[np.argmin(np.abs(x[ok] - goal))]))
                assert rev.sum() == REV[j] and len(set(pick)) == MK[j]
                pick = np.array(pick)[np.argsort(x[np.array(pick)])]; no = np.zeros(MK[j], bool); no[rs.permutation(MK[j])[:MK[j] - AD[j]]] = True; D.append(dict(x=x, yb=yb, d=d, rev=rev, pick=pick, no=no, ph=rs.uniform(0, 6.28, N), h=rs.uniform(0.8, 1.2, N), o=rs.uniform(0, 1, N), lean=rs.uniform(-1, 1, N)))
            k.T['s3'] = D
        D = k.T['s3']; aside = []; na = 0; F = np.linspace(0, 1, 5)
        for j in range(3):
            q = D[j]; gr = k.w(0.1, 1.9, 0.28 * j); nm = k.w(('q', 'm', 'c')[j], 0.7, -0.25); pn = k.ping(('q', 'm', 'c')[j], 0.3, 1.4); up = k.to('reve', 2.4) ; y0 = TOP[j] + 74; x, d = q['x'], q['d']; g_ = np.clip(gr * 1.7 - 0.7 * (x / 1000), 0, 1); r_ = np.clip(up * 1.6 - 0.6 * q['o'], 0, 1) * q['rev']; r_ = r_ * r_ * (3 - 2 * r_)
            if gr <= 0: continue
            wind = np.sin(0.9 * t - x * 0.010 + 0.8 * j) + 0.5 * np.sin(2.1 * t - x * 0.023 + q['ph'] * 0.5); H_ = (15 + 8 * d) * q['h'] * g_ + (27 + 13 * d) * q['h'] * r_; H_[q['pick']] += (27 * k.w('marked', 0.9, -0.3)); wx = (2.5 + 5.5 * r_) * wind * 0.8 + q['lean'] * 3; yb = y0 + q['yb']
            PX = x[:, None] + wx[:, None] * F[None] ** 2; PY = yb[:, None] - H_[:, None] * F[None]; q['tip'] = (PX[:, -1], PY[:, -1]); L = np.zeros((190, 1000, 3), 'uint8'); oy = y0 - 88; P = np.round(np.stack([PX, PY - oy], 2) * 16).astype('int32'); k.fill([(30, y0 - 6), (970, y0 - 6), (990, y0 + 92), (10, y0 + 92)], (0.018, 0.045, 0.045), 0.35 * gr)
            for b in range(5):
                on = (d >= b / 5) & (d <= (b + 1) / 5) if b == 4 else (d >= b / 5) & (d < (b + 1) / 5); dm = 0.42 + 0.58 * (b + 1) / 5
                for rv in (0, 1):
                    sel = on & (q['rev'] == bool(rv)); m_ = up if rv else 0; col = (np.array([58, 82, 88]) * (1 - m_ * rv) + np.array([44, 128, 112]) * m_ * rv) * (dm ** 1.6) * gr * (1 + 1.5 * pn); cv2.polylines(L, list(P[sel]), False, tuple(float(v) for v in col), 1, cv2.LINE_AA, 4)
            fd = np.clip((np.arange(1000) - 8) / 40, 0, 1) * np.clip((992 - np.arange(1000)) / 40, 0, 1); k.C[oy:oy + 190, 0:1000] += L.astype('float32') / 255 * 1.0 * fd[None, :, None].astype('float32'); k.glow(500, y0 + 50, s.acc, 0.03 * gr + 0.02 * up + 0.22 * pn, 330, 44)
            # the marked ones come into ear
            sweep = float(np.clip((tau - c['read'] - 0.62 * j) / 0.80, 0, 1)); lx = 20 + 960 * sweep; ra = min(1, sweep * 8) * min(1, (1 - sweep) * 8); re_ = k.to('reale', 1.9, -0.15)
            for n_, i in enumerate(q['pick']):
                tx, ty = float(PX[i, -1]), float(PY[i, -1]); mk = float(np.clip((tau - c['error'] + 0.15 - (c['bug'] - c['error']) * (x[i] / 1000)) / 0.35, 0, 1)); st_ = k.w('marked', 0.9, -0.3) * (1 - mk)
                if st_ > 0: k.line([(float(PX[i, 0]), float(PY[i, 0])), (float(PX[i, 2]), float(PY[i, 2])), (tx, ty)], s.acc * 0.6 + 0.35, 0.55 * st_, 1.2)
                if mk <= 0: continue
                rd = float(np.clip((lx - tx) / 40, 0, 1)) if sweep > 0 else 0; ad = 0 if q['no'][n_] else float(np.clip(re_ * 2 - (tx / 1000), 0, 1)); out = k.w('rest', 1.3, 0.10 * na) if q['no'][n_] else 0
                if q['no'][n_]: aside.append((tx, ty, out, mk, na)); na += 1
                if out < 1: 
                    col = k.IC * (1 - ad) + k.GO * ad; b_ = mk * (1 + 0.5 * rd) * (1 - out); k.fill([(tx, ty - 13), (tx + 4.6, ty - 3), (tx, ty + 6), (tx - 4.6, ty - 3)], col * (0.95 + 0.6 * ad), b_ if b_ < 1 else 1); k.glow(tx, ty - 3, col, (0.16 + 0.24 * ad) * mk * (1 - out), 11 + 4 * ad); k.line([(float(PX[i, 0]), float(PY[i, 0])), (float(PX[i, 2]), float(PY[i, 2])), (tx, ty)], col, 1.0 * mk * (1 - out), 1.3)
            if ra > 0: k.glow(lx, y0 + 10, k.IC, 0.34 * ra, 46, 70); k.line([(lx, y0 - 66), (lx, y0 + 88)], k.IC, 0.8 * ra, 1.6, taper=0.4)
            k.lab(56 + len(NM[j]) * 9.0, TOP[j] - 47, NM[j], k.LWH * (1 - min(1, pn)) + k.LTE * min(1, pn), nm, 30); a2 = up * (1 - k.w('real', 0.4, -0.1)); txt = '%d REVISED' % REV[j] if tau > c['reve'] - 0.1 else '%d REVISED' % int(REV[j] * up); k.lab(850, TOP[j] - 44, txt, k.LTE, a2 * (1 - k.w('marked', 0.4)), 25); k.lab(850, TOP[j] - 44, '%d MARKED' % MK[j], k.LIC, k.w('markede', 0.5, -0.3) * (1 - k.w('real', 0.5, 0.2)), 25); k.lab(830, TOP[j] - 44, '%d REAL ADMISSIONS' % AD[j], k.LGO, k.w('real', 0.6, 0.7), 25)
        # the seven that use the word for something else
        for tx, ty, out, mk, n_ in aside:
            if out <= 0: continue
            e = float(ease(out)); X_, Y_ = 500 + (n_ - 3) * 78, 772; x_ = tx + (X_ - tx) * e; y_ = ty + (Y_ - ty) * e - 40 * math.sin(math.pi * e); rl = 1.35 * e; c_, s_ = math.cos(rl), math.sin(rl); G = lambda a, b: (x_ + a * c_ - b * s_, y_ + a * s_ + b * c_); k.fill([G(0, -15), G(6, -3), G(0, 8), G(-6, -3)], k.GR * 0.95, 1.0); k.line([G(0, 6), G(1, 24), G(5, 42)], k.GR, 0.8, 1.3); k.glow(x_, y_, k.GR, 0.10, 14)
        a_ = [k.w(q_, 0.35, -0.1) for q_ in ('est', 'pub', 'sty')]
        for tx_, a, b in (('AN ESTIMATE OF ERRORS', a_[0], a_[1]), ("A PUBLISHER'S DISCLAIMER", a_[1], a_[2]), ('A STYLING SLIP', a_[2], 0)): k.lab(500, 806, tx_, k.LGR + 0.12, a * (1 - b), 28)
        k.lab(500, 806, 'ONE STALK = ONE PAPER', k.LGR, k.w('took', 0.8, 0.3) * (1 - k.w('rule', 0.5, -0.1)), 26)
        rc = k.w('rule', 0.7, 0.0) * (1 - k.w('read', 0.6, -0.3))      # the rule: a card with its words, written before the counting
        if rc > 0:
            k.put(k.card('s3r', 760, 72), k.q3(500, 798 + 30 * (1 - k.sp(rc)), 760, 72), 1.2, min(1, rc * 1.6)); k.lab(236, 786, 'WORDS LIKE', k.LIC, rc, 25)
            for tx_, xx_, ky in (('error', 440, 'error'), ('mistake', 606, 'mistake'), ('bug', 768, 'bug')): h_ = k.w(ky, 0.25, -0.1); k.ink(tx_, xx_, 804, 44, k.GR * (1 - h_) + (k.IC * 0.7 + 0.3) * h_, rc * (0.55 + 1.0 * h_) * (1.0 if tau > c['marked'] else k.w('rule', 0.8, 0.5)))
        return k.done(30, 100, 970, 850)

    def k_goldthreads(s, cfg, u, tau, t):
        """Cloth as a rate: 100 threads for 100 revised papers, the admissions in gold (2.8, 2.5 and 0.4 of a thread). Then machine learning's 827 threads across the frame with three in gold; then the same cloth twice, once plain and once mended in its own colour."""
        k = s._K87(s, cfg, u, tau, t, (0, 270, 1920, 880)); c = k.cue; go = k.w('t3', 0.8, -0.75); back = k.w('arch', 0.9, -0.4); two = k.w('either', 0.9, -0.3); NM = ('MATHEMATICS (COMBINATORICS)', 'QUANTUM PHYSICS', 'MACHINE LEARNING'); PL = ((30, 1.0), (52, 1.0), (74, 0.8)), ((36, 1.0), (60, 1.0), (82, 0.5)), ((55, 0.4),)
        ct = (('three', 0.0, 0.32), ('two', 0.0, 0.32), ('less', 0.25, 0.0)); w0, h0, y0 = 500, 372, 402; al1 = (1 - go)
        if al1 > 0 or (back > 0 and two < 1):
            for j in range(3):
                x0 = 120 + j * 590; dr = k.w('per', 1.9, -0.75 + 0.18 * j); foc = k.w(('comb', 'quant', 'ml')[j], 0.6, -0.2); nx_ = k.w(('quant', 'ml', 'ml')[j], 0.6, -0.2) if j < 2 else 0; bright = 0.62 + 0.38 * foc * (1 - 0.35 * nx_); key, lg, st = ct[j]; G = [(i0, sh * k.w(key, 0.9, lg - 0.5 + st * n_), 1.0) for n_, (i0, sh) in enumerate(PL[j])]
                if al1 > 0: k.cloth(x0, y0, w0, h0, 100, al1, bright, dr, ph=1.3 * j, gold=G, seed=3 + j); k.line([(x0 - 16, y0 - 3), (x0 + w0 + 16, y0 - 3)], k.IC * 0.6 + 0.2, 0.9 * al1 * min(1, dr * 3), 3.0); k.lab(x0 + w0 / 2, 808, NM[j], k.LGO if foc and not nx_ else k.LWH, al1 * max(0.45, foc) * min(1, dr * 2), 26)
                b2 = back * (1 - two)
                if b2 > 0: pu = max(k.ping(q, 0.2, 0.5) for q in ('arch', 'box', 'day')); y2 = 474; k.cloth(x0, y2, w0, 306, 100, b2, 0.78 + 0.5 * pu, 1.0, ph=1.3 * j, gold=[(a, b, 1.0) for a, b in PL[j]], seed=3 + j); k.lab(x0 + w0 / 2, 808, NM[j] + ' ', k.LWH, max(0.0, 2 * back - 1) * (1 - two), 26); 
            b2 = back * (1 - two)
            if b2 > 0: k.line([(90, 470), (1830, 470)], k.IC * 0.6 + 0.2, 1.1 * b2 * (1 + 0.8 * max(k.ping(q, 0.2, 0.5) for q in ('arch', 'box', 'day'))), 3.4)
            k.lab(1450, 320, 'ONE THREAD = ONE REVISED PAPER', k.LGR, al1 * k.w('perse', 0.6, -0.5), 26)
            for q, nq, tx in (('arch', 'box', 'SAME ARCHIVE'), ('box', 'day', 'SAME COMMENT BOX'), ('day', 'either', 'SAME STARTING DAY')): k.lab(1390, 392, tx, k.LTE, k.w(q, 0.3, -0.1) * (1 - k.w(nq, 0.3, -0.2)), 36)
        gb = go * (1 - back)
        if gb > 0:
            wd = k.mix(500, 1740, go); xx = k.mix(1300, 90, go); G = [(i0, 1.0, k.w('t3', 0.5, -0.1 + 0.22 * n_)) for n_, i0 in enumerate((187, 402, 655))]; k.cloth(xx, 402, wd, 374, 827, gb, 1.0, 1.0, ph=2.6, gold=G, seed=5, folds=6.5, sway=5, gw=2.0); k.line([(xx - 20, 399), (xx + wd + 20, 399)], k.IC * 0.6 + 0.2, 1.0 * gb, 3.2); k.lab(960, 808, 'MACHINE LEARNING: 3 OF 827 REVISED PAPERS', k.LGO, max(0.0, 2 * gb - 1) * k.w('t3', 0.6), 28)
        if two > 0:
            for j, (key, tx, col) in enumerate((('fewer', 'FEWER ERRORS', k.LWH), ('orr', 'FIXED WITHOUT SAYING SO', k.LWH))):
                x0 = 120 + 890 * j; a = two * (0.55 + 0.45 * k.w(key, 0.6, -0.2)); G = [(q, 1.0, 1.0) for q in (47, 108, 165)]; hm = k.w('orr', 0.6, -0.25); rx = x0 - 160 + 1130 * float(np.clip((tau - c['orr'] + 0.1) / 2.3, 0, 1)); md = [(x0 + a, b, c1, d1, hm * (0.42 + 0.95 * math.exp(-((x0 + a + c1 / 2 - rx + 70) / 190) ** 2))) for a, b, c1, d1 in ((96, 530, 88, 66), (214, 660, 112, 70), (352, 512, 84, 72), (436, 640, 98, 60), (540, 530, 74, 58), (660, 600, 104, 76))] if j else (); lift = 0.70 + 0.5 * k.w(key, 0.6, -0.2) - (0.18 * k.w('orr', 0.6, -0.2) if j == 0 else 0)
                k.cloth(x0, 474, 790, 306, 210, two, lift, k.w('either', 0.8, -0.2 + 0.25 * j) if 0 else 1.0, ph=2.0, gold=G, mend=md, mr=k.w('fix', 1.4, -0.2) if j else 0, seed=7, folds=4.2, gw=1.8, rake=(rx, 110, 0.85 * hm * float(np.clip((c['orr'] + 2.35 - tau) / 0.3, 0, 1))) if j else None); k.line([(x0 - 14, 470), (x0 + 804, 470)], k.IC * 0.6 + 0.2, 1.0 * two, 3.2); k.lab(x0 + 395, 808, tx, col, k.w(key, 0.5, -0.2) * two, 32)
            k.lab(1405, 396, 'EITHER COULD BE TRUE', k.LCO, k.w('fix', 0.5, -0.3), 32); k.lab(1405, 340, 'MENDS: AN ILLUSTRATION', k.LGR, k.w('orr', 0.6, 0.1), 24)
        return k.done(60, 300, 1860, 850)

    def k_bluntnotes(s, cfg, u, tau, t):
        """Three pages and what went wrong with them: a plus that should be a minus cracks the theorem under it; a section is cut out and carried off with its bug; a hand writes across a whole draft. Then 45 note cards: 24 have a pin, and the pin goes into a place on the page, where a checker's lens can be scored against it."""
        k = s._K87(s, cfg, u, tau, t, (0, 60, 1920, 880)); k.ef = 26; c = k.cue; W_, H_ = 520, 620; bt = k.w('n24', 0.8, -0.35); I_ = np.eye(3, dtype='float32')
        def b1(d, z): rs = np.random.RandomState(51); k.print_(d, z, rs, 48, 50, 424, 3, 22, 7); k.row(d, z, 48, 178, [('b', 'Lemma 1.')], 40); k.print_(d, z, rs, 48, 292, 424, 3, 22, 7)
        def bx(d, z): d.rounded_rectangle([3 * z, 3 * z, 421 * z, 157 * z], radius=6 * z, outline=255, width=3 * z); k.row(d, z, 24, 62, [('b', 'Main theorem.')], 44); k.print_(d, z, np.random.RandomState(52), 24, 92, 372, 2, 26, 8)
        def b2(d, z): rs = np.random.RandomState(53); k.row(d, z, 48, 84, [('b', '4  Method')], 40); k.print_(d, z, rs, 48, 112, 424, 4, 22, 7); d.rounded_rectangle([36 * z, 222 * z, 484 * z, 432 * z], radius=3 * z, fill=255); k.print_(d, z, rs, 48, 540, 424, 3, 22, 7); k.row(d, z, 48, 510, [('b', '6  Results')], 40)
        def bs(d, z): k.row(d, z, 14, 52, [('b', '5  Examples')], 40); k.print_(d, z, np.random.RandomState(54), 14, 82, 420, 5, 23, 7)
        def b3(d, z): rs = np.random.RandomState(55); d.rounded_rectangle([90 * z, 50 * z, 430 * z, 66 * z], radius=5 * z, fill=235); d.rounded_rectangle([150 * z, 80 * z, 370 * z, 96 * z], radius=5 * z, fill=235); k.print_(d, z, rs, 48, 150, 424, 20, 22, 7)
        def b4(d, z):
            rs = np.random.RandomState(56)
            for y, nm in ((44, 'Lemma 1.'), (152, 'Proof.')): k.row(d, z, 40, y + 14, [('b', nm)], 40); k.print_(d, z, rs, 40, y + 38, 330, 2, 20, 7)
            k.row(d, z, 440, 58, [('b', '2  Section')], 40); k.print_(d, z, rs, 440, 82, 330, 3, 20, 7); d.rounded_rectangle([440 * z, 156 * z, 770 * z, 250 * z], radius=4 * z, outline=230, width=3 * z); d.line([(456 * z, 236 * z), (530 * z, 210 * z), (600 * z, 220 * z), (680 * z, 178 * z), (754 * z, 168 * z)], fill=230, width=5 * z)
            k.row(d, z, 440, 286, [('b', 'Figure 1.')], 34)
        P_ = [k.paper('s5%d' % i, W_, H_, f, 51 + i) for i, f in enumerate((b1, b2, b3))]; ent = [min(1.0, tau / 0.8), k.w('o2', 0.8, -0.35), k.w('o3', 0.8, -0.35)]; gone = [ent[1], ent[2], 0.0]; fa = 1 - bt
        if fa > 0:
            for i in range(3):
                en, go = ent[i], gone[i]
                if en <= 0: continue
                x = 1476 + 520 * (1 - k.sp(en)) * (i > 0) - go * (1476 - 1084); y = 462 + (290 - 220 * i) * go; z = 1.10 * (1 - go) + 0.30 * go; al = min(1.0, en * (9 if i else 2.5)) * fa; 
                if go > 0.6 and i == 0 and gone[1] > 0: pass
                q = k.q3(x, y, W_, H_, yaw=0.05 * math.sin(0.5 * t + i) * (1 - go), rol=(-0.03 + 0.03 * i) * go, z=z); M = k.hom(W_, H_, q); k.shade(q, 0.6 * al); k.put(P_[i], q, 1.0 - 0.45 * go, al)
                if i == 0:
                    F_ = [('i', '(a '), ('r', '−'), ('i', ' b)² = a² ')]; F2 = [('i', ' 2ab + b²')]; w1, wp = k.wid(F_, 38), k.wid([('r', '+')], 38); k.set_(M, F_, 38, 30, 246, k.CO, 0, 0.95 * al); k.set_(M, F2, 38, 30 + w1 + wp, 246, k.CO, 0, 0.95 * al); hot = k.w('s1', 0.5, -0.1); k.set_(M, [('r', '+')], 38, 30 + w1, 246, k.CO, 0, 0.95 * al * (1 - hot)); k.set_(M, [('b', '+')], 38, 30 + w1 - 2, 246, k.CD, 0.95 * hot * al, 0.95 * hot * al, z=1 + 0.7 * hot + 0.25 * k.ping('s1')); sp_ = k.at(M, [(30 + w1 + 14, 234)])[0]; k.glow(sp_[0], sp_[1], k.CO, 0.13 * hot * al, 50 * z); ar_ = 17 * z * (1 + 0.5 * k.ping('s1')); k.fill([(sp_[0] + 1.75 * ar_ * math.cos(v), sp_[1] + 1.75 * ar_ * math.sin(v)) for v in np.linspace(0, 6.283, 40)], (0.10, 0.02, 0.012), 0.80 * hot * al); k.segs([(sp_[0] - ar_, sp_[1]), (sp_[0], sp_[1] - ar_)], [(sp_[0] + ar_, sp_[1]), (sp_[0], sp_[1] + ar_)], k.CO, 2.2 * hot * al, 2.6 * z)
                    br = k.w('broke', 0.75, -0.1); ha = k.w('thm', 0.6, -0.1); rs = np.random.RandomState(5); cx_ = 30 + w1 + 14; n_ = 26; CR = np.stack([cx_ + np.interp(np.arange(n_), [0, 13, 25], [0, -62, -20]) + rs.uniform(-13, 13, n_) * (np.arange(n_) > 0), np.linspace(256, 588, n_)], 1); bxm = k.mask(424, 160, bx); jx = np.interp(np.arange(160) + 400, CR[:, 1], CR[:, 0]) - 48; lm = (np.arange(424)[None] < jx[:, None]).astype('float32')
                    for sg, mk in ((-1, lm), (1, 1 - lm)):
                        key = ('s5pt', sg); 
                        if key not in k.T: T_ = k.paper('s5bx', 424, 160, bx, 57, 1.05).copy(); k.T[key] = T_ * mk[..., None]
                        cx, cy = 260 + sg * 13 * ha, 480 + (18 * ha if sg > 0 else 6 * ha); an = sg * 0.055 * ha; R2 = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]); Q4 = np.array([(-212, -80), (212, -80), (212, 80), (-212, 80)]) @ R2.T + (cx, cy); k.put(k.T[key], k.at(M, Q4), 1.0 - 0.45 * go, al)
                    if br > 0: pc = k.at(M, CR); k.line(pc + (2, 1), (0, 0, 0), 0.0); k.line(pc, k.CO, 2.0 * al * (1 - 0.4 * go), 2.6 * (0.6 + 0.4 * (1 - go)), upto=br); k.glow(*pc[int((n_ - 1) * br)], k.CO, 0.30 * al * (1 - go), 40)
                if i == 1:
                    cut = k.w('rem', 1.5, -0.1); fx = 330 * cut ** 1.6; fy = -26 * math.sin(math.pi * min(1, cut * 1.3)) + 150 * cut ** 2.4; sa = al * (1 - go) * float(np.clip((1.12 - cut) / 0.3, 0, 1)) if cut > 0.7 else al
                    hole = [(36, 222), (484, 222), (484, 432), (36, 432)]; hq = k.at(M, hole); k.fill(hq, (0.012, 0.03, 0.034), al)
                    A = k.at(M, hole + hole[:1]); k.line(A, k.CO, 1.5 * al * k.w('sec', 0.5), 1.9, dash=13)
                    if cut < 1 or sa > 0:
                        an = 0.22 * cut; R2 = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]); Q4 = np.array([(-224, -105), (224, -105), (224, 105), (-224, 105)]) @ R2.T + (260 + fx, 327 + fy); q4 = k.at(M, Q4); k.shade(q4, 0.5 * sa * min(1, cut * 3), 10, 26); k.put(k.paper('s5s', 448, 210, bs, 58, 1.08), q4, 1.0, sa); Mb = k.hom(448, 210, q4)
                        bw = k.w('sec', 0.5); wk = (tau - c['sec']) * 46; bxp = 300 + 60 * math.sin(wk / 60); byp = 142 + 22 * math.sin(wk / 23); he = 0.6 * math.cos(wk / 60); O_ = lambda a, b: (bxp + a * math.cos(he) - b * math.sin(he), byp + a * math.sin(he) + b * math.cos(he)); el = lambda a, b, ra, rb: [O_(a + ra * math.cos(v), b + rb * math.sin(v)) for v in np.linspace(0, 6.283, 28)]      # a small beetle, for the bug
                        LG = [(O_(o, 0), O_(o + 5 * sg2 * 0 + 6 * math.sin(tau * 16 + o + sg2) + (o - 0) * 0.5, sg2 * 27)) for o in (-13, 0, 13) for sg2 in (-1, 1)]
                        for a, b in LG: k.line(k.at(Mb, [a, ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2), b]), k.CO, 1.3 * bw * sa, 1.5)
                        k.fill(k.at(Mb, el(0, 0, 23, 15)), (0.95, 0.20, 0.11), bw * sa); k.fill(k.at(Mb, el(22, 0, 8, 8)), (0.45, 0.10, 0.06), bw * sa); k.line(k.at(Mb, [O_(-22, 0), O_(16, 0)]), (0.1, 0.02, 0.01), 0.1); k.fill(k.at(Mb, el(-4, -6, 11, 3)), (1.3, 0.62, 0.45), 0.8 * bw * sa)
                if i == 2:
                    a0, a1 = k.at(M, [(58, 566), (468, 56)]); up = float(np.clip((tau - c['this'] - 0.35) / (c['wrong'] - c['this'] - 0.45), 0, 1)); f = np.linspace(0, 1, 70)[:, None]; P = a0 * (1 - f) + a1 * f + np.stack([5 * np.sin(9 * f[:, 0]), 7 * np.sin(6 * f[:, 0] + 1)], 1)      # one stroke across the whole draft
                    if up > 0: k.line(P + (3, 5), k.CO, 0.35 * al, 6.0, upto=up); k.line(P, k.CO, 2.4 * al, 4.4, upto=up); k.glow(*P[int(69 * up)], k.CO, 0.16 * al, 60)
                    if 0 < up < 1: k.pen(*P[int(69 * up)], al, L=300)
        for i, (tx, a_, b_) in enumerate((('a sign error broke the main theorem', c['s1'], c['thm'] + 0.45), ('a section removed: a bug', c['sec'], c['bug'] - 0.1), ('this draft is wrong', c['this'], c['wrong']))):      # each note on its own slip, as it is spoken
            v = float(np.clip((tau - a_ + 0.55) / 0.55, 0, 1)); fl = float(ease((tau - c['wrong'] - 0.12 - 0.07 * i) / 0.55))
            if v <= 0 or fl >= 1: continue
            e = k.sp(v); w_ = (850, 620, 540)[i]; x0, y0 = 112 + w_ / 2 - 90 * (1 - e), 232 + 134 * i; gx, gy = 1443 + (i - 7) * 58, 176; X, Y, zz = k.mix(x0, gx, fl), k.mix(y0, gy, fl) - 70 * math.sin(math.pi * fl), k.mix(1.0, 0.09, fl); al = min(1, v * 2) * (1 - max(0.0, fl * 3 - 2)); on = 1.0 if i == (0 if tau < c['sec'] - 0.5 else 1 if tau < c['this'] - 0.5 else 2) else 0.72; q = k.q3(X, Y, w_, 108, rol=(-0.012, 0.010, -0.008)[i], z=zz); k.shade(q, 0.55 * al); k.put(k.card(('s5n', i), w_, 108), q, 1.2 * on, al); k.glow(X, Y, k.GO, 0.05 * al * on, w_ * 0.3 * zz, 34); wr = float(np.clip((tau - a_ + 0.02) / (b_ - a_), 0, 1))
            if wr > 0: k.script(tx, 64, X - (w_ / 2 - 34) * zz, Y + 20 * zz, 1.1 * al * on, wr, rol=(-0.012, 0.010, -0.008)[i], z=zz)
        if bt > 0:
            say = k.w('say', 0.9, -0.5); PG = k.paper('s5map', 810, 300, b4, 61); q = k.q3(1443, 628, 810, 300, z=1.0 * (0.9 + 0.1 * bt)); M = k.hom(810, 300, q); k.shade(q, 0.6 * bt); k.put(PG, q, 0.92, bt); rs = np.random.RandomState(24); has = np.zeros(45, bool); has[rs.permutation(45)[:24]] = True; SP = ((206, 44, 'lem'), (150, 152, 'pro'), (636, 44, 'se'), (600, 196, 'fig')); tk = k.w('that', 0.7, -0.2)
            for i in range(45):
                r_, cc = divmod(i, 15); a = float(np.clip(bt * 2.2 - 0.03 * i, 0, 1)); xx = 1443 + (cc - 7) * 58; yy = 176 + r_ * 74 - 40 * (1 - a) + 2 * math.sin(t + i); lit = say * has[i]; qq = k.q3(xx, yy, 48, 58, rol=0.05 * math.sin(i * 2.3)); k.put(k.card('s5c', 48, 58), qq, (1.0 + 1.6 * lit) if has[i] else (1.0 - 0.15 * say), a); A = np.array([(xx - 14, yy - 12 + 10 * v) for v in range(3)]); k.segs(A, A + np.array([(26, 0), (20, 0), (24, 0)]), k.GO * (0.5 + 0.5 * lit) + (0 if has[i] else 0.06), (0.55 + 0.6 * lit) * a, 1.1)
                if lit > 0: k.dots([xx], [yy - 24], k.GO, 90 * lit * a, 3.4); k.glow(xx, yy, k.GO, 0.10 * lit * a, 26)
            k.lab(1443, 380, '24 PINNED TO A PLACE, 21 NOT', k.LGO, k.w('say', 0.6) * (1 - 0 * tk), 27)
            for j, (px, py, key) in enumerate(SP):              # the four kinds of place, one after another
                a = k.w(key, 0.45, -0.15); 
                if a <= 0: continue
                p = k.at(M, [(px + (30 if j != 2 else 40), py)])[0]; e = k.sp(a); y_ = p[1] - 150 * (1 - e); k.line([(p[0], p[1]), (p[0] + 9, y_ - 30)], k.GO, 1.6 * a, 1.8); k.fill([(p[0] + 9 + 9 * math.cos(v), y_ - 34 + 9 * math.sin(v)) for v in np.linspace(0, 6.283, 24)], k.GO * 1.2, a); k.glow(p[0], p[1], k.GO, 0.20 * a + 0.2 * k.ping(key), 36); 
            pt = [k.at(M, [(px + (30 if j != 2 else 40), py)])[0] for j, (px, py, _) in enumerate(SP)]; L_ = k.key([(c['that'] - 0.3, 1860, 800), (c['mach'] - 0.1, 1560, 690), (c['scored'] - 0.4, 1500, 660), (c['scored'] + 0.25, pt[1][0], pt[1][1]), (30, pt[1][0], pt[1][1])]); hit = k.w('scored', 0.4, 0.2); k.lens(L_[0], L_[1], 62, tk, mag=1.35)
            if hit > 0: k.glow(*pt[1], k.GO, 0.5 * hit * (0.6 + 0.4 * math.sin(tau * 5)), 46); an = np.linspace(0, 6.283, 90); rr = 62 + 26 * hit; k.line(np.stack([pt[1][0] + rr * np.cos(an), pt[1][1] + rr * np.sin(an)], 1), k.GO, 1.5 * hit * (1.25 - hit * 0.6), 2.0)
            k.lab(1443, 806, 'LENS: THE MACHINE.  PIN: THE AUTHOR.', k.LIC, tk, 27); k.lab(1443, 430, 'HOW A SCORE WOULD WORK', k.LWH, tk, 27)
        return k.done(1010, 130, 1880, 850)

    def k_hundredthousand(s, cfg, u, tau, t):
        """A bolt of cloth unrolls: 100,000 crossings, one for each revised paper, and 1,866 of them stitched in gold. Two finished cloths lie in front of it, for the sets others published. Then one lamp, one reader, a pile of comments with only the top one read, and the cloth of the silent papers."""
        k = s._K87(s, cfg, u, tau, t, (0, 60, 990, 880)); c = k.cue; NX, NY = 250, 400; ro = float(np.clip((tau - 0.9) / (c['pape'] - 0.9), 0, 1)); ro = 0.05 + 0.95 * (0.5 * ro + 0.5 * float(ease(ro)))
        if 's6' not in k.T: rs = np.random.RandomState(6); X_, Z_ = np.meshgrid((np.arange(NX) + 0.5) / NX * 2 - 1, (np.arange(NY) + 0.5) / NY); X_, Z_ = X_.ravel().astype('float32'), Z_.ravel().astype('float32'); g = np.zeros(NX * NY, bool); g[rs.permutation(NX * NY)[:1866]] = True; k.T['s6'] = (X_, Z_, g, rs.uniform(0, 1, NX * NY).astype('float32'), rs.uniform(0.75, 1.25, NX * NY).astype('float32'))
        X_, Z_, G_, R_, J_ = k.T['s6']; push = k.w('others', 1.2, -0.7) * (1 - 0.40 * k.w('adds', 1.0)) * (1 - k.w('one', 1.0, -0.7)); pil = k.w('latest', 0.9, -0.9) * (1 - k.w('sil', 0.8, -0.5)); rd = k.w('one', 0.8, -0.6); dim = (1 - 0.45 * push) * (1 - 0.93 * rd * (1 - k.w('sil', 1.2, -0.4)))
        top, dep = k.mix(180, 164, push), k.mix(590, 330, push)
        def proj(x, z, h): sc = 0.70 + 0.30 * z; return 500 + 455 * sc * x, top + dep * (0.72 * z + 0.28 * z * z) - h * sc
        wave = 15 * np.sin(5.2 * Z_ + 2.1 * X_ + 0.55 * t) + 8 * np.sin(9 * X_ - 3 * Z_ - 0.4 * t); slope = np.cos(5.2 * Z_ + 2.1 * X_ + 0.55 * t) * 0.55 + 0.45 * np.cos(9 * X_ - 3 * Z_ - 0.4 * t); on = Z_ <= ro; x, y = proj(X_, Z_, wave); edge = np.clip((ro - Z_) * 60, 0, 1); L = (0.55 + 0.38 * slope) * J_ * edge * dim; sil = k.w('sil', 1.0, -0.2); sw = np.exp(-((X_ + 1.3 - 2.6 * float(np.clip((tau - c['sil']) / 3.4, 0, 1))) / 0.22) ** 2) * sil; L = L * (1 + 0.9 * sw)
        pl = on & ~G_; col = np.array([0.20, 0.36, 0.38], 'float32'); k.dots(x[pl], y[pl], col, L[pl] * 3.6 * (0.62 + 0.38 * Z_[pl]) * (0.75 + 0.25 * (1 - push)), 0.82)
        gl = float(np.clip((tau - c['nine'] + 0.55) / 1.3, 0, 1)); ga = np.clip(gl * 1.4 - 0.4 * R_[G_], 0, 1) * (Z_[G_] <= ro); ea = k.w('each', 1.6, -0.2) * (1 - k.w('notnew', 0.8)); pr = k.ping('rat', 0.3, 1.0); gb = ga * (0.9 + 0.1 * slope[G_]) * (dim ** 0.6) * (1 + 1.2 * pr) * (1 - 0.45 * sil); gx, gy = x[G_], y[G_]; tw = 0.8 + 0.35 * np.sin(3 * t + 40 * R_[G_]); k.dots(gx, gy, k.GO, gb * tw * 15.0 * (0.55 + 0.45 * Z_[G_]), 1.35 + 0.15 * Z_[G_]); k.glow(500, top + dep * 0.55, k.GO, 0.055 * gl * dim, 330, 0.30 * dep)
        if ea > 0:                                              # each one puts up its own small tag
            h = (9 + 13 * Z_[G_]) * np.clip(ea * 1.5 - 0.5 * (1 - Z_[G_]), 0, 1); A = np.stack([gx, gy], 1); B = A + np.stack([0 * h, -h], 1); k.segs(A, B, k.GO, 0.5 * ga * (0.4 + 0.6 * Z_[G_]), 0.8); k.segs(B, B + np.stack([0.55 * h, 0.18 * h], 1), k.GO, 1.0 * ga * (0.4 + 0.6 * Z_[G_]), 1.0)
        if ro < 1:                                              # the bolt itself
            r_ = 34 * (1.15 - 0.55 * ro) + 8; xa, ya = proj(np.array([-1.0, 1.0]), np.array([ro, ro]), np.array([0, 0])); f1 = float(np.clip((1 - ro) * 12, 0, 1)); n_ = 9
            for i in range(n_): v = (i + 0.5) / n_ * 2 - 1; b = (0.35 + 0.65 * math.sqrt(1 - v * v)) * (0.7 + 0.3 * math.sin(v * 3 - 20 * ro + 1)); k.fill([(xa[0] - 8, ya[0] + v * r_ - r_ / n_ - 1 - r_ * 0.5), (xa[1] + 8, ya[1] + v * r_ - r_ / n_ - 1 - r_ * 0.5), (xa[1] + 8, ya[1] + v * r_ + r_ / n_ + 1 - r_ * 0.5), (xa[0] - 8, ya[0] + v * r_ + r_ / n_ + 1 - r_ * 0.5)], np.array([0.15, 0.27, 0.29]) * b, f1)
            for xq in (xa[0] - 8, xa[1] + 8): k.fill([(xq + 10 * math.cos(a), ya[0] - r_ * 0.5 + r_ * math.sin(a)) for a in np.linspace(0, 6.283, 30)], (0.10, 0.19, 0.20), f1)
        fr_ = k.w('free', 0.5, -0.75) * (1 - k.w('hun', 0.8, 0.9))      # it is free: a tag on the bolt, and that is all it says
        if fr_ > 0 and ro < 1:
            xt, yt = float(xa[1]) - 86, float(ya[0]) + r_ * 0.55; sg = 0.16 * math.sin(2.6 * tau) * (0.4 + 0.6 * math.exp(-0.6 * max(0, tau - c['free']))); T_ = np.array([[math.cos(sg), -math.sin(sg), xt], [math.sin(sg), math.cos(sg), yt], [0, 0, 1]], 'float32'); k.line(k.at(T_, [(0, -6), (0, 46)]), k.WHT * 0.7, 1.0 * fr_, 1.5); tq = k.at(T_, [(-92, 44), (92, 44), (92, 134), (-92, 134)]); k.shade(tq, 0.5 * fr_); k.put(k.paper('s6t', 184, 90, lambda d, z: d.ellipse([85 * z, 6 * z, 99 * z, 20 * z], fill=255), 66), tq, 1.05, fr_); k.set_(k.hom(184, 90, tq), [('hand', 'free')], 66, 48, 68, k.CO, 0, 0.98, k.w('free', 0.45, -0.15), 2)
        k.lab(500, 806, 'ONE STITCH = ONE REVISED PAPER', k.LGR, k.w('hun', 0.7, -0.4) * (1 - k.w('nine', 0.4, 0.3)), 26); k.lab(500, 806, 'GOLD = AN ERROR ITS AUTHOR LABELLED', k.LGO, k.w('nine_', 0.6) * (1 - k.w('notnew', 0.5, -0.1)), 26)
        # the cloths others have finished
        for j, (key, tx) in enumerate((('maths', 'FOR MATHEMATICS'), ('withd', 'FROM WITHDRAWN PAPERS'))):
            a = k.w('others', 0.8, 0.25 * j - 0.1) * (1 - k.w('adds', 0.7, -0.1))
            if a <= 0: continue
            e = k.sp(a); x0 = 70 + 450 * j; yy = 560 + 120 * (1 - e); nm = k.w(key, 0.5, -0.2); k.fill([(x0 - 8, yy + 14), (x0 + 418, yy + 14), (x0 + 430, yy + 238), (x0 - 20, yy + 238)], (0, 0, 0), 0.6 * a); G = [(q, 1.0, 0.75 + 0.35 * nm) for q in ((17, 43, 68) if j == 0 else (20, 47, 71))]; k.cloth(x0, yy + 18, 410, 190, 88, a, 0.55, 1.0, ph=j + 0.5, gold=(), seed=20 + j, col=(0.30, 0.30, 0.34), fr=10); k.cloth(x0 - 6, yy, 422, 172, 88, a, 0.75 + 0.35 * nm, 1.0, ph=j, gold=G, seed=22 + j, col=(0.34, 0.33, 0.36), fr=12); k.lab(x0 + 205, 780, tx, k.LWH, a * nm, 27)
        k.lab(500, 510, 'ALREADY PUBLISHED BY OTHERS', k.LGR, k.w('others', 0.6) * (1 - k.w('adds', 0.5)), 25)
        ga2 = k.w('gap', 0.7, -0.75) * (1 - rd); ra2 = k.w('rat', 0.6, -0.2) * (1 - rd); k.lab(250, 806, 'THE RATE', k.LGO, ra2, 30); k.lab(720, 806, 'THE GAP', k.LGO, ga2, 30)
        if ra2 > 0:                                             # 100 revised papers, 1.87 of them gold
            ii = np.arange(100); X = 250 + (ii % 20 - 9.5) * 18.0; Y = 706 + (ii // 20) * 18.0; gd = np.isin(ii, (33, 71)); k.dots(X[~gd], Y[~gd], k.GR, 14 * ra2, 2.3); k.dots(X[gd], Y[gd], k.GO, 95 * ra2 * np.array([1.0, 0.87]), 3.6)
        for v, h in enumerate((2.8, 2.5, 0.4)): x_ = 632 + 66 * v; k.fill([(x_, 790), (x_ + 44, 790), (x_ + 44, 790 - 36 * h * ga2), (x_, 790 - 36 * h * ga2)], k.GO * 0.8, ga2); k.glow(x_ + 22, 790 - 18 * h, k.GO, 0.12 * ga2, 26, 10 + 14 * h)
        # one reader: 52 cards go under the one lens, one at a time, and it alone says which pile
        ct = k.w('one', 0.9, -0.4) * (1 - k.w('sil', 0.8, -0.3)); sa = rd * (1 - k.w('latest', 0.5, -1.1))
        if sa > 0:
            rs = np.random.RandomState(52); no = np.zeros(52, bool); no[rs.permutation(np.arange(3, 50))[:7]] = True; T0, dT = c['one'] - 0.1, (c['latest'] - 1.9 - c['one']) / 52; lx0, ly0 = 330, 430; ng = nb = 0
            for i in range(52):
                if no[i]: gx, gy = 588 + nb * 48, 640; nb += 1
                else: gx, gy = 556 + (ng % 9) * 44, 246 + (ng // 9) * 60; ng += 1
                p_ = (tau - T0 - i * dT) / 0.62; w1, h1 = 40, 50; c0 = k.GR * 0.55
                if p_ <= 0: X, Y, z = 116 + (i % 3) * 3, 610 - (51 - i) * 5.4, 1.35; al = sa; lit = 0
                else: a = float(ease(p_ / 0.45)); b = float(ease((p_ - 0.55) / 0.45)); X = k.mix(k.mix(116, lx0, a), gx, b); Y = k.mix(k.mix(610 - (51 - i) * 5.4, ly0, a), gy, b) - 46 * math.sin(math.pi * b); z = k.mix(k.mix(1.35, 2.1, a), 1.0, b); al = sa; lit = float(np.clip((p_ - 0.45) * 6, 0, 1))
                cl = k.GR * 0.75 if no[i] else k.GO; q = k.q3(X, Y, w1, h1, z=z, rol=0.04 * math.sin(i * 2.1)); k.fill(q, k.GR * 0.42 * (1 - lit) + cl * (0.80 if not no[i] else 0.45) * lit, al); k.fill(k.q3(X, Y, w1 - 4 / z, h1 - 4 / z, z=z, rol=0.04 * math.sin(i * 2.1)), np.array([0.035, 0.065, 0.080]) + cl * 0.10 * lit, al)
                if p_ > 0 or i % 1 == 0 and i < 3: A = np.array([(X - 11 * z, Y + (v - 1) * 10 * z) for v in range(3)]); k.segs(A, A + np.array([(22, 0), (16, 0), (20, 0)]) * z, cl * lit + k.GR * (1 - lit), 0.9 * al, 1.2)
            k.lens(lx0 + 5 * math.sin(1.1 * tau), ly0 + 4 * math.sin(1.7 * tau), 100, 1.0 * rd if pil <= 0 else 0.0, mag=1.25, lit=0.7); k.glow(lx0, ly0, k.IC, 0.16 * sa * (k.ping('me', 0.3, 1.2) + 0.5), 120)
            k.lab(732, 178, '45 REAL ADMISSIONS', k.LGO, sa * k.w('one', 0.6, 0.3), 27); k.lab(732, 690, '7 SOMETHING ELSE', k.LGR, sa * k.w('one', 0.6, 0.3), 27); k.lab(500, 806, 'ONE READER, NO SECOND', k.LIC, sa * k.w('one', 0.6), 28)
        if pil > 0:
            e = k.sp(pil)
            for i in range(4):                                  # the pile of one paper's comments: only the newest was read
                yy = 610 - 62 * i + 60 * (1 - e); q = k.q3(620 + 14 * i, yy, 480, 104, rol=0.02 * (i - 1.5)); k.shade(q, 0.6 * pil); tp = i == 3; k.put(k.card('s6c', 480, 104), q, 1.7 if tp else 0.55, min(1, pil * 2)); P = np.stack([np.linspace(420 + 14 * i, 780 + 14 * i, 220), yy + (2 if tp else -34) + 7 * np.sin(np.linspace(0, 70, 220) + i) * (0.6 + 0.4 * np.sin(np.linspace(0, 23, 220) + 2 * i))], 1); k.line(P, k.GO, (1.5 if tp else 0.28) * pil, 1.8)
            k.lab(620, 296, 'LATEST COMMENT: READ', k.LGO, pil * k.w('latest', 0.5), 27); k.lab(640, 690, 'EARLIER ONES: NOT READ', k.LGR, pil * k.w('latest', 0.5, 0.5), 27)
        if pil > 0: go_ = pil if tau < c['latest'] + 1 else 1.0; k.lens(k.mix(330, 670 + 110 * math.sin(0.9 * (tau - c['latest'])), go_), k.mix(430, 426, go_), k.mix(100, 80, go_), 1.0 if tau < c['latest'] + 1 else pil, mag=1.3, lit=0.9)
        k.lab(500, 806, 'NO NOTE: NO WAY TO TELL FROM HERE', k.LWH, k.w('nothing', 0.6, -0.3), 28)
        return k.done(40, 120, 960, 850)

    def k_heldthreads(s, cfg, u, tau, t):
        """Ten guesses as ten threads with a weight on each: six hold, four snap, in the real order. Then the planned full year around the 45. Then the practice ground: old versions laid out, their gold notes put away under a cover, and the checker's lens arriving at the edge."""
        k = s._K87(s, cfg, u, tau, t, (985, 60, 1920, 880)); k.ef = 26; c = k.cue; HIT = (0, 1, 1, 0, 1, 0, 1, 1, 1, 0); GX = [1040, 1112, 1184, 1256, 1372, 1444, 1516, 1632, 1704, 1776]; a1 = 1 - k.w('year', 0.6, -0.5); a2 = k.w('year', 0.7, -0.2) * (1 - k.w('then', 0.6, -0.2)); a3 = k.w('then', 0.8, 0.0)
        if a1 > 0:
            y0 = 210; en = min(1.0, max(0.0, tau - 0.1) / 0.5)
            for x0, x1, nm in ((1014, 1282, 'FIRST LOOK'), (1346, 1542, 'SECOND LOOK'), (1606, 1802, 'THIRD LOOK')): k.rod((x0, y0), (x1, y0), 7, k.IC, lit=0.35 * a1, glass=0.6, al=a1); k.lab((x0 + x1) / 2, y0 - 62, nm, k.LWH, a1, 26)
            for i, (x, h) in enumerate(zip(GX, HIT)):
                T0 = 1.05 + 0.10 * i; q = tau - T0; sw = 5 * math.sin(2.2 * t + i) * (1 - 0.6 * min(1, max(0, q + 0.5))); L_ = 400 + 14 * math.sin(i * 1.9); load = float(np.clip((q + 0.45) / 0.45, 0, 1)); st = 16 * load * (1 if h else 1.5); yb = y0 + L_ * en + st
                if h or q < 0:
                    f = np.linspace(0, 1, 50); P = np.stack([x + sw * f ** 1.5, y0 + 6 + (yb - y0) * f], 1); held = float(np.clip(q / 0.3, 0, 1)) if h else 0; cl = k.GR * (1 - held) + k.GO * held; k.line(P, cl, (1.0 + 0.7 * held) * a1 * en, 2.2); wx, wy, wr, wa = x + sw, yb, 0, 1
                    if held: k.glow(x + sw / 2, y0 + L_ / 2, k.GO, 0.12 * held * a1, 15, 150)
                else:                                           # the ones that did not hold: a frayed end above, the weight gone
                    cut = 0.42 + 0.05 * math.sin(i * 3); f = np.linspace(0, 1, 40); bk = math.exp(-3.0 * q); P = np.stack([x + 12 * math.sin(9 * q) * bk * f ** 2 + 8 * f ** 2, y0 + 6 + L_ * cut * f * (1 - 0.18 * bk)], 1); k.line(P, k.CO, 1.2 * a1, 2.0); e_ = P[-1]; k.segs(np.repeat(e_[None], 4, 0), e_ + np.array([(-9, 15), (-2, 19), (5, 17), (12, 11)]), k.CO, 0.9 * a1, 1.1); wx, wy, wr, wa = x + sw + 14 * q, yb + 640 * q * q, 0.9 * q, float(np.clip(1.6 - 2.6 * q, 0, 1)) if yb + 640 * q * q < 830 else 0
                if wa > 0: c_, s_ = math.cos(wr), math.sin(wr); G = lambda a, b: (wx + a * c_ - b * s_, wy + a * s_ + b * c_); k.fill([G(-9, 0), G(9, 0), G(19, 44), G(-19, 44)], (0.16, 0.25, 0.28), a1 * en * wa); k.fill([G(-9, 0), G(-3, 0), G(-9, 44), G(-19, 44)], (0.36, 0.52, 0.56), a1 * en * wa); k.line([G(-9, 0), G(0, -9), G(9, 0)], k.IC, 0.8 * a1 * en * wa, 1.8)
            k.lab(1408, 734, '6 HELD, 4 SNAPPED', k.LGO, a1 * k.w('held', 0.4, -0.3), 34)
        if a2 > 0:
            gr = float(np.clip((tau - c['sev'] + 1.2) / 1.9, 0, 1)); xe = k.mix(1190, 1870, ease(gr)); k.cloth(1016, 250, 170, 400, 34, a2, 0.95, 1.0, ph=0.4, seed=31, sway=0); rs = np.random.RandomState(45); f4 = k.to('f45', 0.6, 0.35)
            A = np.stack([1034 + (np.arange(45) % 5) * 33.0, 276 + (np.arange(45) // 5) * 42.0], 1) + rs.uniform(-5, 5, (45, 2)); k.segs(A - (7, 7), A + (7, 7), k.GO, 1.5 * a2 * np.clip(f4 * 2 - np.arange(45) / 45, 0, 1), 2.4); k.segs(A - (7, -7), A + (7, -7), k.GO, 1.5 * a2 * np.clip(f4 * 2 - np.arange(45) / 45, 0, 1), 2.4); k.glow(1100, 450, k.GO, 0.14 * a2 * f4, 80, 170)
            if gr > 0:
                k.line([(1192, 250), (xe, 250)], k.IC, 1.1 * a2, 1.7, dash=12); k.line([(1192, 650), (xe, 650)], k.IC, 1.1 * a2, 1.7, dash=12); k.line([(xe, 250), (xe, 650)], k.IC, 1.1 * a2 * (gr > 0.05), 1.7, dash=12); nc, nr = 34, 10; ii = np.arange(nc * nr); X = 1208 + (ii % nc) * 19.6 + rs.uniform(-4, 4, nc * nr); Y = 272 + (ii // nc) * 39.5 + rs.uniform(-7, 7, nc * nr); o = np.clip((xe - X) / 30, 0, 1); B = np.stack([X, Y], 1)
                for sg in (1, -1): k.segs(B - (4.5, 4.5 * sg), B + (4.5, 4.5 * sg), k.GO * 0.55 + k.IC * 0.2, 0.42 * o * a2, 1.1)
            k.lab(1100, 668, '45 SO FAR', k.LGO, a2 * f4, 27); k.lab(1530, 668, 'A FULL YEAR: STILL TO DO', k.LIC, a2 * k.w('sev', 0.6, -0.4), 27)
            ev = k.w('every', 0.6, -0.2) * (1 - k.w('turn', 0.5, 0.0)) * a2
            for i in range(4):
                if ev <= 0: break
                q = k.q3(1530 + 16 * i, 560 - 62 * i + 40 * (1 - k.sp(ev)), 460, 100, rol=0.02 * (i - 1.5)); k.shade(q, 0.6 * ev); lt = k.w('every', 0.4, 0.05 + 0.16 * (3 - i)); k.put(k.card('s6c', 480, 104), q, 0.6 + 1.0 * lt, ev); f = np.linspace(0, 1, 220); k.line(np.stack([1340 + 16 * i + 340 * f, 534 - 62 * i + 40 * (1 - k.sp(ev)) + 7 * np.sin(70 * f + i) * (0.6 + 0.4 * np.sin(23 * f + 2 * i))], 1), k.GO, (0.3 + 1.2 * lt) * ev, 1.8)
            pass
        if a3 > 0:
            hid = k.w('without', 1.0, -0.15); ar = k.w('hand', 1.6, -0.2); cn = k.w('count', 0.8, -0.2); fin = k.w('finds', 0.9, -0.85); PG = k.paper('s7p', 330, 360, lambda d, z: (d.rounded_rectangle([54 * z, 28 * z, 276 * z, 44 * z], radius=5 * z, fill=245), k.row(d, z, 30, 104, [('b', 'Lemma 4.')], 38), k.print_(d, z, np.random.RandomState(71), 30, 128, 270, 10, 22, 8)), 71)
            pan = 0.10 * math.sin(0.22 * (tau - c['then'])) ; pr = lambda X, Z: (1446 + 338 * (X + pan * (Z - 0.3)) / (0.58 + Z), 176 + 318 / (0.58 + Z)); tx, ty = 1446, 752; front = None
            for r_, m_ in reversed(list(enumerate((2, 5, 7, 11, 13)))):      # old versions laid out on the ground, row behind row
                Z0 = 0.05 + 0.80 * r_; fade = (1.0, 0.86, 0.62, 0.42, 0.26)[r_]
                for i in range(m_):
                    d_ = float(np.clip(a3 * 2.6 - 0.22 * r_ - 0.05 * abs(i - (m_ - 1) / 2), 0, 1))
                    if d_ <= 0: continue
                    X0 = (i - (m_ - 1) / 2) * (0.86 if r_ == 0 else 0.80); up_ = 50 * (1 - k.sp(d_)) / (0.58 + Z0); h_ = 0.33; q = np.array([pr(X0 - h_, Z0 + 0.62), pr(X0 + h_, Z0 + 0.62), pr(X0 + h_, Z0), pr(X0 - h_, Z0)], 'float32') - np.array([0, up_], 'float32')
                    if q[:, 0].max() < 985 or q[:, 0].min() > 1920: continue
                    if r_ < 2: k.shade(q, 0.5 * d_, 4, 8)
                    k.put(PG, q, 0.98 * fade, d_)
                    if r_ == 0 and i == 1: front = q
                    e = float(np.clip(hid * 2.3 - 0.16 * r_ - 0.05 * i, 0, 1)); e2 = float(ease(e)); na = d_ * fade ** 0.4 * (1 - float(np.clip((e - 0.84) / 0.16, 0, 1)))
                    if na > 0: M = k.hom(330, 360, q); n0 = k.sub(M, 150, 250, 168, 84); cc = n0.mean(0); tg = k.q3(tx, ty, 90, 40); nq = (n0 * (1 - e2) + tg * e2).astype('float32'); nq[:, 1] -= 70 * math.sin(math.pi * e2); k.put(k.card('s7n', 168, 84), nq, 1.5, na); Mn = k.hom(168, 84, nq); g = np.linspace(0, 1, 90 if r_ < 2 else 24); k.line(k.at(Mn, np.stack([22 + 124 * g, 42 + 10 * np.sin(30 * g + i)], 1)), k.GO, 1.5 * na, (1.9, 1.3, 1.0, 0.9, 0.9)[r_]); k.glow(*nq.mean(0), k.GO, 0.12 * na * fade, 60 * fade ** 2 + 8, 26 * fade ** 2 + 6)
            L_ = k.key([(c['hand'] - 0.2, 2060, 300), (c['hand'] + 1.7, 1838, 268), (c['notes'], 1800, 292), (c['finds'] - 0.9, 1806, 276), (c['finds'] + 0.05, 1770, 300), (30, 1770, 300)])
            if fin > 0 and front is not None:                   # its light reaches the first page, and the film stops there
                fc = front.mean(0); far = np.array(L_); sp_ = far + (fc - far) * fin; k.lamp(1 + fin * (0.75 * k.pool(sp_[0], sp_[1], 150, 80)) - 0.22 * fin * (1 - k.pool(sp_[0], sp_[1], 330, 220))); k.seg8(far, sp_, k.IC, 0.13 * fin, 46); k.glow(sp_[0], sp_[1], k.IC, 0.22 * fin, 130, 62)
            k.lens(L_[0], L_[1], 108, ar, mag=1.4, lit=0.5 + 0.8 * fin); k.glow(L_[0], L_[1], k.IC, 0.10 * ar + 0.16 * fin, 110)
            if hid > 0:                                         # the cover the notes go under
                q = k.q3(tx, ty, 440, 62); k.shade(q, 0.6 * hid); k.put(k.card('s7h', 440, 62), q, 1.1, min(1, hid * 2)); k.lab(tx, ty - 17, 'NOTES HIDDEN', k.LGO, k.w('notes', 0.5, -0.4) * (1 - cn), 28); k.lab(tx, ty - 18, 'ERRORS FOUND: ?', k.LIC, k.w('count', 0.5, 0.55), 30)
            k.lab(tx, 796, 'THE TEST: NOT RUN YET', k.LGR, cn, 25)
        return k.done(1010, 130, 1880, 850, last=True)
    # <<< new_kinds_idea87.py
    # >>> new_kinds_idea77r.py
    # ---- Idea 77, "Is AI doing the physics? Ask the papers." (30 Dec 2026). Eight pictures of their own, on paper seen by moonlight.
    # What they share: moonlit blue paper = what a paper shows; amber light = a paper saying an AI tool helped. Amber means nothing else on paper. Places are pixels; every entry has c [960, 540], R 540.
    class _I77(_K87):
        T = {}; N8 = None; MO = (0.225, 0.300, 0.385); AM = np.array([1.0, 0.66, 0.22], 'float32'); IC = np.array([0.55, 0.80, 1.0], 'float32'); LAM = np.array([1.0, 0.80, 0.44]); LIC = np.array([0.76, 0.90, 1.0]); LGR = np.array([0.66, 0.75, 0.80]); LWH = np.array([0.92, 0.96, 1.0])
        # -- a real camera: where it stands, what it looks at, focal length, the middle of its picture
        def eye(k, pos, at, f, c): k.pos = np.asarray(pos, 'float32'); d = np.asarray(at, 'float32') - k.pos; d = d / np.linalg.norm(d); r_ = np.cross((0, 1, 0), d); r_ = r_ / np.linalg.norm(r_); k.ax = np.stack([r_, np.cross(d, r_), d]).astype('float32'); k.fc, k.cc = f, c
        def pr(k, P): q = (np.asarray(P, 'float32') - k.pos) @ k.ax.T; z = np.maximum(q[..., 2], 0.05); return np.stack([k.cc[0] + k.fc * q[..., 0] / z, k.cc[1] - k.fc * q[..., 1] / z], -1), q[..., 2]
        def small(k, key, draw, w, sharp=1):                   # the same sheet at several sizes, so a tiny one does not sparkle
            L = k.T.get(('sm', key))
            if L is None:
                L = [draw() if callable(draw) else draw]
                while L[-1].shape[1] > 12: L.append(cv2.resize(L[-1], (max(2, L[-1].shape[1] // 2), max(2, L[-1].shape[0] // 2)), interpolation=cv2.INTER_AREA))
                k.T[('sm', key)] = L
            i = 0
            while i + 1 < len(L) and L[i + 1].shape[1] >= w * sharp: i += 1
            return L[i]
        def rect(k, x, y, w, h): return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 'float32')
        def flow(k, K, at=None):                                # a path through keys that never stops at them and never overshoots
            K = np.asarray(K, 'float32'); T_, V = K[:, 0], K[:, 1:]; q = float(np.clip(k.tau if at is None else at, T_[0], T_[-1] - 1e-4)); h = np.diff(T_)[:, None]; d = np.diff(V, axis=0) / h; m = np.zeros_like(V); w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[1:] * d[:-1] > 0; m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[:-1], 1) + w2 / np.where(ok, d[1:], 1)), 0); i = int(np.searchsorted(T_, q, side='right') - 1); i = min(i, len(T_) - 2); H = float(h[i, 0]); f = (q - T_[i]) / H; return V[i] * (2 * f ** 3 - 3 * f ** 2 + 1) + m[i] * H * (f ** 3 - 2 * f ** 2 + f) + V[i + 1] * (3 * f ** 2 - 2 * f ** 3) + m[i + 1] * H * (f ** 3 - f ** 2)
        def moon(k, x, y, sx, sy, lo=0.5, hi=1.25):              # moonlight from one side: brightest near x, y, and falling away
            f = lo + (hi - lo) * k.pool(x, y, sx, sy); k.shaft(f)
        # -- the sheets of this film
        def front(k, w=600, h=780, seed=3, abstract=True):
            """A paper's first page: title, names as bars, the abstract as its own narrower block, then two columns."""
            def d_(d, z):
                rs = np.random.RandomState(seed); q = w / 600.0
                for a, b, y, t in ((90, 510, 54, 20), (160, 440, 86, 20), (190, 410, 128, 9)): d.rounded_rectangle([a * q * z, y * q * z, b * q * z, (y + t) * q * z], radius=4 * z, fill=235)
                if abstract: k.print_(d, z, rs, 110 * q, 182 * q, 380 * q, 7, 19 * q, 7 * q, 0.55, 215)
                for x in (54, 312): k.print_(d, z, rs, x * q, 352 * q, 234 * q, 22, 18 * q, 6 * q, 0.7, 150)
            return k.paper(('77f', w, h, seed, abstract), w, h, d_, seed, 1.0, k.MO)
        def back(k, w=600, h=780, seed=5):
            """A paper's last page: text in two columns, and at the foot the place of the small print."""
            def d_(d, z):
                rs = np.random.RandomState(seed); q = w / 600.0
                for x in (54, 312): k.print_(d, z, rs, x * q, 54 * q, 234 * q, 29, 18 * q, 6 * q, 0.7, 150)
                k.print_(d, z, rs, 54 * q, 622 * q, 492 * q, 6, 20 * q, 7 * q, 0.6, 120)
            return k.paper(('77b', w, h, seed), w, h, d_, seed, 1.0, k.MO)
        def lines(k, key, w, h, x, y, ww, rows, lh, th, last=0.6, seed=9, head=0):          # lines of small print as a mask, to be lit
            key = ('77l', key)
            if key not in k.T:
                def d_(d, z):
                    if head: d.rounded_rectangle([x * z, (y - head) * z, (x + ww * 0.34) * z, (y - head + th * 1.5) * z], radius=th * z / 2, fill=255)
                    k.print_(d, z, np.random.RandomState(seed), x, y, ww, rows, lh, th, last, 255)
                m = k.mask(w, h, d_); k.T[key] = np.clip(m + 0.55 * cv2.GaussianBlur(m, (0, 0), 5.0 * w / 600), 0, 1.4).astype('float32')
            return k.T[key]
        def keep(k, x0=96, x1=285, y0=76, y1=126):                # nothing bright behind the scene's name
            X, Y = k.N8; f = 1 - 0.9 * np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y) * 1.5) / 24 + 0.6, 0, 1); k.shaft(f); k.G *= f[..., None]
        def shaft(k, f): k.C[:896] *= cv2.resize(f.astype('float32'), (1920, 1080), interpolation=cv2.INTER_LINEAR)[:896, :, None]
        def dashbox(k, q, col, b=1.0, S=1.6, dash=11, upto=1.0): q = np.asarray(q, 'float32'); k.line(np.concatenate([q, q[:1]]), col, b, S, upto=upto, dash=dash)

    def k_turnaround(s, cfg, u, tau, t):
        """A hundred papers stand in moonlight. From the front one of them has a lit line in its abstract. The camera walks round behind them, and at the foot of 48 the small print is burning."""
        if cfg.get('thumb'): u, tau = 0.95, float(cfg['thumb'])
        k = s._I77(s, cfg, u, tau, t, (0, 300, 1920, 880)); c = k.cue; NC, NR = 20, 5; rs = np.random.RandomState(77)
        if 's1' not in k.T:
            X, Z = np.meshgrid((np.arange(NC) - 9.5) * 1.02, (np.arange(NR) - 2) * 1.75); lit = np.zeros(100, bool); lit[rs.permutation(100)[:48]] = True; k.T['s1'] = dict(x=X.ravel() + rs.uniform(-0.10, 0.10, 100), z=Z.ravel() + rs.uniform(-0.12, 0.12, 100), yaw=rs.uniform(-0.09, 0.09, 100), sd=rs.randint(0, 4, 100), lit=lit, o=rs.uniform(0, 1, 100)); assert lit.sum() == 48
        D = k.T['s1']; one = 1 * NC + 11; F = [k.front(600, 780, 3 + i) for i in range(4)]; B = [k.back(600, 780, 13 + i) for i in range(4)]; NT = k.lines('foot', 600, 780, 54, 640, 492, 5, 20, 8, 0.6, head=22); AB = k.lines('abs', 600, 780, 110, 201, 380, 2, 19, 8, 0.8)
        # the walk: back off from a few sheets to all hundred, then round behind them, then in towards the small print
        g = k.flow([(-0.5, 1.75, 0.03, 0.66, -4.2, -3.5), (0, 1.80, 0.035, 0.66, -3.9, -3.5), (3.0, 2.7, 0.07, 0.62, -1.5, -3.5), (5.6, 5.4, 0.18, 0.50, 0.4, -2.9), (8.4, 13.0, 0.46, 0.22, 0.1, -0.7), (10.6, 19.4, 0.60, 0.1, 0, 0), (14, 19.6, 0.60, 0.1, 0, 0), (30, 19.6, 0.60, 0.1, 0, 0)]); a = math.pi * k.to('half', 4.0, -0.15); push = k.w('half', 2.2, 0.1); R, el, hy, lx, lz = [float(v) for v in g]; R = R - 0.1 * push + 3.2 * math.sin(a); el = el - 0.05 * push; sway = 0.05 * math.sin(0.35 * t) * (1 - push) * float(ease((tau - 8) / 4))
        if k.th: a, R, el, lx, lz = math.pi - 0.16, 9.4, 0.56, 0.0, 0.9; hy, push, sway = 0.45, 1.0, 0.0
        at = np.array([lx, hy, lz], 'float32'); an = a + sway; pos = at + np.array([-R * math.cos(el) * math.sin(an), R * math.sin(el), -R * math.cos(el) * math.cos(an)], 'float32'); k.eye(pos, at, 1500, (960, (600 if not k.th else 470) + 34 * math.sin(a)))
        w, h, ln = 0.39, 1.06, 0.13; cy, sy = np.cos(D['yaw']), np.sin(D['yaw']); P = np.zeros((100, 4, 3), 'float32')
        for j, (sx, yy) in enumerate(((-1, h), (1, h), (1, 0), (-1, 0))): P[:, j, 0] = D['x'] + sx * w * cy; P[:, j, 2] = D['z'] + sx * w * sy + ln * yy / h; P[:, j, 1] = yy
        Q, dz = k.pr(P); Mi = P.copy(); Mi[..., 1] *= -1; Qm, _ = k.pr(Mi); od = np.argsort(-dz.mean(1)); vis = [i for i in od if dz[i].min() > 0.6 and Q[i, :, 0].max() > -40 and Q[i, :, 0].min() < 1960 and Q[i, :, 1].max() > 200 and Q[i, :, 1].min() < 960 and (not k.th or (8 <= i % NC <= 11 and i >= NC))]
        nrm = np.stack([D['yaw'] * 0 - np.sin(D['yaw']), 0 * D['x'], -np.cos(D['yaw'])], 1); toc = pos[None] - np.stack([D['x'], 0 * D['x'], D['z']], 1); fr_ = (nrm * toc).sum(1) > 0
        X8, Y8 = k.N8; ca, sa = math.cos(an), math.sin(an); near = float(np.clip((R - 1.6) / 5, 0, 1))
        # the floor in moonlight. The moon stands at the far left of the field and stays there: seen from the front the shadows come towards us and to the right; from behind they run away from us
        sh_ = np.zeros((270, 480), 'uint8'); SV = np.array([0.95, 0.0, -1.05], 'float32'); B2 = P[:, 2:4].copy(); T2_ = np.stack([P[:, 1], P[:, 0]], 1); T2_[..., 0] += SV[0] * 1.06; T2_[..., 2] += SV[2] * 1.06; B2[..., 1] = 0; T2_[..., 1] = 0; bq, bz = k.pr(np.concatenate([B2, T2_[:, ::-1]], 1).reshape(100, 4, 3)[:, [0, 1, 2, 3]])
        for i in vis:
            if bz[i].min() > 0.5: h4 = bq[i][[0, 1, 2, 3]]; h4 = cv2.convexHull(h4.astype('float32'))[:, 0]; cv2.fillConvexPoly(sh_, np.round(np.clip(h4 / 4, -4000, 4000) * 16).astype('int32'), 255, cv2.LINE_AA, 4)
        sh_ = cv2.GaussianBlur(sh_, (0, 0), 1.6).astype('float32') / 255; yy_ = (np.arange(270) * 4 + 2)[:, None].astype('float32'); xx_ = (np.arange(480) * 4 + 2)[None].astype('float32'); mx = 960 - 620 * ca; fl_ = np.exp(-((xx_ - 960 + 230 * ca) / 640) ** 2 - ((yy_ - (660 if R > 6 else 760)) / (150 if R > 6 else 110)) ** 2) if not k.th else 0.8 * np.exp(-((xx_ - 960) / 300) ** 2 - ((yy_ - 500) / 300) ** 2) * (1 - 0.5 * abs(sa)); fl_ = fl_ * (1 - 0.80 * sh_); fl_ = cv2.resize(fl_, (1920, 1080), interpolation=cv2.INTER_LINEAR); k.C += fl_[..., None] * np.array([0.080, 0.125, 0.175], 'float32') * (0.6 + 0.4 * abs(ca))
        leak = k.w('ifyou', 1.2, -0.2) if not k.th else 1.0; ab = k.w('one', 0.6, -0.15); swp = (tau - c['count']) / 2.6; hf = k.w('half', 0.7, -0.35)
        for ps in (0, 1):                                       # first their reflections in the dark floor, then the sheets
            for i in vis:
                q = Q[i] if ps else Qm[i]; f_ = bool(fr_[i]); sz = float(np.hypot(*(Q[i, 1] - Q[i, 0]))) + 4; fog = math.exp(-max(0.0, float(dz[i].mean()) - 9) * 0.035); face = 0.80 + 0.20 * math.sin(0.5 * t + D['o'][i] * 6) * 0.3; q4 = q if f_ else q[[1, 0, 3, 2]]
                gl = 0.0
                if 0 < swp < 1.25: gl = 0.9 * math.exp(-((D['x'][i] / 20 + 0.5 - swp) / 0.07) ** 2)
                L = face * fog * (1.0 + gl) * (1.0 if f_ else 0.72 - 0.20 * hf); tx = k.small(('77F' if f_ else '77B', int(D['sd'][i])), (F if f_ else B)[D['sd'][i]], sz)
                if not ps: k.put(tx, q4, 0.10 * L, 0.35); 
                else: k.put(tx, q4, L, 1.0)
                me = 1.0 if ps else 0.22
                if f_ and i == one and ab > 0: k.lay(k.small('77AB', AB[..., None], sz)[..., 0] if 0 else AB, q4, k.AM, 1.9 * ab * me); m = q.mean(0) + (0, -0.12 * (q[3, 1] - q[0, 1])); k.glow(m[0], m[1], k.AM, 0.55 * ab * me, 30 + 0.2 * sz)
                if D['lit'][i]:
                    ft = q[2:].mean(0); up = q[:2].mean(0) - ft; m = ft + 0.13 * up; big = sz / 80.0
                    if not f_: k.lay(NT, q4, k.AM, (1.5 + 0.7 * hf) * me); k.glow(m[0], m[1], k.AM, (0.30 + 0.16 * hf) * me * fog, 34 * big, 20 * big)
                    if ps: k.glow(ft[0], ft[1] + 6 * big, k.AM, (0.26 * leak if f_ else 0.24 + 0.10 * hf) * fog, 46 * big, 12 * big)      # its light on the floor; from the front only this much gets round the foot of the sheet
        k.moon(960 - 560 * ca, 420, 820, 460, 0.52 + 0.12 * a / math.pi, 1.20) if not k.th else k.moon(1100, 300, 600, 420, 0.85, 1.6)
        if not k.th:
            m = Q[one].mean(0); k.lab(float(m[0]), float(Q[one, 0, 1]) - 46, '1 IN 100', k.LAM, ab * (1 - k.w('small', 0.4, -0.9)), 36); k.lab(960, 816, '58 OF 120 DRAWN: ABOUT 48 IN 100', k.LAM, hf, 32); k.lab(960, 816, 'THE FRONT PAGE', k.LIC, k.w('front', 0.5, -0.2) * (1 - k.w('small', 0.4, -0.9)), 32)
        return k.done(60, 330, 1860, 850)

    def k_silentwall(s, cfg, u, tau, t):
        """One first page, its abstract lit. Back off: it is one of a hundred, two ringed for the guess, one of them lights. Back off again: 2,276 first pages, 23 lit. Then December 2025's 1,606 with 4 lit, and the two years as 400 against 400."""
        k = s._I77(s, cfg, u, tau, t, (985, 50, 1920, 880)); k.ef = 24; c = k.cue; NC = 52; N1, N0 = 2276, 1606; AS = 1.24; cw = 0.80
        if 's2' not in k.T:
            rs = np.random.RandomState(23); hero = 22 * NC + 26; Rr = 44
            def pick(n, m, must=None):                          # lit ones, spread so each can be told apart
                P = [] if must is None else [must]
                while len(P) < m:
                    q = int(rs.randint(0, n)); 
                    if all(math.hypot((q % NC - p % NC), (q // NC - p // NC)) > (4.5 if m > 10 else 9) for p in P) and not (abs(q % NC - 26) < 7 and abs(q // NC - 22) < 7): (P.append(q) if 1 < q % NC < 50 and 1 < q // NC < n // NC - 1 else None)
                return P
            hi = pick(N1, 23, hero); lo = pick(N0, 4); F = k.front(600, 744, 3); T_ = {}
            for z in (36, 18):
                a = cv2.resize(F, (int(z * cw), int(z * cw * AS)), interpolation=cv2.INTER_AREA); a = a * np.array([1.15, 1.15, 1.15, 1], 'float32'); h_ = int(round(z * 1.06)); W_ = np.zeros((h_ * Rr, z * NC, 4), 'float32'); W_[..., :3] = (0.022, 0.034, 0.048); W_[..., 3] = 1; W_[(Rr - 1) * h_:, (N1 % NC) * z:] = 0; o_ = max(1, z // 12); j = rs.uniform(0.72, 1.12, NC * Rr)
                for i in range(N1): y, x = divmod(i, NC); oy, ox = y * h_ + (h_ - a.shape[0]) // 2, x * z + (z - a.shape[1]) // 2; b = a.copy(); b[..., :3] *= j[i]; W_[oy + o_:oy + o_ + a.shape[0], ox + o_:ox + o_ + a.shape[1]] *= (0.25, 0.25, 0.25, 1); W_[oy:oy + a.shape[0], ox:ox + a.shape[1]] = b
                T_[z] = W_
            k.T['s2'] = dict(hi=hi, lo=lo, W=T_, j=j, hero=hero)
        D = k.T['s2']; hero = D['hero']; hx, hy = hero % NC + 0.5, hero // NC + 0.5; F = k.front(600, 744, 3); AB = k.lines('abs2', 600, 744, 110, 201, 380, 2, 19, 8, 0.8); G2 = hero - 3 * NC - 3
        z1, z2 = k.w('wrote', 2.3, -0.2), k.w('n23', 4.2, -0.5); s0, s1, s2 = 640.0, 72.0 * (0.965 + 0.035 * k.w('two', 6.0, -1.0)), 15.9; lg = math.log(s0) + (math.log(s1) - math.log(s0)) * z1 + (math.log(s2) - math.log(s1)) * z2; Z = math.exp(lg)
        f1 = (1 / Z - 1 / s0) / (1 / s1 - 1 / s0) if z2 <= 0 else 1.0; f2 = (1 / Z - 1 / s1) / (1 / s2 - 1 / s1) if z2 > 0 else 0.0; cx = hx + (26 - hx) * f2 + (1.5 - 2.0) * f1 * (1 - f2) * 1.0; cy = hy + (22 - hy) * f2 - 0.5 * f1 * (1 - f2); X0, Y0 = 1443, 470; k.box = (985, 40 + 40 * (1 - z2), 1920, 880); at = lambda i: np.array([X0 + (i % NC + 0.5 - cx) * Z, Y0 + (i // NC + 0.5 - cy) * Z * 1.06])
        old = k.w('year', 1.5, -0.2); four = k.w('share', 1.2, -0.3); wall = 1 - four; dim_out = 0.30 + 0.70 * max(1 - f1 if z1 < 1 else 0, f2)
        q_ = lambda p, z=1.0: k.rect(p[0] - Z * cw * z / 2, p[1] - Z * cw * AS * z / 2, Z * cw * z, Z * cw * AS * z)
        inblk = lambda i: 0 <= (i % NC) - (int(hx) - 5) < 10 and 0 <= (i // NC) - (int(hy) - 5) < 10
        pul = {hero: k.ping('lm', 0.25, 0.8), G2: k.ping('ag', 0.25, 0.8)}
        if wall > 0:
            if Z > 34:
                bk_ = k.rect(X0 - cx * Z, Y0 - cy * Z * 1.06, NC * Z, 44 * Z * 1.06); k.fill(k.rect(960, 40, 960, 850), (0.022, 0.034, 0.048), wall)
                nx, ny = int(480 / Z) + 2, int(430 / Z / 1.06) + 2
                for r_ in range(int(cy) - ny, int(cy) + ny + 1):
                    for q in range(int(cx) - nx, int(cx) + nx + 1):
                        i = r_ * NC + q
                        if not (0 <= q < NC and 0 <= i < N1): continue
                        p = at(i); pq = pul[hero] if i == hero else pul[G2] if i == G2 else 0.0; k.fill(q_(p) + np.array([0.035 * Z, 0.05 * Z], 'float32'), (0.004, 0.007, 0.011), 0.85); b = 1.0 if inblk(i) else k.mix(0.34, 1.0, f2 if z2 > 0 else 0); k.put(k.small('77F2', F, Z * cw), q_(p, 1 + 0.10 * pq), (1.15 + 0.35 * pq) * D['j'][i] ** (1 if i != hero else 0) * b, 1.0)
            else:
                tz = 18 if Z <= 18.2 else 36; W_ = D['W'][tz]; h_ = W_.shape[0]; tl = np.array([X0 - cx * Z, Y0 - cy * Z * 1.06]); cut = k.mix(N1, N0, old); full = W_
                if old > 0:                                     # the later papers go dark row by row from the foot of the wall until 1,606 are left
                    a = np.ones((44, NC), 'float32'); I = np.arange(44 * NC).reshape(44, NC); a = np.clip((cut + 40 - I) / 40, 0, 1) if old < 1 else (I < N0) * 1.0; full = W_ * cv2.resize(a.astype('float32'), (W_.shape[1], h_), interpolation=cv2.INTER_NEAREST)[..., None]
                k.put(full, k.rect(tl[0], tl[1], NC * Z, 44 * Z * 1.06), 1.0, wall)
        k.moon(1130, 170, 620, 470, 0.50, 1.28)
        # the abstract, read first: the only part most people read
        rd = (1 - k.w('wrote', 0.8, 0.0)); ln = k.w('short', 0.7, -0.5)
        if rd > 0:
            f_ = 1 - 0.80 * k.w('only', 1.0, -0.2) * rd; Y8 = k.N8[1]; edge = Y0 + (-0.5 * AS * cw + 0.44 * cw * AS) * Z; k.shaft(f_ + (1 - f_) * np.clip((edge - Y8) / 40 + 0.5, 0, 1)); p = at(hero); q = q_(p); a = q[0]; w_ = q[1, 0] - q[0, 0]; h_ = q[3, 1] - q[0, 1]; bx = k.rect(a[0] + 0.145 * w_, a[1] + 0.225 * h_, 0.71 * w_, 0.20 * h_); k.line(np.concatenate([bx, bx[:1]]), k.IC, 1.5 * ln * rd, 2.2, upto=ln); k.glow(p[0], a[1] + 0.33 * h_, k.IC, 0.16 * ln * rd, 0.30 * w_, 0.09 * h_)
            k.lab(1443, 42, 'THE ABSTRACT', k.LIC, ln * rd, 30)
        # the guess: two rings. The count: one of them lights.
        gs, ct = k.w('two', 0.9, -0.3), k.w('oneh', 0.8, -0.2); lit = k.w('n23', 3.6, 0.1)
        for j, i in enumerate((hero, G2)):
            if gs > 0 and wall > 0 and f2 < 1:
                a = gs * (1 - f2) * (1 - (0.0 if j == 0 else 0.75 * ct)); pp_ = pul[i]; q = q_(at(i), 1.16 + 0.16 * pp_); k.dashbox(q, k.AM if j == 0 or ct < 0.5 else k.CO, (1.6 + 1.6 * pp_) * a, 2.4 + 1.2 * pp_, 13, gs); m = q.mean(0); k.glow(m[0], m[1], k.AM, (0.10 + 0.45 * pp_) * a * (1 - ct), 60)
        if wall > 0:
            for n_, i in enumerate(D['hi']):
                a = (ct if n_ == 0 else float(np.clip(f2 * 1.5 - 0.02 * n_, 0, 1))) * (1 - k.w('year', 0.6, -0.1 + 0.012 * n_)) * wall
                if a <= 0: continue
                p = at(i); 
                if not (960 < p[0] < 1930 and 20 < p[1] < 900): continue
                q = q_(p, 1.0 + 0.55 * f2); k.fill(q, k.AM * 0.62, 0.80 * a) if Z < 34 else k.lay(AB, q, k.AM, 2.0 * a); k.glow(p[0], p[1] - 0.15 * Z, k.AM, (0.42 + 0.35 * f2) * a, max(15, 0.34 * Z), max(15, 0.30 * Z))
            for n_, i in enumerate(D['lo']):
                a = k.w('oneq', 0.6, -0.3 + 0.16 * n_) * wall
                if a > 0: p = at(i); q = q_(p, 1.55); k.fill(q, k.AM * 0.62, 0.8 * a); k.glow(p[0], p[1], k.AM, 0.75 * a, 16)
        k.lab(1443, 42, 'MY GUESS: 2 IN 100', k.LAM, gs * (1 - k.w('count', 0.5, -0.2)), 30); k.lab(1443, 42, 'THE COUNT: 1 IN 100', k.LAM, ct * (1 - k.w('n23', 0.5, 0.0)), 30)
        # both years at the same size: 400 papers each
        if four > 0:
            for b, (x0, nl, key, nm) in enumerate(((1020, 1, 'share', 'DECEMBER 2025'), (1464, 4, 'four', 'DECEMBER 2026'))):
                z = 20.4; a = k.w('share', 1.0, -0.3 + 0.35 * b); k.put(D['W'][36][:int(38 * 20), :36 * 20], k.rect(x0, 250, z * 20, z * 1.06 * 20), 1.0, a); LT = ((9, 8),) if nl == 1 else ((4, 5), (14, 3), (8, 12), (15, 15)); up = k.w(key, 0.8, 0.1 if b == 0 else -0.1)
                for n_, (qx, qy) in enumerate(LT):
                    e = float(np.clip(up * 1.9 - 0.3 * n_, 0, 1)); p = (x0 + (qx + 0.5) * z, 250 + (qy + 0.5) * z * 1.06)
                    if e > 0: k.fill(k.rect(p[0] - 10, p[1] - 12.5, 20, 25), k.AM * 0.62, 0.85 * e); k.glow(p[0], p[1], k.AM, 0.80 * e, 20)
                k.lab(x0 + 204, 200, nm, k.LWH, a, 28); k.lab(x0 + 204, 704, '%d IN 400' % nl, k.LAM, up, 40)
        return k.done(1010, 60, 1880, 850)

    def k_edgepile(s, cfg, u, tau, t):
        """Paper seen from its edge, one sheet for a hundred papers: 160 for 2025, 222 for 2026. The view pulls back, and one month of all arXiv stands taller than either: 404. Then a slot that takes two and shuts. Then sheets land faster and faster, and the last one shows its face, all but dark."""
        k = s._I77(s, cfg, u, tau, t, (0, 60, 995, 880)); c = k.cue; NM = 404
        if 's3' not in k.T:
            rs = np.random.RandomState(5); P_ = []
            for v in range(3):                                  # the two sides of a pile, sheet by sheet: 6 px to a sheet, 460 px of front and 190 of side
                H_ = NM * 4; im = np.zeros((H_, 720, 4), 'float32'); dx = np.cumsum(rs.normal(0, 1.3, NM)); dx -= np.linspace(0, dx[-1], NM); dx = np.clip(dx, -22, 22) + rs.uniform(-6, 6, NM); sh = rs.uniform(0.62, 1.12, NM)
                for i in range(NM):
                    y0 = H_ - 4 * (i + 1); a, b = int(30 + dx[i]), int(490 + dx[i]); e = b + 190; l = np.array([1.0, 0.92, 0.70, 0.30], 'float32') * sh[i]
                    for q in range(4): im[y0 + q, a:b, :3] = np.array([0.30, 0.40, 0.50], 'float32') * l[q]; im[y0 + q, b:e, :3] = np.array([0.11, 0.16, 0.22], 'float32') * l[q]; im[y0 + q, a:e, 3] = 1
                P_.append(im)
            k.T['s3'] = (P_, [cv2.resize(p, (360, NM * 2), interpolation=cv2.INTER_AREA) for p in P_], rs.uniform(0, 1, (900, 5)).astype('float32'))
        PF, PH, RN = k.T['s3']; bk = k.w('across', 1.7, -0.5); sp_ = k.mix(2.55, 1.42, bk); wd = k.mix(1.0, 0.80, bk); cl = k.w('inoct', 0.8, 0.30) * (1 - k.w('some', 0.9, -0.5)); yb = k.mix(768, 770, bk); fin = k.w('andthe', 1.0, -0.3); lv = (1 - 0.86 * cl)
        spd = k.w('some', 0.8, -0.4); early = float(np.clip((tau - 0.7) / 3.6, 0, 1)); ND = [160 * (0.11 * early + 0.89 * k.to('e16', 2.6, 0.2)), 222 * k.to('e22', 2.0, 0.2), NM * k.to('emon', 4.2, 0.0)]; X = [k.mix(250, 170, bk), k.mix(690, 478, bk), k.mix(1300, 800, bk)]; NMs = ('2025', '2026', 'SEPTEMBER 2026'); CT = (16002, 22202, 40363)
        F = [k.front(600, 780, 3 + i) for i in range(3)]; k.G += (np.array([0.02, 0.04, 0.06], 'float32') * np.exp(-((k.N8[0] - 500) / 380) ** 2 - ((k.N8[1] - yb) / 60) ** 2)[..., None]) * lv
        def tile(x, y, w, z, rx, ry, rz, al, g, f=0):
            q = k.q3(x, y, w, w * 1.3, yaw=ry, pit=rx, rol=rz, z=z, D=1400); k.put(k.small(('77F', f), F[f], w), q, g, al)
        for j in range(3):
            n = ND[j]; x = X[j]; W_ = 286 * wd
            if n < 0.5 or x > 1180: continue
            H_ = n * sp_; big = PF[j]; tx = big if sp_ > 2 else PH[j]; m = int(round(n * tx.shape[0] / NM)); x0 = x - W_ * 0.5; q = k.rect(x0, yb - H_, W_, H_); refl = tx[tx.shape[0] - max(2, m):][::-1]; k.put(refl[:int(0.12 * tx.shape[0])], k.rect(x0, yb, W_, min(H_, 0.12 * NM * sp_)), 0.16 * lv, 1); k.put(tx[tx.shape[0] - max(2, m):], q, 1.18 * lv, 1)
            fw = W_ * 490 / 720.0; sk = W_ * 190 / 720.0; lx = x0 + W_ * 30 / 720; ty = yb - H_; k.put(cv2.resize(F[j], (300, 260)) if 0 else k.small(('77F', j), F[j], 300), np.array([(lx + sk, ty - 34 * wd), (lx + sk + fw - 20 * wd, ty - 34 * wd), (lx + fw - 20 * wd + 3, ty + 1), (lx, ty + 1)], 'float32'), 1.15 * lv, 1)
            lead = k.cue[('e16', 'e22', 'emon')[j]]; T0, T1 = lead - (2.6, 2.0, 4.2)[j] + 0.1, lead + (0.2, 0.2, 0.0)[j]       # the sheets on their way down
            for m_ in range((26, 30, 80)[j]):
                r = RN[m_ + 100 * j]; ta = T0 + (T1 - T0) * (m_ + r[0]) / (26, 30, 80)[j]; f = (tau - ta + 0.75) / 0.75
                if 0 < f < 1: g = f * f; yy = k.mix(20 - 120 * r[1], ty - 14, g); tile(x + (r[2] - 0.5) * 220 * (1 - g), yy, 176 * wd * (0.8 + 0.2 * f), 1, 1.25 + 0.5 * math.sin(6 * f + 9 * r[3]) * (1 - g), 0.9 * (r[4] - 0.5) * (1 - g), 2.0 * (r[1] - 0.5) * (1 - g), min(1, f * 4), 1.1 * lv, m_ % 3)
            if j == 0:                                          # before any number is named: one sheet after another
                for m_ in range(9):
                    r = RN[700 + m_]; f = (tau - 0.35 - 0.42 * m_) / 0.8
                    if 0 < f < 1: g = f * f; tile(x + (r[2] - 0.5) * 260 * (1 - g), k.mix(150, ty - 14, g), 176, 1, 1.25 + 0.5 * math.sin(6 * f + 9 * r[3]) * (1 - g), 0.9 * (r[4] - 0.5) * (1 - g), 2.0 * (r[1] - 0.5) * (1 - g), min(1, f * 4), 1.1, m_ % 3)
            sh = min(1.0, n / (0.5 * (160, 222, 404)[j])); k.lab(x, 778, NMs[j], (k.LWH, k.LWH, k.LIC)[j], sh * lv ** 4 * (1 - fin), 30); k.lab(x + 14, max(66, ty - 34 * wd - 46), '{:,}'.format(int(round(CT[j] * min(1, n / (160, 222, 404)[j])))), k.LWH, sh * (k.to('e16', 1.6, 0.1) if j == 0 else 1) * lv ** 4 * (1 - fin), 36)
        k.lab(k.mix(470, 330, bk), k.mix(820, 170, bk), 'ONE SHEET = 100 PAPERS', k.LGR, k.to('e16', 1.6) * abs(2 * bk - 1) ** 4 * lv ** 4 * (1 - spd), 26); k.lab(324, 820, 'QUANTUM PHYSICS, BY YEAR', k.LGR, max(0.0, 2 * bk - 1) * (1 - cl) ** 5 * (1 - fin), 26)
        k.lab(800, 820, 'ALL OF ARXIV, ONE MONTH', k.LIC, max(0.0, 2 * bk - 1) * k.w('sept', 0.6) * (1 - cl) ** 5 * (1 - fin), 26); hold = k.ping('emon', 0.3, 1.4) * bk; k.glow(800, 200, k.IC, 0.10 * hold, 120, 60)
        # October: a slot in a plate, two sheets each, then it shuts
        if cl > 0:
            e = k.sp(cl); py = 520 + 300 * (1 - e); q = k.rect(120, py - 74, 760, 148); shut = k.w('two', 0.35, 0.55); X_, Y_ = 500, py
            for m_ in range(5):                                 # one submitter's sheets, waiting their turn
                go = [k.w('every', 0.8, -0.1), k.w('two', 0.8, -0.35)][m_] if m_ < 2 else 0.0; nx_ = k.w('every', 0.7, 0.1) + k.w('two', 0.7, -0.1); rank = m_ - (nx_ if m_ >= 2 else (k.w('every', 0.7, 0.1) if m_ == 1 else 0)); push = k.ping('two', 0.1, 0.5) if m_ == 2 and shut > 0.5 else 0; y = py - 190 - 54 * max(0, rank) + go * 460 + 0 * push; al = cl * (1 - 0.12 * max(0, rank)); hw, hh = 170, 221
                sx = X_ + 10 * math.sin(m_ * 2.2); 
                if go > 0:                                      # going through: only what is above the slot, then only what has come out below it
                    f = k.small(('77F', m_ % 3), F[m_ % 3], 340); top = y - hh * 0.72; bot = y + hh * 0.72; H2 = bot - top; ca = float(np.clip((py - 8 - top) / H2, 0, 1)); cb = float(np.clip((py + 8 - top) / H2, 0, 1)); fh = f.shape[0]
                    if ca > 0.02: k.put(f[:max(2, int(fh * ca))], k.rect(sx - hw, top, 2 * hw, H2 * ca), 1.0, al)
                    gone = 1 - float(np.clip((go - 0.75) / 0.25, 0, 1)); 
                    if cb < 0.98: k.T['pb%d' % m_] = 0; bl = (f[int(fh * cb):], k.rect(sx - hw, top + H2 * cb, 2 * hw, H2 * (1 - cb)), al * gone)
                    else: bl = None
                    k.T['bl'] = bl
                    if bl: k.put(bl[0], bl[1], 0.9, bl[2])
                else: k.put(k.small(('77F', m_ % 3), F[m_ % 3], 340), k.q3(sx, y - 16 * push, 2 * hw, 2 * hh * 0.72, pit=0.0), 1.0 - 0.14 * max(0, rank), al)
            if 'plate' not in k.T: n8 = cv2.resize(k.noise(512, 512, 12, 3), (760, 148)); yy = np.linspace(0, 1, 148, dtype='float32')[:, None]; m = k.mask(760, 148, lambda d, z: d.rounded_rectangle([z, z, 759 * z, 147 * z], radius=16 * z, fill=255)); ed = m - k.mask(760, 148, lambda d, z: d.rounded_rectangle([5 * z, 5 * z, 755 * z, 143 * z], radius=13 * z, fill=255)); sl = k.mask(760, 148, lambda d, z: d.rounded_rectangle([190 * z, 62 * z, 570 * z, 86 * z], radius=10 * z, fill=255)); L = (0.20 - 0.10 * yy) * (0.8 + 0.4 * n8) + 0.35 * ed; k.T['plate'] = np.dstack([np.array([0.62, 0.78, 0.95], 'float32')[None, None] * (L * m * (1 - 0.95 * sl))[..., None], m]).astype('float32')
            k.shade(q, 0.6 * cl); k.put(k.T['plate'], q, 1.2, cl); k.line([(312, py - 12), (688, py - 12)], k.IC, 0.8 * cl, 1.6)
            if shut > 0: k.fill(k.rect(308, py - 14, 384 * shut, 28), (0.42, 0.13, 0.08), cl); k.line([(308, py), (308 + 384 * shut, py)], k.CO, 1.8 * cl, 3.0); k.glow(500, py, k.CO, 0.22 * shut * cl, 190, 24)
            k.lab(500, 806, 'OCTOBER 2026: TWO A MONTH FOR EACH SUBMITTER', k.LCO, k.w('capped', 0.6, -0.1) * cl, 27)
        # faster, and faster; and then one face
        if spd > 0:
            t_ = tau - c['some'] + 0.3; cnt = 0
            for m_ in range(150):
                ta = 3.0 * (m_ / 150.0) ** 0.52; f = (t_ - ta) / 0.62; r = RN[300 + m_]
                if 0 < f < 1: j = m_ % 3; g = f * f; ty = yb - ND[j] * sp_; tile(X[j] + (r[2] - 0.5) * 260 * (1 - g), k.mix(-60, ty - 16, g), 150, 1, 1.25 + 0.5 * math.sin(7 * f + 9 * r[3]) * (1 - g), 1.0 * (r[4] - 0.5) * (1 - g), 2.2 * (r[1] - 0.5) * (1 - g), min(1, f * 5) * (1 - fin), 1.0, j)
        if fin > 0:
            k.dim(1 - 0.80 * fin); e = k.sp(fin); q = k.q3(540, 482 - 60 * (1 - e), 510, 663, pit=1.2 * (1 - e), rol=0.5 * (1 - e), z=0.35 + 0.65 * e); k.shade(q, 0.7 * fin); k.put(F[1], q, 0.95, min(1, fin * 3)); M = k.hom(600, 780, q); bx = k.sub(M, 92, 166, 416, 156); ab = k.w('abst', 0.8, -0.1); k.line(np.concatenate([bx, bx[:1]]), k.IC, 1.4 * ab, 2.0, upto=ab); br = k.w('barely', 0.9, -0.1); w1 = k.sub(M, 268, 236, 66, 13); k.fill(w1, k.AM * 0.75, 0.85 * br); m = w1.mean(0); k.glow(m[0], m[1], k.AM, 0.30 * br * (0.85 + 0.15 * math.sin(5 * tau)), 44, 22)
        k.keep(); return k.done(40, 80, 960, 850)

    def k_longstrips(s, cfg, u, tau, t):
        """The front page opens and the pages turn past. 120 papers are lifted out of 2,404, and each unrolls to its full length, front at the top, end at the foot. A reading light goes down them all; 58 are lit at the foot; they gather, nearly half; then close up to two of the notes."""
        k = s._I77(s, cfg, u, tau, t, (985, 50, 1920, 880)); k.ef = 24; c = k.cue; SEQ = '011001000100011010111100010010010010001011111111100001001111001011001100010110011100100110001100010001010001001111011011'      # the 120 papers in the order they were drawn; 1 = says an AI tool helped
        assert len(SEQ) == 120 and SEQ.count('1') == 58, (len(SEQ), SEQ.count('1'))
        if 's4' not in k.T:
            rs = np.random.RandomState(44); all_ = np.stack([1016 + rs.rand(2404) * 852, 96 + rs.rand(2404) * 730], 1); ang = rs.uniform(-0.5, 0.5, 2404); V = []
            for v in range(6):
                q = np.random.RandomState(400 + v)
                def d_(d, z, q=q):
                    d.rectangle([14 * z, 10 * z, 70 * z, 19 * z], fill=235); d.rectangle([22 * z, 30 * z, 62 * z, 56 * z], fill=130)
                    for r_ in range(110):
                        y = 74 + r_ * 17.4
                        if y > 1990: break
                        e = 74 if q.rand() > 0.12 else 40; d.rectangle([10 * z, y * z, e * z, (y + 6) * z], fill=170 if r_ % 13 else 30)
                V.append(k.paper(('77s', v), 84, 2016, d_, 40 + v, 1.0, k.MO))
            k.T['s4'] = (all_, ang, rs.permutation(2404)[:120], V, rs.uniform(0, 1, 120)); 
        ALL, ANG, PK, V, RO = k.T['s4']; F = [k.front(600, 780, 3 + i) for i in range(4)]; B = [k.back(600, 780, 13 + i) for i in range(4)]
        go = k.w('drew', 0.7, -0.5)
        if go < 1:                                              # through the front door
            zz = 1 + 1.1 * k.key([(0, 0.0), (0.9, 0.0), (2.6, 1.0)])[0] ** 1.5; w_, h_ = 520 * zz, 676 * zz; x0, y0 = 1443 - w_ / 2, 470 - h_ / 2; pages = [F[0], B[0], F[1], B[1], B[2], B[3]]
            for j in range(5, -1, -1):
                th = float(ease((tau - 0.85 - 0.24 * j) / 0.75)) * 2.3
                if th > 2.2: continue
                dpt = 0.07 * j * max(0.0, 1 - 0.3 * j * 0); ox = w_ * math.cos(th); dz_ = -w_ * math.sin(th); fz = 1500 / (1500 + dz_ * 0.8); q = np.array([(x0, y0), (x0 + ox * fz, 470 - h_ / 2 * fz), (x0 + ox * fz, 470 + h_ / 2 * fz), (x0, y0 + h_)], 'float32')
                if abs(ox) > 6: k.put(pages[j] if ox > 0 else pages[j][:, ::-1], q, (1.05 - 0.10 * j * (th <= 0)) * (0.55 + 0.45 * abs(math.cos(th))), 1 - go)
        PT, W0, L0, YT = 14.15, 10.6, 326.0, (92, 478); lift = k.w('ahundred', 3.0, -0.2); ur = [float(ease((tau - c['pulled'] + 0.3 - 0.55 * RO[i]) / 1.0)) for i in range(120)]; so = k.to('nearly', 1.5, 0.5); dv = k.w('usually', 1.7, -0.6); hit = [float(np.clip((tau - c['f58'] + 0.25 - 0.85 * RO[i]) / 0.4, 0, 1)) if SEQ[i] == '1' else 0.0 for i in range(120)]; litr = np.cumsum([int(q) for q in SEQ]) - 1; drk = np.cumsum([1 - int(q) for q in SEQ]) - 1
        if go > 0 and dv < 1:
            tgt = np.array([1016 + 14.5 * PT + W0 / 2, YT[1] + 0.93 * L0]); Zm = math.exp(math.log(46.0) * dv); cc = np.array([1443.0, 452.0]); tgt = tgt + (-4, 0); cf = tgt - (tgt * (1 - dv) + np.array([1443.0, 640.0]) * dv - cc) / Zm; T2 = lambda p: (np.asarray(p, 'float32') - cf) * Zm + cc; fa = go * (1 - float(np.clip((dv - 0.62) / 0.25, 0, 1)))
            if ur[0] < 1:
                a = go * (1 - 0.72 * k.w('ahundred', 1.0)) * (1 - k.w('pulled', 0.8, -0.4)); cs, sn = np.cos(ANG), np.sin(ANG); k.segs(ALL - np.stack([-sn, cs], 1) * 4.5, ALL + np.stack([-sn, cs], 1) * 4.5, (0.30, 0.42, 0.54), 0.95 * a, 2.4)
            read = float(np.clip((tau - c['every']+0.3) / 2.5, 0, 1)); rd = min(1, read * 8) * min(1, (1 - read) * 8)
            for i in range(120):
                r_, q = divmod(i, 60); X = 1016 + q * PT; Yt = YT[r_]
                if so > 0: n_ = litr[i] if SEQ[i] == '1' else 58 + drk[i]; r2, q2 = (n_ % 2, n_ // 2) if n_ < 58 else ((n_ - 58) % 2, 29 + (n_ - 58) // 2); X2 = 1016 + q2 * PT + (10 if q2 >= 29 else -4); X = k.mix(X, X2, so); Yt = k.mix(Yt, YT[r2], so) + (0 if r2 == r_ else 26 * math.sin(math.pi * so))
                g12 = (r_ == 0 and 24 <= q < 36) * k.w('guessed', 0.7, -0.2) * (1 - k.w('f58', 0.5, -0.4)); Yt = Yt - 13 * g12 * (1 + 0.25 * math.sin(3.2 * t - 0.5 * q)); e = float(np.clip(lift * 1.6 - 0.6 * RO[i], 0, 1)); e = e * e * (3 - 2 * e); p = ALL[PK[i]] * (1 - e) + np.array([X + W0 / 2, Yt + 7]) * e + np.array([0, -50 * math.sin(math.pi * e)]); L = 14 + (L0 - 14) * ur[i]; tl = T2((p[0] - W0 / 2, p[1] - 7)); fl_ = 1 + 1.3 * math.sin(math.pi * e) * (dv < 0.01); w_ = W0 * Zm * fl_; h_ = L * Zm * (fl_ if ur[i] <= 0 else 1)
                if tl[0] > 1930 or tl[0] + w_ < 970 or tl[1] > 890 or tl[1] + h_ < 40: continue
                T_ = V[i % 6]; T_ = T_[:max(20, int(2016 * L / L0))]; lift_a = min(1.0, k.w('ahundred', 0.6, -0.3) * 1.0); k.put(T_ if Zm > 3 else k.small(('77S', i % 6), V[i % 6], 10.6, 1.8)[:max(4, int(L / L0 * k.small(('77S', i % 6), V[i % 6], 10.6, 1.8).shape[0]))], k.rect(tl[0], tl[1], w_, h_), (1.05 + 0.45 * g12 + 0.8 * (1 - ur[i])) * (1 - 0.35 * so * (SEQ[i] == '0')), fa * lift_a)
                if hit[i] > 0:
                    a = hit[i] * fa; y1 = tl[1] + h_ * 0.905; k.fill(k.rect(tl[0], y1, w_, h_ * 0.062), k.AM * 0.80, 0.88 * a); 
                    if dv < 0.5: k.glow(tl[0] + w_ / 2, y1 + 0.03 * h_, k.AM, 0.36 * a * (1 + 0.8 * math.exp(-max(0, tau - c['f58'] - 0.85 * RO[i]) * 3)), 13 * Zm, 17 * Zm)
            if rd > 0:
                for y in YT: ly = y + 14 + (L0 - 14) * read; k.line([(1010, ly), (1872, ly)], k.IC, 1.5 * rd, 2.2); k.glow(1443, ly - 8, k.IC, 0.24 * rd, 300, 26)
            gs = k.w('twelve', 0.6, -0.25) * (1 - k.w('f58', 0.6, 0.6))
            if gs > 0 and dv < 0.01: xa = 1016 + 24 * PT - 3; xb = xa + 12 * PT + 2; k.line([(xa, 422), (xa, 438), (xb, 438), (xb, 422)], k.AM, 1.8 * gs, 2.4, upto=gs); k.lab(1443, 446, 'MY GUESS: AT LEAST 12', k.LAM, gs, 26)
            k.lab(1443, 838 - 20, '120 OF 2,404, DRAWN AT RANDOM', k.LIC, k.w('ahundred', 0.6, 0.3) * (1 - k.w('pulled', 0.5)), 27); k.lab(1443, 818, 'ONE STRIP = ONE PAPER, FRONT PAGE AT THE TOP', k.LGR, k.w('pulled', 0.6, 0.8) * (1 - k.w('f58', 0.4, -0.4)), 25); k.lab(1000 + 15 * PT + 16, 818, '58 SAY SO', k.LAM, k.w('nearly', 0.5, 0.2) * (1 - min(1, dv * 5)), 30); k.lab(1016 + 45 * PT, 818, '62 DO NOT', k.LGR, k.w('nearly', 0.5, 0.2) * (1 - min(1, dv * 5)), 30)
        if dv > 0.55:                                           # the foot of two of them, close
            a = float(np.clip((dv - 0.6) / 0.3, 0, 1)); sl = k.to('tucked', 1.3, 0.3); W2, H2 = 700, 960; q0 = 0.75 + 0.25 * float(ease((dv - 0.5) / 0.5)); dr = 10 * math.sin(0.4 * t)
            def end1(d, z): rs = np.random.RandomState(81); k.print_(d, z, rs, 60, 40, 580, 19, 25, 9, 0.6, 190); k.row(d, z, 60, 862, [('b', 'References')], 34); k.print_(d, z, rs, 60, 886, 580, 3, 22, 8, 1.0, 150)
            def end2(d, z): rs = np.random.RandomState(82); k.print_(d, z, rs, 60, 40, 580, 16, 25, 9, 0.6, 190); k.row(d, z, 60, 520, [('b', 'Acknowledgements')], 42); k.print_(d, z, rs, 60, 552, 580, 9, 27, 10, 0.5, 190); k.row(d, z, 60, 862, [('b', 'References')], 34); k.print_(d, z, rs, 60, 886, 580, 3, 22, 8, 1.0, 150)
            for j, dw in enumerate((end1, end2)):
                xc = 1443 + (j - sl) * 830; 
                if not 560 < xc < 2300: continue
                q = k.q3(xc, 300 + dr * 0.4, W2, H2, yaw=0.10 * (j - sl), z=1.08 * q0); M = k.hom(W2, H2, q); k.shade(q, 0.6 * a); k.put(k.paper(('77e', j), W2, H2, dw, 83 + j, 1.0, k.MO), q, 0.80, a)
                if j == 0:
                    on = k.w('usually', 0.6, 0.25); hd = k.w('aid', 0.7, -0.15); k.fill(k.sub(M, 40, 556, 620, 262), (0.10, 0.075, 0.035), 0.0); ms = k.lines('e1', W2, H2, 60, 664, 580, 5, 29, 11, 0.55, 84); k.lay(ms, q, k.AM, 1.6 * on * a, 0.6); k.set_(M, [('b', 'AI disclosure')], 54, 60, 630, k.AM, (0.35 * on + 1.5 * hd) * a, 0.9 * a); m = k.at(M, [(300, 690)])[0]; k.glow(m[0], m[1], k.AM, (0.20 * on + 0.12 * hd) * a, 280, 84); bx = k.sub(M, 40, 572, 620, 246); k.line(np.concatenate([bx, bx[:1]]), k.AM, 1.3 * hd * a, 2.2, upto=hd)
                else:
                    on = k.w('tucked', 0.9, 0.35); k.set_(M, [('b', 'Acknowledgements')], 42, 60, 520, k.IC * 0.5 + 0.5, 0.9 * k.w('tucked', 0.6, -0.1) * a); ms = k.lines('e2', W2, H2, 60, 660, 580, 2, 27, 10, 0.7, 86); k.lay(ms, q, k.AM, 1.9 * on * a, 0.6); m = k.at(M, [(300, 678)])[0]; k.glow(m[0], m[1], k.AM, 0.26 * on * a, 270, 34)
        return k.done(1010, 60, 1880, 850)

    def k_whatfor(s, cfg, u, tau, t):
        """The 58 notes, sorted by what they name, from the reader's own list: eight for wording alone step aside; of the other fifty, 34 name code and 38 the research, and 22 carry both marks. Then the four kinds of research work, two notes in paraphrase with the authors' ticks, and the 58 front pages: three speak."""
        k = s._I77(s, cfg, u, tau, t, (0, 60, 995, 880)); k.ef = 24; c = k.cue; rs = np.random.RandomState(58)
        def slip():
            def d_(d, z): k.print_(d, z, np.random.RandomState(6), 14, 74, 126, 3, 15, 6, 0.6, 170)
            return k.paper('77slip', 154, 124, d_, 6, 1.0, k.MO)
        if 's5' not in k.T: k.T['s5'] = (rs.permutation(58), rs.uniform(-1, 1, (58, 4)))
        PM, JT = k.T['s5']; grid = lambda n: ((n % 10) * 90 + 95, (n // 10) * 100 + 205)
        SL = k.lines('slip', 154, 124, 14, 30, 126, 6, 15, 7, 0.6, 6); A1 = k.w('vig', 0.7, -0.5); sp = k.w('eight', 1.1, -0.3); out_ = 1 - A1
        # one big note with a misspelt word: the thing it is not
        b1 = min(1.0, tau / 0.7) * (1 - k.w('eight0', 0.7, -0.4))
        if b1 > 0:
            zz = 1 - 0.75 * k.w('eight0', 0.7, -0.4); q = k.q3(510, 450, 720, 330, rol=-0.03 + 0.008 * math.sin(t), z=zz); M = k.hom(720, 330, q); k.shade(q, 0.6 * b1); k.put(k.paper('77big', 720, 330, lambda d, z: (k.row(d, z, 60, 150, [('r', 'we ')], 70), k.print_(d, z, np.random.RandomState(8), 60, 210, 600, 3, 32, 11, 0.6, 150)), 7, 1.0, k.MO), q, 1.0, b1); fx = k.w('spell', 0.5, -0.1); x0 = 60 + k.wid([('r', 'we ')], 70); k.set_(M, [('r', 'mesure')], 70, x0, 150, k.CO, 0, 0.95 * b1 * (1 - fx)); k.set_(M, [('r', 'measure')], 70, x0, 150, k.AM, 1.5 * fx * b1, 0); wv = np.linspace(0, 1, 90); P = np.stack([x0 + wv * k.wid([('r', 'mesure')], 70), 168 + 5 * np.sin(wv * 62)], 1); k.line(k.at(M, P), k.CO, 1.9 * b1 * (1 - fx), 2.6, upto=k.w('notj', 0.5, -0.1)); m = k.at(M, [(x0 + 110, 130)])[0]; k.glow(m[0], m[1], k.AM, 0.16 * fx * b1, 120, 50)
        if out_ > 0 and tau > c['eight0'] - 0.5:
            cs, rs_ = k.w('code', 0.9, -0.55), k.w('rese', 0.9, -0.55); cg, rg = 1.0 - 0.0 * rs_, 1.0; g0 = float(np.clip((tau - c['eight0'] + 0.45) / 0.8, 0, 1))
            both = k.ping('some', 0.4, 0.9)
            for i in range(58):
                n = int(PM[i]); xa, ya = grid(n); w8 = i < 8
                if w8: xb, yb = 150 + i * 96, 175
                else: m = i - 8; xb, yb = 97 + (m // 5) * 92, 346 + (m % 5) * 94
                e = k.sp(float(np.clip(g0 * 1.7 - 0.7 * n / 58, 0, 1))); f = float(ease(np.clip(sp * 1.5 - 0.5 * (0 if w8 else (i % 9) / 9), 0, 1))); x = k.mix(xa, xb, f); y = k.mix(ya, yb, f) - (60 if w8 else 18) * math.sin(math.pi * f); x, y = k.mix(510, x, e), k.mix(450, y, e); code, res = 8 <= i < 42, i >= 20; pale = 0.55 * f if w8 else 0; bg_ = 0 if w8 else f; up_ = both * (20 <= i < 42); q = k.q3(x, y + 1.5 * math.sin(t + i) - 7 * up_, 77 + 4 * bg_, 62 + 20 * bg_, rol=0.05 * JT[i, 0] * (1 - 0.5 * f), yaw=0.2 * JT[i, 1] * (1 - f), z=(0.3 + 0.7 * e) * (1 + 0.07 * up_)); a = min(1, e * 1.5) * out_; k.fill(q + np.array([5, 8], 'float32'), (0.004, 0.008, 0.012), 0.6 * a); k.put(k.small('77slip', slip, 77, 1.3), q, 1.05 - 0.35 * pale, a); M = k.hom(154, 124, q); k.lay(SL, q, k.AM, 1.3 * a * (1 - f) + 0.35 * a * f * (1 - cs) * (not w8), 0.3 * a * (1 - f)); k.glow(x, y, k.AM, 0.07 * a * (1 - 0.8 * pale), 34)
                if w8: k.set_(M, [('b', 'Aa')], 62, 34, 72, k.AM, 1.3 * a * f, 0.0)
                if code or res:                                 # a note that names one thing is one colour; a note that names both is split down the middle
                    ha = rs_ if (code and res) else 0.0; hf = 146 - 72 * ha; g_ = 84 - 18 * ha
                    if code: k.fill(k.sub(M, 4, 4, hf, 116), k.IC * 0.62, 0.94 * cs * a); k.set_(M, [('b', '{}')], 84, 4 + hf / 2 - k.wid([('b', '{}')], 84) / 2, 84, k.IC, 0, 1.0 * cs * a, z=g_ / 84.0); k.glow(x, y, k.IC, 0.10 * cs * a, 30)
                    if res: x0_ = 78 if code else 4; w0_ = 72 if code else 146; k.fill(k.sub(M, x0_, 4, w0_, 116), k.AM * 0.78, 0.94 * rs_ * a); tz_ = 58 if code else 84; k.set_(M, [('i', 'x²')], tz_, x0_ + w0_ / 2 - k.wid([('i', 'x²')], tz_) / 2, 84, k.AM, 0, 1.0 * rs_ * a); k.glow(x, y, k.AM, 0.13 * rs_ * a, 30)
            k.lab(486, 214, 'WORDING ALONE: 8', k.LGR + 0.1, k.w('wording', 0.5, -0.2) * out_, 27); k.lab(52 + 7.0 * 45, 254, 'CODE: 34', k.LIC, cs * out_, 30); k.line([(54, 294), (54 + 6.93 * 92, 294)], k.IC, 1.4 * cs * out_, 2.2, upto=cs); k.line([(52 + 2.08 * 92, 776), (968, 776)], k.AM, 1.5 * rs_ * out_, 2.2, upto=rs_); k.lab(600, 784, 'THE RESEARCH ITSELF: 38', k.LAM, rs_ * out_, 30); k.lab(510, 822, 'SOME NAME BOTH, SO THESE OVERLAP', k.LGR, k.w('rese', 0.5, 0.35) * out_, 25)
        # what "the research itself" means, one after another
        A2 = A1 * (1 - k.w('few', 0.7, -0.4))
        if A2 > 0:
            for j, (key, nm) in enumerate((('deriv', 'DERIVATIONS'), ('proofs', 'PROOFS'), ('ana', 'ANALYSIS'), ('chk', 'CHECKING RESULTS'))):
                on = k.w(key, 0.6, -0.3); go = k.w(key, 1.25, -0.2); cx, cy = 280 + 460 * (j % 2), 300 + 350 * (j // 2); e = k.sp(on); W_, H_ = 430, 316; q = k.q3(cx, cy + 40 * (1 - e), W_, H_, z=0.8 + 0.2 * e); M = k.hom(W_, H_, q); a = A2 * on
                if a <= 0: continue
                k.shade(q, 0.5 * a); k.put(k.card('77v', W_, H_), q, 1.0, a); k.glow(cx, cy, k.AM, 0.05 * a, 150, 100); k.lab(cx, cy + 104, nm, k.LAM, a, 26)
                if j == 0:
                    for v, tx in enumerate(([('i', 'E = p²/2m + V')], [('i', 'p²/2m = E − V')], [('i', 'p² = 2m(E − V)')])): k.set_(M, tx, 44, 40 + 16 * v, 74 + 72 * v, k.AM, 1.5 * a, 0, float(np.clip(go * 2.4 - 0.7 * v, 0, 1)))
                if j == 1:
                    k.set_(M, [('b', 'Proof.')], 44, 40, 70, k.AM, 1.5 * a, 0, min(1, go * 3)); L = k.T.setdefault('77pl', k.mask(W_, H_, lambda d, z: k.print_(d, z, np.random.RandomState(12), 40, 100, 350, 5, 24, 8, 0.6, 255))); r = np.clip((go * 1.35 * 150 + 90 - np.arange(H_)) / 20, 0, 1).astype('float32')[:, None]; k.lay(L * r, q, k.AM, 1.1 * a); bx = k.sub(M, 362, 192, 26, 26); k.fill(bx, k.AM * 0.9, a * float(np.clip(go * 5 - 4, 0, 1)))
                if j == 2:
                    k.line(k.at(M, [(50, 40), (50, 216), (394, 216)]), k.IC, 0.9 * a, 1.8); r2 = np.random.RandomState(3); xx = np.linspace(66, 380, 15); f_ = lambda v: 206 - 150 / (1 + np.exp(-(v - 220) / 42)); yy = f_(xx) + r2.normal(0, 9, 15); P = k.at(M, np.stack([xx, yy], 1)); k.dots(P[:, 0], P[:, 1], k.IC, 62 * a * np.clip(go * 24 - np.arange(15), 0, 1), 3.4); vv = np.linspace(60, 388, 60); k.line(k.at(M, np.stack([vv, f_(vv)], 1)), k.AM, 1.9 * a, 2.6, upto=float(np.clip(go * 2 - 1, 0, 1)))
                if j == 3:
                    for v in range(4):
                        L = k.at(M, [(100, 56 + 48 * v), (100 + (250, 200, 270, 180)[v], 56 + 48 * v)]); k.line(L, k.IC * 0.6 + 0.1, 0.7 * a, 4.0); o = float(np.clip(go * 5 - v, 0, 1)); T3 = k.at(M, [(50, 54 + 48 * v), (62, 68 + 48 * v), (84, 38 + 48 * v)]); k.line(T3, k.AM, 2.0 * a, 3.4, upto=o)
        # two notes, in paraphrase
        A3 = k.w('few', 0.7, -0.1) * (1 - k.w('how', 0.6, -0.3))
        if A3 > 0:
            for j, key in enumerate(('dev', 'ran')):
                e = k.sp(k.w('few' if j == 0 else 'orr', 0.8, 0.0 if j == 0 else -0.3)); a = A3 * min(1, 2 * e); y = 292 + 326 * j; W_, H_ = 820, 292
                if a <= 0: continue
                q = k.q3(510 + 60 * (1 - e) * (1 - 2 * j), y, W_, H_, rol=0.012 * (1 - 2 * j)); M = k.hom(W_, H_, q); k.shade(q, 0.6 * a); k.put(k.paper(('77n', j), W_, H_, None, 90 + j, 1.0, k.MO), q, 0.62, a); ck = k.w('checked', 0.7, 0.12 * j)
                if j == 0:
                    go = float(np.clip((tau - c['few'] - 0.1) / (c['dev'] + 1.0 - c['few']), 0, 1)); k.set_(M, [('b', 'Proof of the main result')], 46, 48, 80, k.AM, 1.4 * a, 0.5 * a, min(1, go * 3.2)); L = k.T.setdefault('77pp', k.mask(W_, H_, lambda d, z: k.print_(d, z, np.random.RandomState(13), 48, 118, 600, 5, 30, 11, 0.5, 255))); n5 = np.zeros((H_, W_), 'float32')
                    for v in range(5): n5[110 + 30 * v:140 + 30 * v] = np.clip((np.clip(max(0.0, go * 1.35 - 0.35) * 5 - v, 0, 1) * 660 + 48 - np.arange(W_)) / 24, 0, 1)
                    k.lay(L, q, k.AM, 0, 0.55 * a * 0); k.lay(L * n5, q, k.AM, 1.5 * a, 0.5 * a)
                else:
                    go = float(np.clip((tau - c['ran']) / 0.9, 0, 1)); g2 = float(np.clip((tau - c['draf'] + 0.1) / 0.9, 0, 1)); k.line(k.at(M, [(60, 50), (60, 236), (330, 236)]), k.IC * 0.4, 0.8 * a, 2.0); vv = np.linspace(66, 326, 60); k.line(k.at(M, np.stack([vv, 226 - 160 * np.exp(-((vv - 190) / 48) ** 2)], 1)), k.AM, 2.0 * a, 3.0, upto=go); L = k.T.setdefault('77pt', k.mask(W_, H_, lambda d, z: k.print_(d, z, np.random.RandomState(14), 380, 60, 280, 7, 27, 10, 0.5, 255))); n5 = np.zeros((H_, W_), 'float32')
                    for v in range(7): n5[54 + 27 * v:81 + 27 * v] = np.clip((np.clip(g2 * 7 - v, 0, 1) * 330 + 380 - np.arange(W_)) / 24, 0, 1)
                    k.lay(L * n5, q, k.AM, 1.5 * a, 0.5 * a)
                m = q.mean(0); k.glow(m[0], m[1], k.AM, 0.08 * a, 260, 90)
                if ck > 0: P = k.at(M, [(688, 150), (724, 196), (790, 78)]); k.line(P, k.IC, 2.6 * a, 6.0, upto=ck); k.glow(*P.mean(0), k.IC, 0.32 * ck * a, 54); 
                if 0 < ck < 1: f = ck; pt = P[0] + (P[1] - P[0]) * min(1, f * 3) if f < 0.33 else P[1] + (P[2] - P[1]) * (f - 0.33) / 0.67; k.pen(pt[0], pt[1], a, L=240)
            k.lab(510, 806, 'TWO NOTES, PARAPHRASED', k.LGR, A3 * (1 - k.w('authors', 0.3, -0.2)), 25); k.lab(510, 806, 'TICKED = THE AUTHORS CHECKED IT', k.LIC, A3 * k.w('authors', 0.4, 0.05), 27)
        # the same 58, from the front
        A4 = k.w('how', 0.9, -0.1)
        if A4 > 0:
            F = [k.front(600, 780, 3 + i) for i in range(4)]; AB = k.lines('abs', 600, 780, 110, 201, 380, 2, 19, 8, 0.8); sw = float(np.clip((tau - c['mention']) / 2.3, 0, 1)); T3_ = (13, 36, 44)
            for i in range(58):
                r_, q_ = divmod(i, 10); x = 95 + 90 * q_ + (90 if i >= 50 else 0); y = 190 + 118 * r_; e = float(ease(np.clip(A4 * 1.7 - 0.07 * (q_ + r_), 0, 1))); th = math.pi * (1 - e); wx = abs(math.cos(th)); q = k.q3(x, y, 78 * max(0.05, wx), 101); on = k.w('three', 0.35, 0.10 * T3_.index(i) - 0.15) if i in T3_ else 0; ly = 140 + 720 * sw; g = 0.8 * math.exp(-((y - 24 - ly) / 34) ** 2) * (0 < sw < 1); quiet = 1 - 0.30 * k.w('three', 0.5) * (i not in T3_); k.put(k.small(('77F', i % 4), F[i % 4], 80, 1.3) if e > 0.5 else k.small('77slip', slip, 77, 1.3), q, (0.86 + g) * quiet, min(1, A4 * 1.5))
                if on > 0: k.lay(AB, q, k.AM, 2.2 * on); k.fill(k.sub(k.hom(600, 780, q), 104, 178, 392, 150), k.AM * 0.75, 0.75 * on); k.glow(x, y - 20, k.AM, 0.75 * on, 40, 32)
            if 0 < sw < 1: k.line([(45, 140 + 720 * sw), (965, 140 + 720 * sw)], k.IC, 1.1 * min(1, 8 * sw, 8 * (1 - sw)), 2.0)
        k.moon(150, 210, 560, 460, 0.62, 1.22); k.keep(); return k.done(40, 100, 960, 850)

    def k_booktown(s, cfg, u, tau, t):
        """A December night, twice. Each house is a paper set down open, like a tent, and a lit one says an AI tool helped: on the left hill 8 of 120, five of them pale (wording alone); on the right hill 58 of 120. Then the lights rise and are laid in rows of eight: one row, against seven and two over. Twelve moons lie between."""
        k = s._I77(s, cfg, u, tau, t, (0, 60, 1920, 880)); c = k.cue; HW = 1920
        if 's6' not in k.T:
            rs = np.random.RandomState(612); Y, X = np.mgrid[0:900, 0:HW].astype('float32'); im = np.zeros((900, HW, 3), 'float32'); H_ = []; nz = cv2.resize(k.noise(512, 512, 120, 21), (HW, 900)); n2 = cv2.resize(k.noise(512, 512, 14, 22), (HW, 900))
            far = 520 + 26 * np.sin(X[0] / 210 + 1.0) + 14 * np.sin(X[0] / 83); m = np.clip((Y - far[None]) / 2, 0, 1)[..., None]; im = im * (1 - m) + m * np.array([0.030, 0.052, 0.078], 'float32') * (0.7 + 0.6 * nz)[..., None]
            TOPS = [560 + 95 * ((X[0] - 480) / 560) ** 2 * (1 + 0 * X[0]) - 14 * np.sin(X[0] / 130), 552 + 95 * ((X[0] - 1440) / 560) ** 2 - 14 * np.sin(X[0] / 140 + 2)]
            for j in (0, 1): m = np.clip((Y - TOPS[j][None]) / 1.6, 0, 1); lit = np.clip(1.25 - (Y - TOPS[j][None]) / 330, 0.25, 1.3) * (0.72 + 0.40 * nz + 0.10 * n2) * np.clip(1.25 - np.abs(X - (480, 1440)[j]) / 760, 0.2, 1); im = im * (1 - m[..., None]) + (m * lit)[..., None] * np.array([0.105, 0.165, 0.245], 'float32')
            for j in (0, 1):
                L = []
                for r_ in range(8):
                    for q in range(15): x = (480, 1440)[j] + (q - 7) * (47.5 + 1.1 * r_) + (12 if r_ % 2 else -12) + rs.uniform(-4, 4); y = TOPS[j][int(np.clip(x, 0, HW - 1))] * 0.42 + 0.58 * (548 if r_ == 0 else 548) + 30 + r_ * 30.5 + rs.uniform(-3, 3); L.append((x - 12, y, 23 + 1.1 * r_, rs.uniform(0.85, 1.15)))
                H_.append(L)
            def poly(P, col, a=1.0):
                P = np.asarray(P, 'float32'); m = np.zeros((900, HW), 'uint8') if 0 else None; x0, y0 = np.floor(P.min(0)).astype(int) - 2; x1, y1 = np.ceil(P.max(0)).astype(int) + 3; x0, y0 = max(0, x0), max(0, y0); m = np.zeros((min(900, y1) - y0, min(HW, x1) - x0), 'uint8'); cv2.fillPoly(m, [np.round((P - (x0, y0)) * 16).astype('int32')], 255, cv2.LINE_AA, 4); f = (m.astype('float32') / 255 * a)[..., None]; r_ = im[y0:min(900, y1), x0:min(HW, x1)]; r_ *= 1 - f; r_ += f * np.asarray(col, 'float32')
            GAB, ROOF = [], []
            for j in (0, 1):
                for x, y, w, b in H_[j]:
                    A, B_, T_ = (x - 0.5 * w, y), (x + 0.5 * w, y), (x, y - 0.86 * w); R1, R2 = (x + 0.72 * w, y - 1.06 * w), (x + 1.16 * w, y - 0.24 * w); poly([(x - 0.5 * w, y), (x + 1.1 * w, y - 0.2 * w), (x + 1.7 * w, y + 0.10 * w), (x + 0.2 * w, y + 0.30 * w)], (0.02, 0.035, 0.055), 0.55); poly([T_, R1, R2, B_], np.array([0.24, 0.325, 0.42]) * b)
                    for v in range(4):                          # the page's lines, running along the roof
                        f = 0.18 + 0.2 * v; p = np.array(T_) * (1 - f) + np.array(B_) * f; q = np.array(R1) * (1 - f) + np.array(R2) * f; d_ = q - p; n_ = np.array([0, 0.055 * w]); poly([p + 0.10 * d_, p + 0.88 * d_, p + 0.88 * d_ + n_, p + 0.10 * d_ + n_], np.array([0.09, 0.13, 0.18]), 0.85)
                    poly([A, T_, B_], (0.014, 0.022, 0.034)); e = 0.10 * w; poly([A, T_, (x, y - 0.86 * w + 2.2 * e), (x - 0.5 * w + 1.2 * e, y)], np.array([0.20, 0.27, 0.35]) * b); poly([B_, T_, (x, y - 0.86 * w + 2.2 * e), (x + 0.5 * w - 1.2 * e, y)], np.array([0.15, 0.21, 0.28]) * b); GAB.append([(x - 0.5 * w + 1.4 * e, y), (x, y - 0.86 * w + 2.4 * e), (x + 0.5 * w - 1.4 * e, y)])
            for _ in range(26):                                 # a few firs at the edges of the hills
                j = rs.randint(0, 2); sd = rs.choice([-1, 1]); x = (480, 1440)[j] + sd * rs.uniform(405, 470); y = TOPS[j][int(np.clip(x, 0, HW - 1))] + rs.uniform(8, 200); h = rs.uniform(34, 62)
                for v in range(4): w_ = h * (0.14 + 0.09 * v); yy = y - h + h * 0.24 * (v + 1); poly([(x, yy - h * 0.34), (x + w_, yy), (x - w_, yy)], np.array([0.022, 0.045, 0.058]) * (1 + 0.35 * v)); poly([(x, yy - h * 0.34), (x + 0.5 * w_, yy - h * 0.14), (x - 0.2 * w_, yy - h * 0.14)], np.array([0.16, 0.23, 0.31]), 0.8)
            i8 = []; 
            while len(i8) < 8:
                q = int(rs.randint(0, 120)); x, y = H_[0][q][:2]
                if 120 < x < 850 and all(math.hypot(x - H_[0][p][0], (y - H_[0][p][1]) * 1.5) > 105 for p in i8): i8.append(q)
            p58 = rs.permutation(120)[:58]; assert len(set(i8)) == 8 and len(H_[0]) == len(H_[1]) == 120
            st = np.stack([rs.uniform(0, HW, 260), rs.uniform(40, 540, 260), rs.uniform(0.2, 1, 260) ** 3, rs.uniform(0, 6.28, 260)], 1); k.T['s6'] = (im, H_, GAB, i8, [int(v) for v in p58], st, rs.uniform(0, 1, (400, 4)))
        im, H_, GAB, I8, I58, ST, SN = k.T['s6']; pan = k.to('now', 2.2, -0.2); z = k.mix(1.24 + 0.017 * min(tau, 14), 1.0, pan); cx, cy = k.mix(545, 960, pan), k.mix(690, 612, pan); ox, oy = k.mix(min(738.0, 545 * z - 2), 960, pan), k.mix(660, 612, pan); T2 = lambda p: (np.asarray(p, 'float32') - (cx, cy)) * z + (ox, oy)
        if z > 1.001: M = np.array([[z, 0, ox - cx * z], [0, z, oy - cy * z]], 'float32'); k.C[:900] = cv2.warpAffine(im, M, (1920, 900), flags=cv2.INTER_LINEAR)
        else: k.C[:900] = im
        rise = min(1.0, tau / 1.6); k.C *= rise; bx_ = float(T2([(960, 600)])[0, 0]); wait_ = 1 - pan; k.shaft(1 - 0.80 * wait_ / (1 + np.exp(np.clip(-(k.N8[0] - bx_ - 90) / 45, -30, 30)))); X8, Y8 = k.N8; k.G += np.array([0.020, 0.036, 0.058], 'float32') * (np.exp(-((Y8 - 520) / 150) ** 2) * 0.9)[..., None] * rise
        cl = Y8 * 0; tx = T2(np.stack([ST[:, 0], ST[:, 1]], 1)); ok = (tx[:, 1] < 520 * 1.0) & (tx[:, 1] > 60); wt = (tx[:, 0] > 1180) | (tx[:, 1] > 440); k.dots(tx[ok, 0], tx[ok, 1], (0.8, 0.9, 1.0), (7 * ST[:, 2] * (0.75 + 0.25 * np.sin(1.7 * t + ST[:, 3])) * np.where(wt, 1, 0.35))[ok] * rise, 0.9)
        gl = float((tau - c['outof'] + 0.1) / 1.6)              # a glint of the moon over all 120 roofs, as they are counted
        up = k.w('seven', 1.6, -0.45); pale = k.w('five', 0.9, 0.1); lights = []
        for j, idx in ((0, I8), (1, I58)):
            for n_, i in enumerate(idx):
                on = k.w('eightp', 0.45, -0.35 + 0.11 * n_) if j == 0 else float(np.clip((tau - c['f58'] + 0.15 - 1.25 * n_ / 58) / 0.35, 0, 1))
                if on <= 0: continue
                x, y, w, b = H_[j][i]; pl = pale if (j == 0 and n_ < 5) else 0; col = k.AM * (1 - pl) + np.array([0.62, 0.60, 0.56], 'float32') * pl; fl = 0.93 + 0.07 * math.sin(3.1 * t + 7 * i); g = T2(GAB[120 * j + i]); lv = on * (1 - 0.45 * pl) * fl; k.fill(g, col * 1.25, min(1, lv)); ctr = g.mean(0); k.fill([ctr + (-0.16 * w * z, 0.29 * w * z), ctr + (0, -0.1 * w * z), ctr + (0.16 * w * z, 0.29 * w * z)], np.array([1.3, 1.1, 0.7]), 0.7 * lv); k.glow(ctr[0], ctr[1], col, 0.42 * lv, 15 * z); k.glow(ctr[0] - 4 * z, ctr[1] + 15 * z, col, 0.30 * lv, 26 * z, 9 * z)
                lights.append((j, n_, ctr, col))
        if 0 < gl < 1.2:
            for j_ in (0,):
                for x, y, w, b in H_[0]: a = math.exp(-(((x - 90) / 800 - gl) / 0.05) ** 2); (k.fill(T2([(x, y - 0.86 * w), (x + 0.72 * w, y - 1.06 * w), (x + 1.16 * w, y - 0.24 * w), (x + 0.5 * w, y)]), k.IC * 0.75, 0.6 * a) if a > 0.03 else None)
        if up > 0:                                              # one light from each house, laid in rows of eight
            for j, n_, p, col in lights:
                r_, q = (0, n_) if j == 0 else (1 + n_ // 8, n_ % 8); tg = np.array([1420 + q * 52, (118 if j == 0 else 140) + r_ * 43.0]); e = float(ease(np.clip(up * 1.7 - 0.7 * (r_ / 8.0), 0, 1))); 
                if e <= 0: continue
                P = p * (1 - e) + tg * e + np.array([0, -60 * math.sin(math.pi * e) * (1 - e)]); k.dots([P[0]], [P[1]], col * 0.6 + 0.4, 190 * min(1, e * 4), 4.6); k.glow(P[0], P[1], col, 0.42 * min(1, e * 4), 15)
            a = float(np.clip(up * 3 - 2, 0, 1)); k.lab(1300, 104, '8 THEN', k.LWH, a, 32); k.lab(1300, 296, '58 NOW', k.LAM, a, 32)
        mo = k.w('intw', 1.3, -0.4)
        for i in range(12):                                     # twelve moons, for the twelve months between
            a = float(np.clip(mo * 1.5 * 12 / 12 * 1.0 * 12 - i * 1.3, 0, 1)) if mo > 0 else 0
            if a > 0:
                f = (i + 0.5) / 12; x, y = 480 + 960 * f, 540 - 58 * math.sin(math.pi * f) + 0; ph = i / 12 * 2 * math.pi; r = 13; th = np.linspace(0, 6.283, 40); k.fill(np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1), (0.05, 0.075, 0.10), a); tt = np.linspace(-math.pi / 2, math.pi / 2, 20); sg = 1 if ph < math.pi else -1; ed = np.stack([x + sg * r * np.cos(tt), y + r * np.sin(tt)], 1); te = np.stack([x + sg * r * math.cos(ph if sg > 0 else 2 * math.pi - ph) * np.cos(tt[::-1]), y + r * np.sin(tt[::-1])], 1); k.fill(np.concatenate([ed, te]), (0.85, 0.95, 1.05), a); k.glow(x, y, k.IC, 0.10 * a, 20)
        r = SN; xs = (r[:, 0] * 1960 + 22 * np.sin(0.5 * t + 9 * r[:, 2]) - 14 * t * (0.4 + r[:, 3])) % 1960 - 20; ys = 470 + ((r[:, 1] * 420 + 26 * t * (0.5 + r[:, 2])) % 420); k.dots(xs, ys, (0.75, 0.88, 1.0), 5.5 * (0.3 + r[:, 3]) * rise * np.clip((ys - 470) / 50, 0, 1), 0.9 + 0.7 * r[:, 2])
        a_ = T2([(480, 830)])[0]; k.lab(k.mix(650, 480, pan), 818, 'DECEMBER 2025', k.LWH, rise * k.w('dec', 0.6, -0.2), 30); k.lab(1440, 818, 'DECEMBER 2026', k.LWH, pan, 30); k.lab(1300, 400, '120 HOUSES = 120 PAPERS', k.LGR, k.w('outof', 0.5) * (1 - k.w('five', 0.4)), 25); k.lab(1300, 400, 'PALE: WORDING ALONE', k.LWH, k.w('wording', 0.5, -0.3) * (1 - k.w('then', 0.4, -0.2)), 27)
        return k.done(60, 480, 1860, 850)

    def k_fourdoubts(s, cfg, u, tau, t):
        """What the count cannot say, followed by one small light all the way through. It floats on a level that will not settle (120 papers poured into a glass: anywhere from 40 to 57); it climbs out and reads the notes, and turns out to have proposed the idea; it becomes the lamp that throws a note's shadow, never one size; it goes along closed folders that were lit inside already and they come open; it stretches into the beam that reads every paper; and it ends as the chalk on a slate of its own, for mathematics."""
        k = s._I77(s, cfg, u, tau, t, (0, 50, 995, 880)); k.ef = 24; c = k.cue; X8, Y8 = k.N8; IW = k.IC * 0.45 + 0.55
        x0, x1, yt, yb = 330, 700, 150, 790; YP = lambda p: yb - (yb - yt) * p / 100.0
        def level(v):                                           # the draw says 48.3; then the level wanders through the whole band and keeps clear of both marks
            fil = float(ease((v - c['ah']) / (c['draw'] + 0.2 - c['ah']))); un = float(ease((v - c['any'] + 0.5) / 0.9)); return 48.3 * fil + un * 5.2 * math.sin(2.2 * (v - c['any'] + 0.5)), un, fil
        OP = (1, 3, 4, 8, 6); fp_ = lambda i: (148 + 176 * (i % 5), 440 + 226 * (i // 5)); topen = [c['partof'] + 0.46 * n for n in range(5)]
        M0 = k.hom(900, 610, k.q3(500, 466, 900, 610, pit=0.05)); sc = lambda a, b: tuple(k.at(M0, [(a, b)])[0]); r2 = np.random.RandomState(100); GP = {}
        for j, xg in enumerate((74, 486)): GP[j] = k.at(M0, np.array([(xg + 26 + 32 * (i % 10), 158 + 36 * (i // 10)) for i in range(100)], 'float32') + r2.uniform(-2.5, 2.5, (100, 2)))
        FL = {0: (17, 44, 71, 88), 1: [i for i in range(100) if (i % 10) < 5 and i // 10 < 5]}; assert len(FL[0]) == 4 and len(FL[1]) == 25; tf = {0: [c['four'] - 0.30 + 0.17 * n for n in range(4)], 1: [c['quar'] - 0.35 + 0.042 * n for n in range(25)]}
        wA, wQ, wP, wF = 230, 190, 200, 170; tA, tQ, tP, tF = c['form'] + 0.55, c['quar'] + 0.80, c['apr'] - 0.05, c['four'] + 0.45; lz_ = lambda v: (515 + 80 * math.sin(0.9 * v), YP(level(v)[0]) + 1, 15)
        t0 = c['oner'] - 0.55; K = [(t0, *lz_(t0)), (c['oner'] + 0.45, 690, 238, 58), (c['that'] - 0.45, 690, 250, 58), (c['that'] + 0.85, 250, 330, 56), (c['anote'] - 0.75, 250, 334, 56), (c['anote'] + 0.30, 178, 742, 30), (c['notw'] - 0.35, 182, 742, 30), (c['notw'] + 0.35, 190, 730, 53), (c['notw'] + 1.05, 176, 746, 25), (c['notw'] + 1.75, 188, 734, 44), (c['asks'] - 0.30, 180, 742, 32), (c['asks'] + 0.60, 214, 310, 22), (c['discl'] + 1.3, 786, 310, 22)]
        for n, i in enumerate(OP): a, b = fp_(i); K.append((topen[n] - 0.02, a + 70, b - 20, 20))
        K += [(c['andthis'] - 0.55, 560, 560, 20), (c['andthis'] + 0.75, 520, 150, 26), (c['form'] - 0.35, 520, 152, 26), (tA, *sc(486 + 66, 92), 9), (tA + 0.6, *sc(486 + 60 + wA, 92), 9)]
        K += [(tf[1][n], *GP[1][i], 8) for n, i in enumerate(FL[1])] + [(tQ, *sc(486 + 84, 552), 9), (tQ + 0.8, *sc(486 + 80 + wQ, 552), 9), (tP - 0.15, *sc(74 + 66, 92), 9), (tP + 0.6, *sc(74 + 60 + wP, 92), 9)] + [(tf[0][n], *GP[0][i], 8) for n, i in enumerate(FL[0])] + [(tF, *sc(74 + 84, 552), 9), (tF + 0.7, *sc(74 + 80 + wF, 552), 9), (tF + 9, *sc(74 + 90 + wF, 556), 9)]
        assert all(q[0] > p_[0] for p_, q in zip(K, K[1:])), [round(q[0], 2) for q in K]
        lx, ly, lr = [float(v) for v in k.flow(K)] if tau >= t0 else lz_(tau); la = 1.0
        if tau < t0: fd = float(np.clip((tau - c['true'] + 0.55) / 0.75, 0, 1)); la = min(1, fd * 4); ly = 60 + (ly - 60) * fd * fd if fd < 1 else ly
        # 1. the glass
        a = min(1.0, tau / 0.8) * (1 - k.w('oner', 0.7, -0.35))
        if a > 0:
            lv, un, fil = level(tau); xs = np.arange(x0 + 8, x1 - 7); amp = (2.4 - 0.4 * un) * min(1, fil * 3); ys = YP(lv) + amp * np.sin((xs - x0) / 46.0 + 3.0 * t) + 0.5 * amp * np.sin((xs - x0) / 21.0 - 4.1 * t); Y, X = np.mgrid[yt:yb, x0 + 8:x1 - 7].astype('float32'); dp = Y - ys[None].astype('float32'); m = np.clip(dp / 1.5, 0, 1); nz = k.noise(512, 512, 110, 31); n_ = nz[((Y * 0.8 - 26 * t) % 512).astype(int), ((X + 18 * np.sin(Y / 60 + t)) % 512).astype(int)]; L = m * (0.16 + 0.30 * np.exp(-dp / 60) + 0.55 * np.exp(-(dp / 5) ** 2) + 0.20 * n_)
            for p, key in ((57, 'f57'), (40, 'f40')): k.fill(k.rect(x0 + 8, YP(57), x1 - x0 - 15, YP(40) - YP(57)), (0.060, 0.026, 0.018), 0.5 * a * k.w(key, 0.5, -0.2))
            if fil > 0.02: k.C[yt:yb, x0 + 8:x1 - 7] += L[..., None] * k.AM * 1.25 * a; k.glow(515, YP(lv * 0.5), k.AM, 0.13 * a * fil, 150, 40 + 2.4 * lv)
            for i in range(120):                                # the 120 papers, poured in
                ta = c['ah'] - 0.5 + (c['draw'] - c['ah'] + 0.1) * i / 120.0; f = (tau - ta) / 0.8; r = s.rnd[i]
                if 0 < f < 1: g = f * f; x = 515 + (r[0] - 0.5) * (460 - 220 * f); k.put(k.small(('77F', i % 4), k.front(600, 780, 3 + i % 4), 40), k.q3(x, 60 + (YP(lv) - 60) * g, 38, 50, yaw=2 * r[1] - 1 + 3 * f, rol=6 * (r[2] - 0.5) + 2 * f), 1.1, a * min(1, f * 5) * min(1, (1 - f) * 5))
            k.line([(x0, yt - 20), (x0, yb - 26), (x0 + 10, yb - 8), (x0 + 28, yb), (x1 - 28, yb), (x1 - 10, yb - 8), (x1, yb - 26), (x1, yt - 20)], k.IC, 1.0 * a, 3.0); k.line([(x0 + 14, yt), (x0 + 14, yb - 60)], k.IC, 0.55 * a, 5.0, taper=0.2)
            for p, key in ((57, 'f57'), (40, 'f40')): o = k.w(key, 0.5, -0.25); k.line([(x0 - 34, YP(p)), (x1 + 34, YP(p))], k.CO, 1.7 * o * a, 2.6, upto=o); k.lab(x1 + 134, YP(p) - 18, '%d PERCENT' % p, k.LCO, o * a, 28)
            for p in (0, 25, 50, 75, 100): k.line([(x0 + 2, YP(p)), (x0 + 22, YP(p))], k.IC, 0.8 * a, 1.8); k.lab(x0 - 46, YP(p) - 16, str(p), k.LGR, a * (1 if p != 50 else 1 - k.w('f57', 0.4, -0.4)), 24)
            k.lab(515, 806, 'THE DRAW: 58 OF 120', k.LAM, a * k.w('draw', 0.5) * (1 - k.w('true', 0.4)), 28); k.lab(515, 806, 'THE TRUE SHARE COULD SIT ANYWHERE BETWEEN', k.LCO, a * k.w('any', 0.5), 26)
        # 2. the light is the reader, and it had another job before
        a = k.w('oner', 0.7, -0.2) * (1 - k.w('anote', 0.7, -0.6)); ly2 = ly; sx = 0.0
        if a > 0:
            back = k.w('that', 1.3, -0.4); srt = float(np.clip((tau - c['oner'] - 0.2) / 2.6, 0, 1)); ly2 = ly + 8 * math.sin(1.4 * t) * a; sx = 40 * math.sin(5.5 * tau) * (0 < srt < 1)
            for i in range(24):
                f = float(ease(np.clip(srt * 2.4 - 0.09 * i, 0, 1))); si = 1 if i % 2 else -1; j = i // 2; p0 = np.array([690 + 6 * math.sin(i * 3), 440 - 2.0 * (24 - i)]); p1 = np.array([690 + si * 128, 760 - 13 * j]); p = p0 * (1 - f) + p1 * f + np.array([0, -70 * math.sin(math.pi * f)]); q = k.q3(p[0], p[1], 190, 110, pit=1.05, rol=0.05 * math.sin(i * 2.1)); k.put(k.paper(('77h', i % 3), 190, 110, lambda d, z: k.print_(d, z, np.random.RandomState(6), 20, 26, 150, 4, 20, 7, 0.6, 190), 20 + i % 3, 1.0, k.MO), q, (0.9 if i < 23 else 1.0) * (1 - 0.55 * back), a)
            idc = 0.20 + 0.80 * back; q = k.q3(250, 610, 300, 210, rol=-0.04); k.shade(q, 0.5 * a); k.put(k.card('77i', 300, 210), q, 1.0 + 0.6 * back, a * idc); k.set_(k.hom(300, 210, q), [('b', 'Idea 77')], 62, 44, 126, k.AM, 1.5 * a * idc)
            if back > 0: f = np.linspace(0, 1, 60); k.line(np.stack([690 + (250 - 690) * f, 250 + 80 * f - 60 * np.sin(np.pi * f)], 1), k.IC, 1.0 * a * back, 2.0, upto=back, dash=15); k.seg8((250, 370), (250, 520), k.IC, 0.12 * a * back, 60)
            else: k.seg8((lx + sx, ly2 + 30), (690 + sx * 3, 660), k.IC, 0.10 * a, 80)
            k.lab(690, 806, 'SORTED THE NOTES', k.LIC, a * k.w('oner', 0.5, 0.55), 28); k.lab(250, 738, 'PROPOSED THE IDEA', k.LAM, a * back, 28); k.lab(500, 128, 'THE SAME AI', k.LIC, a * k.w('that', 0.5, 0.8), 34)
        # 3. the light is a lamp: a note, and a shadow that depends on where the lamp stands
        a = k.w('anote', 0.8, -0.2) * (1 - k.w('asks', 0.6, -0.55)); warm = a
        if a > 0:
            fl = 0.95 + 0.05 * math.sin(9 * t) * math.sin(3.7 * t); wl = (0.72 * np.exp(-((X8 - 540) / 330) ** 2 - ((Y8 - 420) / 280) ** 2) + 0.55 * np.exp(-((X8 - lx) / 190) ** 2 - ((Y8 - ly) / 190) ** 2)) * a * fl; sh = k.w('notw', 0.7, -0.4); z = 0.22 + 0.037 * lr; nx_, ny_ = 500, 630; xx, yy = nx_ + 0.30 * (nx_ - lx), ny_ - 262 + 0.10 * (742 - ly); w_, h_ = 300 * z, 200 * z; bl = 11.0 + 5 * z; Sx = 1 / (1 + np.exp(np.clip((np.abs(X8 - xx) - w_ / 2) / bl * 2.2, -30, 30))); Sy = 1 / (1 + np.exp(np.clip((np.abs(Y8 - yy) - h_ / 2) / bl * 2.2, -30, 30))); k.G += (wl * (1 - Sx * Sy * (0.66 + 0.29 * sh)))[..., None] * np.array([0.80, 0.50, 0.20], 'float32')
            q = k.q3(nx_, ny_, 330, 220, yaw=0.12 * math.sin(0.7 * t)); k.shade(q, 0.4 * a); k.put(k.paper('77d', 330, 220, None, 41, 1.0, k.MO), q, 0.85, a); k.lay(k.lines('note', 330, 220, 34, 62, 262, 6, 24, 9, 0.6, 15), q, k.AM, 1.7 * a, 0.5 * a); k.glow(nx_, ny_, k.AM, 0.08 * a, 150, 90)
            k.lab(nx_, 762, 'WHAT AUTHORS DECLARE', k.LAM, a * k.w('decl', 0.5, -0.3), 30); k.ink('?', xx, yy - 30, 150, k.IC * 0.5 + 0.5, 1.5 * a * sh); k.lab(560, 122, 'WHAT THEY DID', k.LIC, a * sh, 30)
        # 4. it goes along closed folders, some of them lit inside already
        a = k.w('asks', 0.8, -0.1) * (1 - k.w('andthis', 0.7, -0.45))
        if a > 0:
            q = k.q3(500, 222, 640, 132, rol=0.006 * math.sin(t)); k.shade(q, 0.5 * a); k.put(k.card('77r', 640, 132), q, 1.2, a); k.lab(500, 168, 'ARXIV ASKS AUTHORS TO', k.LIC, a, 27); k.lab(500, 216, 'DISCLOSE SIGNIFICANT AI USE', k.LAM, a * k.w('discl', 0.6, -0.1), 34)
            for i in range(10):
                x, y = fp_(i); o = float(ease((tau - topen[OP.index(i)]) / 0.75)) if i in OP else 0.0; had = i in OP or i == 9; w_, h_ = 132, 172; inn = (0.55 + 0.05 * math.sin(3 * t + i)) if had else 0; bk = k.rect(x - w_ / 2, y - h_ / 2, w_, h_); k.shade(bk, 0.5 * a); k.put(k.small(('77F', i % 4), k.front(600, 780, 3 + i % 4), 140), bk, 0.8, a)
                if had: k.lay(k.lines('fold', 132, 172, 16, 100, 100, 4, 15, 6, 0.6, 15), bk, k.AM, 1.8 * a * o, 0); k.glow(x, y + 38, k.AM, (0.05 * inn + 0.34 * o) * a, 46, 34)
                th = 1.9 * float(o); ox = w_ * math.cos(th); fz = 900 / (900 - w_ * math.sin(th)); cq = np.array([(x - w_ / 2, y - h_ / 2), (x - w_ / 2 + ox * fz, y - h_ / 2 * fz), (x - w_ / 2 + ox * fz, y + h_ / 2 * fz), (x - w_ / 2, y + h_ / 2)], 'float32'); by_ = math.exp(-((lx - x - 40) ** 2 + (ly - y) ** 2) / 130.0 ** 2)
                if abs(ox) > 3: k.fill(cq, np.array([0.10, 0.15, 0.20]) * (0.7 + 0.5 * abs(math.cos(th)) + 0.9 * by_), a); k.line(np.concatenate([cq, cq[:1]]), k.IC, (0.45 + 0.6 * by_) * a, 1.4)
                if had and o < 0.6: ed = [(x + w_ / 2 + 2, y - h_ / 2 + 8), (x + w_ / 2 + 2, y + h_ / 2 - 6)]; k.line(ed, k.AM, 1.7 * a * inn * (1 - o), 2.6, taper=0.12); k.seg8(ed[0], ed[1], k.AM, 0.20 * a * inn * (1 - o), 16)
            k.lab(500, 806, 'PART OF THE RISE MAY BE THIS: AN ILLUSTRATION', k.LGR, a * k.w('partof', 0.6, 0.2), 25)
        # 5. it stretches into a beam: somebody else's count, every paper through one light
        a = k.w('andthis', 0.8, -0.1) * (1 - k.w('form', 0.7, -0.4)); bm = k.w('group', 1.5, -0.1) * (1 - k.w('form', 0.6, -0.75)); by = 150 + 640 * bm
        if a > 0:
            rd = k.w('reads', 0.8, -0.4)
            for i in range(66):
                ln_ = i % 6; ph = (i * 0.0909 + 0.13 * ln_ + (tau * 0.11)) % 1.0; x = -60 + 1120 * ph; y = 214 + 100 * ln_ + 6 * math.sin(2 * t + i); on = float(np.clip((by - y + 40) / 60, 0, 1)); near = math.exp(-((x - 520) / 46) ** 2) * on; past = float(np.clip((x - 520) / 60, 0, 1)) * on; k.put(k.small(('77F', i % 4), k.front(600, 780, 3 + i % 4), 66), k.q3(x, y, 62 * (1 + 0.14 * near), 81 * (1 + 0.14 * near), yaw=0.5), 0.46 + (0.6 + 0.5 * rd) * near + 0.28 * past, a)
            k.lab(500, 806, 'EPOCH AI: EVERY PAPER ON ARXIV, NOT A DRAW', k.LIC, a * rd * (1 - k.w('form', 0.35, -0.65)), 27)
        if bm > 0.01: k.line([(520, 150), (520, by)], k.IC, 1.6 * min(1, a * 2), 2.8); k.seg8((520, 160), (520, max(170, by - 10)), k.IC, 0.32 * min(1, a * 2), 38)
        # 6. and then it is the chalk
        a = k.w('form', 0.9, -0.1)
        if a > 0:
            if 'slate' not in k.T:
                W_, H_ = 900, 610; n8 = cv2.resize(k.noise(512, 512, 200, 51), (W_, H_)); n9 = cv2.resize(k.noise(512, 512, 40, 52), (W_, H_)); m = k.mask(W_, H_, lambda d, z: d.rounded_rectangle([z, z, (W_ - 1) * z, (H_ - 1) * z], radius=10 * z, fill=255)); fr = m - k.mask(W_, H_, lambda d, z: d.rounded_rectangle([16 * z, 16 * z, (W_ - 16) * z, (H_ - 16) * z], radius=4 * z, fill=255)); k.T['slate'] = np.dstack([(np.array([0.045, 0.062, 0.070], 'float32')[None, None] * (0.6 + 0.8 * n8 * n9 + 0.3 * n9)[..., None] * (1 - fr)[..., None] + fr[..., None] * np.array([0.20, 0.14, 0.085], 'float32') * (0.7 + 0.5 * n9)[..., None]) * m[..., None], m]).astype('float32')
            e = k.sp(a); q = k.q3(500, 466 + 60 * (1 - e), 900, 610, pit=0.05); k.shade(q, 0.6 * a); k.put(k.T['slate'], q, 1.2, a); M = k.hom(900, 610, q); CH = np.array([0.90, 0.95, 0.92], 'float32'); k.lab(500, 806, 'MATHEMATICS ONLY, AS EPOCH AI REPORTS IT', k.LGR, a * k.w('form', 0.6, 0.2), 26)
            for j, (xg, nm, tn, tx, tt) in enumerate(((74, 'April 2026', tP, '4 in 100', tF), (486, 'August 2026', tA, 'a quarter', tQ))):
                o = float(np.clip((tau - tn) / 0.6, 0, 1)); k.set_(M, [('hand', nm)], 62, xg + 60, 108, CH, 1.1 * a, 0, o, 1); Q = GP[j]
                if o <= 0: continue
                for i in range(100): an = np.linspace(0, 6.3, 26); k.line(np.stack([Q[i, 0] + 9.5 * np.cos(an), Q[i, 1] + 9.5 * np.sin(an)], 1), CH, 0.36 * a * float(np.clip(o * 2.2 - i / 80.0, 0, 1)), 1.2)
                for n_, i in enumerate(FL[j]):
                    v = float(np.clip((tau - tf[j][n_] + 0.03) / 0.16, 0, 1))
                    if v > 0: ty = np.arange(-8, 9, 2.1); hw_ = np.sqrt(np.maximum(1, 81 - ty ** 2)); B0 = np.stack([Q[i, 0] - hw_, Q[i, 1] + ty + 3], 1); B1 = np.stack([Q[i, 0] + hw_, Q[i, 1] + ty - 3], 1); k.segs(B0, B0 + (B1 - B0) * v, CH, 1.0 * a, 1.25); k.glow(Q[i, 0], Q[i, 1], CH, 0.10 * a * v, 14)
                k.set_(M, [('hand', tx)], 60, xg + 80, 566, CH, 1.35 * a, 0, float(np.clip((tau - tt) / 0.75, 0, 1)), 1)
        # the light itself, over everything
        col = k.IC * (1 - 0.75 * warm) + k.AM * 0.75 * warm; lx += 0.3 * sx
        if lr >= 14: k.orb(lx, ly2, lr, col, 1.1, la); k.glow(lx, ly2, col, (0.22 + 0.15 * warm) * la, 1.5 * lr + 10)
        else: k.dots([lx], [ly2], IW, 330 * la, 5.2); k.glow(lx, ly2, k.IC, 0.38 * la, 20)
        k.keep(); return k.done(40, 100, 960, 850)

    def k_twelvedoors(s, cfg, u, tau, t):
        """One tall paper turns: nothing in its abstract, a light at its foot, and then the silent front again. Eight sealed guesses are opened. A row of twelve was guessed and the light runs on to 58. Then a house with a door for every month of 2026: only December has been opened."""
        k = s._I77(s, cfg, u, tau, t, (985, 50, 1920, 880)); k.ef = 24; c = k.cue; X0 = 1443
        a = min(1.0, tau / 0.8) * (1 - k.w('half8', 0.7, -0.5))
        if a > 0:
            tb = k.w('inthis', 1.5, -0.3) - k.to('front', 1.3, 0.1); th = math.pi * tb; yr = k.w('ayear', 0.7, -0.2) * (1 - k.w('justn', 0.6, -0.2)); W_, H_ = 430, 560; xx = X0; yy = 450 - 50 * 0; bkv = math.cos(th) < 0; an = th + 0.10 * math.sin(0.6 * t); q = k.q3(xx, yy, W_, H_, yaw=an, z=1.12 - 0.12 * yr, D=1500); q = q + np.array([0, -44 * yr], 'float32'); lit = tb ** 3; F = k.front(600, 780, 3); B = k.back(600, 780, 13); fl = 0.95 + 0.05 * math.sin(2.7 * t)
            k.glow(xx, 800 - 60 * yr, k.IC, 0.05 * a, 230, 26); k.shade(q, 0.5 * a)
            if bkv: q = q[[1, 0, 3, 2]]
            sh = 0.35 + 0.65 * abs(math.cos(an)); k.put(k.small('77B0' if bkv else '77F0', B if bkv else F, 430, 1.05), q, (0.62 if bkv else 0.95) * sh, a); M = k.hom(600, 780, q)
            if bkv:
                k.fill(k.sub(M, 40, 604, 520, 150), (0.075, 0.055, 0.028), 0.86 * a * lit); own = k.w('own', 1.3, -0.4); nt = k.lines('big', 600, 780, 60, 640, 470, 5, 22, 9, 0.6, 21); k.lay(nt, q, k.AM, 1.7 * a * lit * fl * (1 - own)); k.set_(M, [('hand', 'an AI tool helped')], 84, 66, 706, k.AM, 1.8 * a, 0, own, 1); m = k.at(M, [(300, 676)])[0]; k.glow(m[0], m[1], k.AM, 0.36 * a * lit * fl, 210, 60); k.glow(m[0], m[1] + 90, k.AM, 0.22 * a * lit * fl, 260, 26)
            else:
                m = k.at(M, [(300, 262)])[0]; bx = k.sub(M, 92, 166, 416, 172); srch = k.w('stands', 0.6, -0.4) * (1 - k.w('inthis', 0.5, -0.4)) + k.w('front', 0.6, -0.1); k.line(np.concatenate([bx, bx[:1]]), k.IC, 1.4 * a * srch, 2.4, upto=srch); k.glow(m[0], m[1], k.IC, 0.13 * a * srch, 170, 60)
            k.lab(X0, 822 - 0, 'NOW: 58 OF 120 SAY IT HERE', k.LAM, a * k.w('nearly', 0.6, -0.1) * (1 - k.w('ayear', 0.5, -0.4)), 28); k.lab(X0, 822, 'THE FRONT PAGE: SILENT', k.LIC, a * k.w('front', 0.5, 0.1), 28); k.lab(X0, 58, 'A PARAPHRASE, NOT A QUOTE', k.LGR, a * k.w('own', 0.5, 0.2) * (1 - k.w('justn', 0.4, -0.1)), 24)
            if yr > 0:
                for i in range(15):
                    e = float(np.clip(yr * 1.6 - 0.04 * i, 0, 1)); on = k.w('onein', 0.6, 0.2) * (i == 9); q = k.rect(1030 + 56 * i, 744 + 26 * (1 - e), 42, 55); k.put(k.small(('77B', 1), k.back(600, 780, 14), 42, 1.4), q, 0.85, a * e * yr); 
                    if on > 0: k.fill(k.rect(1033 + 56 * i, 784, 36, 11), k.AM * 0.85, 0.9 * on * yr * a); k.glow(1051 + 56 * i, 789, k.AM, 0.55 * on * yr * a, 24, 18)
                k.lab(X0, 822, 'A YEAR AGO: 1 IN 15', k.LAM, a * yr * k.w('onein', 0.5), 28)
        # eight sealed guesses
        a = k.w('half8', 0.7, -0.2) * (1 - k.w('mybig', 0.6, -0.3))
        if a > 0:
            OK = (1, 0, 0, 0, 1, 1, 0, 1); assert sum(OK) == 4
            for i in range(8):
                r_, q_ = divmod(i, 4); x, y = 1124 + 212 * q_, 330 + 250 * r_; o = k.w('half8', 0.55, 0.15 + 0.12 * i); hf = abs(math.cos(math.pi * o)); q = k.q3(x, y - 20 * math.sin(math.pi * o), 176 * max(0.04, hf), 200, rol=0.02 * math.sin(i * 2)); k.shade(q, 0.5 * a); M = k.hom(176, 200, q); k.put(k.paper(('77g', o > 0.5), 176, 200, None if o > 0.5 else (lambda d, z: (d.line([(0, 0), (88 * z, 104 * z), (176 * z, 0)], fill=150, width=2 * z))), 61, 1.0, k.MO), q, 0.75 if o > 0.5 else 0.9, a)
                if o <= 0.5: p = M; P = k.at(M, [(88 + 24 * math.cos(v) * (1 + 0.06 * math.sin(5 * v)), 104 + 24 * math.sin(v) * (1 + 0.06 * math.sin(5 * v))) for v in np.linspace(0, 6.283, 40)]); k.fill(P, (0.50, 0.10, 0.07), a); k.glow(*P.mean(0), k.CO, 0.07 * a, 30)
                else:
                    v = float(np.clip((o - 0.5) * 2, 0, 1)); L = [(48, 104), (78, 140), (132, 56)] if OK[i] else None
                    if L: k.line(k.at(M, L), k.AM, 2.4 * a, 7.0, upto=v); k.glow(x, y, k.AM, 0.26 * a * v, 60)
                    else: k.segs(k.at(M, [(54, 62), (122, 62)]), k.at(M, [(122, 138), (54, 138)]), k.CO, 1.5 * a * v, 5.0)
            k.lab(X0, 178, 'FIRST LOOK, THE ABSTRACTS', k.LGR, a, 26); k.lab(X0, 702, 'SECOND LOOK, THE FULL TEXT', k.LGR, a, 26); k.lab(X0, 790, '4 OF 8 HELD', k.LAM, a * k.w('held', 0.4), 32)
        # guessed one row, found nearly five
        a = k.w('mybig', 0.7, -0.1) * (1 - k.w('nextt', 0.7, -0.5))
        if a > 0:
            fd = float(np.clip((tau - c['ifound'] + 0.1) / (c['f58e'] - c['ifound'] + 0.1), 0, 1)) * 58; g = k.w('g12', 0.6, -0.3)
            for i in range(120):
                r_, q_ = divmod(i, 12); x, y = 1058 + 70 * q_, 774 - 67 * r_; e = float(ease(np.clip(a * 1.6 - 0.05 * r_, 0, 1))); on = float(np.clip(fd - i, 0, 1)); q = k.q3(x, y, 46, 58, rol=0.03 * math.sin(i * 1.7)); k.put(k.small(('77B', i % 4), k.back(600, 780, 13 + i % 4), 46, 1.4), q, 0.72 + 0.15 * on, a * e)
                if on > 0: k.fill(k.rect(x - 20, y + 9, 40, 13), k.AM * 0.85, 0.92 * on * a); k.glow(x, y + 14, k.AM, 0.36 * on * a * (1 + 1.2 * math.exp(-max(0.0, fd - i) / 3) * (fd < 58)), 26, 20)
            k.dashbox(k.rect(1020, 737, 846, 74), k.CO, 2.0 * g * a, 2.8, 14, g); k.lab(X0, 822, 'GUESSED: AT LEAST 12', k.LCO, g * a, 28); k.lab(X0, 82, 'FOUND: 58', k.LAM, a * k.to('f58e', 0.4), 36)
        # a door for every month
        a = k.w('nextt', 0.9, -0.1)
        if a > 0:
            e = k.sp(a); dy = 50 * (1 - e); wx, wy, ww, wh = 1040, 222 + dy, 806, 590; WL = np.array([0.150, 0.098, 0.060]); k.glow(X0, 830, k.IC, 0.16 * a, 420, 34)
            for sx_, h_ in ((1008, 150), (1884, 190), (1868, 120)):          # firs beside it, as in the book village
                for v in range(4): w_ = h_ * (0.14 + 0.09 * v); yy = 838 + dy - h_ + h_ * 0.24 * (v + 1); k.fill([(sx_, yy - h_ * 0.34), (sx_ + w_, yy), (sx_ - w_, yy)], np.array([0.022, 0.045, 0.058]) * (1 + 0.35 * v), a); k.fill([(sx_, yy - h_ * 0.34), (sx_ + 0.5 * w_, yy - h_ * 0.14), (sx_ - 0.3 * w_, yy - h_ * 0.13)], (0.30, 0.42, 0.54), 0.9 * a)
            if 'wood' not in k.T: nz = cv2.resize(k.noise(512, 512, 26, 71), (806, 590)); n2 = cv2.resize(k.noise(512, 64, 120, 72), (806, 590)); pl = 0.80 + 0.20 * (np.arange(590) % 42 > 3)[:, None]; k.T['wood'] = np.dstack([WL[None, None].astype('float32') * ((0.7 + 0.35 * nz + 0.35 * n2) * pl)[..., None].astype('float32'), np.ones((590, 806), 'float32')]).astype('float32')
            k.put(k.T['wood'], k.rect(wx, wy, ww, wh), 1.0, a); f1 = np.linspace(0, 1, 40)[:, None]; L1 = np.array([(wx - 40, wy + 12)]) * (1 - f1) + np.array([(X0, 66 + dy)]) * f1; R1 = L1[::-1] * (-1, 1) + (2 * X0, 0); top = np.concatenate([L1, R1[1:]]); k.fill(np.concatenate([top, [(wx + ww + 40, wy + 12), (wx - 40, wy + 12)]]), WL * 0.62, a)
            s_ = np.arange(len(top)); deep = 26 + 9 * np.sin(0.55 * s_) + 6 * np.sin(1.3 * s_ + 1); sn = np.concatenate([top + np.stack([0 * s_, -16 - 0 * s_], 1), (top + np.stack([0 * s_, deep], 1))[::-1]]); k.fill(sn, (0.50, 0.64, 0.78), a); k.line(top + (0, -13), (0.85, 0.95, 1.05), 0.55 * a, 3.0)      # snow lying on the roof
            for q in range(17): xi = wx - 20 + q * (ww + 40) / 16.0; k.fill([(xi - 5, wy + 12), (xi + 5, wy + 12), (xi, wy + 26 + 14 * ((q * 7) % 5) / 4.0)], (0.45, 0.60, 0.74), a)
            k.fill([(wx - 40, wy + 4), (wx + ww + 40, wy + 4), (wx + ww + 40, wy + 15), (wx - 40, wy + 15)], (0.42, 0.55, 0.68), a); MN = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'); lamp = k.key([(c['every'] - 0.3, 0.0), (c['turned'] + 0.1, 11.0)])[0]; lon = k.w('every', 0.5, -0.3)
            def pos(v): i = min(11, int(v)); f = v - i; p = [np.array([1138 + 203 * (j % 4), 324 + 188 * (j // 4)]) for j in (i, min(11, i + 1))]; f = f * f * (3 - 2 * f); return p[0] * (1 - f) + p[1] * f + np.array([0, dy])
            for i in range(12):
                x, y = pos(float(i)); w_, h_ = 142, 158; near = lon * math.exp(-((lamp - i) / 0.55) ** 2); o = 1.0 * k.w('nextt', 1.0, 0.1) if i == 11 else 0.16 * near; k.fill(k.rect(x - w_ / 2 - 8, y - h_ / 2 - 8, w_ + 16, h_ + 16), WL * 1.9, a); xs_ = np.linspace(x - w_ / 2 - 12, x + w_ / 2 + 12, 24); k.fill(np.concatenate([np.stack([xs_, y - h_ / 2 - 17 - 4 * np.sin(np.linspace(0, 3.14, 24))], 1), np.stack([xs_, y - h_ / 2 - 6 + 2.5 * np.sin(xs_ * 0.11 + i)], 1)[::-1]]), (0.50, 0.64, 0.78), a); k.fill(k.rect(x - w_ / 2, y - h_ / 2, w_, h_), (0.80, 0.53, 0.19) if i == 11 else np.array([0.018, 0.026, 0.036]) + near * np.array([0.05, 0.07, 0.09]), a)
                if i == 11: k.glow(x, y, k.AM, 0.42 * a * o, 90); k.glow(x, 838, k.AM, 0.20 * a * o, 120, 20)
                th = 2.05 * o; ox = w_ * math.cos(th); fz = 1100 / (1100 - w_ * math.sin(th)); L_, R_ = x - w_ / 2, x - w_ / 2 + ox * fz; cq = np.array([(L_, y - h_ / 2), (R_, y - h_ / 2 * fz), (R_, y + h_ / 2 * fz), (L_, y + h_ / 2)], 'float32')
                if abs(ox) > 4:
                    k.fill(cq, np.array([0.150, 0.205, 0.265]) * (1 + 0.9 * near), a); k.line(np.concatenate([cq, cq[:1]]), k.IC, (0.35 + 0.6 * near) * a, 1.5); Mq = k.hom(100, 110, cq)
                    if ox > 0: k.set_(Mq, [('b', MN[i][0] + MN[i][1:].lower())], 34, 50 - k.wid([('b', MN[i][0] + MN[i][1:].lower())], 34) / 2, 52, k.IC * 0.5 + 0.5, (0.75 + 0.6 * near) * a); k.set_(Mq, [('b', '?')], 32, 43, 92, k.IC, 1.0 * a * near)
            x, y = pos(11.0); Md = k.hom(142, 158, k.rect(x - 71, y - 79, 142, 158)); op = a * k.w('nextt', 0.8, 0.4); [k.set_(Md, [('b', tx)], sz, 74 - k.wid([('b', tx)], sz) / 2, yb_, k.AM, 0, 1.0 * op) for tx, sz, yb_ in (('Dec', 34, 36), ('58', 82, 104), ('of 120', 36, 142))]
            if lon > 0: p = pos(lamp); k.glow(p[0], p[1] - 10, k.IC, 0.20 * lon * a, 110); ly_ = float(np.clip((lamp - 10.3) / 0.7, 0, 1)); k.dots([p[0] + 58], [p[1] - 64 - 26 * ly_], k.IC * 0.4 + 0.6, 300 * lon * a, 6.0); k.glow(p[0] + 58, p[1] - 64 - 26 * ly_, k.IC, 0.5 * lon * a, 20)
            r3 = s.rnd[:260]; ys_ = 60 + (r3[:, 1] * 800 + 30 * t * (0.5 + r3[:, 2])) % 800; k.dots(1000 + (r3[:, 0] * 900 + 20 * np.sin(0.5 * t + 9 * r3[:, 2])) % 900, ys_, (0.8, 0.9, 1.0), 7 * (0.3 + r3[:, 3]) * a, 0.9 + 0.8 * r3[:, 2]); k.lab(X0, 160, 'WHEN DID IT TURN?', k.LWH, k.w('tofind', 0.6, -0.1), 32)
        return k.done(1010, 60, 1880, 850, last=False)
    # <<< new_kinds_idea77r.py
    # >>> new_kinds_epic1231.py
    # ---- Epic result of 31 Dec 2026, "The web's locks just got an end date". Eight pictures made for it.
    # What they share: ICE BLUE = the locks the web stands on; CORAL = the new end date (always a paper tag, never a break); GOLD = the mathematics nobody outside has seen, which is only ever light round the edge of something closed.
    # The solid things (padlock, key, telescope) are marched in solids1231.c, kept beside this file. Places on the screen are pixels; every entry has c [960, 540], R 540.
    class _W31(_I77):
        T = {}; N8 = None; LIBS = None
        BL = np.array([0.40, 0.72, 1.0], 'float32'); GO = np.array([1.0, 0.70, 0.27], 'float32'); CO = np.array([1.0, 0.40, 0.27], 'float32'); IC = np.array([0.60, 0.85, 1.0], 'float32'); TE = np.array([0.26, 0.90, 0.76], 'float32'); AMB = np.array([1.0, 0.62, 0.18], 'float32')
        LCO = np.array([1.0, 0.66, 0.54]); LGO = np.array([1.0, 0.83, 0.50]); LIC = np.array([0.76, 0.90, 1.0]); LGR = np.array([0.66, 0.75, 0.80]); LWH = np.array([0.93, 0.96, 1.0]); LTE = np.array([0.50, 0.95, 0.84])
        @staticmethod
        def turn(yaw, pit=0.0, rol=0.0): return (rot_y(yaw) @ rot_x(pit) @ rot_z(rol)).astype('float32')
        def solid(k, ty, P, yaw=0.0, pit=0.0, rol=0.0, size=1.0, q=(0, 0), gain=1.0, al=1.0, tex=None, win=1.0, strip=0.8, sc=(0.70, 0.88, 1.0), pt=None, pc=(0, 0, 0), amb=0.55, enam=(0.030, 0.120, 0.235), brass=(0.85, 0.60, 0.28), glow=(0, 0, 0), hole=(0.02, 0.05, 0.08), steel=(0.60, 0.74, 0.86), fog=(0, 0, 0)):
            """ty: 0 padlock, 1 key, 2 telescope. Drawn live, with this scene's own camera."""
            if al < 0.004: return
            if k.LIBS is None:
                src = os.path.join(HERE, 'solids1231.c'); so = src[:-1] + 'so'
                if not os.path.exists(so): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', src, '-o', so, '-lm'])
                type(k).LIBS = ctypes.CDLL(so)
            P = np.asarray(P, 'float32'); M = k.turn(yaw, pit, rol); bc = np.array([(0, 0.27, 0), (0, 0, 0), (0, 0, 0.15)][ty], 'float32'); m, z = k.pr(P + M @ bc * size); r = 1.2 * size
            if z < r * 1.1: return
            e = k.fc * r / math.sqrt(z * z - r * r) + 2; x0, x1, y0, y1 = int(max(0, m[0] - e)), int(min(1920, m[0] + e)), int(max(0, m[1] - e)), int(min(890, m[1] + e))
            if x1 <= x0 or y1 <= y0: return
            A = lambda *v: np.concatenate([np.atleast_1d(np.asarray(w_, 'float32')).ravel() for w_ in v]).astype('float32'); cf = ctypes.c_float
            cam = A(k.pos, k.ax, k.fc, k.cc); ob = A(P, M[:, 0], M[:, 1], M[:, 2], size); L = A(win, strip, sc, pt if pt is not None else (0, 0, 0), pc, amb); mt = A(enam, brass, glow, hole, steel); fg = A(fog); q = A(q); tx = None if tex is None else fp(np.ascontiguousarray(tex))
            k.LIBS.solid(fp(k.C), 1920, 1080, x0, y0, x1, y1, fp(cam), fp(ob), ty, fp(q), fp(L), fp(mt), tx, 0 if tex is None else tex.shape[0], cf(gain), cf(al), fp(fg))
        def sprite(k, key, ty, yaw, w=240, h=360, pit=0.0, size=1.0, up=0.27, **kw):
            """A solid drawn once, with its cover, for crowds of small ones."""
            key = ('spr', key)
            if key not in k.T:
                C, pos, ax, fc, cc = k.C, getattr(k, 'pos', None), getattr(k, 'ax', None), getattr(k, 'fc', 1), getattr(k, 'cc', (0, 0)); o = []
                for bg in (0.0, 1.0): k.C = np.full((1080, 1920, 3), bg, 'float32'); k.eye((0, up, -8), (0, up, 0), h / 2.0 * 8 / 0.92, (400, 440)); k.solid(ty, (0, 0, 0), yaw, pit, 0, size, **kw); o.append(k.C[int(440 - h / 2):int(440 + h / 2), int(400 - w / 2):int(400 + w / 2)].copy())
                k.C = C; k.pos, k.ax, k.fc, k.cc = pos, ax, fc, cc; k.T[key] = np.dstack([o[0], np.clip(1 - (o[1] - o[0]).mean(2), 0, 1)]).astype('float32')
            return k.T[key]
        def stamp(k, key, x, y, w, h, gain=1.0, al=1.0, rol=0.0): k.put(k.small(key, k.T[key], max(8, w), 1.2), k.q3(x, y, w, h, rol=rol) if rol else k.rect(x - w / 2, y - h / 2, w, h), gain, al)
        def curve(k, n=512):
            """A plain elliptic curve, y2 = x3 - 3x + 3.2, as a line to be engraved on a lock's face: a shape, not anybody's secret."""
            if 'ell' not in k.T:
                P = k.ellpts(); m = np.asarray(Image.fromarray((k.mask(n, n, lambda d, z: [d.line([(n * (0.5 + 0.30 * a) * z, n * (0.5 - 0.30 * b) * z) for a, b in P], fill=255, width=int(9 * z), joint='curve')]) * 255).astype('uint8')), 'float32') / 255; k.T['ell'] = np.ascontiguousarray(cv2.GaussianBlur(m, (0, 0), 1.6))
            return k.T['ell']
        def ellpts(k, m=240):
            """Its points, from the lower arm round to the upper one, in a square of about -1 to 1."""
            r_ = float(np.max(np.real(np.roots([1, 0, -3, 3.2])[np.abs(np.imag(np.roots([1, 0, -3, 3.2]))) < 1e-6]))); X = r_ + (np.linspace(0, 1, m) ** 2) * (2.25 - r_); Y = np.sqrt(np.maximum(X ** 3 - 3 * X + 3.2, 0)); x = (np.r_[X[::-1], X[1:]] - 0.1) / 2.45; y = np.r_[-Y[::-1], Y[1:]] / 3.1; return np.stack([x, y], 1)
        # -- paper tags, panes, and the closed folder
        def tagtex(k, lines, kind='co'):
            key = ('tag', tuple(lines), kind)
            if key not in k.T:
                w, h = 340, 226; col = dict(co=(0.62, 0.205, 0.125), old=(0.235, 0.32, 0.39), am=(0.62, 0.36, 0.08))[kind]
                def body(d, z): d.polygon([(a * z, b * z) for a, b in ((46, 2), (w - 46, 2), (w - 3, 44), (w - 3, h - 12), (w - 12, h - 3), (12, h - 3), (3, h - 12), (3, 44))], fill=255); d.ellipse([(w / 2 - 11) * z, 13 * z, (w / 2 + 11) * z, 35 * z], fill=0)
                m = k.mask(w, h, body); e = np.clip(m - cv2.erode(m, np.ones((5, 5))), 0, 1); nz = cv2.resize(k.noise(512, 512, 16, 31), (w, h)); yy = np.linspace(0, 1, h, dtype='float32')[:, None]
                def wr(d, z):
                    H_ = [sz for _, sz in lines]; y = 46 + (h - 58 - sum(H_) * 1.08) / 2
                    for tx, sz in lines: d.text((w / 2 * z, (y + sz * 0.92) * z), tx, font=k.font('serif', sz * z), fill=255, anchor='ms', stroke_width=int(1.6 * z), stroke_fill=255); y += sz * 1.08
                    d.ellipse([(w / 2 - 17) * z, 7 * z, (w / 2 + 17) * z, 41 * z], outline=130, width=int(3 * z))
                k.T[key] = np.dstack([np.asarray(col, 'float32')[None, None] * ((1.12 - 0.26 * yy) * (0.88 + 0.24 * nz) * (1 - 0.96 * k.mask(w, h, wr)) * m + 0.55 * e)[..., None], m]).astype('float32')
            return k.T[key]
        def tag(k, x, y, w, lines, rol=0.0, al=1.0, kind='co', yaw=0.0, gain=1.0, glow=0.10, hole=None, string=None):
            """A paper tag hung by its hole at x, y; string = where the thread comes from."""
            if al < 0.01 or w < 3: return
            h = w * 226 / 340; c, s_ = math.cos(rol), math.sin(rol); cy = h * 0.5 - w * 0.0706; q = k.q3(0, 0, w, h, yaw=yaw, rol=rol) + (x - s_ * cy, y + c * cy)
            if string is not None: k.line([string, (0.5 * (string[0] + x) + 2, 0.5 * (string[1] + y) + 3), (x, y)], k.LWH * 0.8, 0.75 * al, max(0.9, w / 150))
            k.shade(q, 0.45 * al, 0.03 * w, 0.06 * w); T_ = k.tagtex(lines, kind); k.put(k.small(('tg', tuple(lines), kind), T_, w, 1.1), q, gain, al); m = q.mean(0); k.glow(m[0], m[1], dict(co=k.CO, old=k.IC, am=k.AMB)[kind], glow * al * gain, w * 0.62, h * 0.7); return q
        def pane(k, key, w, h, draw=None, rad=16, tint=(0.030, 0.062, 0.095), inkc=(0.62, 0.86, 1.0), rim=0.42):
            """Dark glass with a lit rim: a screen."""
            key = ('pane', key)
            if key not in k.T:
                m = k.mask(w, h, lambda d, z: d.rounded_rectangle([z, z, (w - 1) * z, (h - 1) * z], radius=rad * z, fill=255)); e = np.clip(m - k.mask(w, h, lambda d, z: d.rounded_rectangle([4 * z, 4 * z, (w - 4) * z, (h - 4) * z], radius=(rad - 3) * z, fill=255)), 0, 1); yy = np.linspace(0, 1, h, dtype='float32')[:, None]; ink = k.mask(w, h, draw) if draw else 0 * m
                k.T[key] = np.dstack([(np.asarray(tint, 'float32')[None, None] * (1.5 - 0.8 * yy)[..., None] + e[..., None] * np.array([0.45, 0.72, 0.95], 'float32') * rim + ink[..., None] * np.asarray(inkc, 'float32') * 0.62) * m[..., None], m * 0.94]).astype('float32')
            return k.T[key]
        def folder(k, x, y, w, al=1.0, leak=1.0, band=0.0, yaw=0.0, rol=0.0, name=True, lift=0.0):
            """The mathematics: a closed folder. Light gets out round its edges and nothing else does."""
            if al < 0.01: return None
            W_, H_ = 640, 440; h = w * H_ / W_; fl = 0.93 + 0.05 * math.sin(2.3 * k.t) + 0.03 * math.sin(5.1 * k.t + 1); q = k.q3(x, y, w, h, yaw=yaw, rol=rol); key = ('fold', name)
            if key not in k.T:
                m = k.mask(W_, H_, lambda d, z: (d.rounded_rectangle([z, 34 * z, (W_ - 1) * z, (H_ - 1) * z], radius=12 * z, fill=255), d.rounded_rectangle([40 * z, z, 250 * z, 80 * z], radius=14 * z, fill=255))); e = np.clip(m - cv2.erode(m, np.ones((5, 5))), 0, 1); nz = cv2.resize(k.noise(512, 512, 22, 41), (W_, H_)); yy = np.linspace(0, 1, H_, dtype='float32')[:, None]; cr = k.mask(W_, H_, lambda d, z: d.line([(18 * z, 74 * z), ((W_ - 18) * z, 74 * z)], fill=255, width=int(3 * z)))
                tx = k.mask(W_, H_, lambda d, z: (d.text((W_ / 2 * z, 178 * z), 'The mathematics', font=k.font('serif', 58 * z), fill=255, anchor='ms'))) if name else 0 * m
                k.T[key] = np.dstack([(np.array([0.042, 0.066, 0.098], 'float32')[None, None] * ((1.45 - 0.7 * yy) * (0.75 + 0.5 * nz) * (1 - 0.6 * cr))[..., None] + e[..., None] * k.GO * 0.75 + tx[..., None] * k.GO * 0.62) * m[..., None], m]).astype('float32')
            c = q.mean(0); L_ = leak * al * fl; k.cg(c[0], c[1], k.GO, 0.16 * L_, 0.62 * w, 0.62 * h); k.cg(c[0], c[1], k.GO, 0.34 * L_, 0.42 * w, 0.40 * h); k.shade(q, 0.5 * al, 6, 16); M = k.hom(W_, H_, q); ed = k.at(M, [(2, 40), (42, 38), (46, 6), (244, 6), (252, 38), (W_ - 2, 38), (W_ - 2, H_ - 2), (2, H_ - 2), (2, 40)]); k.line(ed, k.GO * 0.75 + 0.25, 2.2 * L_, 5.0); k.put(k.small(key, k.T[key], w, 1.1), q, 1.0, al); k.line(ed, k.GO * 0.6 + 0.4, 1.0 * L_, 1.5)
            r = k.s.rnd[2000:2150]; a = (r[:, 0] + 0.10 * k.t * (0.5 + r[:, 1])) % 1; sd = (r[:, 2] * 4).astype(int); f = r[:, 3]; ex = np.where(sd % 2 == 0, f * 2 - 1, np.where(sd == 1, 1, -1)) * w / 2; ey = np.where(sd % 2 == 1, f * 2 - 1, np.where(sd == 0, -1, 1)) * h / 2; ln = np.hypot(ex, ey); k.dots(c[0] + ex * (1 + 0.38 * a), c[1] + ey * (1 + 0.38 * a) - 14 * a, k.GO, 5.0 * L_ * np.sin(math.pi * a) * r[:, 4], 1.1)
            if band > 0:                                       # the band goes round and is closed
                e_ = float(ease(min(1.0, band * 1.6))); b0 = k.sub(M, W_ / 2 - W_ / 2 * e_, 238, W_ * e_, 62); k.fill(b0, (0.30, 0.095, 0.060), al); k.line([b0[0], b0[1]], k.CO, 0.7 * al, 1.3); k.line([b0[3], b0[2]], k.CO, 0.4 * al, 1.3); v = float(np.clip(band * 2.2 - 1.2, 0, 1))
                if v > 0: z_ = 1 + 0.6 * (1 - k.sp(v)); P_ = lambda r_: k.at(M, [(W_ / 2 + r_ * z_ * math.cos(a_) * (1 + 0.025 * math.sin(7 * a_)), 269 + r_ * z_ * math.sin(a_) * (1 + 0.025 * math.sin(5 * a_ + 1))) for a_ in np.linspace(0, 6.283, 60)]); k.fill(P_(50) + (3, 5), (0, 0, 0), 0.4 * al * v); k.fill(P_(50), (0.46, 0.125, 0.075), al * v); k.fill(P_(38), (0.36, 0.090, 0.055), al * v); k.line(P_(38), k.CO, 0.8 * al * v, 1.4)
            return q
        def cg(k, x, y, col, b, sx, sy=None):                   # soft light laid on the sheet itself, so a thing put down after it stands in front of it
            if b < 0.003: return
            sy = sy or sx; X, Y = k.N8; f = b * np.clip(np.exp(-((X - x) / sx) ** 2 / 2 - ((Y - y) / sy) ** 2 / 2) - 0.006, 0, 1); k.C[:896] += cv2.resize(f.astype('float32'), (1920, 1080), interpolation=cv2.INTER_LINEAR)[:896, :, None] * np.asarray(col, 'float32')
        def lab(k, x, y, txt, col, a=1.0, size=None):          # as before; a label fades only where it would really touch the edge of the frame or the words beside the picture
            hw = 0.30 * (size or 28) * len(txt); lo = k.box[0] - 22 if k.box[0] > 0 else 34; hi = 1886 if k.box[2] >= 1920 else k.box[2] + 6; g = float(np.clip((min(x - hw - lo, hi - x - hw) + 8) / 24, 0, 1)); a = float(np.clip(a, 0, 1)); (k.s._asked.append((txt, a, a * g)) if hasattr(k.s, '_asked') else None)
            if a * g > 0.004: k.s.lab.append(((x - 960) / 540, (540 - y) / 540, 0.0, txt, np.clip(np.asarray(col, 'float32'), 0, 1), a * g))
            if size: k.s.lmap[txt] = size
        def net(k, P, Q, sag=0.12, col=None, b=0.3, S=0.9, run=None, m=14):      # a thread of light between two places, hanging a little
            f = np.linspace(0, 1, m)[:, None]; L = np.asarray(P, 'float32') * (1 - f) + np.asarray(Q, 'float32') * f; L[:, 1] -= sag * (4 * f[:, 0] * (1 - f[:, 0])); X, z = k.pr(L)
            if z.min() > 0.2: k.line(X, k.BL if col is None else col, b, S, run=run)
        def tops(k, y, a=1.0, h=60, x0=0, x1=1920):              # nothing bright climbs behind the words above y
            Y = np.arange(1080, dtype='float32') + 0.5; f = 1 - a * (1 - np.clip((Y - y) / h, 0, 1)); k.C[:, x0:x1] *= f[:, None, None]; Yg = k.N8[1][:, x0 // 8:x1 // 8]; k.G[:, x0 // 8:x1 // 8] *= (1 - a * (1 - np.clip((Yg - y) / h, 0, 1)))[..., None]

    def k_enddate(s, cfg, u, tau, t):
        """One padlock, close; a paper tag swings down on it. The camera draws back: it is one of a whole web of them. A bank login, a phone, a browser come up behind the front three. Then their light sinks and the reason rises in front of them, closed."""
        th = bool(cfg.get('thumb')); 
        if th: u, tau = 0.95, float(cfg['thumb'])
        k = s._W31(s, cfg, u, tau, t, (0, 306, 1920, 880)); c = k.cue; w = k.w
        g = k.flow([(-0.5, 0.30, 0.30, 4.6, 0.26), (0, 0.27, 0.30, 4.6, 0.26), (5.6, -0.06, 0.28, 4.9, 0.24), (8.1, -0.2, 1.9, 11.0, 0.55), (9.6, -1.1, 1.35, 8.5, 0.42), (11.7, 0.1, 1.25, 8.3, 0.42), (13.5, 1.1, 1.25, 8.5, 0.42), (15.2, 0.2, 1.6, 9.8, 0.42), (23, 0.0, 1.7, 10.4, 0.42)]); x_, y_, d_, a_ = [float(v) for v in g]
        if th: x_, y_, d_, a_ = 0.0, 0.40, 4.3, 0.36
        k.eye((x_, y_, -d_), (x_ * 0.55, a_, 0), 1500, (960, 606 + 44 * w('locks', 1.8, -0.6) if not th else 560)); dk = 1 - 0.72 * k.to('new', 1.4, 0.2) if not th else 1.0; far = w('locks', 1.6, -0.9) if not th else 0.0; tagx = c['end']
        if 'e1' not in k.T: k.T['e1'] = True; [k.sprite('lk%d' % i, 0, yw, strip=1.0) for i, yw in enumerate((-0.45, -0.15, 0.2, 0.5))]
        rs = np.random.RandomState(5); rows = [(r_, i) for r_ in (4, 3, 2, 1) for i in range(-5, 6)]; node = {}
        for r_ in range(5):
            for i in range(-6, 7): node[(r_, i)] = (i * 3.4 + (1.7 if r_ % 2 else 0) + (0.25 * rs.uniform(-1, 1) if r_ else 0), 0.86 + 0.46 * r_ + (0.18 * rs.uniform(-1, 1) if r_ else 0), 3.3 * r_)
        if far > 0:
            for (r_, i), P in node.items():
                b = 0.42 * far * dk * (0.86 ** r_)
                if (r_, i + 1) in node: k.net(P, node[(r_, i + 1)], 0.20, None, b, 1.0, run=((0.13 * t * (1 + 0.3 * (i % 3)) + 0.37 * i + 0.2 * r_) % 1.4 - 0.2, 0.05, 2.2))
                for j in (i, i + (1 if r_ % 2 else -1)):
                    if (r_ + 1, j) in node: k.net(P, node[(r_ + 1, j)], 0.10, None, 0.6 * b, 0.9)
            for r_, i in rows:
                P = np.array(node[(r_, i)]) - (0, 0.86, 0); m, z = k.pr(P + (0, 0.27, 0)); hh = 2 * 0.92 / 0.92 * k.fc / z; e = far * dk * (0.80 ** r_)
                if -100 < m[0] < 2020:
                    k.stamp(('spr', 'lk%d' % ((i + r_) % 4)), m[0], m[1], hh * 240 / 360 * 1.0, hh, 1.15 * (0.82 ** r_) * (0.35 + 0.65 * dk), far)
                    tw = k.w('much', 0.5, 0.06 * abs(i) + 0.16 * r_) * far
                    if tw > 0: k.tag(m[0] + 0.10 * hh, m[1] - 0.10 * hh, 0.26 * hh, (('', 20),), 0.10 * math.sin(1.3 * t + i + r_) - 0.1, tw, 'co', gain=0.9 * dk * (0.84 ** r_), glow=0.05)
        # the front three, and what each one guards
        front = (-1, 0, 1); keys = ('bank', 'pass_', 'pad'); GX = {-1: -3.4, 0: 0.0, 1: 3.4}
        def bankd(d, z): d.text((40 * z, 64 * z), 'Your bank', font=k.font('serif', 40 * z), fill=255, anchor='ls'); d.rounded_rectangle([40 * z, 96 * z, 420 * z, 150 * z], radius=8 * z, outline=170, width=int(2.5 * z)); d.rounded_rectangle([60 * z, 118 * z, 230 * z, 128 * z], radius=5 * z, fill=170); d.rounded_rectangle([40 * z, 172 * z, 420 * z, 226 * z], radius=8 * z, outline=170, width=int(2.5 * z)); [d.ellipse([(62 + 26 * q) * z, 192 * z, (76 + 26 * q) * z, 206 * z], fill=255) for q in range(8)]; d.rounded_rectangle([40 * z, 252 * z, 190 * z, 300 * z], radius=10 * z, fill=120)
        def phoned(d, z):
            for q in range(6): r_ = 14 + 13 * q; d.arc([(100 - r_) * z, (196 - r_ * 1.15) * z, (100 + r_) * z, (196 + r_ * 1.15) * z], 150 + 9 * q, 390 - 7 * q, fill=255, width=int(5 * z)); d.line([((100 + r_ * math.cos(math.radians(150 + 9 * q))) * z, (196 + 1.15 * r_ * math.sin(math.radians(150 + 9 * q))) * z), ((100 + r_ * 0.96 * math.cos(math.radians(150 + 9 * q))) * z, (216 + 7 * q) * z)], fill=255, width=int(5 * z))
            d.rounded_rectangle([70 * z, 16 * z, 130 * z, 24 * z], radius=4 * z, fill=110); d.text((100 * z, 70 * z), 'passkey', font=k.font('serif', 34 * z), fill=255, anchor='ms')
        def browd(d, z): [d.ellipse([(24 + 26 * q) * z, 20 * z, (38 + 26 * q) * z, 34 * z], fill=150) for q in range(3)]; d.rounded_rectangle([22 * z, 52 * z, 478 * z, 104 * z], radius=24 * z, outline=200, width=int(2.5 * z)); d.rounded_rectangle([44 * z, 74 * z, 66 * z, 92 * z], radius=3 * z, fill=255); d.arc([48 * z, 62 * z, 62 * z, 84 * z], 180, 360, fill=255, width=int(3 * z)); d.text((80 * z, 88 * z), 'https://', font=k.font('serif', 30 * z), fill=255, anchor='ls'); k.print_(d, z, np.random.RandomState(4), 30, 136, 260, 8, 20, 8, 0.6, 130); d.rounded_rectangle([316 * z, 134 * z, 470 * z, 270 * z], radius=8 * z, outline=120, width=int(2 * z))
        PN = {-1: ('bank', 460, 326, bankd, 2.35), 0: ('phone', 200, 356, phoned, 1.28), 1: ('brow', 500, 326, browd, 2.5)}
        for i, ky in zip(front, keys):
            v = w(ky, 0.8, -0.5)
            if v > 0 and not th:
                nm, pw, ph, dr, ww = PN[i]; m, z = k.pr((GX[i] + (-0.62 if i else -0.72), 0.36, 0.9)); W_ = ww * k.fc / z; H_ = W_ * ph / pw; on = k.ping(ky, 0.3, 1.6); e = k.sp(v); q = k.q3(m[0], m[1] + 60 * (1 - e), W_, H_, yaw=-0.10 * i, z=0.8 + 0.2 * e); k.glow(m[0], m[1], k.BL, (0.05 + 0.15 * on) * dk * v, W_ * 0.6, H_ * 0.6); k.put(k.pane(nm, pw, ph, dr), q, (1.0 + 0.55 * on) * dk, v)
        fl_ = far * (0.35 + 0.65 * dk)
        gold = (k.w('new', 1.6) if not th else 0.0); lead = 0.94 * max(0.0, 1.0 - 0) 
        for i in (-1, 1, 0):
            ap = 1.0 if i == 0 else far; yw = {-1: 0.30, 0: 0.34 * math.sin(0.35 * t + 0.6) if far < 1 else 0.10, 1: -0.30}[i]; yw = yw if i else 0.42 * math.cos(0.30 * tau) * (1 - 0.5 * far) + 0.06; q0 = tau - tagx
            if ap <= 0: continue
            kick = 0.05 * math.exp(-max(0, q0) * 1.6) * math.sin(5.2 * q0) if q0 > 0 and i == 0 else 0.0; P = (GX[i], 0.0 if not th else 0.02, 0.0); k.solid(0, P, yw + kick, 0.02, kick * 0.6, 1.0, gain=(1.2 if i == 0 and far < 0.5 else 1.1) * (0.40 + 0.60 * dk), al=ap, strip=1.1, pt=(0, -0.3, -2.4), pc=np.array([2.6, 1.6, 0.5]) * gold, hole=(0.05, 0.15, 0.25))
            hk, z = k.pr((GX[i] + 0.285 * math.cos(yw), 0.62, -0.285 * math.sin(yw) * -1)); sc_ = k.fc / z; tt = tau - (tagx if i == 0 else c['much'] + 0.12); fall = float(np.clip(tt / 0.42 + 1, 0, 1)) if not th else 1.0
            if fall > 0: sw = (0.50 * math.exp(-max(0, tt) * 0.95) * math.cos(4.1 * max(0, tt)) + 0.02 * math.sin(1.1 * t + i)) if tt > 0 or th else 0.5; dy = -330 * (1 - fall) ** 2 * (i == 0); tw = 0.86 * sc_; k.tag(hk[0] + 0.16 * sc_, hk[1] + 0.12 * sc_ + dy, tw, (('END', 74), ('DATE', 74)), sw if not th else -0.06, min(1.0, fall * 1.5) * ap, 'co', gain=(1.05 if i == 0 else 0.95) * (0.42 + 0.58 * dk), glow=0.12, string=(hk[0], hk[1] + dy))
        if not th and far > 0:                                 # the floor under the web: dark water that gives it back
            yl = 806; dp = 62; rf = k.C[yl - 2 * dp - 14:yl - 14][::-1][::2].copy(); xs_ = np.arange(1920); rp = (2.4 * np.sin(np.arange(dp) * 0.55 + 1.6 * t) * np.linspace(0.2, 1.6, dp)).astype(int)
            for r_ in range(dp): rf[r_] = rf[r_][np.clip(xs_ + rp[r_], 0, 1919)]
            k.C[yl:yl + dp] += rf * (np.linspace(0.62, 0.05, dp)[:, None, None] * fl_).astype('float32'); k.line([(0, yl), (1920, yl)], k.BL, 0.16 * fl_, 1.2); k.glow(960, yl + 20, k.BL, 0.05 * fl_, 700, 24)
        if not th and tau > c['new'] - 1.4:
            e = k.to('new', 1.2, 0.35); y = 594 + 210 * (1 - k.sp(e)) - 4 * math.sin(0.8 * t); k.shaft(1 - 0.55 * e * k.pool(960, 600, 330, 220)); k.folder(960, y, 470, min(1, e * 1.4), 0.75 + 0.5 * k.ping('maths', 0.4, 1.4), k.w('shown', 0.9, -0.35), yaw=0.10 * math.sin(0.5 * t))
            k.lab(960, 812, 'NOT SHOWN TO THE PUBLIC', k.LCO, w('shown', 0.5, 0.35), 34); k.lab(960, 812, 'FROM US AI LABS', k.LGO, w('labs', 0.4, -0.8) * (1 - w('andit', 0.4, -0.2)), 34)
        k.tops(306, 1.0, 46); return k.done(0, 330, 1920, 850, k.BL, 0.4)

    def k_fivehands(s, cfg, u, tau, t):
        """One sheet, signed by five hands as each is named; a padlock stands on its corner. Then the rulebook is opened under it, one leaf is turned, and copies of the book open behind, row on row."""
        k = s._W31(s, cfg, u, tau, t, (992, 50, 1920, 880)); k.ef = 24; c = k.cue; w = k.w; go = k.to('same', 1.0, 0.7); X0 = 1452
        NM = ('Intelligence chiefs', 'White House cyber office', 'NSA', 'Cyber defence agency', 'NIST'); ST = [c['intel'], c['white'], c['nsa'], c['cyb'], c['nist'] - 1.5]; W_, H_ = 620, 800; ry = [398 + 82 * i for i in range(5)]
        def sig(i, m=150):                                     # five plain scribbles, each its own; nobody's real hand
            f = np.linspace(0, 1, m); a, b, d_, e, g = ((3.2, 0.9, 19, 0.35, 2.0), (5.4, 0.55, 14, 0.9, 0.6), (2.1, 1.3, 22, 0.2, 3.6), (6.6, 0.35, 11, 1.4, 1.2), (3.9, 1.1, 17, 0.6, 5.0))[i]
            x = 6 + 178 * f + 13 * np.sin(2 * math.pi * a * f + g); y = -d_ * (0.35 + 0.65 * np.abs(np.cos(math.pi * (1.1 * f + 0.2 * e)))) * np.sin(2 * math.pi * a * f + g + b) - 5 * np.sin(5 * f * e); x[-22:] += np.linspace(0, 22, 22); y[-22:] = y[-23] + np.linspace(0, 9 * (-1) ** i, 22); return np.stack([x, y], 1)
        T8 = lambda d, z, x, y, tx, sz: d.text((x * z, y * z), tx, font=k.font('serif', sz * z), fill=255, anchor='ls', stroke_width=max(1, int(0.6 * z)), stroke_fill=255)
        def page(d, z):
            rs = np.random.RandomState(12); T8(d, z, 54, 92, 'Statement', 56); T8(d, z, 54, 130, '30 December 2026', 28); k.print_(d, z, rs, 54, 176, 512, 7, 24, 10, 0.55, 250); d.line([(54 * z, 346 * z), (566 * z, 346 * z)], fill=110, width=int(2 * z))
            for i, n_ in enumerate(NM): T8(d, z, 50, ry[i] + 12, n_, 28); d.line([(386 * z, (ry[i] + 18) * z), (572 * z, (ry[i] + 18) * z)], fill=200, width=int(1.6 * z))
        e = k.sp(w(0.15, 1.1)); al = min(1, tau / 0.7)
        read = w('it', 1.6, -0.3) * (1 - go); pu = sum(k.w(v_, 1.5, -0.2) for v_ in ST) / 5 * (1 - read) * (1 - go); sx, sy, z_ = X0 - 24 - 100 * go + 26 * pu, 452 + 40 * (1 - e) + 40 * read - 330 * go - 6 * pu, 0.90 + 0.12 * read - 0.40 * go + 0.07 * pu; q = k.q3(sx, sy, W_, H_, yaw=0.10 * math.sin(0.35 * t) * (1 - go) - 0.05, pit=0.10 + 0.5 * go, rol=-0.018 + 0.02 * math.sin(0.23 * t), z=z_)
        if go < 1:
            k.cg(sx, sy, k.BL, 0.07 * al * (1 - go), 420, 420); k.shade(q, 0.55 * al); k.put(k.small('stm', k.paper('stm', W_, H_, page, 5, 1.0, (0.215, 0.285, 0.365)), W_ * z_, 1.1), q, 1.0, al * (1 - go)); M = k.hom(W_, H_, q); px = None
            for i in range(5):
                v = float(np.clip((tau - ST[i] - 0.05) / 1.25, 0, 1)); on = k.ping(ST[i] + 0.2, 0.3, 1.1)
                if on > 0.02: k.lay(np.ones((8, 8), 'float32'), k.sub(M, 44, ry[i] - 26, 532, 58), k.IC, 0.10 * on * (1 - go))
                if v > 0:
                    if ('sig', i) not in k.T: k.T[('sig', i)] = k.mask(230, 80, lambda d, z: d.line([(a * z, (b + 40) * z) for a, b in sig(i)], fill=255, width=int(5.4 * z), joint='curve'))
                    m = k.T[('sig', i)] * np.clip((v * 262 - np.arange(230)) / 26, 0, 1).astype('float32')[None]; k.lay(m, k.sub(M, 378, ry[i] - 38, 222, 80), (0.02, 0.07, 0.20), 0.8 * (1 - go), 0.97 * (1 - go))
            pt = k.flow([(-1, 700, 200), (c['signed'], 640, 330), (ST[0], 378, ry[0])] + sum([[(ST[i] + 1.25, 600, ry[i] + 2), (max(ST[i] + 1.5, ST[min(4, i + 1)] - 0.05), 378 if i < 4 else 760, ry[min(4, i + 1)] if i < 4 else 470)] for i in range(5)], [])); act = [i for i in range(5) if 0 < tau - ST[i] < 1.3]
            wob = 13 * math.sin(tau * 21) if act else 0.0; pp = k.at(M, [(pt[0], pt[1] + wob)])[0]; k.pen(pp[0], pp[1], w('five', 0.6) * (1 - w(ST[4] + 1.5, 0.5)), -0.95, 300)
            hl = float(np.clip((tau - c['math']) / (c['risk'] - c['math']), 0, 1))      # the light runs along the lines as the sentence is said
            if hl > 0:
                m = k.lines('stmhl', W_, H_, 54, 176 + 24, 512, 4, 24, 9, 0.8, 12); rowf = np.clip(hl * 4 - ((np.arange(H_) - 200) // 24), 0, 1)[:, None]; X_ = np.arange(W_)[None]; k.lay((m * np.clip((rowf * 560 + 30 - X_) / 30, 0, 1) * ((np.arange(H_) > 192) & (np.arange(H_) < 296))[:, None]).astype('float32'), q, k.GO, 1.3 * (1 - go), 0.4)
            k.eye((0, 0.2, -8), (0, 0.2, 0), 1500 * (1 + 0.10 * pu), (1770 + 8 * pu, 708 + 8 * pu)); rk = w('risk', 0.6, -0.7); up = w('codes', 0.6, -0.9); k.solid(0, (0, -0.05 * (1 - e), 0), -0.42 + 0.06 * math.sin(0.4 * t), 0.05, 0, 0.98, gain=1.1 + 0.4 * k.ping('codes', 0.4, 1.0), al=al * (1 - go), hole=(0.05, 0.14, 0.22), tex=k.curve(), q=(1, 0), glow=k.BL * (0.45 + 0.9 * up))
            k.tag(1716, 652, 168 * (0.6 + 0.4 * k.sp(rk)), (('AT', 84), ('RISK', 84)), 0.10 + 0.4 * math.exp(-max(0, tau - c['risk'] + 0.6) * 1.4) * math.cos(4 * (tau - c['risk'])), rk * (1 - go), 'co')
            k.lab(X0 - 24, 846 - 14, 'DRAWN: NOT THE REAL PAGE, NOT REAL SIGNATURES', k.LGR, w('one', 0.6) * (1 - w('math', 0.6, -0.4)), 22)
        if tau > c['same'] - 0.9:
            b = k.to('same', 1.0, 0.8); fly = float(ease((tau - c['rewrote'] + 0.15) / (c['time'] - c['rewrote'] + 0.1))); bk = k.w('gov', 2.6, -0.4); ey = k.mix(np.array([0.0, 2.75, -2.55, 0.10]), np.array([0.05, 3.25, -4.3, 1.55]), bk); k.eye((ey[0] + 0.12 * math.sin(0.3 * t), ey[1], ey[2]), (0, 0, ey[3]), 1330 + 200 * bk, (X0 + 4, 470 - 24 * bk - 40 * (1 - b)))
            TW, TH = 500, 680
            def leaf(new):
                def d_(d, z):
                    T8(d, z, 44, 84, 'Timetable', 54); rs = np.random.RandomState(8)
                    for r_ in range(8): y = 142 + 64 * r_; d.rounded_rectangle([44 * z, y * z, (44 + 90 + 40 * rs.rand()) * z, (y + 14) * z], radius=6 * z, fill=255); d.line([(44 * z, (y + 34) * z), (456 * z, (y + 34) * z)], fill=70, width=int(z))
                    if not new: rs = np.random.RandomState(9); [d.rounded_rectangle([200 * z, (138 + 64 * r_) * z, (200 + 215 + 40 * rs.rand()) * z, (158 + 64 * r_) * z], radius=9 * z, fill=170) for r_ in range(8)]
                return d_
            def blank(d, z): k.print_(d, z, np.random.RandomState(3), 44, 74, 410, 24, 24, 8, 0.7, 150)
            OLD, NEW, TXT = k.paper('lfo', TW, TH, leaf(0), 21, 1.0, (0.215, 0.285, 0.365)), k.paper('lfn', TW, TH, leaf(1), 22, 1.06, (0.215, 0.28, 0.355)), k.paper('lft', TW, TH, blank, 23, 0.86, (0.215, 0.285, 0.365))
            def quad(P, x0, x1, y0=0.0, y1=0.0, sc_=1.0): Z = 0.68 * sc_; return k.pr(np.array([(P[0] + x0, y0, P[2] + Z), (P[0] + x1, y1, P[2] + Z), (P[0] + x1, y1, P[2] - Z), (P[0] + x0, y0, P[2] - Z)], 'float32'))[0]
            def bars(M, a_, v):
                rs = np.random.RandomState(10)
                for r_ in range(8): L = (54 + 26 * rs.rand()) if r_ < 3 else (120 + 34 * rs.rand()); o = float(np.clip(v * 2.2 - 0.14 * r_, 0, 1)); qd = k.sub(M, 200, 138 + 64 * r_, L * o + 1, 20); k.fill(qd, k.CO * 0.62 if r_ < 3 else k.CO * 0.40, a_ * min(1, o * 3)); m = qd.mean(0); (k.glow(m[0], m[1], k.CO, 0.10 * a_ * o, 26, 12) if r_ < 3 and L > 3 else None)
            def book(P, a_, g_, f_=1.0, v=1.0, sc_=1.0, big=False):
                if a_ < 0.01: return
                q0 = quad(P, -1.06 * sc_, 1.06 * sc_, -0.10, -0.10, 1.05 * sc_); k.shade(q0, 0.6 * a_, 4, 14); k.fill(q0, np.array([0.030, 0.075, 0.13]) * g_, a_); k.line(np.concatenate([q0, q0[:1]]), k.BL, 0.28 * a_ * g_, 1.2)
                for h_ in ((0.085, 0.065, 0.045, 0.025, 0.012) if big else (0.05,)): qk = quad(P, -sc_, sc_, -h_, -h_, sc_); k.fill(qk, np.array([0.15, 0.20, 0.26]) * g_ * (0.7 + 3 * (0.09 - h_)), a_)
                wd = abs(quad(P, -sc_, 0, 0, 0, sc_)[3, 0] - quad(P, -sc_, 0, 0, 0, sc_)[2, 0]); ql = quad(P, -sc_, 0, 0, 0, sc_); qr = quad(P, 0, sc_, 0, 0, sc_); k.put(k.small('lft', TXT, wd, 1.1), ql, 0.9 * g_, a_); k.put(k.small('lfn', NEW, wd, 1.1) if f_ > 0 else k.small('lfo', OLD, wd, 1.1), qr, g_, a_)
                if f_ > 0: bars(k.hom(TW, TH, qr), a_ * min(1.0, 0.35 + g_), v)
                if 0 < f_ < 1:
                    th = math.pi * f_; q1 = quad(P, 0, math.cos(th) * sc_, 0, math.sin(th) * sc_, sc_); sh = 0.55 + 0.45 * abs(math.cos(th)); k.put(k.small('lfo', OLD, wd, 1.1) if th < math.pi / 2 else k.small('lft', TXT, wd, 1.1), q1 if th < math.pi / 2 else q1[[1, 0, 3, 2]], g_ * sh, a_)
                k.line(k.pr([(P[0], 0.004, P[2] - 0.68 * sc_), (P[0], 0.004, P[2] + 0.68 * sc_)])[0], (0.02, 0.03, 0.04), 0.0, 1); cq = qr.mean(0); k.glow(cq[0], cq[1], k.BL, 0.05 * a_ * g_, wd * 0.8)
            ind = w('much', 1.6, -0.2)
            for r_, xs, z0, st, g_ in ((3, (-4.8, -2.4, 0, 2.4, 4.8), 7.2, c['copies'] - 0.25, 0.42), (2, (-3.6, -1.2, 1.2, 3.6), 5.0, c['much'], 0.55), (1, (-2.4, 0.0, 2.4), 2.55, c['must'] - 0.75, 0.9)):
                for j, x_ in enumerate(xs):
                    skip = r_ > 1 and (j * 7 + r_) % 5 == 0; v = float(ease((tau - st - 0.13 * j) / 0.7)); book((x_ * 1.12, 0, z0), v, g_ * (0.35 if skip else 1.0), 0.0 if skip else 1.0, v, 0.62 + 0.38 * v)
            book((0, 0, -0.05), b, 1.08, fly, float(np.clip((fly - 0.45) * 2.2, 0, 1)), 0.9 + 0.1 * b, True)
            k.lab(X0, 826, 'THE RULEBOOK: NIST’S TIMETABLE, SIMPLIFIED', k.LIC, w('rule', 0.5, -0.9), 24); k.lab(X0 + 215, 372, 'GOVERNMENT SYSTEMS', k.LIC, 0, 24)
        return k.done(1010, 60, 1900, 850, k.BL, 0.35)

    def k_lightpath(s, cfg, u, tau, t):
        """An elliptic curve is drawn, and becomes the face of the lock named P-256. The lock goes down a lit path to the gate of 2035. Then the path turns amber, the lock comes all the way back to 2027, and the eight years behind it go out one by one. RSA and the larger curves stop at 2032."""
        k = s._W31(s, cfg, u, tau, t, (0, 50, 996, 880)); c = k.cue; w = k.w; HZ = 236; k.eye((0.0, 1.8, 0), (0.0, 1.8, 1), 1000, (430, HZ)); N = 9; path = w('named', 2.0, 1.15)
        gz = lambda j: 3.25 + 1.12 * j; gx = lambda j: -0.45 + 4.55 * (np.clip(j, 0, 9) / 8.0) ** 1.5 if np.isscalar(j) else -0.45 + 4.55 * (np.clip(j, 0, 9) / 8.0) ** 1.5
        go = float(ease((tau - c['oct'] - 0.5) / (c['y35'] - c['oct'] - 0.3))); bk = float(ease((tau - c['after']) / (c['y27'] + 0.10 - c['after']))); pos = 8 * (go - bk) if tau > c['oct'] else 0.0; amb = w('now', 1.6); rsa = w('older', 0.9, -0.2); done8 = tau > c['y27'] + 0.1
        sky = path * (1 - 0) ; k.cg(620, HZ + 60, k.BL, 0.07 * path, 420, 90)
        rev = lambda j: float(np.clip(path * 1.5 * 10 - j, 0, 1))
        for j in range(8, -1, -1):                             # tile j is the year that ends at gate j: gate 0 = the end of 2027, gate 8 = the end of 2035
            a = rev(j)
            if a <= 0: continue
            z1 = gz(j) - 0.10; z0 = (gz(j - 1) + 0.10) if j else 2.35; xa = gx(j - 0.92) if j else -0.62; xb = gx(j - 0.08) if j else gx(0); hw = 0.60; q = k.pr(np.array([(xa - hw, 0, z0), (xa + hw, 0, z0), (xb + hw, 0, z1), (xb - hw, 0, z1)], 'float32'))[0]; near = 3.25 / gz(j)
            left = 1.0 if j == 0 else float(np.clip((pos - j) / 0.5 + 1.0, 0, 1)) if bk > 0 else 1.0; am = float(np.clip(amb * 9.5 - j, 0, 1)); col = k.mix(k.BL * 0.30, k.AMB * 0.34, am); lit = left
            if rsa > 0 and j > 0: r_ = float(np.clip(w('older', 2.6, 0.1) * 6 - j + 1, 0, 1)) * (j <= 5); lit = r_; col = k.BL * 0.30 if j == 1 else k.AMB * 0.30
            if rsa > 0 and j == 0: col = k.mix(col, k.BL * 0.30, w('older', 0.8))
            fl = 1 + 0.10 * math.sin(1.7 * t + j); k.fill(q, col * (0.55 + 0.45 * near) * fl, 0.92 * a * lit); k.fill(q, np.array([0.012, 0.022, 0.032]), 0.75 * a * (1 - lit)); ed = np.concatenate([q, q[:1]]); k.line(ed, col / 0.3, 0.75 * a * lit * (0.4 + 0.6 * near), 1.6)
            gone = 0.0
            if done8 and j > 0: st = c['eight'] + 0.115 * (j - 1); gone = float(np.clip((tau - st) / 0.12, 0, 1)) * (1 - w('older', 0.9, -0.5)); k.line(ed, k.CO, 1.5 * a * gone, 2.6, dash=13); k.glow(q[:, 0].mean(), q[:, 1].mean(), k.CO, 0.20 * gone, 60 * near + 20, 20 * near + 8)
            if lit > 0.05: m = q.mean(0); k.glow(m[0], m[1], col / 0.3, 0.12 * lit * a * near, 260 * near, 60 * near)
        def gate(j, a, col, b=1.0):
            x, z = float(gx(j)), gz(j); big = 1 + 0.55 * (j == 8) * (1 - rsa); hw, h = 0.86 * big, 1.46 * big; P = k.pr([(x - hw, 0, z), (x - hw, h * 0.72, z)] + [(x - hw * math.cos(v), h * 0.72 + 0.42 * math.sin(v), z) for v in np.linspace(0.05, math.pi - 0.05, 18)] + [(x + hw, h * 0.72, z), (x + hw, 0, z)])[0]; n_ = 3.25 / z; k.line(P, col, 1.1 * a * b * (0.45 + 0.55 * n_), 1.3 + 2.6 * n_); return k.pr((x, h * 0.72 + 0.42, z))[0]
        def lock(j, a, sz=1.0, dx=0.0, yaw=0.0, tex=True, **kw):
            z = gz(j) - 0.02 if j >= 0 else gz(j); x = float(gx(j)) if j >= 0 else -0.45; S_ = (0.74 + (0.115 if tex and sz == 1.0 else 0.075) * j) * sz; P = (x + dx, 0.40 * S_ + 0.02 + 0.03 * math.sin(1.2 * t), z); k.solid(0, P, yaw, 0.0, 0, S_, al=a, q=(1 if tex else 0, 0), tex=k.curve() if tex else None, **kw); m, d_ = k.pr((x + dx, 0.40 * S_, z)); return m, 1000 * S_ / d_
        cur = path * (1 if tau > c['oct'] else 0); cols = {}
        order = list(range(8, -1, -1)); drew = False; k27 = w('y27', 0.5, -0.4); r28 = w('follow', 0.6, -0.5) ; pl = k.w('named', 1.3, -0.1); lockat = pos; near27 = 1 - 0.45 * rsa
        for j in order:
            a = rev(j) * path; sel = j in (0, 8) or (rsa > 0 and j in (1, 5)); col = k.IC
            if j == 0 and k27 > 0: col = k.mix(k.IC, k.CO, k27)
            if rsa > 0 and j == 1: col = k.mix(k.IC, k.AMB, r28)
            if rsa > 0 and j == 5: col = k.mix(k.IC, k.CO, r28)
            hot = 1.0 if (j == 8 and k27 < 1) or (j == 0 and k27 > 0) else 0.0; hot = max(hot * (1 - 0.0), r28 if j in (1, 5) else 0); m = gate(j, a, col, (0.30 - 0.21 * float(np.clip((lockat - 2) / 4, 0, 1)) * (0 < j < 8)) + 1.0 * hot * (1 if j != 8 else 1 - k27)); cols[j] = m
            if j == 5 and rsa > 0:
                ar = float(ease((tau - c['older'] - 0.2) / (c['follow'] - c['older'] + 0.1))); jj = 1.0 + 4 * ar; 
                ab = float(ease((tau - c['bigger'] + 0.2) / 1.6)); jb = 2.0 + 3 * ab
                lock(jb, w('bigger', 0.4, -0.2), 0.84, 0.44, -0.25, True, glow=k.TE * 1.2, enam=(0.03, 0.15, 0.16), gain=1.1); RL = lock(jj, w('older', 0.6, -0.1), 0.84, -0.42, 0.25, False, enam=(0.10, 0.12, 0.15), hole=(0.2, 0.5, 0.8), gain=1.15)
        if path > 0: lp = lock(lockat, 1.0, 1.0, 0, 0.18 * math.sin(0.4 * t) + 0.05, glow=k.IC * (0.8 + 0.5 * k.ping('y27', 0.2, 1) + 0.12 * lockat), gain=(1.15 + 0.03 * lockat) * near27); (k.glow(lp[0][0], lp[0][1] - 0.15 * lp[1], k.IC, 0.030 * lockat, 0.8 * lp[1]) if lockat > 0.5 else None)
        if path <= 0:                   # the curve, then the lock it names
            a0 = 1 - 0.0; P = k.ellpts(); dr = float(ease((tau - c['these'] - 0.5) / (c['curves'] - c['these'] + 0.1))); S0 = 0.74; z = gz(0) - 0.02; f0 = k.pr((-0.45, 0.40 * S0 + 0.02 + 0.03 * math.sin(1.2 * t), z - 0.185 * S0))[0]; bg = np.array([470, 440]); sc0 = k.mix(330, 1000 * 0.36 * 0.75 * S0 / (z - 0.137), pl); ctr = k.mix(bg, f0, pl); L = ctr + P * (1, -1) * sc0
            ax = (1 - pl) * w('these', 0.8); k.line([(110, 440), (850, 440)], k.IC, 0.20 * ax, 1.2); k.line([(436, 110), (436, 790)], k.IC, 0.20 * ax, 1.2); mid = 0.5; k.line(L, k.IC, 1.7 * (1 - w('named', 0.4, 1.0)), 5.0 - 2 * pl, upto=dr, run=((0.22 * t) % 1.3 - 0.15, 0.06, 1.0)); k.cg(ctr[0], ctr[1], k.BL, 0.08 * dr * (1 - pl), 260, 260)
            if path <= 0: lock(0, w('named', 0.7, 0.35), 1.0, 0, 0.05 + 0.18 * math.sin(0.4 * t) * w('named', 0.5, 1.2), glow=k.IC * 1.5 * w('named', 0.5, 0.9), gain=1.15); lp = (f0, 200)
            k.lab(470, 818, 'AN ELLIPTIC CURVE: ITS SHAPE, AN ILLUSTRATION', k.LGR, dr * (1 - w('named', 0.5)), 24)
        m, wd = lp; near = float(np.clip(1 - lockat / 1.5, 0, 1))
        k.lab(m[0], min(816, m[1] + 0.50 * wd + 6), 'P-256', k.LIC, w('p256', 0.4, -1.0) * (1 - rsa), 34 if lockat < 1 else 30)
        L35 = cols.get(8)
        if L35 is not None: k.lab(L35[0], L35[1] - 46, '2035', k.LIC, w('y35', 0.4, -0.35) * (1 - 0.62 * k27) * (1 - rsa), 40)
        if 0 in cols: k.lab(cols[0][0] - 74 * rsa, cols[0][1] - 54, 'END OF 2027', k.LCO, w('y27', 0.4, 0.05), 38)
        ur = w('use', 0.5, -0.1) * (1 - w('after', 0.5, 0.2)); k.lab(720, 640, 'USE AT YOUR', k.LGO, ur, 44); k.lab(720, 700, 'OWN RISK, NOW', k.LGO, ur, 44); tg = w('y27', 0.35, 0.15)
        if tg > 0 and lockat < 0.1: q0 = tau - c['y27'] - 0.4; k.tag(m[0] + 0.26 * wd, m[1] - 0.40 * wd, 0.66 * wd, (('31 DEC', 66), ('2027', 82)), -0.05 + 0.45 * math.exp(-max(0, q0) * 1.2) * math.cos(4.3 * max(0, q0)), tg, 'co', gain=near27, string=(m[0] + 0.28 * wd, m[1] - 0.52 * wd))
        a8 = w('years', 0.35, -0.35) * (1 - w('older', 0.6, -0.5)); k.lab(742, 610, '8 YEARS', k.LCO, a8, 64); k.lab(742, 690, 'GONE', k.LCO, w('gone', 0.3) * (1 - w('older', 0.6, -0.5)), 44)
        if rsa > 0 and 5 in cols:
            k.lab(cols[1][0] + 48, cols[1][1] - 46, '2028', k.LGO, r28, 34); k.lab(cols[5][0] + 10, cols[5][1] - 48, '2032', k.LCO, r28, 40); k.fill(k.rect(566, 640, 420, 190), (0.010, 0.020, 0.030), 0.62 * w('rsa', 0.5)); k.lab(776, 652, 'RSA' , k.LIC, w('rsa', 0.4) * (1 - w('bigger', 0.22, -0.25)), 36); k.lab(776, 654, 'RSA AND THE LARGER CURVES', k.LIC, w('bigger', 0.3, 0.02), 27); k.lab(776, 706, 'RISKY AFTER 2028', k.LGO, r28, 34); k.lab(776, 764, 'OUT AFTER 2032', k.LCO, w('follow', 0.5, 0.0), 34)
        return k.done(20, 80, 980, 850, k.BL, 0.35)

    def _w31ridge(s, k):
        """The mountains, made once: a height field walked from front to back, with moonlight from the left, snow, and distance."""
        if 'ridge' in k.T: return k.T['ridge']
        W_, H_ = 960, 860; n1, n2, n3 = k.noise(1024, 1024, 256, 71), k.noise(1024, 1024, 90, 72), k.noise(1024, 1024, 26, 73); hz, f = 520.0, 620.0
        PK = [(-2.6, 10.5, 3.55, 0.36, 0.10), (-0.75, 12.0, 3.1, 0.62, -0.22), (0.75, 9.2, 3.0, 0.33, 0.16), (2.55, 14.0, 6.6, 0.50, -0.12), (5.1, 11.5, 2.7, 0.74, 0.25), (-4.6, 13.0, 3.0, 0.6, 0.0), (7.6, 14.0, 4.9, 0.4, 0.1)]
        def hgt(x, z):
            x = np.asarray(x, 'float64'); z = np.broadcast_to(np.asarray(z, 'float64'), x.shape); u, v = (x * 62) % 1023, (z * 62) % 1023; i, j = u.astype(int), v.astype(int); r1 = 1 - np.abs(2 * n1[j, i] - 1); r2 = 1 - np.abs(2 * n2[j, i] - 1); h = 0 * x + 0.35 * r1
            for a, b, p, wd, sk in PK: dx = x - a; dx = dx * (1 + sk * np.sign(dx)); d = np.hypot(dx, (z - b) * 0.9) * (1 + 0.55 * (r2 - 0.5)); h = np.maximum(h, p * np.exp(-(d / (wd * p)) ** 1.15) + 0.20 * p * (r2 - 0.5) * np.exp(-d / p))
            return h * np.clip((z - 3.2) / 2.5, 0.05, 1) + 0.10 * r2 + 0.05 * n3[j, i]
        C = np.zeros((H_, W_, 3), 'float32'); A = np.zeros((H_, W_), 'float32'); yb = np.full(W_, float(H_)); X = np.arange(W_, dtype='float32'); Y = np.arange(H_)[:, None]; z = 2.6; top = np.full(W_, float(H_))
        while z < 19:
            x = (X - 460) / f * z; h = hgt(x, z); y = hz - f * (h - 1.35) / z; e = 0.035; sx = (hgt(x + e, z) - h) / e; sz = (hgt(x, z + e) - h) / e; N = np.stack([-sx, np.ones_like(h), -sz], -1); N = N / np.linalg.norm(N, axis=1)[:, None]; l = np.clip(N @ np.array([-0.62, 0.45, -0.60], 'float32'), 0, 1); sn = np.clip((h - 1.1) / 1.0 + 0.8 * (N[:, 1] - 0.45), 0, 1); q = math.exp(-0.055 * z)
            c = np.stack([0.030 + 0.21 * l * sn, 0.050 + 0.30 * l * sn + 0.03 * l, 0.075 + 0.41 * l * sn + 0.05 * l], -1) * (0.45 + 0.75 * q) + np.array([0.012, 0.030, 0.048]) * (1 - q); r = (Y >= y[None]) & (Y < yb[None]); C += r[..., None] * c[None].astype('float32'); A[r] = 1; yb = np.minimum(yb, y); z *= 1.0042
        A = cv2.GaussianBlur(A, (0, 0), 0.8); C = cv2.GaussianBlur(C, (0, 0), 0.7); pk = []
        for a, b, p, wd, sk in PK[:5]:
            xs = np.linspace(a - 0.5, a + 0.5, 60); g = np.array([[hz - f * (hgt(np.array([x]), np.array([z_]))[0] - 1.35) / z_ for z_ in np.linspace(b - 0.6, b + 0.6, 24)] for x in xs]); i, j = np.unravel_index(np.argmin(g), g.shape); z_ = np.linspace(b - 0.6, b + 0.6, 24)[j]; pk.append((460 + f * xs[i] / z_, g[i, j]))
        foot = np.clip((H_ - 1 - np.arange(H_)) / 60, 0, 1)[:, None]; k.T['ridge'] = (np.dstack([C * foot[..., None], A * foot]).astype('float32'), pk); return k.T['ridge']

    def k_nightridge(s, cfg, u, tau, t):
        """Night. A telescope beside a lock has long been turned to a machine in the sky that is only a drawing in dotted light. It swings down to the mountains, where the lamps of the labs are on and lines of gold climb some of the peaks; and that light comes down to the lock."""
        k = s._W31(s, cfg, u, tau, t, (985, 50, 1920, 880)); k.ef = 60; c = k.cue; w = k.w; tex, pk = s._w31ridge(k); OX, OY = 980, 34 + 6 * math.sin(0.12 * t); pk = [(a + OX, b + OY) for a, b in pk]; al = min(1, tau / 1.0); rs = np.random.RandomState(4)
        turn = float(ease((tau - c['not_'] + 0.1) / (c['points'] - c['not_'] + 0.9))); r = s.rnd[4000:4420]; sx = 985 + 935 * r[:, 0]; sy = 50 + 520 * r[:, 1] ** 1.2; k.dots(sx, sy, k.LWH, 2.2 * al * (0.25 + r[:, 2] ** 6 * 3) * (0.75 + 0.25 * np.sin(t * (1 + 2 * r[:, 3]) + 9 * r[:, 4])), 0.8 + 0.6 * r[:, 2] ** 5); k.cg(1450, 470, k.BL, 0.10 * al, 460, 120)
        # the machine that is not there yet: plates and rods in dotted lines, hung among the stars
        qx, qy = 1366, 92; qa = al * (0.72 + 0.28 * w('years', 1.2)) * (1 - 0.52 * turn); PL = [(0, 128), (62, 112), (122, 92), (180, 70), (232, 50)]
        if qa > 0:
            for i, (dy, R_) in enumerate(PL):
                a = np.linspace(0, 2 * math.pi, 80); up = 1.0; k.line(np.stack([qx + R_ * np.cos(a), qy + dy + 0.20 * R_ * np.sin(a)], 1), k.IC, 1.25 * min(1, qa * 1.3), 1.8, dash=8, upto=up)
                if i < 4:
                    for v in (0.3, 1.4, 2.5, 3.6, 4.7, 5.8): x0 = qx + PL[i + 1][1] * 0.86 * math.cos(v); k.line([(x0, qy + dy + 0.17 * R_ * math.sin(v)), (x0, qy + PL[i + 1][0] + 0.17 * PL[i + 1][1] * math.sin(v))], k.IC, 0.75 * qa, 1.2, dash=6, upto=up)
                for v in np.arange(0.2, 6.2, 1.25): k.dots([qx + R_ * math.cos(v + i)], [qy + dy + 0.20 * R_ * math.sin(v + i)], k.LWH, 26 * qa * up * (0.8 + 0.2 * math.sin(2 * t + v * 5 + i)), 1.9)
            k.line([(qx - 26, qy + 262), (qx + 26, qy + 262), (qx + 26, qy + 314), (qx - 26, qy + 314), (qx - 26, qy + 262)], k.IC, 1.3 * qa, 1.8, dash=7); k.line([(qx, qy + 242), (qx, qy + 262)], k.IC, 0.8 * qa, 1.2, dash=6); k.cg(qx, qy + 140, k.BL, 0.07 * qa, 170, 160)
        k.put(tex, k.rect(OX, OY, 960, 860), 1.05 + 0.15 * turn, al)
        fr = np.random.RandomState(9)                          # a frozen lake on the plain, and firs on its shores
        lk_ = np.array([(1500 + (250 + 26 * math.sin(3 * v)) * math.cos(v), 706 + (17 + 3 * math.sin(2 * v + 1)) * math.sin(v)) for v in np.linspace(0, 6.283, 60)]); k.fill(lk_, (0.085, 0.140, 0.195), 0.75 * al); k.line(lk_, k.IC, 0.30 * al, 1.2)
        for v in range(46):
            fx = 1010 + 890 * fr.rand(); fy = 622 + 58 * fr.rand() ** 0.7; h_ = (15 + 22 * (fy - 620) / 58) * fr.uniform(0.7, 1.3)
            if 1480 < fx < 1840 and fy > 612: fy = 612 + 8 * fr.rand(); h_ *= 0.5
            for w_ in range(3): yy = fy - h_ * (0.30 * w_); q_ = h_ * (0.25 - 0.06 * w_); k.fill([(fx - q_, yy), (fx + q_, yy), (fx, yy - 0.46 * h_)], np.array([0.016, 0.036, 0.050]) * (1 + 0.3 * w_), 0.95 * al)
        # the labs at the foot, and the climbs
        LX, LY = 1652, 668; math_ = w('math', 0.9, -0.9); lb = w('labs', 1.2, -0.9)
        BD = [(-150, 74, 34), (-92, 58, 52), (-30, 88, 40), (64, 66, 58), (134, 82, 36)]
        if math_ > 0:
            k.cg(LX, LY - 10, k.GO, 0.16 * math_ + 0.10 * lb, 200, 60)
            for n_, (dx, wd, ht) in enumerate(BD):
                q = k.rect(LX + dx, LY - ht, wd, ht + 14); k.fill(q, (0.020, 0.034, 0.052), math_); k.line([q[3], q[0], q[1], q[2]], k.BL, 0.35 * math_, 1.2); nx, ny = int(wd // 13), int(ht // 14)
                for a in range(nx):
                    for b in range(ny):
                        on = float(np.clip(math_ * 0.35 + lb * 1.7 - rs.rand(), 0, 1)) * (0.8 + 0.2 * math.sin(0.7 * t + 7 * rs.rand())); k.fill(k.rect(LX + dx + 5 + a * 13, LY - ht + 6 + b * 14, 7, 7), k.GO * 0.95, on * math_)
        SO = (0, 2, 3); solved = [k.w('solved', 0.9, 0.05 + 0.75 * i) for i in range(3)]; cl_ = [float(ease((tau - c['these'] + 0.2 - 0.62 * i) / 1.35)) for i in range(3)]; tips = [pk[i] for i in SO]
        for i, (px_, py_) in enumerate(tips):
            f = np.linspace(0, 1, 60); wx = (LX + (-60, 20, 90)[i]) * (1 - f) + px_ * f + (1 - f) * 34 * np.sin(f * (13 + 3 * i)) * np.sin(math.pi * np.clip(f * 1.1, 0, 1)); wy = (LY - 30) * (1 - f) + (py_ + 2) * f; k.line(np.stack([wx, wy], 1), k.GO, 1.35, 1.9, upto=cl_[i], run=((0.35 * t + 0.3 * i) % 1.4 - 0.2, 0.05, 1.2))
            if 0 < cl_[i] < 1: j = int(cl_[i] * 59); k.dots([wx[j]], [wy[j]], k.GO * 0.6 + 0.4, 90, 3.0); k.glow(wx[j], wy[j], k.GO, 0.4, 22)
            v = float(np.clip((cl_[i] - 0.96) / 0.04, 0, 1)); 
            if v > 0: k.dots([px_], [py_ - 2], k.GO * 0.5 + 0.5, 150 * v, 4.0); k.glow(px_, py_, k.GO, 0.55 * v, 34); k.segs([(px_ - 24, py_ - 2), (px_, py_ - 26)], [(px_ + 24, py_ - 2), (px_, py_ + 18)], k.GO, 0.8 * v, 1.2)
        # the hill in front, the lock, the telescope
        hx = np.linspace(940, 1920, 90); hy = 742 + 0.00022 * (hx - 1180) ** 2 + 5 * np.sin(hx * 0.03) + 3 * np.sin(hx * 0.083); hill = np.concatenate([np.stack([hx, hy], 1), [(1920, 899), (940, 899)]]); k.fill(hill, (0.010, 0.019, 0.027), al); k.line(np.stack([hx, hy], 1), k.BL, 0.35 * al, 1.6)
        gx_ = s.rnd[5000:5300]; bx = 960 + 900 * gx_[:, 0]; by = np.interp(bx, hx, hy) + 1; k.segs(np.stack([bx, by], 1), np.stack([bx + 6 * np.sin(0.9 * t + 0.02 * bx) + 5 * (gx_[:, 1] - 0.5), by - 6 - 14 * gx_[:, 2]], 1), k.BL, 0.22 * al, 0.9)
        TX_, TY_ = 1262, 640; goal = np.array([qx - 6, qy + 170]) * (1 - turn) + np.array([LX - 40, LY - 40]) * turn; d = goal - (TX_, TY_); an = math.atan2(-d[1], d[0]); an = (1 - turn) * math.atan2(-(qy + 170 - TY_), qx - 6 - TX_) + turn * math.atan2(-(LY - 34 - TY_), LX - 60 - TX_)
        for fx in (-54, 8, 60): k.fill([(TX_ - 5, TY_ + 14), (TX_ + 5, TY_ + 14), (TX_ + fx + 4, 752), (TX_ + fx - 4, 752)], (0.045, 0.070, 0.095), al); k.line([(TX_ - 4, TY_ + 14), (TX_ + fx - 3, 750)], k.BL, 0.35 * al, 1.2)
        sl = al * w('years', 1.2, 0.6) * (1 - w('not_', 0.5, -0.1)) + w('points', 0.7, 0.25) * (1 - 0.65 * w('these', 1.0)); s0 = np.array([TX_ + 150 * math.cos(an), TY_ - 150 * math.sin(an)]); s1 = goal if turn < 0.5 else np.array([LX - 175, LY - 30]); k.line([s0, s1], k.IC if turn < 0.5 else k.GO, 0.85 * sl, 1.6, dash=12)
        k.eye((0, 0, -8), (0, 0, 0), 1500, (TX_, TY_)); k.solid(2, (0, 0, 0), math.pi / 2 - 0.30, 0, 0, 0.0001, al=0)
        M = np.array([math.cos(an) * 0.94, math.sin(an) * 0.94, -0.34]); yaw = math.atan2(M[0], M[2]); pit = -math.asin(M[1] / np.linalg.norm(M)); k.solid(2, (0, 0, 0), yaw, pit, 0, 0.78, gain=1.15, al=al, enam=(0.03, 0.10, 0.18), hole=(0.10, 0.25, 0.40), pt=(3.0, 0.2, -1.5), pc=np.array([5, 3.2, 1.0]) * turn * 0.8)
        gl = w('cons', 1.0, 0.2); lx, ly = 1088, 706; k.eye((0, 0.25, -8), (0, 0.25, 0), 1500, (lx, ly)); 
        if gl > 0:
            for i, (px_, py_) in enumerate(tips + [(LX - 100, LY - 20)]):
                f = np.linspace(0, 1, 50); ex, ey = lx + 40, ly - 6; v = float(ease((tau - c['cons'] + 0.5 - 0.12 * i) / 1.3)); k.line(np.stack([px_ * (1 - f) + ex * f, py_ * (1 - f) + ey * f - 60 * np.sin(math.pi * f) * (1 - i * 0.2)], 1), k.GO, 0.65 * (1 - 0.35 * w('codes', 0.8)), 1.3, upto=v, run=((0.5 * t + 0.27 * i) % 1.3 - 0.15, 0.05, 2.0))
        lk = k.ping('locks', 0.4, 1.4); k.solid(0, (0, 0, 0), 0.32 + 0.08 * math.sin(0.3 * t), 0.02, 0, 0.62, gain=1.1 + 0.5 * lk, al=al, q=(1, 0), tex=k.curve(), glow=k.IC * (0.8 + 0.8 * lk) * (1 - gl) + k.GO * 1.8 * gl, pt=(1.5, 0.5, -1.2), pc=np.array([6, 3.8, 1.2]) * gl); k.glow(lx, ly, k.GO, 0.20 * gl, 90)
        k.lab(1700, 118, 'A QUANTUM COMPUTER', k.LIC, w('quant', 0.5, -0.1) * (1 - 0.40 * turn), 26); k.lab(1700, 154, 'THAT IS NOT BUILT YET', k.LIC, w('exist', 0.5, -1.2) * (1 - 0.40 * turn), 26)
        k.lab(LX, LY + 24, 'AI LABS, NOW', k.LGO, w('labs', 0.5, -0.7), 30); k.lab(1500, 812, 'EACH PEAK: A HARD OPEN PROBLEM. SOME REACHED. A DRAWING, NOT A COUNT', k.LGR, 0, 20); k.lab(1450, 812, 'PEAKS = HARD OPEN PROBLEMS (A DRAWING, NOT A COUNT)', k.LGR, w('hard', 0.6) * (1 - w('cons', 0.5, -0.5)), 25); k.lab(1450, 812, 'THE STATEMENT’S WORDS, NOT A SHOWN RESULT', k.LGO, w('cons', 0.5, 0.0), 29)
        return k.done(1010, 70, 1900, 760, k.BL, 0.3)

    def k_emptycases(s, cfg, u, tau, t):
        """A walk along a museum at night. Three cases, each under its lamp, each with nothing in it. A line on the wall that has not moved. A closed door with light round it and people outside. Then, further on, three locks that still wear their old tags."""
        k = s._W31(s, cfg, u, tau, t, (0, 50, 996, 880)); c = k.cue; w = k.w; T_ = c; F0 = 900
        g = k.flow([(-1, -0.2, 1.6), (0, -0.05, 1.6), (T_['pub'], 0.12, 1.5), (T_['pub'] + 0.35, 0.20, 1.5), (T_['broken'] + 0.65, 2.02, 1.5), (T_['shown'] + 0.35, 2.16, 1.45), (T_['name'] - 0.3, 3.25, 1.0), (T_['name'], 3.20, 0.85), (T_['labs'] - 0.1, 1.75, -0.38), (T_['agen'] + 1.0, 1.82, -0.32), (T_['view'] + 0.55, 7.35, 2.0), (T_['threat'], 7.75, 2.15), (T_['nobody'] + 0.3, 13.35, 0.8), (T_['world'], 13.6, 1.0), (T_['trust'], 15.6, 0.9), (T_['analyst'] + 0.6, 20.75, 1.35), (T_['old'], 20.95, 1.5), (40, 21.0, 1.55)])
        ex, ez = float(g[0]), float(g[1]); k.eye((ex, 0.0, ez), (ex, 0.0, ez + 1), F0, (486, 440)); ZW, ZF, FL = 7.0, 4.7, -1.62; pr = lambda P: k.pr(np.asarray(P, 'float32'))[0]; al = min(1, tau / 0.8)
        yw = pr((ex, FL, ZW))[1]; Y = np.arange(1080, dtype='float32') + 0.5; up = np.clip((yw - Y) / 700, 0, 1); wl = (0.050 - 0.026 * up) * (Y < yw) + (Y >= yw) * 0.050 * np.exp(-(Y - yw) / 130); k.C[:, :1000] += (wl[:, None, None] * np.array([0.42, 0.78, 1.10], 'float32')) * al
        for i in range(int((ex - 6) // 2.35), int((ex + 8) // 2.35) + 1):          # panels on the wall and the lines of the floor, so the walk is felt
            X = i * 2.35 + 1.1; a, b = pr((X, FL + 0.18, ZW)), pr((X, 2.6, ZW)); k.line([a, b], k.BL, 0.16 * al, 1.6); a, b = pr((X, FL, ZW)), pr((X, FL, max(ez + 1.2, 2.2))); k.line([a, b], k.BL, 0.08 * al, 1.3)
        k.line([(0, yw), (1000, yw)], k.BL, 0.30 * al, 1.8); a = pr((ex, FL + 0.18, ZW))[1]; k.line([(0, a), (1000, a)], k.BL, 0.14 * al, 1.2)
        def lamp(X, Z, on, col, wide=0.62, top=2.05, b=1.0):
            if on < 0.01: return
            q = pr([(X - 0.10, top, Z), (X + 0.10, top, Z), (X + wide, FL + 1.0, Z), (X - wide, FL + 1.0, Z)]); x0, x1, y0, y1 = int(max(0, q[:, 0].min())), int(min(1000, q[:, 0].max() + 1)), int(max(0, q[0, 1])), int(min(890, q[2, 1]))
            if x1 <= x0 or y1 <= y0: return
            yy, xx = np.mgrid[y0:y1, x0:x1].astype('float32'); f = (yy - q[0, 1]) / max(1, q[2, 1] - q[0, 1]); hf = (q[1, 0] - q[0, 0]) / 2 * (1 - f) + (q[2, 0] - q[3, 0]) / 2 * f; cxm = (q[0, 0] + q[1, 0]) / 2; k.C[y0:y1, x0:x1] += (np.clip((1 - np.abs(xx - cxm) / hf) * 3.0, 0, 1) ** 1.3 * (0.17 - 0.10 * f) * on * b)[..., None] * np.asarray(col, 'float32'); k.fill(pr([(X - 0.14, top + 0.13, Z), (X + 0.14, top + 0.13, Z), (X + 0.10, top, Z), (X - 0.10, top, Z)]), np.array([0.55, 0.62, 0.66]) * (0.25 + on), al)
        # three cases with nothing in them
        CS = (('The method', 'NOT PUBLISHED', 'method', 'pub'), ('A broken key', 'NOT SHOWN', 'broken', 'shown'), ('The labs’ names', 'NOT NAMED', 'name', 'labs'))
        for i, (nm, no, k0, k1) in enumerate(CS):
            X = i * 1.75; on = w(k0, 0.5, -0.25); hw, d_, y0, y1 = 0.62, 0.42, FL, -0.55
            if abs(pr((X, 0, ZF))[0] - 486) > 900: continue
            lamp(X, ZF, on, (1.0, 0.94, 0.80)); P = lambda x, y, z: (X + x, y, ZF + z); base = 0.45 + 0.75 * on
            k.fill(pr([P(-hw, y1, -d_), P(hw, y1, -d_), P(hw, y1, d_), P(-hw, y1, d_)]), np.array([0.10, 0.135, 0.165]) * (0.5 + 2.2 * on), al); k.fill(pr([P(-hw, y1, -d_), P(hw, y1, -d_), P(hw, y0, -d_), P(-hw, y0, -d_)]), np.array([0.034, 0.052, 0.072]) * base, al); sd = 1 if ex > X else -1
            if abs(ex - X) > hw: k.fill(pr([P(sd * hw, y1, -d_), P(sd * hw, y1, d_), P(sd * hw, y0, d_), P(sd * hw, y0, -d_)]), np.array([0.020, 0.032, 0.046]) * base, al)
            q = pr([P(-hw * 0.86, y1 - 0.16, -d_), P(hw * 0.86, y1 - 0.16, -d_), P(hw * 0.86, y1 - 0.50, -d_), P(-hw * 0.86, y1 - 0.50, -d_)]); k.fill(q, np.array([0.30, 0.34, 0.36]) * (0.30 + 0.75 * on), al); m = k.type_([('serif', nm)], 60); r_ = (q[1, 0] - q[0, 0]) * 0.90; h_ = r_ * m.shape[0] / m.shape[1]; h_ = min(h_, (q[2, 1] - q[1, 1]) * 1.1); r2 = h_ * m.shape[1] / m.shape[0]; cq = q.mean(0); k.lay(m, k.rect(cq[0] - r2 / 2, cq[1] - h_ * 0.49, r2, h_), (0, 0, 0), 0, 0.97 * al)
            top = 0.92; B = [P(a, y, z) for y in (y1, top) for a, z in ((-hw, -d_), (hw, -d_), (hw, d_), (-hw, d_))]; B = pr(B)
            for a, b in ((4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7), (0, 1), (1, 2), (2, 3), (3, 0)): k.line([B[a], B[b]], k.IC, (0.35 + 0.65 * on) * al * (1.0 if a in (0, 1, 4, 5) and b in (0, 1, 4, 5) else 0.5), 1.7)
            sh = pr([P(-hw * 0.7, top - 0.05, -d_), P(-hw * 0.35, top - 0.05, -d_), P(-hw * 0.75, y1 + 0.1, -d_), P(-hw * 0.92, y1 + 0.1, -d_)]); k.C *= 1; cs = pr([P(-0.17, y1 + 0.01, 0), P(0.17, y1 + 0.01, 0)]); k.line([(cs[:, 0].mean() + 0.5 * (cs[1, 0] - cs[0, 0]) * math.cos(v), cs[0, 1] + 0.12 * (cs[1, 0] - cs[0, 0]) * math.sin(v)) for v in np.linspace(0, 6.3, 40)], k.LWH, 0.9 * on * al, 1.6)          # the empty stand: a ring where the thing would be
            r = s.rnd[6000 + 60 * i:6060 + 60 * i]; dp = pr(np.stack([X + (r[:, 0] - 0.5) * hw * 1.7, y1 + 0.1 + 1.3 * ((r[:, 1] + 0.02 * t) % 1), ZF + 0 * r[:, 0]], 1)); k.dots(dp[:, 0], dp[:, 1], k.WARM if hasattr(k, 'WARM') else k.LGO, 2.2 * on * r[:, 2], 1.0)
            mt = pr(P(0, 0.46, -d_)); sz = int(round(np.clip(36 * F0 / (ZF - ez) / 280, 30, 36))); hw_ = 0.30 * sz * len(no); vis = float(np.clip((mt[0] + 40) / 70, 0, 1) * np.clip((960 - mt[0]) / 70, 0, 1)); k.lab(float(np.clip(mt[0], 46 + hw_, 966 - hw_)), mt[1], no, k.LCO, w(k1, 0.35, (-1.0, -0.85, -1.1)[i]) * al * vis, sz)
        # the line that has not moved
        X = 7.6; on = w('view', 1.0, -1.2)
        if on > 0 and ex > 3 and ex < 13:
            q = pr([(X - 1.75, 1.0, ZW - 0.02), (X + 1.75, 1.0, ZW - 0.02), (X + 1.75, -0.72, ZW - 0.02), (X - 1.75, -0.72, ZW - 0.02)]); lamp(X, ZW - 0.4, on, (0.8, 0.95, 1.0), 1.6, 2.0, 0.6); k.fill(q + np.array([(-9, -9), (9, -9), (9, 9), (-9, 9)]), (0.14, 0.19, 0.23), on); k.fill(q, (0.016, 0.032, 0.046), on); M = k.hom(350, 172, q)
            for gx_ in range(0, 351, 25): k.segs(k.at(M, [(gx_, 0)]), k.at(M, [(gx_, 172)]), k.BL, 0.13 * on, 1.0)
            for gy in range(0, 173, 24): k.segs(k.at(M, [(0, gy + 2)]), k.at(M, [(350, gy + 2)]), k.BL, 0.13 * on, 1.0)
            v = float(ease((tau - c['view']) / (c['dec'] - c['view']))); L = k.at(M, [(36, 84), (314, 84)]); k.line(L, k.TE, 1.7 * on, 4.0, upto=v); nb = L[0] * (1 - v) + L[1] * v; k.glow(nb[0], nb[1], k.TE, 0.35 * on, 26); k.dots([L[0][0]], [L[0][1]], k.TE, 90 * on, 4.0); k.dots([nb[0]], [nb[1]], k.TE * 0.6 + 0.4, 110 * on, 4.0)
            a = k.at(M, [(36, 100), (314, 100), (175, 20)]); k.lab(a[0][0] + 14, a[0][1], '2 DEC', k.LTE, on, 34); k.lab(a[1][0] - 14, a[1][1], '30 DEC', k.LTE, w('chg', 0.5) * on, 34); k.lab(a[2][0], a[2][1], 'THEIR VIEW: UNCHANGED', k.LTE, w('chg', 0.5) * on, 36); f_ = pr((X, -0.72, ZW)); k.lab(f_[0], f_[1] + 34, 'NO IMMEDIATE, WIDESPREAD THREAT', k.LIC, w('immed', 0.6) * (1 - w('nobody', 0.4, -1.2)), 34)
        # the closed door
        X = 13.6; on = w('nobody', 1.2, -1.2)
        if on > 0 and 8 < ex < 19:
            q = pr([(X - 1.05, 1.45, ZW), (X + 1.05, 1.45, ZW), (X + 1.05, FL, ZW), (X - 1.05, FL, ZW)]); m = q.mean(0); fl = 0.94 + 0.06 * math.sin(2.1 * t); k.cg(m[0], m[1], k.GO, 0.30 * on * fl, 150, 210); k.cg(m[0], q[2, 1] + 16, k.GO, 0.42 * on * fl, 170, 22); k.fill(q + np.array([(-7, -7), (7, -7), (7, 0), (-7, 0)]), k.GO * 1.1, on); hx_ = (q[0, 0] + q[1, 0]) / 2
            for a, b in ((q[0, 0], hx_ - 2.5), (hx_ + 2.5, q[1, 0])):
                k.fill(k.rect(a, q[0, 1], b - a, q[2, 1] - q[0, 1] - 5), (0.026, 0.044, 0.064), on); wd = b - a
                for yy_ in (0.06, 0.52): k.line(np.concatenate([k.rect(a + 0.15 * wd, q[0, 1] + yy_ * (q[2, 1] - q[0, 1]), 0.70 * wd, 0.38 * (q[2, 1] - q[0, 1])), [(a + 0.15 * wd, q[0, 1] + yy_ * (q[2, 1] - q[0, 1]))]]), k.BL, 0.35 * on, 1.4)
            k.dots([hx_ - 15, hx_ + 15], [m[1] + 22] * 2, k.GO, 60 * on, 3.0); k.lab(m[0], q[0, 1] - 48, 'THE MATHEMATICS', k.LGO, on, 32)
        # three locks further on, with their old tags
        for i, (nm, ky) in enumerate((('BRITAIN', 'brit'), ('CANADA', 'can'), ('THE EU', 'eu'))):
            X = 19.35 + 1.62 * i; on = w(ky, 0.6, -0.35); dimv = w('analyst', 1.0, -0.8)
            if ex < 15: continue
            lamp(X, 6.4, 0.35 * dimv + 0.65 * on, (0.85, 0.95, 1.0), 0.66, 2.0, 0.8); a, b = pr((X - 0.02, 0.98, 6.4)), pr((X, 0.80, 6.4)); k.line([a, b], k.LWH, 0.8 * dimv, 3.0); k.solid(0, (X, -0.02, 6.4), 0.25 * math.sin(0.5 * t + i) * 0.4 + 0.12, 0, 0, 0.88, gain=0.45 + 0.75 * on, al=dimv, hole=(0.05, 0.14, 0.22)); S_ = F0 * 0.88 / (6.4 - ez); hk = pr((X + 0.22, 0.50, 6.2)); sw = 0.03 * math.sin(0.9 * t + 2 * i); k.tag(hk[0], hk[1] + 0.14 * S_, 0.74 * S_, (('OLD', 80), ('DATE', 80)), -0.04 + sw, w(ky, 0.4, -0.1), 'old', gain=1.0 + 0.4 * k.ping('old', 0.4, 1.0), string=hk); f_ = pr((X, -0.60, 6.4)); k.lab(f_[0], f_[1] + 14, nm, k.LIC, on, 32)
        k.lab(486, 790, 'KEPT SO FAR, ONE ANALYST REPORTS', k.LIC, w('kept', 0.5, -0.2), 34)
        # the people: they stand outside the door, then walk on
        wk = float(np.clip((tau - c['world'] - 0.4) / 5.5, 0, 1)); pa = w('nobody', 1.0, -1.0)
        if pa > 0 and ex > 9:
            for i, (dx, z, hs, ph) in enumerate(((-1.62, 5.3, 0.97, 0.1), (-0.85, 5.0, 0.90, 1.9), (0.0, 5.4, 0.99, 3.1), (0.80, 5.0, 0.86, 4.4), (1.62, 5.35, 0.94, 5.2))):
                q_ = tau - c['world'] - 0.15 - 0.18 * (4 - i); st = float(np.clip(q_ / 0.7, 0, 1) * np.clip((4.3 - q_) / 0.8, 0, 1)); X = 13.6 + dx + 2.5 * float(ease(q_ / 4.0)); f_, z_ = k.pr((X, FL, z)); H = 1.72 * hs * F0 / z_; x, y = f_[0], f_[1]; bob = 0.012 * H * abs(math.sin(4.2 * tau + ph)) * st; stp = 0.13 * H * math.sin(4.2 * tau + ph) * st
                if x < -150 or x > 1150: continue
                body = np.array([0.012, 0.020, 0.030]); y -= bob; leg = 0.050 * H
                for sg in (-1, 1): hp = x + sg * 0.034 * H * (1 - 0.6 * st); ft = x + sg * (stp + 0.046 * H * (1 - st)); kn = 0.5 * (hp + ft) + 0.02 * H * st; k.fill([(hp - 0.036 * H, y - 0.52 * H), (hp + 0.036 * H, y - 0.52 * H), (kn + 0.028 * H, y - 0.26 * H), (ft + 0.022 * H, y + bob), (ft + 0.050 * H * st + 0.022 * H, y + bob + 2), (ft - 0.022 * H, y + bob + 2), (kn - 0.028 * H, y - 0.26 * H)], body, pa)
                sh_ = 0.135 * H * (1 - 0.32 * st); tor = [(x - sh_ * 0.45, y - 0.845 * H), (x + sh_ * 0.45, y - 0.845 * H), (x + sh_, y - 0.79 * H), (x + sh_ * 1.10, y - 0.55 * H), (x + sh_ * 0.72, y - 0.46 * H), (x - sh_ * 0.72, y - 0.46 * H), (x - sh_ * 1.10, y - 0.55 * H), (x - sh_, y - 0.79 * H)]; k.fill(tor, body, pa); a = np.linspace(0, 6.283, 30); hd = np.stack([x + 0.052 * H * np.cos(a), y - 0.925 * H + 0.066 * H * np.sin(a)], 1); k.fill(hd, body, pa); near = math.exp(-((X - 13.6) / 1.9) ** 2); rc = k.GO * near + k.IC * 0.6 * (1 - near); k.line(hd[15:30], rc, 0.65 * pa, 1.6); k.line([tor[7], tor[0]], rc, 0.6 * pa, 1.6); k.line([tor[1], tor[2], tor[3]], rc, 0.5 * pa, 1.6); k.line([tor[7], tor[6]], rc, 0.4 * pa, 1.4)
        k.lab(486, 818, 'OUTSIDE', k.LGR, w('outside', 0.5) * (1 - w('world', 0.5, 0.2)), 32); k.keep(96, 262, 78, 122); return k.done(10, 80, 980, 850, k.BL, 0.3)

    def k_mastercabinet(s, cfg, u, tau, t):
        """Threads from many connections lean on one small cabinet. It is opened: 115 keys on hooks, counted. Three are lifted out to a rail; the other 112 close ranks, sixteen by seven, in their three kinds; a third shelf has hooks and no keys. Then every key turns away, one after another."""
        k = s._W31(s, cfg, u, tau, t, (988, 50, 1920, 880)); k.ef = 24; c = k.cue; w = k.w; X0 = 1452; Y0 = 452; rs = np.random.RandomState(115)
        op = float(ease((tau - c['opened'] + 0.2) / 1.7)); gr = float(ease((tau - c['opened'] + 0.5) / 1.9)); W_, H_ = 270 + 576 * gr, 340 + 428 * gr; x0, y0 = X0 - W_ / 2, Y0 - H_ / 2; al = min(1, tau / 0.7)
        # the threads
        th = 1 - gr
        if th > 0.01:
            for i in range(34):
                a = 2 * math.pi * (i + 0.5 * rs.rand()) / 34; R_ = 0.90 + 0.16 * rs.rand(); ex, ey = X0 + 432 * R_ * math.cos(a), Y0 + 372 * R_ * math.sin(a); v = float(ease((tau - c['every'] - 0.05 * ((i * 13) % 34)) / 1.3)); ix, iy = X0 + 0.47 * W_ * np.clip(1.5 * math.cos(a), -1, 1), Y0 + 0.47 * H_ * np.clip(1.5 * math.sin(a), -1, 1)
                if v <= 0: continue
                f = np.linspace(0, 1, 24); q = np.stack([ex + (ix - ex) * f, ey + (iy - ey) * f + 26 * np.sin(math.pi * f) * (1 if ey < Y0 + 60 else -0.5)], 1); k.line(q, k.BL, 0.62 * th * al, 1.3, upto=v, run=((0.42 * t + 0.31 * i) % 1.5 - 0.2, 0.05, 3.0)); sz = 15; k.put(k.small('wn', k.pane('mini', 120, 84, lambda d, z: (d.rounded_rectangle([12 * z, 12 * z, 108 * z, 26 * z], radius=6 * z, fill=255), k.print_(d, z, rs, 12, 42, 96, 3, 13, 5, 0.6, 180)), 9, rim=1.0), 44, 1.1), k.rect(ex - 24, ey - 17, 48, 34), 1.5 * th, v * th)
            ln = k.ping('leans', 0.4, 1.4) + 0.6 * k.ping('trusts', 0.4, 1.0); k.cg(X0, Y0, k.BL, (0.12 + 0.22 * ln) * th * al, 230, 260)
        # the cabinet: its back, its frame, its two doors
        bx = k.rect(x0, y0, W_, H_); k.shade(bx, 0.5 * al, 6, 14); key = 'cabk'
        if key not in k.T: n1 = cv2.resize(k.noise(512, 512, 20, 51), (430, 390)); yy = np.linspace(0, 1, 390)[:, None]; k.T[key] = np.dstack([np.array([0.026, 0.050, 0.074])[None, None] * ((1.25 - 0.5 * yy) * (0.75 + 0.5 * n1))[..., None], np.ones((390, 430))]).astype('float32')
        k.put(k.T[key], bx, 1.0, al); fr_ = 10 + 6 * gr
        for a, b_, wd, hg in ((x0 - fr_, y0 - fr_, W_ + 2 * fr_, fr_), (x0 - fr_, y0 + H_, W_ + 2 * fr_, fr_), (x0 - fr_, y0, fr_, H_), (x0 + W_, y0, fr_, H_)): k.fill(k.rect(a, b_, wd, hg), (0.050, 0.095, 0.135), al)
        k.line(np.concatenate([k.rect(x0 - fr_, y0 - fr_, W_ + 2 * fr_, H_ + 2 * fr_), [(x0 - fr_, y0 - fr_)]]), k.BL, 0.60 * al, 1.5); k.line(np.concatenate([bx, bx[:1]]), k.BL, 0.35 * al, 1.2)
        # the keys: 76 RSA, 35 on P-384, 1 on P-521, and 3 on the small curve, mixed as a list would mix them
        kd = np.array([0] * 76 + [1] * 35 + [2] + [3] * 3)[rs.permutation(115)]; assert [(kd == q).sum() for q in range(4)] == [76, 35, 1, 3]; rk = np.zeros(115, int); o = np.argsort(kd, kind='stable'); rk[o] = np.arange(115)
        ST = [(0.66, 0.74, 0.82), (0.30, 0.66, 1.0), (0.22, 0.95, 0.78), (1.0, 0.42, 0.28)]
        for q in range(4): k.sprite('key%d' % q, 1, 0.32, 150, 320, up=0.0, size=0.98, steel=ST[q], enam=ST[q], win=1.6, strip=1.6, amb=1.6)
        sep = float(ease((tau - c['three'] - 0.55) / 1.2)); cl_ = float(ease((tau - c['three'] - 0.75) / 1.5)); lit2 = w('h112', 0.8, -0.2); cnt = float(np.clip((tau - c['hund'] + 0.1) / (c['n115'] - c['hund'] + 0.1), 0, 1)) * 115; show = float(np.clip((op - 0.25) / 0.75, 0, 1)); card = w('guessed', 0.8, -0.4)
        if gr > 0.3 and show > 0:
            sx, sy = W_ / 846, H_ / 768; cw = 826 / 13.0; rr = 1.0
            for i in range(115):
                r_, q_ = divmod(i, 13); xa = x0 + (10 + cw * (q_ + 0.5)) * sx; ya = y0 + (56 + 81.5 * r_) * sy; j = rk[i]
                if kd[i] == 3: e = sep; xb, yb = X0 - 172 + 0 + 172 * (j - 112), 142.0; s1 = 1.55
                else: e = cl_; r2, q2 = divmod(j, 16); xb, yb = x0 + 10 + 826 / 16.0 * (q2 + 0.5), 306 + 60.5 * r2; s1 = 0.80
                x, y = xa * (1 - e) + xb * e, ya * (1 - e) + yb * e - 26 * math.sin(math.pi * e) * (kd[i] == 3); sc_ = sy * (1 + (s1 - 1) * e); hh = 74 * sc_; on = float(np.clip(cnt - i, 0, 1)); fl = math.exp(-max(0, cnt - i) / 3.5) * (cnt < 115) * (on > 0); g = (0.34 + 0.70 * on) * show
                if kd[i] == 3: hot = w('three', 0.6, -0.2); g *= 1 + 0.5 * hot
                else: hot = 0; g *= 1 - 0.55 * w('three', 0.6, -0.1) * (1 - lit2)
                if kd[i] != 3:                                 # 'which are next in line': the light goes over the three kinds in turn
                    gp = k.ping(('rsa', 'bigger', 'next')[kd[i]], 0.25, 0.8) + (1.0 * math.exp(-((j - (tau - c['next']) / 1.25 * 112) / 9.0) ** 2) if 0 < tau - c['next'] < 1.6 else 0); g *= 1 + 0.75 * gp; (k.glow(x, y, k.LWH, 0.16 * gp, 22, 30) if gp > 0.1 else None)
                uy = 100 + 640 * (tau - c['under']) / 1.7; ud = math.exp(-((y - uy) / 34) ** 2) * (c['under'] < tau < c['under'] + 1.75); g *= 1 + 0.9 * ud
                sw = 0.05 * math.sin(1.4 * t + i * 1.7) + 0.35 * fl; rp = float(np.clip((tau - c['every2'] + 0.1 - 0.0165 * (j if kd[i] != 3 else j - 112)) / 0.5, 0, 1)); sq = abs(math.cos(math.pi * 0.5 * rp)) if rp < 1 else 0.0
                k.dots([x], [y - 0.44 * hh], k.LWH, 7 * show, 1.4)
                if rp < 1: k.stamp(('spr', 'key%d' % (kd[i] if (kd[i] != 3 or hot > 0.3) and (lit2 > 0.3 or kd[i] == 3) else 0)), x, y, hh * 150 / 320 * max(0.06, sq), hh, (1.5 + 0.8 * fl) * g, show, sw)
                if rp > 0:                                     # what is left: its outline, waiting for the key that will replace it
                    a_ = min(1.0, rp * 2) * (1 - 0.45 * card); yk = y - 0.22 * hh; rk_ = 0.115 * hh; v = np.linspace(0, 6.283, 16); k.line(np.stack([x + rk_ * np.cos(v), yk + rk_ * np.sin(v)], 1), k.CO if kd[i] == 3 else k.IC, 0.75 * a_, 1.3); k.line([(x, yk + rk_), (x, y + 0.36 * hh)], k.CO if kd[i] == 3 else k.IC, 0.75 * a_, 1.3); k.line([(x, y + 0.34 * hh), (x + 0.09 * hh, y + 0.34 * hh)], k.CO if kd[i] == 3 else k.IC, 0.75 * a_, 1.3)
                if kd[i] == 3 and hot > 0: k.glow(x, y, k.CO, 0.22 * hot * (1 - rp), 34, 50)
                if fl > 0.05: k.glow(x, y, k.IC, 0.35 * fl, 26, 36)
        k.lab(X0, 846 - 6, '%d' % round(cnt), k.LIC, 0, 24); nl = w('hund', 0.3, -0.1) * (1 - w('three', 0.4, -0.35))
        if nl > 0: k.fill(k.rect(X0 + 246, 758, 166, 68), (0.016, 0.034, 0.052), 0.88 * nl); k.lab(X0 + 329, 762, '%d' % round(cnt), k.LWH, nl, 58)
        a = sep
        if a > 0: k.line([(x0 + 14, 206), (x0 + W_ - 14, 206)], k.CO, 0.45 * a, 1.5); k.lab(X0 + 318, 112, '3', k.LCO, a, 62); k.lab(X0 - 322, 112, 'SMALL', k.LCO, w('curve', 0.4, -0.7), 30); k.lab(X0 - 322, 148, 'CURVE', k.LCO, w('curve', 0.4, -0.7), 30)
        a = cl_ * w('n112', 0.4, -0.35); k.lab(X0, 212, '112', k.LIC, a, 50); k.lab(X0 - 250, 712, '76 RSA', k.LWH, w('rsa', 0.4, -0.1), 28); k.lab(X0 + 20, 712, '35 ON P-384', k.LIC, w('bigger', 0.4, -0.1), 28); k.lab(X0 + 290, 712, '1 ON P-521', k.LTE, w('bigger', 0.4, 0.25), 28)
        a = w('new', 0.7, -0.1)
        if a > 0:
            k.line([(x0 + 14, 756), (x0 + W_ - 14, 756)], k.TE, 0.5 * a, 1.5); z = w('zero', 0.35, -0.15); k.cg(X0, 800, k.TE, 0.06 * a + 0.08 * k.ping('zero', 0.2, 1.2), 380, 30)
            hh_ = (tau - c['safe'] + 0.1) / (c['zero'] - 0.25 - c['safe'] + 0.1) * 8.6; hop = float(np.clip(hh_, 0, 8)); sx_ = X0 - 80 + 42 * (math.floor(hop) + float(ease((hop % 1) * 1.6))); sy_ = 790 - 20 * math.sin(math.pi * min(1.0, (hop % 1) * 1.6)); sa_ = float(np.clip((hh_ + 0.5) * 2, 0, 1) * np.clip((9.2 - hh_) * 1.6, 0, 1)) * a
            if sa_ > 0: v = np.linspace(0, 6.283, 22); k.line(np.stack([sx_ + 8 * np.cos(v), sy_ + 8 * np.sin(v)], 1), k.LWH, 1.6 * sa_, 2.0, dash=5); k.line([(sx_, sy_ + 8), (sx_, sy_ + 34)], k.LWH, 1.6 * sa_, 2.0, dash=5); k.line([(sx_, sy_ + 32), (sx_ + 8, sy_ + 32)], k.LWH, 1.5 * sa_, 2.0); k.glow(sx_, sy_ + 10, k.TE, 0.5 * sa_, 28)          # the outline of a key, tried on each hook: there is none to hang
            for i in range(9): hx = X0 - 90 + 42 * i; k.line([(hx, 766), (hx, 790), (hx + 5, 799), (hx + 14, 801), (hx + 21, 794)], k.TE, 1.2 * a, 2.6)
            k.lab(X0 - 270, 782, 'QUANTUM-SAFE', k.LTE, w('safe', 0.4, -0.1), 32); k.lab(X0 + 330, 766, '0', k.LTE, z, 62)
        if c['under'] < tau < c['under'] + 1.75: uy = 100 + 640 * (tau - c['under']) / 1.7; k.line([(x0 + 10, uy), (x0 + W_ - 10, uy)], k.CO, 1.3 * math.sin(math.pi * (tau - c['under']) / 1.75), 2.4); k.seg8((x0 + 20, uy), (x0 + W_ - 20, uy), k.CO, 0.16 * math.sin(math.pi * (tau - c['under']) / 1.75), 22)
        # the doors, over the keys until they have swung
        if op < 1:
            hw = W_ / 2; an = 1.95 * op; dz = math.sin(an) * hw; ps = 1 + dz / 1500 * 1.0; dx = math.cos(an) * hw
            for sd in (-1, 1):
                h0 = X0 + sd * hw; e0 = h0 - sd * dx * (1 + dz / 1600); yt, yb_ = Y0 - H_ / 2 * (1 + dz / 1300), Y0 + H_ / 2 * (1 + dz / 1300); q = np.array([(h0, Y0 - H_ / 2), (e0, yt), (e0, yb_), (h0, Y0 + H_ / 2)], 'float32'); sh = 0.55 + 0.6 * abs(math.cos(an)); fd = al * (1 - float(np.clip((op - 0.72) / 0.28, 0, 1))); k.fill(q, np.array([0.036, 0.086, 0.150]) * sh, fd); k.line(np.concatenate([q, q[:1]]), k.BL, 0.75 * fd, 1.5); M = k.hom(100, 200, q)
                for yy_ in (12, 106): k.line(k.at(M, [(14, yy_), (86, yy_), (86, yy_ + 82), (14, yy_ + 82), (14, yy_)]), k.BL, 0.35 * fd, 1.3)
                kn = k.at(M, [(92, 100)])[0]; k.dots([kn[0]], [kn[1]], k.LGO, 90 * fd, 3.2)
            k.lab(X0, Y0 + H_ / 2 + 26, 'THE TRUSTED LIST', k.LIC, w('short', 0.6) * (1 - op) * (gr < 0.3), 30)
        # a guess, written first
        if card > 0:
            e = k.sp(card); y = 470 + 300 * (1 - e); q = k.q3(X0, y, 470, 262, rol=-0.03, yaw=0.05 * math.sin(0.5 * t)); k.shade(q, 0.7 * card, 8, 18); k.put(k.paper('guess', 470, 262, lambda d, z: (k.row(d, z, 40, 84, [('serif', 'My guess,')], 52), k.row(d, z, 40, 142, [('serif', 'written first')], 52), k.print_(d, z, np.random.RandomState(3), 40, 182, 250, 2, 24, 8, 0.7, 170)), 77, 1.0, (0.225, 0.29, 0.365)), q, 1.1, card); M = k.hom(470, 262, q); v = w('held', 0.45, -0.1); k.line(k.at(M, [(322, 156), (362, 206), (436, 88)]), k.TE, 2.4 * v, 8.0, upto=v); k.glow(*k.at(M, [(376, 150)])[0], k.TE, 0.35 * v, 60)
        return k.done(1010, 60, 1900, 850, k.BL, 0.3)

    def k_twoglobes(s, cfg, u, tau, t):
        """Two crystal balls go round each other: two worlds that may be, neither of them shown as so. In one a line of gold runs through a foundation; in the other the hands of the great clock move while a curtain hangs over the reason. Then both draw back, and the closed folder is what is left to watch."""
        k = s._W31(s, cfg, u, tau, t, (0, 50, 996, 880)); c = k.cue; w = k.w; al = min(1, tau / 0.9)
        A = k.flow([(-1, 276, 430, 168), (0, 276, 430, 172), (c['either'], 276, 440, 182), (c['first'], 300, 440, 186), (c['if1'] + 1.1, 372, 424, 280), (c['y80'], 378, 424, 286), (c['if2'] + 1.3, 126, 620, 90), (c['see'], 126, 620, 90), (c['brow'] + 0.9, 250, 300, 134), (c['so2'] + 1.0, 236, 268, 114), (39, 236, 268, 114)]); B = k.flow([(-1, 712, 430, 168), (0, 712, 430, 172), (c['either'], 712, 440, 182), (c['first'], 716, 440, 186), (c['if1'] + 1.1, 838, 236, 104), (c['y80'], 838, 236, 104), (c['if2'] + 1.3, 570, 424, 280), (c['see'], 564, 424, 286), (c['brow'] + 0.9, 734, 300, 134), (c['so2'] + 1.0, 748, 268, 114), (39, 748, 268, 114)])
        fA = w('if1', 0.9) * (1 - w('if2', 1.0)); fB = w('if2', 0.9) * (1 - w('brow', 0.9)); ei = w('either', 0.5) * (1 - w('if1', 0.8)); cs_ = np.linspace(c['crack'] - 0.1, c['found'] + 0.25, 4); crk = float(sum(ease((tau - v_) / 0.42) for v_ in cs_) / 4); mv = float(ease((tau - c['moved'] + 0.1) / (c['table'] - c['moved']))); cur = w('results', 1.4, -0.3)
        def worldA(x, y, z):                                   # the web's towers on courses of old stone
            k.C[int(max(0, y - 235 * z)):int(min(896, y + 235 * z)), int(max(0, x - 235 * z)):int(min(1920, x + 235 * z))] += np.array([0.012, 0.030, 0.050], 'float32'); k.cg(x, y + 10 * z, k.BL, 0.16, 190 * z, 50 * z); r3 = np.random.RandomState(6); hs = [70, 118, 84, 150, 104, 176, 96, 132, 74, 100, 60]
            for i, h in enumerate(hs):
                xx = x + (-176 + 33 * i) * z; q = k.rect(xx, y + (18 - h) * z, 28 * z, h * z); k.fill(q, (0.030, 0.070, 0.115), 1.0); k.line([q[0], q[1]], k.IC, 0.6, 1.2); k.line([q[0], q[3]], k.IC, 0.25, 1.0)
                for a in range(3):
                    for b in range(int(h // 14)):
                        if r3.rand() < 0.62: k.fill(k.rect(xx + (4 + 8 * a) * z, y + (24 - h + 14 * b) * z, 4.6 * z, 7 * z), k.IC * (0.35 + 0.35 * math.sin(0.6 * t + 9 * r3.rand()) ** 2), 1.0)
            r3 = np.random.RandomState(8)
            for r_ in range(4):
                q_ = -220.0
                while q_ < 215: wd = r3.uniform(56, 92); sh = r3.uniform(0.8, 1.25); k.fill(k.rect(x + q_ * z, y + (20 + 40 * r_) * z, (wd - 3) * z, 37 * z), np.array([0.105, 0.135, 0.165]) * sh * (1.05 - 0.17 * r_), 1.0); k.line([(x + q_ * z, y + (20 + 40 * r_) * z), (x + (q_ + wd - 3) * z, y + (20 + 40 * r_) * z)], k.LWH, 0.32, 1.0); q_ += wd
            y8 = w('trusted', 0.8) * float(np.clip(fA * 1.3, 0, 1))
            if y8 > 0:
                k.fill(k.rect(x - 196 * z, y + 63 * z, 236 * z, 74 * z), (0.042, 0.060, 0.078), 0.94 * y8)
                for tx, yy, ww in (('trusted since', 62, 214), ('the 1980s', 99, 156)): m = k.type_([('serif', tx)], 60, 1); k.lay(m, k.rect(x - 78 * z - ww * z / 2, y + (yy - 3) * z, ww * z, ww * z * m.shape[0] / m.shape[1]), k.LWH, 1.15 * y8)
            if crk > 0:
                L = np.array([(74, 20), (81, 31), (71, 45), (76, 60), (64, 71), (71, 86), (60, 100), (66, 113), (55, 126), (60, 140), (50, 153), (54, 178)], 'float32') * z + (x, y); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; f = np.linspace(0, 1, 140); f = f[f <= crk]; P_ = np.stack([np.interp(f * d_[-1], d_, L[:, v]) for v in (0, 1)], 1); wd = z * (3.6 * (1 - 0.55 * f) * np.clip((crk - f) / 0.10, 0.12, 1) + 0.5); k.cg(x + 64 * z, y + (20 + 78 * crk) * z, k.GO, 0.10 * crk, 30 * z, (24 + 50 * crk) * z)
                if len(P_) > 2:                                # an open seam: dark in its heart, with gold only on its two lips
                    A_, B_ = P_ - np.stack([wd, 0 * wd], 1), P_ + np.stack([wd, 0 * wd], 1); k.line(A_, k.GO, 1.15, 1.2 * max(0.6, z)); k.line(B_, k.GO, 0.75, 1.0 * max(0.6, z)); k.fill(np.concatenate([A_, B_[::-1]]), (0.004, 0.004, 0.005), 1.0)
                for Q_, u0 in ((((71, 45), (54, 50), (46, 58)), 0.30), (((71, 86), (88, 92), (97, 103)), 0.55), (((55, 126), (38, 131), (28, 141)), 0.78)): k.line(np.array(Q_) * z + (x, y), k.GO, 0.8, 1.1 * max(0.5, z), upto=float(np.clip((crk - u0) / 0.2, 0, 1)))
        def worldB(x, y, z):                                   # the great clock of the web, and the curtain
            k.C[int(max(0, y - 235 * z)):int(min(896, y + 235 * z)), int(max(0, x - 235 * z)):int(min(1920, x + 235 * z))] += np.array([0.012, 0.030, 0.050], 'float32'); cy = y + 34 * z; a = np.linspace(0, 6.2832, 90); R_ = 122 * z; ci = np.stack([x + R_ * np.cos(a), cy + R_ * np.sin(a)], 1); r3 = np.random.RandomState(12); nd = np.stack([x + 205 * z * np.sin(2.4 * np.arange(26)) * np.sqrt((np.arange(26) + 1) / 26), cy + 205 * z * np.cos(2.4 * np.arange(26)) * np.sqrt((np.arange(26) + 1) / 26)], 1)
            for i in range(26):
                for j in range(i): 
                    if np.hypot(*(nd[i] - nd[j])) < 74 * z: k.line([nd[i], nd[j]], k.BL, 0.35, 1.0)
            k.dots(nd[:, 0], nd[:, 1], k.IC, 22 * z, 2.2 * max(0.6, z)); k.fill(ci, (0.028, 0.058, 0.088), 0.96); k.line(ci, k.IC, 1.5, 3.4 * max(0.5, z)); k.line((ci - (x, cy)) * 0.90 + (x, cy), k.IC, 0.4, 1.1)
            for q in range(12): v = q * math.pi / 6; r0 = 0.74 if q % 3 == 0 else 0.80; k.line([(x + r0 * R_ * math.sin(v), cy - r0 * R_ * math.cos(v)), (x + 0.87 * R_ * math.sin(v), cy - 0.87 * R_ * math.cos(v))], k.IC, 1.1, (3.4 if q % 3 == 0 else 2.0) * max(0.5, z))
            h_ = 0.35 + 5.0 * mv; m_ = 12 * h_ * 0.5236 / 6.2832 * 1.0
            for an, L_, S_ in ((h_ * 0.5236, 0.50, 6.0), (h_ * 6.2832 * 0.5, 0.74, 4.0)): k.line([(x - 0.10 * R_ * math.sin(an), cy + 0.10 * R_ * math.cos(an)), (x + L_ * R_ * math.sin(an), cy - L_ * R_ * math.cos(an))], k.CO if mv > 0 and mv < 1 else k.mix(k.LWH.astype('float32'), k.CO, 0.5 * (mv > 0)), 1.7, S_ * max(0.5, z))
            k.dots([x], [cy], k.LWH, 90 * z, 4 * max(0.5, z))
            if cur > 0:                                        # what moved them hangs behind cloth
                ry = 232 * z * cur; x0_, x1_ = int(max(0, x - 232 * z)), int(min(1000, x + 232 * z)); y0_ = int(max(0, y - 235 * z)); k.cg(x, y - 128 * z, k.GO, 0.30 * cur, 120 * z, 52 * z); xx = np.arange(x0_, x1_, dtype='float32'); fo = 0.5 + 0.5 * np.sin((xx - x) / (15 * z) + 0.9 * np.sin((xx - x) / (41 * z)) + 0.25 * math.sin(0.7 * t)); hm = y - 235 * z + (150 * z + 7 * z * np.sin((xx - x) / (15 * z))) * cur; yy = np.arange(y0_, int(y - 60 * z), dtype='float32')
                if len(yy) > 1: m = np.clip(hm[None] - yy[:, None], 0, 1)[..., None]; q = k.C[y0_:y0_ + len(yy), x0_:x1_]; q *= 1 - 0.97 * m; q += m * (np.array([0.150, 0.040, 0.034], 'float32') * (0.22 + 1.1 * fo[None] ** 2)[..., None])
                k.line(np.stack([xx, hm], 1)[::3], k.GO, 1.2 * cur, 2.0)
        def ball(x, y, r, world, lit, ph):
            r = float(r); x, y = float(x), float(y); sv, sg = k.C, k.G; k.C = np.zeros_like(sv); k.G = np.zeros_like(sg); world(x, y, r / 230.0); inn = k.C; k.C, k.G = sv, sg; q = r * 1.03 + 3; x0, x1, y0, y1 = int(max(0, x - q)), int(min(1920, x + q)), int(max(0, y - q)), int(min(896, y + q)); Y, X = np.mgrid[y0:y1, x0:x1].astype('float32'); dx, dy = (X + 0.5 - x) / r, (Y + 0.5 - y) / r; d = np.sqrt(dx * dx + dy * dy); ins = np.clip((1 - d) * r + 0.5, 0, 1); g = 0.80 + 0.20 * np.clip(d, 0, 1) ** 3.0; im = cv2.remap(inn, x + dx * r * g - 0.5, y + dy * r * g - 0.5, cv2.INTER_LINEAR)
            k.cg(x, y + 1.10 * r, k.BL, 0.10 * al * (0.4 + lit), 0.62 * r, 0.07 * r); k.cg(x, y, k.BL, (0.05 + 0.10 * lit) * al, 0.95 * r, 0.95 * r); vg = 1 - 0.55 * np.clip(d, 0, 1) ** 4; rim = np.clip(d, 0, 1) ** 9 * ins; an = np.arctan2(dy, dx); hi = np.exp(-(((dx + 0.42) * 0.8 + (dy + 0.52) * 0.6) / 0.26) ** 2 - ((-(dx + 0.42) * 0.6 + (dy + 0.52) * 0.8) / 0.085) ** 2) + 0.35 * np.exp(-((d - 0.90) / 0.03) ** 2) * np.clip(np.cos(an - 0.8), 0, 1) ** 4
            out = im * (vg * (0.42 + 0.75 * lit))[..., None] + np.array([0.45, 0.72, 0.95], 'float32') * (0.62 * rim)[..., None] + (0.55 * hi)[..., None]; C = k.C[y0:y1, x0:x1]; C *= 1 - (ins * al * 0.97)[..., None]; C += out * (ins * al)[..., None]; a = np.linspace(0, 6.2832, 120) + 0.06 * t * ph; k.line(np.stack([x + (r + 13) * np.cos(a), y + (r + 13) * np.sin(a)], 1), k.IC, (0.35 + 0.65 * lit) * al, 1.7, dash=11)      # a dotted ring: only an if
            by = y + r * 0.985; k.fill([(x - 0.42 * r, by + 0.02 * r), (x + 0.42 * r, by + 0.02 * r), (x + 0.52 * r, by + 0.15 * r), (x - 0.52 * r, by + 0.15 * r)], (0.050, 0.075, 0.100), al); k.line([(x - 0.42 * r, by + 0.02 * r), (x + 0.42 * r, by + 0.02 * r)], k.IC, 0.8 * al, 1.6)
        fin = w('so2', 0.9); lt = 0.35 + 0.35 * ei
        for nm, P, wd_, L_, ph in sorted((('A', A, worldA, max(lt * (1 - fB), fA), 1), ('B', B, worldB, max(lt * (1 - fA), fB), -1)), key=lambda q: q[1][2]): ball(P[0], P[1] - 3 * math.sin(0.7 * t + ph), P[2], wd_, L_ * (1 - 0.35 * fin), ph)
        for nm, P, f_, sh, lg, cl in (('A', A, fA, 'IF', 'IF IT IS THAT STRONG', k.LGO), ('B', B, fB, 'IF NOT', 'IF IT IS NOT', k.LCO)):      # each world wears its if for as long as it is on the screen
            yb = float(P[1]) + 1.17 * float(P[2]) + 10; sz = int(round(np.clip(0.30 * float(P[2]), 38, 56))); up = float(ease(np.clip((f_ - 0.50) / 0.10, 0, 1))); hw_ = 0.30 * 46 * len(lg); k.lab(float(np.clip(P[0], 50 + 0.3 * sz * len(sh), 985 - 0.3 * sz * len(sh))), yb, sh, cl, al * (1 - float(ease(np.clip((f_ - 0.40) / 0.10, 0, 1)))), sz); k.lab(float(np.clip(P[0], 46 + hw_, 985 - hw_)), min(790, yb), lg, cl, up * al, 46)
        sp_ = w('brow', 0.8, -0.1) * (1 - w('so2', 0.7, 0.1))
        if sp_ > 0:                                            # three browser windows, each with its spring date
            for i in range(3): e = k.sp(float(np.clip(sp_ * 1.5 - 0.25 * i, 0, 1))); x, y = 200 + 292 * i, 642 + 160 * (1 - e); q = k.rect(x - 118, y - 82, 236, 164); k.shade(q, 0.6 * sp_, 5, 12); k.put(k.pane('brw7', 236, 164, lambda d, z: ([d.ellipse([(14 + 16 * v) * z, 12 * z, (23 + 16 * v) * z, 21 * z], fill=170) for v in range(3)], d.rounded_rectangle([12 * z, 32 * z, 224 * z, 54 * z], radius=10 * z, outline=210, width=int(2 * z)), k.print_(d, z, np.random.RandomState(4), 16, 72, 200, 5, 16, 6, 0.6, 130)), 10), q, 1.15, sp_); k.tag(x + 44, y - 26, 150, (('SPRING', 74),), 0.05 * math.sin(1.1 * t + i) - 0.03 + 0.3 * math.exp(-max(0, tau - c['spring']) * 1.6) * math.cos(4 * (tau - c['spring'])), w('spring', 0.35, -0.30 + 0.10 * i) * sp_, 'co', string=(x + 58, y - 60))
            k.lab(492, 790, 'BROWSER MAKERS, AS THE PRESS REPORTS', k.LIC, w('press', 0.4, -0.9) * sp_, 32)
        f_ = w('watch', 1.3, -0.4)
        if f_ > 0: e = k.sp(f_); ask = w('will', 0.8); k.folder(492, 628 + 120 * (1 - e) - 3 * math.sin(0.8 * t), 400 + 34 * ask, f_, 0.7 + 0.55 * ask * (0.8 + 0.2 * math.sin(1.6 * t)), 1.0, yaw=0.08 * math.sin(0.5 * t)); k.lab(492, 806, 'STILL CLOSED', k.LGO, w('ever', 0.6, -0.2), 40)
        return k.done(10, 80, 980, 850, k.BL, 0.3)

    def k_standson(s, cfg, u, tau, t):
        """A page of a standards table, seen as a plain at night, with one great lock standing on its lines. The two signed papers are set up beside it, and the closed folder. Lights of browsers and phones come on to the horizon. Then the camera goes down to the lines themselves, and one date moves."""
        k = s._W31(s, cfg, u, tau, t, (0, 40, 1920, 880)); c = k.cue; w = k.w; al = min(1, tau / 0.9); D7 = k.D
        g = k.flow([(-1, 0.55, 2.02, -6.9, -0.10), (0, 0.50, 2.02, -6.8, -0.10), (c['stands'], 0.25, 2.12, -6.5, -0.16), (c['proof'], 0.05, 2.12, -6.6, -0.15), (c['unpub'], -0.05, 2.14, -6.6, -0.15), (c['phone'], 0.0, 2.30, -6.9, -0.10), (c['fif'], 0.0, 2.30, -6.9, -0.10), (c['table'] + 0.4, 0.0, 2.3, -6.35, -0.27), (c['dead'], 0.0, 2.3, -5.95, -0.32), (40, 0.0, 2.3, -5.9, -0.32)]); ex, ey, ez, ay = [float(v) for v in g]; k.eye((ex, ey, ez), (ex * 0.4, ay, 0.6), 1500, (960, 640)); pr = lambda P: k.pr(np.asarray(P, 'float32'))[0]; dn = w('few', 1.4, -0.2)
        hz = pr((0, 0, 60))[1]; rc = w('rfive', 1.0, -1.5); sx = s.rnd[7000:7400]; k.dots(1920 * sx[:, 0], 40 + (hz - 60) * sx[:, 1], k.LWH, 2.0 * al * (0.3 + 2.5 * sx[:, 2] ** 6), 0.9); k.cg(960, hz, k.BL, (0.13 + 0.12 * rc) * al, 900, 34)
        # the page as ground: rows run across it, away to the dark
        TW, TH = 1800, 1500; X_, Z0, Z1 = 5.4, -3.6, 5.4; ROW = [150 + 135 * i for i in range(10)]; RP = 7
        if 'tab8' not in k.T:
            rs = np.random.RandomState(20)
            def tb(d, z):
                for i, y in enumerate(ROW):
                    if i not in (RP, RP - 1): [d.rounded_rectangle([a * z, (y - 16) * z, (a + b * rs.uniform(0.7, 1)) * z, (y + 10) * z], radius=12 * z, fill=205) for a, b in ((500, 120), (1150, 110))]
            nz = cv2.resize(k.noise(1024, 1024, 60, 61), (TW, TH)); ink = k.mask(TW, TH, tb); e = np.minimum(np.minimum(np.arange(TW), np.arange(TW)[::-1])[None] / 160, np.minimum(np.arange(TH)[:, None] / 900.0, 1)); k.T['tab8'] = np.dstack([np.array([0.120, 0.180, 0.245])[None, None] * ((0.88 + 0.24 * nz) * (1 - 0.88 * ink) * np.where(((np.arange(TH) - ROW[0] - 44) // 135) % 2 == 0, 1.30, 0.74)[:, None])[..., None] * np.clip(e, 0, 1)[..., None], np.clip(e, 0, 1)]).astype('float32')
        q = pr([(-X_, 0, Z1), (X_, 0, Z1), (X_, 0, Z0), (-X_, 0, Z0)]); lv = 1 + 0.35 * k.ping('stands', 0.6, 1.5) + 0.35 * dn; k.put(k.small('tab8', k.T['tab8'], 1800, 1.0), q, lv, al); M = k.hom(TW, TH, q); yr = ROW[RP]
        for i in range(0, 10): a_, b_ = k.at(M, [(80, ROW[i] + 44), (TW - 80, ROW[i] + 44)]); k.line([a_, b_], k.IC, al * float(np.interp(i, [0, 5, 9], [0.10, 0.34, 0.50])), 1.0 + 0.10 * i)
        for x_ in (300, 830, 1460): k.line(k.at(M, [(x_, 470), (x_, TH - 60)]), k.IC, 0.26 * al, 1.3)
        land = c['five'] + 0.08; drop = float(np.clip((land - tau) / 0.62, 0, 1)); q_ = tau - land
        if 0 < q_ < 1.6:                                       # the lock comes down on the table, and the table feels it
            for v_ in (0.0, 0.22):
                r_ = 0.75 + 2.4 * max(0.0, q_ - v_); a = np.linspace(0, 6.2832, 80); rg, dz_ = k.pr(np.stack([2.95 + r_ * np.cos(a), 0 * a + 0.005, 0.75 + r_ * np.sin(a)], 1)); k.line(rg, k.IC, 1.3 * max(0.0, 1 - q_ / 1.4) ** 1.5 * (q_ > v_), 2.4)
        hd = w('if_', 0.9, 0.05) * (1 - w('docs', 0.8, -1.4))
        if hd > 0:                                             # 'if it holds': the dotted ring that means only an if, as round the two worlds
            a = np.linspace(0, 6.2832, 120) + 0.12 * t; rg, dz_ = k.pr(np.stack([2.95 + 1.18 * np.cos(a), 0 * a + 0.005, 0.75 + 1.18 * np.sin(a)], 1)); k.line(rg, k.GO, 1.7 * hd, 3.0, dash=11, upto=hd); fl_ = k.pr((2.95, 0, 0.75))[0]; k.glow(fl_[0], fl_[1], k.GO, 0.16 * hd, 190, 40)
        stn = k.ping('stands', 0.7, 1.3) * (1 - dn)
        for i in range(2, 9): k.line(k.at(M, [(80, ROW[i] + 44), (TW - 80, ROW[i] + 44)]), k.IC, 1.0 * stn, 2.0, upto=k.w('stands', 0.9, -0.8 + 0.06 * (8 - i)))
        # lights of browsers and phones out to the horizon
        if rc > 0:
            rs = np.random.RandomState(33); n = 190; zz = 2.2 + 22 * rs.rand(n) ** 1.5; xx = rs.uniform(-1, 1, n) * (2.2 + 0.55 * (zz + 6)); o = np.argsort(-zz); P, dz = k.pr(np.stack([xx, 0 * xx + 0.0, zz], 1)); kd = rs.rand(n)
            hh_ = lambda q_, H: H * (0.92 if q_ < 0.5 else 1.0)
            for i in o:
                on = float(np.clip(rc * 1.9 - zz[i] / 24 - 0.1 * kd[i], 0, 1)) * (1 - 0.62 * dn); H = 0.46 * 1500 / dz[i]; x, y = P[i]
                on *= 1 - (x < 800) * float(np.clip((440 + 70 * dn - y + hh_(kd[i], H)) / 26, 0, 1)) - (1040 < x < 1440) * float(np.clip((430 - y + hh_(kd[i], H)) / 26, 0, 1))      # none behind the small words
                if on <= 0 or not -60 < x < 1980: continue
                bw = kd[i] < 0.5; wd = H * (1.35 if bw else 0.55); hh = H * (0.92 if bw else 1.0); f = math.exp(-0.05 * zz[i]); k.fill(k.rect(x - wd / 2, y - hh, wd, hh), k.BL * 0.16, on); k.line(np.concatenate([k.rect(x - wd / 2, y - hh, wd, hh), [(x - wd / 2, y - hh)]]), k.IC, 0.9 * on * f, 1.2); (k.line([(x - wd * 0.38, y - hh * 0.80), (x + wd * 0.38, y - hh * 0.80)], k.IC, 0.8 * on * f, 1.4) if bw else None); lx, ly = x, y - hh * 0.40; r_ = 0.085 * H; k.fill(k.rect(lx - r_, ly - r_ * 0.6, 2 * r_, 1.6 * r_), k.IC * 0.95, on); a = np.linspace(math.pi, 2 * math.pi, 9); k.line(np.stack([lx + 0.65 * r_ * np.cos(a), ly - 0.6 * r_ + 0.9 * r_ * np.sin(a)], 1), k.IC, 1.1 * on, 1.2)
        # the two papers that are real, and the folder that is closed
        dc = w('docs', 0.9, -0.5)
        if dc > 0:
            for i, (X, Z, nm, yw) in enumerate(((-2.45, 0.05, 'Statement', 0.20), (-1.42, -0.05, 'Timetable', 0.08))):
                e = k.sp(float(np.clip(dc * 1.4 - 0.3 * i, 0, 1))); hw, hh = 0.42, 0.98; ca, sa = math.cos(yw), math.sin(yw); q = pr([(X - hw * ca, hh * e, Z + 0.10 + hw * sa), (X + hw * ca, hh * e, Z + 0.10 - hw * sa), (X + hw * ca, 0, Z - hw * sa), (X - hw * ca, 0, Z + hw * sa)]); b = 0.95 + 0.35 * k.ping('read', 0.4, 1.3)
                def pg(d, z, nm=nm, i=i):
                    d.text((30 * z, 66 * z), nm, font=k.font('serif', 54 * z), fill=255, anchor='ls', stroke_width=int(0.8 * z), stroke_fill=255); rs = np.random.RandomState(7 + i)
                    if i == 0: k.print_(d, z, rs, 30, 104, 240, 6, 18, 7, 0.6, 170); [(k.print_(d, z, rs, 30, 238 + 30 * v, 110, 1, 18, 7, 1.0, 190), d.line([((170 + a * 4.6) * z, (242 + 30 * v - 9 * math.sin(a * (0.7 + 0.2 * v))) * z) for a in range(22)], fill=230, width=int(3 * z))) for v in range(5)]
                    else: [(d.rounded_rectangle([30 * z, (112 + 34 * v) * z, 120 * z, (121 + 34 * v) * z], radius=4 * z, fill=190), d.rounded_rectangle([150 * z, (109 + 34 * v) * z, (190 + 24 * (v % 4)) * z, (124 + 34 * v) * z], radius=5 * z, fill=235)) for v in range(8)]
                k.put(k.small(('p8', i), k.paper(('p8', i), 300, 400, pg, 80 + i, 1.0, (0.215, 0.28, 0.355)), np.ptp(q[:, 0]), 1.1), q, b, min(1, dc * 2) * (1 - dn)); m = q.mean(0); k.glow(m[0], m[1], k.IC, 0.12 * dc * (1 - dn), 90)
        fo = w('disc', 0.9, -0.3)
        if fo > 0: p_ = pr((-0.10, 0.42, 0.5)); S_ = 1500 / (0.5 - ez); k.folder(p_[0], p_[1] + 30 * (1 - k.sp(fo)), 1.12 * S_, fo * (1 - 0.0 * dn), (0.55 + 0.35 * k.ping('unpub', 0.5, 1.2)) * (1 - 0.35 * dn) + 0.7 * k.ping('math', 0.5, 1.6), 1.0)
        # the lock the web stands on, standing on the lines
        lx, lz = 2.95, 0.75; S_ = 1.45; P = (lx, 0.412 * S_ + 2.6 * drop ** 2 + 0.05 * abs(math.sin(9 * max(0.0, q_))) * math.exp(-5 * max(0.0, q_)) * (q_ > 0), lz); f_ = pr((lx, 0, lz - 0.2)); gl = 1500 * S_ / (lz - ez); k.C[int(max(0, f_[1] - 30)):890] *= 1 - 0.55 * al * (1 - drop) * np.exp(-((np.arange(1920) - f_[0]) / (0.42 * gl)) ** 2 - ((np.arange(int(max(0, f_[1] - 30)), 890)[:, None] - f_[1] + 4) / (0.10 * gl)) ** 2)[..., None].astype('float32'); mvd = w('math', 1.2, -0.2); k.solid(0, P, 0.34 + 0.07 * math.sin(0.35 * t), 0, 0, S_, q=(1, 0), tex=k.curve(), glow=k.IC * (0.9 + 0.5 * k.ping('size', 0.5, 1.5) + 0.5 * k.ping('changes', 0.5, 1.6)), gain=1.12, al=al, strip=1.1, pt=(-0.4, 0.5, -0.4), pc=np.array([2.6, 1.65, 0.5]) * fo)
        # the lines, and the date that moves
        def say(tx, sz, x, y, col, b, bold=0, xs=0.42):         # words lying on the page, drawn narrow so that they read true from where we stand
            m_ = k.type_([('serif', tx)], sz, bold); h_, w_ = m_.shape; q_ = k.sub(M, x - w_ * xs / 2, y - sz * 0.80, w_ * xs, h_); k.lay(m_, q_, col, b); return q_.mean(0)
        go = float(ease((tau - c['moved'] + 0.15) / (c['nation'] - c['moved'] + 0.25))); xo = 1210
        hv = al * (0.42 + 0.58 * dn); st = float(np.clip(go * 2.2, 0, 1)); say('P-256', 104, 560, yr, k.LWH, 0.95 * hv); say('curve', 72, 560, ROW[RP - 1] + 8, k.LIC, 0.80 * hv); say('no new use after the end of', 72, 1130, ROW[RP - 1] + 8, k.LIC, 0.80 * hv); say('2035', 104, xo, yr, k.LWH, 0.95 * hv * (1 - 0.66 * st))
        if dn > 0:
            if st > 0: k.line(k.at(M, [(xo - 72, yr - 12), (xo + 72, yr - 12)]), k.CO, 1.9 * dn, 4.5, upto=st)
            v = float(np.clip(go * 1.6 - 0.6, 0, 1))
            if v > 0: m = say('2027', 116, xo - 290 * float(ease(v)), yr, k.CO, 1.9 * min(1, v * 3) * dn, 1); k.glow(m[0], m[1], k.CO, 0.36 * v, 130, 34)
            ln = w('lines', 0.8, -0.2) * (1 - 0.6 * w('table', 1.6, 0.6))
            for i in (RP - 2, RP - 1, RP): k.line(k.at(M, [(80, ROW[i] + 44), (TW - 80, ROW[i] + 44)]), k.IC, 0.9 * ln, 2.4, upto=w('lines', 0.9, 0.12 * (i - RP + 2)))
            if mvd > 0: a_ = pr((-0.10, 0.10, 0.4)); b_ = k.at(M, [(xo - 145 * float(ease(np.clip(go * 1.6 - 0.6, 0, 1))) * 2, yr - 74)])[0]; f = np.linspace(0, 1, 50); k.line(np.stack([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f ** 1.6 + 0 * f], 1), k.GO, 1.1 * mvd * (1 - 0.6 * w('dead', 1.0)), 2.2, upto=mvd, run=((0.6 * t) % 1.3 - 0.15, 0.08, 1.6))
        sh = 1 - 0.35 * rc * k.pool(400, 390, 270, 110); k.shaft(np.clip(sh, 0.1, 1)); return k.done(0, 60, 1920, 850, k.BL, 0.3, last=True)
    # <<< new_kinds_epic1231.py
    # >>> new_kinds_idea88.py
    # ---- Idea 88, "Dating the turn". Nine pictures made for it.
    # What they share: GOLD = a paper that says an AI helped, and my own small draw; MINT = the tracker's big count; CORAL = June, where the two do not meet.
    # Places on the screen are pixels; every entry has c [960, 540], R 540. The counts drawn are asserted beside the drawing.
    class _G88(_W31):
        T = {}; N8 = None
        MI = np.array([0.34, 0.95, 0.62], 'float32'); GO = np.array([1.0, 0.66, 0.22], 'float32'); GRN = np.array([0.085, 0.30, 0.185], 'float32'); GLD = np.array([1.55, 0.86, 0.20], 'float32'); MOO = np.array([0.62, 0.80, 0.95], 'float32')
        LMI = np.array([0.56, 0.96, 0.72]); LGO = np.array([1.0, 0.82, 0.48])
        DRAW = (3, 1, 1, 1, 1, 6, 4, 9, 6, 9, 13); TRK = ((36, 976), (25, 947), (34, 1292), (69, 1320), (93, 1358), (95, 1256), (182, 1517), (289, 1344), (627, 1807), (675, 1748), (667, 1650)); MON = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC')
        assert sum(DRAW) == 54 and sum(DRAW[:5]) == 7
        FD = 0.25
        def end(k, fade=0.45): return super().end(k.FD if fade else 0)
        def bake(k, key, w, h, fn):
            """Something drawn once in the corner of an empty sheet, kept with its cover."""
            key = ('bk', key)
            if key not in k.T:
                C, G = k.C, k.G; o = []
                for bg in (0.0, 1.0): k.C = np.full((1080, 1920, 3), bg, 'float32'); k.G = np.zeros((135, 240, 3), 'float32'); fn(); o.append(k.C[:h, :w].copy())
                k.C, k.G = C, G; k.T[key] = np.dstack([o[0], np.clip(1 - (o[1] - o[0]).mean(2), 0, 1)]).astype('float32')
            return k.T[key]
        def tx(k, key, tex, x, y, w, h, gain=1.0, al=1.0, rol=0.0, yaw=0.0, pit=0.0):     # a kept picture, its middle at x, y
            if al < 0.004 or w < 1.5: return
            k.put(k.small(key, tex, max(6, w), 1.1), k.q3(x, y, w, h, yaw=yaw, pit=pit, rol=rol) if (rol or yaw or pit) else k.rect(x - w / 2, y - h / 2, w, h), gain, al)
        def leaftex(k):
            if 'leaf' not in k.T:
                w, h = 160, 96; f = np.linspace(0, 1, 60); hw = 0.46 * np.sin(np.pi * f ** 0.80).clip(0) ** 0.85 * h; X = 6 + f * (w - 10); up = [(a, h / 2 - b) for a, b in zip(X, hw)]; dn = [(a, h / 2 + b) for a, b in zip(X, hw)]; Z_ = lambda P, z: [(a * z, b * z) for a, b in P]
                m = k.mask(w, h, lambda d, z: d.polygon(Z_(up + dn[::-1], z), fill=255)); lo = k.mask(w, h, lambda d, z: d.polygon(Z_(dn + [(X[0], h / 2)], z), fill=255))
                def ve(d, z):
                    d.line([(0, h / 2 * z), ((w - 8) * z, h / 2 * z)], fill=255, width=int(3 * z))
                    for i in range(1, 6):
                        x = 6 + (w - 10) * (0.10 + 0.14 * i); q = 0.42 * np.interp((x - 6) / (w - 10), f, hw) + 6
                        for s_ in (-1, 1): d.line([(x * z, h / 2 * z), ((x + q * 1.1) * z, (h / 2 + s_ * q * 1.55) * z)], fill=150, width=int(1.6 * z))
                v = k.mask(w, h, ve); e = np.clip(m - cv2.erode(m, np.ones((5, 5))), 0, 1); xx = np.linspace(0, 1, w, dtype='float32')[None]; L = m * (1.02 - 0.34 * lo + 0.16 * xx) * (1 - 0.42 * v * m) + 0.28 * e; a = np.clip(m + 0.9 * k.mask(w, h, lambda d, z: d.line([(0, h / 2 * z), (12 * z, h / 2 * z)], fill=255, width=int(3 * z))), 0, 1); L = L + (a - m) * 0.5; k.T['leaf'] = np.dstack([L, L, L, a]).astype('float32')
            return k.T['leaf']
        def leaf(k, x, y, L, rol, col, al=1.0, tip=0.0):          # its stalk end at x, y; tip = how far it has turned over, about its own length
            if L < 1.5: return
            k.tx('leaf', k.leaftex(), x + math.cos(rol) * L / 2, y + math.sin(rol) * L / 2, L, L * 0.62, col, al, rol=rol, pit=tip if abs(math.cos(tip)) > 0.06 else 1.5)
        def ring(k, x, y, rx, ry, col, b=1.0, S=1.2, a0=0.0, a1=6.2832, dash=0.0): a = np.linspace(a0, a1, 90); k.line(np.stack([x + rx * np.cos(a), y + ry * np.sin(a)], 1), col, b, S, dash=dash)
        def bead(k, x, y, r, col, lit=1.0, al=1.0):               # a small lit ball
            k.glow(x, y, col, 0.34 * lit * al, r * 2.6 + 6); k.tx('ball', k.balltex(), x, y, 2 * r, 2 * r, np.asarray(col, 'float32') * (0.5 + 1.5 * lit), al)
        def balltex(k):
            if 'ballt' not in k.T:
                n = 96; Y, X = np.mgrid[0:n, 0:n].astype('float32'); X = (X + 0.5) / n * 2 - 1; Y = (Y + 0.5) / n * 2 - 1; d2 = X * X + Y * Y; z = np.sqrt(np.clip(1 - d2, 0, 1)); m = np.clip((0.97 - np.sqrt(d2)) * 40, 0, 1); L = (0.16 + 0.95 * np.clip(-0.5 * X - 0.6 * Y + 0.6 * z, 0, 1) + 1.1 * np.exp(-((X + 0.36) ** 2 + (Y + 0.40) ** 2) / 0.02)) * m; k.T['ballt'] = np.dstack([L, L, L, m]).astype('float32')
            return k.T['ballt']
        @staticmethod
        def mono_(X, Y, q):                                       # a smooth path through given heights that never overshoots them
            X, Y = np.asarray(X, 'float64'), np.asarray(Y, 'float64'); h = np.diff(X); d = np.diff(Y) / h; m = np.zeros_like(Y); ok = d[1:] * d[:-1] > 0; m[1:-1] = np.where(ok, 2 * d[1:] * d[:-1] / np.where(ok, d[1:] + d[:-1], 1), 0); m[0], m[-1] = d[0], d[-1]; q = np.clip(q, X[0], X[-1]); i = np.clip(np.searchsorted(X, q, side='right') - 1, 0, len(X) - 2); f = (q - X[i]) / h[i]; return Y[i] * (2 * f ** 3 - 3 * f ** 2 + 1) + m[i] * h[i] * (f ** 3 - 2 * f ** 2 + f) + Y[i + 1] * (3 * f ** 2 - 2 * f ** 3) + m[i + 1] * h[i] * (f ** 3 - f ** 2)
        # -- the tree of a hundred leaves
        def tree(k, sd):
            key = ('tree', sd)
            if key not in k.T:
                rs = np.random.RandomState(sd); L = []
                while len(L) < 100:                                # a hundred places, well apart, in a wide crown
                    c = [(rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(60)]; c = [(a * 335, 326 + b * 178) for a, b in c if a * a + (b if b > 0 else b * 1.25) ** 2 < 0.96 + 0.10 * math.sin(5 * math.atan2(b, a) + sd)]
                    if not c: continue
                    c = np.array(c); D = np.full(len(c), 1e9) if not L else np.min(np.hypot(c[:, None, 0] - np.array(L)[None, :, 0], c[:, None, 1] - np.array(L)[None, :, 1]), 1); L.append(tuple(c[int(np.argmax(D))]))
                L = np.array(L); N_ = [np.array([0.0, 0.0])]; Pa = [-1]
                for i in range(9): N_.append(np.array([10 * math.sin(i * 0.5 + sd), 12.0 * (i + 1)])); Pa.append(i)
                A = np.concatenate([L, L[rs.randint(0, 100, 60)] * [0.85, 1] + rs.normal(0, 14, (60, 2))]); live = np.ones(len(A), bool)
                for it in range(120):
                    if not live.any(): break
                    M = np.array(N_); d = np.hypot(A[live][:, None, 0] - M[None, :, 0], A[live][:, None, 1] - M[None, :, 1]); j = d.argmin(1); new = {}
                    for a_, j_ in zip(A[live], j): v = a_ - M[j_]; new.setdefault(j_, []).append(v / (np.linalg.norm(v) + 1e-6))
                    for j_, v in new.items(): v = np.mean(v, 0) + rs.normal(0, 0.16, 2) + (0, 0.05); v /= np.linalg.norm(v) + 1e-6; N_.append(M[j_] + 13 * v); Pa.append(j_)
                    M = np.array(N_); live &= np.min(np.hypot(A[:, None, 0] - M[None, :, 0], A[:, None, 1] - M[None, :, 1]), 1) > 17
                M = np.array(N_); W_ = np.zeros(len(M)); kids = np.bincount(np.array(Pa[1:]), minlength=len(M)); W_[kids == 0] = 1.0
                for i in range(len(M) - 1, 0, -1): W_[Pa[i]] += W_[i]
                W_ = 1.5 * W_ ** 0.52; up = np.arctan2(L[:, 1] - 200, 260) * 0.7; rol = np.where(L[:, 0] < 0, np.pi + up, -up) + rs.normal(0, 0.45, 100)
                k.T[key] = dict(L=L, M=M, Pa=Pa, W=W_, rol=rol, o=rs.permutation(100), ph=rs.uniform(0, 6.28, 100)); assert len(L) == 100
            return k.T[key]
        def wood(k, sd):
            """Its trunk and branches, once. 960 x 520, the foot at 480, 508."""
            D = k.tree(sd)
            def draw():
                M = np.stack([480 + D['M'][:, 0], 508 - D['M'][:, 1]], 1)
                for ps in (0, 1, 2):
                    m = np.zeros((520 * 2, 960 * 2), 'uint8')
                    for i in range(1, len(M)):
                        w = D['W'][i] * (1.0 + 0.55 * max(0.0, 1 - i / 6) ** 2 if i < 10 else 1.0); a, b = M[D['Pa'][i]], M[i]; o = ((0, 0), (-0.26 * w, -0.10 * w), (0.30 * w, 0.0))[ps]; th = w * (1, 0.34, 0.22)[ps]
                        cv2.line(m, tuple(int(v * 32) for v in a + o), tuple(int(v * 32) for v in b + o), 255, max(1, int(round(th * 2))), cv2.LINE_AA, 4)
                    m = cv2.resize(m, (960, 520), interpolation=cv2.INTER_AREA).astype('float32')[..., None] / 255; c = k.C[:520, :960]
                    if ps == 0: c *= 1 - m; c += m * np.array([0.052, 0.070, 0.074], 'float32')
                    else: c += m * (np.array([0.24, 0.33, 0.36], 'float32') if ps == 1 else np.array([0.05, 0.10, 0.09], 'float32'))
            return k.bake(('wood', sd), 960, 520, draw)
        def whole(k, sd, gold):
            """The tree with that many of its leaves gold, as one kept picture."""
            D = k.tree(sd); W_ = k.wood(sd)
            def draw():
                k.put(W_, k.rect(0, 0, 960, 520)); g = np.zeros(100, bool); g[D['o'][:gold]] = True; assert g.sum() == gold
                for ps in (False, True):
                    for i in np.nonzero(g == ps)[0]: k.leaf(480 + D['L'][i, 0], 508 - D['L'][i, 1], 47, D['rol'][i], k.GLD * 0.9 if ps else k.GRN * (0.8 + 0.4 * ((i * 37) % 10) / 10))
            return k.bake(('whole', sd, gold), 960, 520, draw)

    def k_leafturn(s, cfg, u, tau, t):
        """A tree of a hundred leaves, seven of them gold; it turns to forty-eight. Then the camera draws back: it is the last of twelve, a year of trees, and a lantern goes along them looking for the one where it turned. It hangs itself on one, five sparks catch, and then it has to move two trees on."""
        th = bool(cfg.get('thumb'))
        if th: u, tau = 0.5, float(cfg['thumb'])
        k = s._G88(s, cfg, u, tau, t, (0, 330, 1920, 880)); c = k.cue; D = k.tree(4); zf = 0.0 if th else k.w('change', 3.0, -0.35)
        # the twelve: Jan to Nov as the tracker reports them, Dec as this dossier's own earlier count (58 of 120)
        SH = [round(100 * a / b) for a, b in k.TRK] + [48]; assert SH == [4, 3, 3, 5, 7, 8, 12, 22, 35, 39, 40, 48]
        P = [(122 + 152.4 * i, 0.0, 0.218) for i in range(12)]; X12, Y12, S12 = P[11]; cam = k.flow([(-1, 0, 960, 0), (c['looking'] - 1.3, 0, 960, 0), (c['looking'] + 0.9, 0.93, 440, 0), (c['found'] - 1.0, 1.0, 640, 0), (c['one'] + 0.6, 1.0, 920, 0), (c['better'], 1.0, 960, 0), (c['two'] + 0.6, 1.0, 1070, 0), (40, 1.0, 1090, 0)]) if not th else (0, 960, 0); near, cx = float(cam[0]), float(cam[1]); Z = math.exp((1 - zf) * math.log(1 / S12)) * math.exp(near * math.log(2.46)); by = 866 - 82 * zf; cx = X12 + (cx - X12) * zf; pt = lambda x, y: (960 + (x - cx) * Z, by + y * Z); fx, fy = pt(X12, 0)
        LX = -1e9; lk = 0.0 if th else k.w('looking', 0.8, -0.5)
        if lk > 0: mv = k.to('two', 1.5, 0.75); q = float(np.interp(tau, [c['looking'] - 0.4, c['found'] - 1.0, c['one'] + 0.15], [0, 3.3, 5])) + 2 * mv; LX = P[0][0] + 152.4 * q
        k.glow(960, 640, k.MOO, 0.115 if not th else 0.09, 620 if not th else 210, 150); k.glow(960, 860, k.MI, 0.05, 900 if not th else 190, 46 if not th else 18)
        Yr = np.arange(1080, dtype='float32'); k.C += (not th) * (np.clip((Yr - (800 - 95 * zf)) / 90, 0, 1) * np.clip((900 - Yr) / 60, 0, 1))[:, None, None] * np.array([0.010, 0.030, 0.026], 'float32')
        if zf > 0.02:
            for i in range(12):
                if i == 11 and zf < 0.985: continue
                x, y = pt(P[i][0], 0); sc = P[i][2] * Z
                if x < -480 * sc - 20 or x > 1920 + 480 * sc: continue
                hit = lk * math.exp(-((P[i][0] - LX) / 70.0) ** 2); k.tx(('wh', i), k.whole(4 if i == 11 else 20 + i, SH[i]), x, y - 248 * sc, 960 * sc, 520 * sc, 0.80 + 0.75 * hit - 0.18 * near, float(np.clip(zf * 2.2 - 0.06 * (11 - i), 0, 1)), rol=0.010 * math.sin(0.7 * t + i)); k.glow(x, y - 300 * sc, k.GO, (0.0040 * SH[i] + 0.10 * hit) * zf, 170 * sc, 90 * sc); k.glow(x, y, k.MOO, 0.05 * zf, 200 * sc, 10)
        if zf < 0.985:
            sc = S12 * Z; x0, y0 = fx, fy; k.tx(('wd', 4), k.wood(4), x0, y0 - 248 * sc, 960 * sc, 520 * sc); rk = np.empty(100, int); rk[D['o']] = np.arange(100); ta, tb = c['dec'] - 0.1, c['half'] + 0.15; amb = 0.5 + 0.5 * k.w(0.1, 1.2); gold = 0
            for i in np.argsort(rk < 48, kind='stable'):
                a_ = D['ph'][i]; sw = 0.07 * math.sin(1.1 * t + a_) + 0.03 * math.sin(2.7 * t + 2 * a_); x, y = x0 + D['L'][i, 0] * sc, y0 - D['L'][i, 1] * sc; r = rk[i]; p = 0.0
                if r < 7: p = float(np.clip((tau - (c['few'] - 0.3 + 0.10 * r)) / 0.7, 0, 1))
                elif r < 48: p = float(np.clip((tau - (ta + (tb - ta - 0.6) * ((r - 7) / 41.0) ** 0.8)) / 0.7, 0, 1))
                if th: p = 1.0 if r < 48 else 0.0
                e = float(ease(p)); tip = math.pi * e + 0.35 * math.sin(0.9 * t + a_ * 3); col = k.GLD if e > 0.5 else k.GRN * (0.8 + 0.4 * ((i * 37) % 10) / 10) * 1.15
                k.leaf(x, y, 47 * sc, D['rol'][i] + sw, col * (1 + 1.2 * math.sin(math.pi * p)), amb, tip)
                if e > 0.5: gold += 1; k.glow(x + 20 * sc * math.cos(D['rol'][i]), y + 20 * sc * math.sin(D['rol'][i]), k.GO, 0.10 + 0.35 * math.sin(math.pi * p), 30 * sc)
            assert gold <= 48 and (tau < c['half'] + 1 or gold == 48)
            a1 = 1 - k.w('change', 0.5, -0.3); k.lab(1640, 700, 'ONE LEAF = 1 PAPER IN 100', k.LGR, k.w(1.0, 0.6) * a1, 24); k.lab(290, 560, 'A YEAR AGO', k.LWH, k.w('few', 0.5, -0.4) * a1, 28); k.lab(290, 600, 'ABOUT 7 IN 100', k.LGO, k.w('few', 0.5) * a1, 32); k.lab(1640, 560, 'THIS DECEMBER', k.LWH, k.w('dec', 0.5, -0.3) * a1, 28); k.lab(1640, 600, 'ABOUT 48 IN 100', k.LGO, k.to('half', 0.5, 0.0) * a1, 32); k.lab(1640, 740, 'BOTH: MY SAMPLES OF 120 PAPERS', k.LGR, k.w('dec', 0.6, 0.2) * a1, 24)
        # the lantern, hung above the crowns
        if lk > 0:
            top = by - 508 * S12 * Z - 34; X = pt(LX, 0)[0]; xj, x8 = pt(P[5][0], 0)[0], pt(P[7][0], 0)[0]; Y = top - 14 * abs(math.sin(math.pi * q)) * (q < 4.99) - 46 * math.sin(math.pi * mv); pu = k.ping('one', 0.2, 1.0)
            if mv > 0.02: k.ring(xj, top, 24, 24, k.CO, 1.4 * min(1, mv * 3), 1.8, dash=9); a = np.linspace(0, mv, 40); k.line(np.stack([xj + (x8 - xj) * a, top - 46 * np.sin(np.pi * a)], 1), k.GO, 1.0, 1.6, dash=14)
            k.glow(X, Y, k.GO, 0.30 * lk * (1 + 0.8 * pu), 44); k.glow(X, Y + 120, k.GO, 0.10 * lk, 130, 110); k.bead(X, Y, 15, k.GO, 1.6 * lk, lk); k.ring(X, Y, 25, 25, k.GO, 1.3 * lk, 1.6)
            for j in range(5):                                     # five tests, five sparks
                v = float(np.clip((tau - (c['passed'] + 0.15 + (c['seti'] - c['passed'] + 0.55) * j / 4)) / 0.3, 0, 1)); xs, ys = xj + (j - 2) * 34, top - 52; b = v * (1 - 0.55 * mv); k.bead(xs, ys, 7.5 * float(k.sp(v)), k.GO, 1.2 * b + 1.5 * math.sin(math.pi * v), min(1.0, v * 3) * (1 - 0.55 * mv))
            k.lab(xj, top - 108, 'THE MONTH I FOUND', k.LGO, k.w('one', 0.5) * (1 - 0.35 * mv), 28); k.lab(x8, top - 108, 'TWO MONTHS ON', k.LMI, k.to('two', 0.45, 0.25), 28)
        k.lab(960, 800, 'TWELVE MONTHS OF 2026, ONE TREE EACH', k.LGR, k.w('date', 0.6, -0.5), 24); k.lab(960, 832, 'JAN TO NOV: AS THE TRACKER REPORTS  ·  DEC: MY SAMPLE', k.LGR, k.w('date', 0.6, -0.3), 21)
        return k.done(60, 380, 1860, 840)

    def k_dealtfans(s, cfg, u, tau, t):
        """Thirty papers are dealt into a fan like cards; then ten more fans, one for each month. One card comes up, turns over, and the notes on its back light. Then back to before any of it: the cards lie face down, five guesses are laid on them, and the main one marks four months."""
        k = s._G88(s, cfg, u, tau, t, (985, 40, 1920, 880)); k.ef = 24; c = k.cue; cw, ch = 104, 150
        def front(d, z): k.print_(d, z, np.random.RandomState(3), 22, 16, 60, 1, 10, 8, 1.0, 235); k.print_(d, z, np.random.RandomState(4), 12, 40, 80, 9, 11, 4, 0.6, 150)
        def backs(d, z): d.rounded_rectangle([8 * z, 8 * z, (cw - 8) * z, (ch - 8) * z], radius=5 * z, outline=140, width=int(2 * z)); [d.line([(8 * z, (20 + i * 16) * z), ((cw - 8) * z, (20 + i * 16) * z)], fill=60, width=int(z)) for i in range(8)]
        F, B = k.paper('88f', cw, ch, front, 5, 1.0, (0.33, 0.42, 0.46)), k.paper('88b', cw, ch, backs, 6, 1.0, (0.12, 0.23, 0.22)); rs = np.random.RandomState(88)
        if 'fan' not in k.T: k.T['fan'] = dict(an=rs.uniform(0, 6.28, (11, 30)), d=rs.uniform(900, 1500, (11, 30)), sp=rs.uniform(-5, 5, (11, 30)), j=rs.normal(0, 0.012, (11, 30)))
        Q = k.T['fan']; N = 0; zo = k.w('every', 1.7, -0.55); Z = 2.9 - 1.97 * zo; W0 = lambda m: (m % 4 * 226, m // 4 * 266); ox, oy = 339 * zo, 6 + 253 * zo; pt = lambda x, y: (1447 + (x - ox) * Z, 470 + (y - oy) * Z)
        rd = k.w('each', 0.9, 0.2) * (1 - k.w('before', 0.8, -0.4)); fd = k.w('before', 1.0, 0.0); wr = k.w('wrote', 0.7, -0.2); mn = k.w('main', 0.9, -0.3); win = k.w('june', 0.6, -0.1); lit = (1 - 0.80 * rd) * (1 - 0.45 * wr * (1 - 0.6 * mn))
        for m in range(11):
            t0 = c['thirty'] + 0.1 if m == 0 else c['every'] + 0.35 + (c['all'] - c['every'] - 0.9) * (m - 1) / 10.0; du = c['papers'] - c['thirty'] + 0.2 if m == 0 else 0.62; wx, wy = W0(m); inw = 5 <= m <= 8; px, py = pt(wx, wy + 74)
            for i in range(30):
                p = float(np.clip((tau - t0 - du * i / 30) / 0.42, 0, 1))
                fa = 1.0
                if m == 0 and p <= 0: fa = k.w(0.0, 0.6)
                elif p <= 0: continue
                N += 1; e = 1 - (1 - p) ** 3; an = -1.02 + 2.04 * i / 29 + Q['j'][m, i]; r = 96; x, y = pt(wx + r * math.sin(an), wy + 74 - r * math.cos(an)); far = (1 - e) * (Q['d'][m, i] if m else 120 + 0.24 * Q['d'][m, i] * (0.6 + 0.4 * math.sin(2.3 * i))); x += far * math.cos(Q['an'][m, i] + (0.10 * tau if m == 0 else 0)); y += far * math.sin(Q['an'][m, i] + (0.10 * tau if m == 0 else 0)) * (0.8 if m == 0 else 1); fl = float(np.clip(fd * 1.7 - 0.06 * m - 0.01 * i, 0, 1)); yaw = math.pi * fl; f_ = math.cos(yaw) > 0
                g = lit * (0.86 + 0.14 * math.sin(0.6 * t + m + 0.2 * i)) * (0.75 + 0.25 * i / 29); g = g * (1 + 1.6 * win) if inw else g * (1 - 0.35 * win); k.tx('88F' if f_ else '88B', F if f_ else B, x, y, 52 * Z, 75 * Z, g * (np.array([1.35, 1.0, 0.55], 'float32') * win + 1 - win if inw else 1.0), fa, rol=an + (1 - e) * (Q['sp'][m, i] + 0.25 * math.sin(0.6 * t + i)), yaw=yaw if 0.02 < fl < 0.98 else 0.0)
            v = float(np.clip((tau - t0 - 0.2) / 0.5, 0, 1)); k.lab(px, py + 2 * Z, k.MON[m], k.LGO if inw and win > 0.5 else k.LGR, v * (1 - rd) * (1 if zo > 0.95 or m == 0 else zo) * (1 - mn if m < 4 else 1 - wr * (1 - mn) if m < 8 else 1), 22)
            if inw and win > 0: k.glow(px, py - 90, k.GO, 0.16 * win, 90, 70)
        assert N <= 330 and (tau < c['all'] + 0.8 or N == 330)
        k.lab(1447, 800, 'THIRTY PAPERS, DRAWN AT RANDOM', k.LWH, k.w('thirty', 0.5, 0.3) * (1 - k.w('every', 0.4, -0.4)), 28); a = k.to('all', 0.5, 0.2) * (1 - rd) * (1 - fd); k.lab(1786, 690, '11 X 30', k.LGR, a, 26); k.lab(1786, 728, '= 330', k.LWH, a, 38)
        if rd > 0.01:                                             # one of them, from March's fan
            x0, y0 = pt(*W0(2)); x, y = x0 + (1447 - x0) * rd, y0 + (430 - y0) * rd; h = 75 + 615 * rd; w = h * 0.72; tv = k.to('back', 0.9, 0.1); yaw = math.pi * tv + 0.06 * math.sin(0.5 * t); PW, PH = 500, 694; NL = k.w('authors', 1.7, -0.5)
            def fr(d, z): rs_ = np.random.RandomState(8); d.rounded_rectangle([80 * z, 50 * z, 420 * z, 66 * z], radius=5 * z, fill=235); d.rounded_rectangle([140 * z, 80 * z, 360 * z, 96 * z], radius=5 * z, fill=235); k.print_(d, z, rs_, 90, 136, 320, 6, 19, 7, 0.5, 200); [k.print_(d, z, rs_, a, 280, 196, 20, 18, 6, 0.7, 150) for a in (44, 260)]
            def bk(d, z): rs_ = np.random.RandomState(9); [k.print_(d, z, rs_, a, 46, 196, 19, 18, 6, 0.7, 130) for a in (44, 260)]; k.row(d, z, 44, 462, [('b', 'Notes')], 34, 220); k.print_(d, z, np.random.RandomState(91), 44, 490, 412, 7, 24, 8, 0.6, 190)
            q = k.q3(x, y, w, h, yaw=yaw, rol=0.03 * math.sin(0.4 * t)); f_ = math.cos(yaw) > 0; q = q if f_ else q[[1, 0, 3, 2]]; k.shade(q, 0.6); k.put(k.paper('88pf', PW, PH, fr, 5, 1.0, (0.36, 0.45, 0.49)) if f_ else k.paper('88pb', PW, PH, bk, 7, 1.0, (0.33, 0.42, 0.46)), q, 1.0, min(1, rd * 3))
            if not f_ and NL > 0:
                if '88n' not in k.T: k.T['88n'] = k.mask(PW, PH, lambda d, z: (k.row(d, z, 44, 462, [('b', 'Notes')], 34, 255), k.print_(d, z, np.random.RandomState(91), 44, 490, 412, 7, 24, 8, 0.6, 255)))
                up = np.clip((NL * 1.15 * 270 - (np.arange(PH) - 430)) / 40, 0, 1).astype('float32')[:, None]; k.lay(k.T['88n'] * up, q, k.GO, 1.7 * rd); M = k.hom(PW, PH, q); ct = k.at(M, [(250, 560)])[0]; k.glow(ct[0], ct[1], k.GO, 0.26 * NL * rd, 230, 90); bx = k.sub(M, 26, 420, 448, 250); k.line(np.concatenate([bx, bx[:1]]), k.GO, 0.9 * NL * rd, 1.6)
            k.lab(1447, 806, 'THE NOTES AT THE BACK', k.LGO, k.w('back', 0.5) * rd, 28)
        if wr > 0.01:                                             # five guesses, laid down face up one after another
            for j in range(4, -1, -1):
                v = float(np.clip((tau - (c['wrote'] - 0.05 + 0.24 * j)) / 0.45, 0, 1)); e = float(k.sp(v)); x, y, w = 1095 + 176 * j, 445 + 60 * (1 - e), 160.0; ro = (-0.05, 0.03, -0.02, 0.05, -0.03)[j]; big = j == 0 and mn > 0.5
                if v <= 0: continue
                if j == 0: x += (1447 - x) * mn; y += (184 - y) * mn; w += (740 - w) * mn; ro *= 1 - mn
                else: x += (1786 + (j - 2.5) * 34 - x) * mn; y += (742 - y) * mn; w += (92 - w) * mn; ro += (j - 2.5) * 0.10 * mn
                h = w * (0.62 + (0.36 - 0.62) * (mn if j == 0 else 0)); q = k.q3(x, y, w, h, rol=ro); k.shade(q, 0.5 * v, 5, 10); k.put(k.card('88g%d' % big, 360, 130 if big else 224), q, 1.4, v)
                if j or mn < 0.6: M = k.hom(360, 224, q); a = v * (1 if j else 1 - mn / 0.6); [k.line(k.at(M, [(40 + p_ * 280 * f_, 60 + r_ * 50 + 9 * math.sin(p_ * 40 + j * 2 + r_)) for p_ in np.linspace(0, 1, 60)]), k.GO, 0.9 * a, 1.3, upto=k.w('wrote', 0.6, 0.24 * j + 0.2)) for r_, f_ in enumerate((1.0, 0.85, 0.5))]
                if j == 0 and mn > 0.6: k.ink('The turn comes between', x, y - 72, 44, k.GO, 1.2 * k.w('main', 0.7, 0.25)); k.ink('June and September', x, y - 8, 54, k.GO, 1.5 * k.w('june', 0.6, -0.15)); yr = k.w('main', 0.9, 0.5); jw = k.w('june', 0.9, -0.1); k.line([(x - 300, y + 62), (x + 300, y + 62)], k.MOO, 0.5 * yr, 1.4, upto=yr); [(k.line([(x - 300 + 60 * i_, y + 52), (x - 300 + 60 * i_, y + 72)], k.MOO, 0.7 * yr, 1.4), k.ink('JFMAMJJASON'[i_], x - 300 + 60 * i_, y + 94, 26, k.GO if 5 <= i_ <= 8 else k.MOO, (0.45 + (0.9 * jw if 5 <= i_ <= 8 else 0)) * yr)) for i_ in range(11)]; k.line([(x, y + 62), (x + 180, y + 62)], k.GO, 2.4 * jw, 5.0, upto=jw); k.glow(x + 90, y + 62, k.GO, 0.22 * jw, 100, 14)
            k.lab(1447, 590, 'FIVE GUESSES, BEFORE ANY PAPER IS READ', k.LGO, k.w('wrote', 0.5, 0.3) * (1 - k.w('main', 0.4, -0.3)), 28)
        return k.done(1000, 60, 1900, 850)

    def k_countframe(s, cfg, u, tau, t):
        """A counting frame: eleven wires, thirty beads on each. The papers that say so drop to the foot and burn. One line of light marks one in five. Then all fifty-four step forward, thirty of them for the research itself."""
        k = s._G88(s, cfg, u, tau, t, (0, 40, 985, 880)); k.ef = 20; c = k.cue; zz = k.w('by', 1.6, -0.4); pan = k.w('then', 1.4, -0.9)
        Z = 1.62 - 0.62 * zz; fx, fy = 270 + 150 * pan + (492 - 420) * zz, 640 + (468 - 640) * zz; pt = lambda x, y: (492 + (x - fx) * Z, 468 + (y - fy) * Z); back = k.w('andacross', 0.9, 0.5); proof = k.w('credited', 0.9, -0.2); dimm = (1 - 0.90 * back) * (1 - 0.85 * proof)
        X = lambda m: 112 + 76 * m; bh = 16.8; TOP, BOT = 150, 790; bw = 58; fc = np.array([0.085, 0.120, 0.110], 'float32')
        for x0, y0, x1, y1 in ((52, TOP - 26, 932, TOP - 4), (52, BOT + 2, 932, BOT + 26), (40, TOP - 34, 64, BOT + 34), (920, TOP - 34, 944, BOT + 34)):
            a, b = pt(x0, y0), pt(x1, y1); q = np.array([a, (b[0], a[1]), b, (a[0], b[1])], 'float32'); k.fill(q, fc * dimm, 1.0); k.line([q[0], q[1]], k.MOO, 0.42 * dimm, 1.2); k.line([q[0], q[3]], k.MOO, 0.32 * dimm, 1.2); k.line([q[3], q[2]], k.MOO, 0.10 * dimm, 1.2)
        if 'abead' not in k.T:
            w, h = 174, 51; Y, Xx = np.mgrid[0:h, 0:w].astype('float32'); xn = (Xx + 0.5) / w * 2 - 1; yn = (Y + 0.5) / h * 2 - 1; r = 1 - 0.72 * np.abs(yn) ** 1.25; m = np.clip((r - np.abs(xn)) * w / 3.2, 0, 1) * np.clip((0.97 - np.abs(yn)) * 22, 0, 1); nx = np.clip(xn / np.maximum(r, 0.05), -1, 1); L = (0.22 + 0.60 * np.clip(-0.45 * nx + 0.75 * np.sqrt(1 - nx ** 2) - 0.55 * yn, 0, 1.4) + 1.0 * np.exp(-((nx + 0.45) / 0.10) ** 2 - ((yn + 0.42) / 0.16) ** 2) + 0.25 * np.exp(-(yn / 0.07) ** 2)) * m; k.T['abead'] = np.dstack([L, L, L, m]).astype('float32')
        BT = k.T['abead']; keyt = {0: ('almost', 0.0), 1: ('almost', 0.35), 2: ('almost', 0.7), 3: ('seven', -0.25), 4: ('seven', 0.1), 5: ('six', -0.35), 10: ('thirteen', -0.55)}; tot = 0
        bounce = lambda p: (p / 0.72) ** 2 if p < 0.72 else 1 - 0.10 * math.sin(math.pi * (p - 0.72) / 0.28)
        for m in range(11):
            n = k.DRAW[m]; x = X(m); a, b = pt(x, TOP - 6), pt(x, BOT + 4)
            if a[0] < -80 or a[0] > 1060: continue
            k.line([a, b], k.MOO, 0.42 * dimm, 1.2); ky, lg = keyt.get(m, ('by', 0.45 + 0.16 * (m - 6))); t0 = c[ky] + lg
            for i in range(30):                                    # i = 0 is the lowest
                y = TOP + (30 - i) * bh - bh / 2; on = 0.0
                if i < n: p = float(np.clip((tau - t0 - 0.075 * i) / 0.42, 0, 1)); y += (BOT - (i + 0.5) * bh - y) * (bounce(p) if p > 0 else 0.0); on = float(ease(p * 1.4)); tot += p >= 1
                sx, sy = pt(x, y); g = (k.GRN * 1.25 * (1 - 0.35 * back) * (0.85 + 0.15 * math.sin(i * 1.7 + m))) * (1 - on) + k.GLD * 0.95 * on; k.tx('abead', BT, sx, sy, bw * Z, bh * Z * 0.97, g * dimm, 1.0)
                if on > 0.3: k.glow(sx, sy, k.GO, 0.085 * on * dimm, 34 * Z, 15 * Z)
            ly = pt(0, BOT + 34)[1]; inx = 1 if 60 < a[0] < 930 else 0; k.lab(a[0], min(ly, 832) if Z > 1.1 else ly, k.MON[m], k.LGO if m in (5, 10) else k.LGR, (1 - back) * inx, 24)
            k.lab(a[0], pt(0, BOT - n * bh)[1] - (52 if n in (6, 13) else 42) * (0.6 + 0.4 * Z), '%d' % n, k.LGO, float(np.clip((tau - t0 - 0.075 * n - 0.35) / 0.35, 0, 1)) * (1 - back) * inx, 30 if n not in (6, 13) else 40)
        assert tot <= 54 and (tau < c['of30'] + 0.9 or tot == 54), tot
        o5 = k.to('five', 0.7, 0.1) * (1 - back)
        if o5 > 0: y5 = BOT - 6 * bh - 1; a, b = pt(66, y5), pt(918, y5); k.line([a, b], k.WHT, 1.1 * o5, 1.5, upto=o5, dash=16); k.lab(pt(X(2), 0)[0], pt(0, y5)[1] - 40, '1 IN 5 = 6 OF 30', k.LWH, o5, 26)
        if back > 0.02:                                           # the fifty-four, in one block: thirty of them name research itself
            src = [(m, i) for m in range(11) for i in range(k.DRAW[m])]; od = np.random.RandomState(5).permutation(54); half = k.to('half', 0.7, 0.5); z1 = 1 - 0.45 * proof
            for j in range(54):
                m, i = src[od[j]]; x0, y0 = pt(X(m), BOT - (i + 0.5) * bh); f = float(ease(np.clip(back * 1.5 - 0.009 * j, 0, 1))); x1 = 492 + (j % 9 - 4) * 92 * z1; y1 = 300 - 120 * proof + (j // 9) * 52 * z1; x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; b = 1.0 + 0.4 * half if j < 30 else 1.0 - 0.74 * half; k.tx('abead', BT, x, y, 80 * z1 * f + bw * (1 - f), 23 * z1 * f + 16 * (1 - f), k.GLD * b, min(1, f * 3)); k.glow(x, y, k.GO, 0.09 * b * f, 44 * z1, 18 * z1)
            k.lab(492, 620 - 260 * proof, 'THE RESEARCH ITSELF: 30 OF 54', k.LGO, k.to('half', 0.6, 0.7), 30)
        if proof > 0.02:                                          # what the notes name
            for j, (ky, sym, nm, fnt) in enumerate((('proofs', 'Q.E.D.', 'PROOFS', 'b'), ('deriv', 'dy/dx', 'DERIVATIONS', 'i'), ('checks', None, 'CHECKS', 'b'))):
                v = k.to(ky, 0.55, 0.12); x, y = 190 + 302 * j, 560 + 50 * (1 - float(k.sp(v)))
                if v <= 0: continue
                k.tx('abead', BT, x, y, 290, 166, k.GLD * 0.55, v); k.glow(x, y, k.GO, 0.25 * v, 120, 60)
                if sym: mm = k.type_([(fnt, sym)], 62, 2); hh, ww = mm.shape; k.lay(mm, k.rect(x - ww / 2 + 2, y - hh / 2 + 1, ww, hh), (1.0, 0.8, 0.4), 0.55 * v); k.lay(mm, k.rect(x - ww / 2, y - hh / 2 - 2, ww, hh), (0.05, 0.02, 0), 0.4 * v, 1.0 * v)
                else:
                    if '88tick' not in k.T: k.T['88tick'] = k.mask(120, 90, lambda d, z: d.line([(26 * z, 46 * z), (50 * z, 70 * z), (94 * z, 18 * z)], fill=255, width=int(11 * z), joint='curve'))
                    k.lay(k.T['88tick'], k.rect(x - 58, y - 42, 120, 90), (1.0, 0.8, 0.4), 0.55 * v); k.lay(k.T['88tick'], k.rect(x - 60, y - 45, 120, 90), (0.05, 0.02, 0), 0.4 * v, 1.0 * v)
                k.lab(x, 660, nm, k.LGO, v, 28)
            k.lab(492, 760, 'NOT ONLY WORDING', k.LWH, k.w('wording', 0.6, -0.7), 28)
        k.tops(142 - 20 * zz, 1.0, 46, 0, 985); k.keep()
        return k.done(60, 140, 960, 840)

    def k_fivebells(s, cfg, u, tau, t):
        """Five bells on a beam, one for each guess. They ring one after another. A line is written: the turn came in June. All hang still and gold: finished. Then the camera goes down past them, and in the dark below hangs a sixth, much bigger, that has not been rung."""
        k = s._G88(s, cfg, u, tau, t, (985, 40, 1920, 880)); k.ef = 24; c = k.cue
        if 'bell' not in k.T:
            n = 560; w = 760; Y, X = np.mgrid[0:n, 0:w].astype('float32'); y = (Y + 0.5) / 500.0 - 0.02; x = ((X + 0.5) - w / 2) / 500.0; prof = lambda v: np.interp(v, [0, 0.015, 0.05, 0.12, 0.25, 0.5, 0.72, 0.86, 0.95, 1.0], [0.10, 0.20, 0.285, 0.325, 0.345, 0.395, 0.475, 0.575, 0.665, 0.69]).astype('float32')
            R_ = cv2.GaussianBlur(np.repeat(prof(np.clip((np.arange(n) + 0.5) / 500 - 0.02, 0, 1))[:, None], 4, 1), (0, 0), 4)[:, :1]; sl = np.gradient(R_[:, 0])[:, None] * 500; bulge = 0.095 * np.sqrt(np.clip(1 - (x / 0.69) ** 2, 0, 1)); xn = np.clip(x / np.maximum(R_, 1e-3), -1, 1); m = np.clip((R_ - np.abs(x)) * 500, 0, 1) * np.clip(y * 500 + 1, 0, 1); m = np.where(y > 1.0, np.clip((1.0 + bulge - y) * 500, 0, 1) * (np.abs(x) < 0.69), m)
            nz = np.sqrt(np.clip(1 - xn ** 2, 0, 1)); ny = -sl / np.sqrt(1 + sl ** 2); L = 0.10 + 0.55 * np.clip(-0.62 * xn + 0.45 * nz - 0.35 * ny, 0, 1) + 0.95 * np.exp(-((xn + 0.52) / 0.085) ** 2) + 0.22 * np.exp(-((xn + 0.20) / 0.05) ** 2) + 0.42 * np.exp(-((xn - 0.90) / 0.07) ** 2)
            for a, h_ in ((0.135, 0.006), (0.165, 0.004), (0.70, 0.006), (0.735, 0.004), (0.90, 0.007)): d = y - a - 0.09 * nz * (a - 0.1); L = L * (1 - 0.55 * np.exp(-((d - h_) / h_) ** 2)) + 0.30 * np.exp(-((d + h_ * 0.6) / h_) ** 2) * (0.4 + nz)
            L = L * (0.80 + 0.40 * cv2.resize(k.noise(512, 512, 40, 8), (w, n))) * m; k.T['bell'] = np.dstack([L, L, L, m]).astype('float32')
        T_ = k.T['bell']; BZ = np.array([1.15, 0.70, 0.30], 'float32'); dn = k.w('itwasnot', 2.6, -0.3); cy = -760 * dn; done_ = k.w('finished', 1.0, -0.4); XB = [1096 + 172 * j for j in range(5)]; HB = [172, 164, 156, 148, 140]; by = 112 + cy
        ring_ = [c['all'] - 0.05 + (c['true'] + 0.2 - c['all']) * j / 4.0 for j in range(5)]; again = {0: c['turnfell'], 2: c['august'], 3: c['november']}; wu = k.w('wrote', 0.7, -0.1); veil = wu * (1 - 0.35 * done_)
        q = np.array([(985, by - 34), (1920, by - 34), (1920, by - 4), (985, by - 4)], 'float32'); k.fill(q, (0.070, 0.082, 0.070), 1.0); k.line([q[0], q[1]], k.MOO, 0.45, 1.3); k.line([q[3], q[2]], k.MOO, 0.12, 1.2)
        for g_ in range(6): k.line([(985, by - 29 + 4 * g_ + 1.5 * math.sin(g_ * 5)), (1920, by - 29 + 4 * g_ + 2.0 * math.sin(g_ * 3))], k.MOO, 0.035, 1.0)
        NM = (('THE TURN', 'JUN TO SEP', 'JUNE'), ('APRIL', 'AT MOST 3', '1'), ('AUGUST', 'AT LEAST 8', '9'), ('NOVEMBER', 'AT LEAST 9', '13'), ('JUL TO NOV', '3 X JAN-MAY', '41 TO 7')); la = 1 - k.w('itwasnot', 0.7, -0.3)
        for j in range(5):
            h = HB[j]; x = XB[j]; rg = [ring_[j]] + ([again[j]] if j in again else []); an = 0.012 * math.sin(0.8 * t + j); lit = 0.0; dr0 = 340 if j % 2 else 40
            for r0 in rg:
                q_ = tau - r0
                if q_ > -0.25: an += 0.24 * math.exp(-max(0, q_) / 1.5) * math.sin(5.4 * q_ + 0.2) * float(np.clip((q_ + 0.25) / 0.25, 0, 1))
                if q_ > 0: lit = max(lit, math.exp(-q_ / 1.6)); [k.ring(x, by + dr0 + 0.75 * h, 40 + 200 * f_, 34 + 165 * f_, k.GO, 0.75 * (1 - f_) ** 2, 1.4) for f_ in [((q_ - 0.22 * w_) / 1.5) for w_ in range(3)] if 0 < f_ < 1]
            held = float(np.clip((tau - ring_[j]) / 0.3, 0, 1)); g = (0.40 + 0.60 * held + 0.9 * lit) * (1 - 0.70 * veil); dr = 340 if j % 2 else 40; at = lambda d_: (x - math.sin(an) * d_, by + math.cos(an) * d_)
            k.line([(x, by - 4), at(dr + 4)], k.MOO, 0.8, 2.6); hc = at(dr + h * 1.14); k.bead(hc[0] + an * 60, hc[1], 0.075 * h, BZ, 0.45 * g, 1.0); bc = at(dr + 0.54 * h); k.tx('bell', T_, bc[0], bc[1], 1.52 * h, 1.12 * h, BZ * g, 1.0, rol=an); k.glow(bc[0], bc[1], k.GO, (0.12 * held + 0.34 * lit) * (1 - 0.6 * veil), 0.7 * h, 0.65 * h)
            ty = by + dr0 + 1.22 * h + 10; a = k.w(0.2, 0.6, 0.08 * j) * la * (1 - wu); ty -= 8; k.lab(x, ty, NM[j][0], k.LWH, a, 26); k.lab(x, ty + 33, NM[j][1], k.LIC, a, 25); k.lab(x, ty + 68, NM[j][2], k.LGO, held * la * (1 - wu), 40 if j < 4 else 34)
        # the write-up: one line, written
        if wu > 0 and la > 0: q = k.q3(1447, 470 + cy * 0.6 + 24 * (1 - wu), 760, 150); k.shade(q, 0.5 * wu * la); k.put(k.card('88w', 760, 150), q, 1.4, wu * la); k.ink('The turn came in', 1447 - 92, 470 + cy * 0.6, 58, k.GO, 1.25 * wu * la * k.w('wrote', 0.8, 0.2)); k.ink('June.', 1447 + 226, 470 + cy * 0.6, 58, k.GO, 1.8 * wu * la * k.w('injune', 0.4, -0.1)); k.glow(1447, 470, k.GO, 0.26 * done_ * la, 330, 70)
        if dn > 0.02:                                             # the sixth
            e = k.w('itwasnot', 2.6, 0.1); y0 = 230 + 620 * (1 - dn); H_ = 455; tp = k.w('onemore', 1.6, -0.3); an = 0.004 * math.sin(0.5 * t); k.glow(1447, y0 + 260, k.MI, 0.12 * tp, 220, 230); k.line([(1444, 30), (1444, y0 + 12)], k.MOO, 0.5 * e, 2.4); k.line([(1450, 30), (1450, y0 + 12)], k.MOO, 0.35 * e, 2.0, dash=9); k.bead(1447, y0 + H_ * 1.10, 30, k.MOO, 0.05, e)
            k.tx('bell', T_, 1447, y0 + 0.54 * H_, 1.52 * H_, 1.12 * H_, np.array([0.22, 0.40, 0.34], 'float32') * (0.35 + 0.85 * tp), e, rol=an); k.lab(1650, 150, 'ONE MORE TEST', k.LMI, tp * dn, 34); k.lab(1447, 806, 'LEFT FOR LAST, NOT YET RUNG', k.LIC, k.w('last', 0.5, -0.9), 28)
        return k.done(1000, 60, 1900, 850)

    def k_paperfleet(s, cfg, u, tau, t):
        """A night sea with a month of papers on it, folded into boats, and a lighthouse whose beam goes over every one. Thirty in a small light; then all 1,256. Twenty come close to be checked and nineteen agree. Fog shuts it away; in the fog two buoys and a rule. Then the fog opens."""
        k = s._G88(s, cfg, u, tau, t, (0, 40, 985, 880)); k.ef = 20; c = k.cue; NB = 1256
        if 'boat' not in k.T:
            def dr():
                k.fill([(8, 62), (152, 62), (126, 96), (34, 96)], (0.95, 0.95, 0.95)); k.fill([(8, 62), (80, 70), (72, 96), (34, 96)], (0.62, 0.62, 0.62)); k.fill([(80, 10), (116, 64), (80, 70)], (1.0, 1.0, 1.0)); k.fill([(80, 10), (44, 64), (80, 70)], (0.55, 0.55, 0.55))
            k.T['boat'] = k.bake('boat', 160, 104, dr); rs = np.random.RandomState(12); gx, gz = np.meshgrid(np.arange(38), np.arange(34)); g = np.stack([gx.ravel() + 0.5 * (gz.ravel() % 2), gz.ravel()], 1).astype('float32'); g = g[rs.permutation(len(g))[:NB]] + rs.uniform(-0.30, 0.30, (NB, 2)); X = (g[:, 0] - 19) * 1.0; Zz = g[:, 1] * 1.25; k.T['fleet'] = dict(x=X.astype('float32'), z=Zz.astype('float32'), ph=rs.uniform(0, 6.28, NB), od=np.argsort(-Zz)); assert len(X) == NB
        F = k.T['fleet']; BT = k.T['boat']; rise = float(ease((tau - 2.2) / 5.6)); k.eye((0, 5.2 + 18.8 * rise, -7.5 - 9.5 * rise), (0, 0, 10 + 9 * rise), 900, (492, 520 - 20 * rise)); P = np.stack([F['x'] + 0.12 * np.sin(0.4 * t + F['ph']), 0.12 * np.sin(1.1 * t + F['ph']), F['z']], 1); q, dz = k.pr(P); sz = k.fc * 0.80 / dz
        fog = k.w('kept', 2.2, -0.4) * (1 - k.w('thenopen', 1.3, 0.0)); chk = k.w('person', 0.9, -0.5) * (1 - k.w('kept', 0.8, -0.6)); th30 = k.to('thirty', 0.7, 0.2) * (1 - k.to('allof', 0.6, 0.0)); al_ = k.to('allof', 1.4, 0.6); op = k.w('thenopen', 0.7, -0.1)
        # the water: light in long low bands
        Y = np.arange(896, dtype='float32') + 0.5; hz = 150.0; wn = k.noise(512, 512, 60, 21); yy = np.clip(Y - hz, 1, 999); row = wn[(5200 / yy + 1.2 * t).astype(int) % 512]; xx = ((np.arange(985)[None] * (0.35 + 60 / (yy[:, None] + 40)) + 9 * t).astype(int)) % 512; W_ = np.take_along_axis(row, xx, 1); fall = np.exp(-yy / 420) * np.clip((Y - hz) / 20, 0, 1); k.C[:896, :985] += (np.clip(W_ - 0.42, 0, 1) * 0.12 * fall[:, None] + 0.018 * fall[:, None])[..., None] * np.array([0.45, 0.95, 0.90], 'float32'); k.glow(492, hz, k.MOO, 0.07, 520, 26)
        # the lighthouse, on the far edge, and its beam
        lx, ly = 742.0, 96.0; k.fill([(lx - 13, ly + 12), (lx + 13, ly + 12), (lx + 21, ly + 92), (lx - 21, ly + 92)], (0.12, 0.17, 0.18)); k.fill([(lx - 16, ly + 34), (lx + 16, ly + 34), (lx + 18, ly + 52), (lx - 18, ly + 52)], (0.055, 0.13, 0.105)); k.fill([(lx - 60, ly + 92), (lx + 66, ly + 92), (lx + 90, ly + 106), (lx - 90, ly + 106)], (0.02, 0.035, 0.035)); k.line([(lx - 13, ly + 12), (lx - 21, ly + 92)], k.MOO, 0.5, 1.2); k.fill(k.rect(lx - 10, ly - 10, 20, 20), (0.10, 0.2, 0.15)); k.fill([(lx - 14, ly - 10), (lx, ly - 24), (lx + 14, ly - 10)], (0.10, 0.14, 0.15))
        on = k.w('runs', 0.6, -0.3) * (1 - 0.9 * th30) * (1 - 0.75 * chk) * (1 - k.w('kept', 0.9, -0.2) * (1 - op)); a0, a1 = math.pi * 0.985, math.pi * 0.05; late = tau > c['kept'] + 2.5
        if tau < c['thirty'] - 0.3: f = (tau - c['tracker']) / (c['notes'] + 0.2 - c['tracker'])
        elif tau < c['person']: f = (tau - c['allof'] + 0.35) / 1.5
        elif not late: f = 2.0
        else: f = (tau - c['thenopen']) / 1.35
        an = a0 + (a1 - a0) * (f if f < 1.5 else 0.5 + 0.4 * math.sin(0.5 * tau)); k.glow(lx, ly, k.MI, 0.9 * on, 24); k.dots([lx], [ly], k.MI, 260 * on, 5.0); X8, Y8 = k.N8; da = np.arctan2(Y8 - ly, X8 - lx) - an; rr = np.hypot(X8 - lx, Y8 - ly); k.G += (np.exp(-(da / 0.075) ** 2) * np.exp(-rr / 900) * 0.30 * on * (Y8 > ly - 6) * np.clip(rr / 40, 0, 1))[..., None] * k.MI
        ba = np.arctan2(q[:, 1] - ly, q[:, 0] - lx); hit = np.exp(-((ba - an) / 0.085) ** 2) * on; seen = np.clip((ba - an) / 0.05, 0, 1) if f < 1.5 else np.ones(NB)
        small = np.zeros(NB, bool); small[np.argsort(np.hypot(q[:, 0] - 470, (q[:, 1] - 560) * 1.35))[:30]] = True; assert small.sum() == 30
        if late: mint = seen * 1.2 * (op > 0)
        elif tau >= c['allof'] - 0.4: mint = seen * 0.95
        else: mint = seen * 0.75 * k.w('tracker', 0.3) * (1 - th30) * (tau < c['allof'] - 0.4)
        dimm = (1 - 0.72 * chk) * (1 - 0.86 * fog)
        for i in F['od']:
            if q[i, 0] < -20 or q[i, 0] > 1000 or q[i, 1] > 890: continue
            g = np.array([0.105, 0.150, 0.155], 'float32') * (1 - 0.55 * th30) + k.MI * (0.42 * mint[i] + 1.5 * hit[i]) + (k.GO * 1.05 * th30 if small[i] else 0); w = sz[i]; k.tx('boat', BT, q[i, 0], q[i, 1] - 0.3 * w, w, w * 0.65, g * dimm * (1 + 1.3 * (1 - rise) * min(1.0, 9 / dz[i])) * min(1.0, (dz[i] - 2) / 4 + 0.35), 1.0, rol=0.10 * math.sin(0.9 * t + F['ph'][i]) if w > 18 else 0.0)
        k.C[:896, :985] *= (1 - 0.85 * np.clip((Y - 800) / 30, 0, 1))[:, None, None]
        if th30 > 0: k.glow(470, 548, k.GO, 0.30 * th30, 105, 74); k.lab(470, 660, 'THIRTY', k.LGO, k.w('thirty', 0.35, -0.45) * (1 - k.w('allof', 0.3, -0.3)), 34)
        k.lab(492, 826, 'JUNE: 1,256 PAPERS, ONE BOAT EACH', k.LMI, al_ * (1 - k.w('person', 0.5, -0.5)), 26); k.lab(866, 84, 'THE TRACKER', k.LMI, k.w('tracker', 0.5, 0.1) * (1 - fog), 24)
        if chk > 0.01:                                            # twenty of its calls, checked by a person
            for j in range(20):
                x, y = 135 + 79 * (j % 10), 590 + 104 * (j // 10) + 60 * (1 - chk); v = float(np.clip((tau - (c['checked'] + (c['twenty'] - 0.55 - c['checked']) * j / 19.0)) / 0.3, 0, 1)); no = j == 13; g = np.array([0.30, 0.38, 0.40], 'float32') * (1 - v) + (k.CO * 0.95 if no else k.MI * 0.85) * v; k.tx('boat', BT, x, y + 3 * math.sin(1.2 * t + j), 74, 48, g, chk, rol=0.05 * math.sin(t + 2 * j) + (0.35 * v if no else 0)); k.glow(x, y, k.CO if no else k.MI, 0.13 * v * chk, 40)
                if v > 0 and not no: k.line([(x - 9, y + 38), (x - 2, y + 45), (x + 12, y + 30)], k.MI, 1.5 * v * chk, 1.8, upto=v)
            k.lab(492, 806, 'A PERSON AGREED WITH ABOUT 19 IN 20', k.LMI, k.w('nineteen', 0.5, -1.3) * (1 - k.w('kept', 0.4, -0.3)), 28)
        if fog > 0.01:
            n1 = k.noise(512, 512, 170, 31); ys = np.arange(0, 896, 4); xs = np.arange(0, 988, 4); a = n1[(ys[:, None] // 2 + int(9 * t)) % 512, ((xs[None] * 0.42 + 34 * t).astype(int)) % 512]; b = k.noise(512, 512, 90, 37)[(ys[:, None] // 2 + 90 + int(16 * math.sin(0.3 * t))) % 512, ((xs[None] * 0.9 - 26 * t).astype(int)) % 512]; den = cv2.GaussianBlur(np.clip(0.35 + 0.9 * (0.55 * a + 0.45 * b), 0, 1).astype('float32'), (0, 0), 3); den = cv2.resize(den, (988, 896), interpolation=cv2.INTER_LINEAR)[:, :985]; x_ = np.linspace(0, 1, 985, dtype='float32')[None]; fr_ = np.clip(k.w('kept', 2.2, -0.4) * 1.5 - x_ * 0.5, 0, 1); gap = k.w('thenopen', 1.2, -0.25); pt_ = np.clip((np.abs(x_ - 0.5) * 2 - 1.25 * gap + 0.15) / 0.3, 0, 1) if gap > 0 else 1.0; soft = np.clip((1 - x_) / 0.22, 0, 1) ** 1.3 * (np.clip((Y - 40) / 190, 0, 1) * np.clip((872 - Y) / 170, 0, 1))[:, None]; den = np.clip(den * 2.5 - 1.15, 0, 1); al = (np.clip(den * 0.30 + 0.74, 0, 1) * fr_ * pt_ * (0.35 + 0.65 * soft) * 0.96)[..., None]; k.C[:896, :985] = k.C[:896, :985] * (1 - al) + al * np.array([0.052, 0.088, 0.092], 'float32') * ((0.10 + 1.75 * den) * soft)[..., None]; k.G *= 1 - 0.9 * fog
            k.lab(492, 300, 'ITS FILE: CLOSED', k.LMI, k.w('kept', 0.6, 0.5) * (1 - k.w('thenopen', 0.3, -0.3)), 32); k.lab(492, 346, 'UNTIL MY COUNT WAS PUBLISHED', k.LGR, k.w('until', 0.6) * (1 - k.w('rule', 0.5, -0.3)), 26); ru = k.w('rule', 0.9, -0.5) * (1 - k.w('thenopen', 0.35, -0.3))
            if ru > 0.01:                                          # the rule: between the buoys, or not
                y0 = 600; xa, xb = 190, 560; bob = lambda p_: 5 * math.sin(1.3 * t + p_); k.line([(60 + i * 8, y0 + 34 + 3 * math.sin(i * 0.5 + 1.5 * t)) for i in range(110)], k.MOO, 0.45 * ru, 1.2, taper=0.12); k.line([(xa, y0 - 44 + bob(0)), (xb, y0 - 44 + bob(2))], k.GO, 1.5 * ru, 2.0, upto=k.w('rule', 0.8))
                for x, p_ in ((xa, 0), (xb, 2)): y = y0 + bob(p_); k.fill([(x - 30, y + 26), (x + 30, y + 26), (x + 12, y - 30), (x - 12, y - 30)], (0.42, 0.24, 0.06), ru); k.fill([(x - 25, y + 10), (x + 25, y + 10), (x + 19, y - 8), (x - 19, y - 8)], (0.09, 0.05, 0.02), ru); k.bead(x, y - 44, 12, k.GO, 1.2, ru)
                k.lab((xa + xb) / 2, y0 + 62, 'WHAT 30 PAPERS CAN EXPLAIN', k.LGO, ru, 26); fl = k.w('number', 0.7, -0.4); out = k.to('outside', 1.2, 0.3); x = 375 + 425 * out; y = y0 + bob(4) - 6 - 40 * (1 - fl); wr = k.w('oneof', 0.5, -0.1); k.bead(x, y, 27, k.MI, 0.9 + 0.3 * wr * math.sin(4 * t), fl * ru); k.ink('?', x, y - 70, 58, k.MI if out < 0.9 else k.CO, 1.3 * fl * ru); k.lab(800, y0 + 62, 'ITS NUMBER', k.LMI, out * ru, 26); k.lab(492, 760, 'THEN ONE OF US IS WRONG', k.LCO, wr * ru, 32)
        k.keep(); fl_ = k.ping('thenopen', 0.3, 0.6) if late else 0; k.glow(lx, ly, k.MI, 0.7 * fl_, 150, 110)
        return k.done(40, 130, 960, 840)

    def k_climbingvine(s, cfg, u, tau, t):
        """A vine climbs a trellis. Its height at each month's post is the tracker's share, on one honest scale. It is low in June, passes the one-in-five rail in August, and leaps in September. A second plant, mathematics, is known at two posts only."""
        k = s._G88(s, cfg, u, tau, t, (985, 40, 1920, 880)); k.ef = 20; c = k.cue; X0, DX = 1104, 74.0; Y0, PX = 792, 15.6; zi = k.to('three', 2.4, 0.1) * (1 - k.w('notonly', 1.5, -0.45)); ZV = 1 + 1.15 * zi; qx, qy = X0 + DX * 7.35, Y0 - PX * 27.5; ex_, ey_ = qx + (1450 - qx) * zi, qy + (455 - qy) * zi; X = lambda m: ex_ + (X0 + DX * m - qx) * ZV; Y = lambda p: ey_ + (Y0 - PX * p - qy) * ZV; ins = lambda y_: 1.0 if 66 < y_ < 800 else 0.0; SH = [100 * a / b for a, b in k.TRK]; assert abs(SH[5] - 7.56) < .01 and abs(SH[7] - 21.5) < .01 and abs(SH[8] - 34.7) < .01
        ap = k.w(0.0, 1.0); wd = np.array([0.070, 0.098, 0.092], 'float32'); no = k.w('notonly', 0.6)      # the trellis: a rail every ten in a hundred
        yt_, yb_ = max(40.0, Y(44.6)), min(806.0 + 60 * zi, Y(-1))
        for m in range(11): inx = float(1062 < X(m) < 1880); hw_ = 4 * ZV ** 0.7; k.fill(k.rect(X(m) - hw_, yt_, 2 * hw_, yb_ - yt_), wd * 0.8, ap * inx); k.line([(X(m) - hw_, yt_), (X(m) - hw_, yb_)], k.MOO, 0.16 * ap * inx, 1.0); k.lab(X(m), Y0 + 20, k.MON[m], k.LMI if m in (5, 7, 8) else k.LGR, ap * float(1062 < X(m) < 1848), 22 if zi < 0.5 else 28)
        for p in (0, 10, 20, 30, 40):
            y = Y(p); hot = k.to('oneinfive2', 0.6, 0.3) * (1 - 0.7 * no) if p == 20 else 0; k.fill(k.rect(1062, y - 5, 822, 10), wd, ap * ins(y)); k.line([(1062, y - 5), (1884, y - 5)], k.MOO, 0.26 * ap * ins(y), 1.0); ap_ = ap * ins(y); k.lab(1030, y - 15, '%d%%' % p, k.LMI if hot > 0.5 else k.LGR, ap_, 22 if zi < 0.5 else 26)
            if hot > 0: k.line([(1062, y), (1884, y)], k.WHT, 1.2 * hot, 1.8, upto=k.to('oneinfive2', 0.6, 0.3)); k.glow(1470, y, k.MI, 0.14 * hot, 420, 14)
        G = float(np.interp(tau, [0.1, c['ninety'] + 0.5, c['by'], c['august'] + 0.15, c['september'], c['three'] - 0.1, c['notonly'] - 0.2, c['notonly'] + 1.3], [-0.3, 5, 5, 7, 7, 8, 8, 10])); f = np.arange(0, 10.001, 0.02); L = np.stack([X(f) + 3.0 * np.sin(f * 7), Y(k.mono_(np.arange(11), SH, f))], 1); on = f <= G + 1e-6; dimv = 1 - 0.55 * no; steep = k.w('steep', 0.6, -0.2) * (1 - no)
        if on.sum() > 2:
            V = np.concatenate([[(X(0) - 14, Y(0) + 4), (X(0) - 10, Y(0) - 24)], L[on]]); V = V[(V[:, 0] > 1050) & (V[:, 1] < 860)] if zi > 0 else V
            for col, b, S, o in (((0.10, 0.36, 0.22), 1.6, 4.2, 0), (k.MI, 0.95, 1.5, -2.2)): k.line(V + (0, o), col, b * dimv, S * ZV ** 0.6)
            for i in range(4, len(f), 9):                          # leaves, wherever it has already passed: they are only leaves
                if f[i] > G: break
                if L[i, 0] < 1070 or L[i, 1] > 830: continue
                v = float(k.sp(np.clip((G - f[i]) / 0.35, 0, 1))) * ZV ** 0.75; sd = 1 if (i // 9) % 2 else -1; tn = L[min(i + 1, len(f) - 1)] - L[i - 1]; a = math.atan2(tn[1], tn[0]) + sd * (1.0 + 0.3 * math.sin(i)); k.leaf(L[i, 0], L[i, 1], (30 + 9 * math.sin(i * 1.3)) * v, a + 0.06 * math.sin(1.3 * t + i), np.array([0.13, 0.52, 0.30], 'float32') * dimv * (0.8 + 0.3 * math.sin(i * 2.1)), 0.95)
            if 0 < G < 10: tip = L[on][-1]; a = np.linspace(0, 5.2, 40); k.line(np.stack([tip[0] + 6 + (3 + 2.6 * a) * np.cos(a - 1.2), tip[1] - 8 + (3 + 2.6 * a) * np.sin(a - 1.2)], 1), k.MI, 0.9, 1.4); k.glow(tip[0], tip[1], k.MI, 0.35, 34)
        if steep > 0: k.line(L[350:401], k.WHT, 1.9 * steep, 3.0 * ZV ** 0.7, upto=k.w('steep', 0.8, -0.2)); k.glow(X(7.5), Y(28), k.MI, 0.20 * steep, 60 * ZV, 90 * ZV); k.lab(X(7) - 150, Y(30), '+13 POINTS', k.LWH, steep, 38); k.lab(X(7) - 150, Y(30) + 48, 'IN ONE MONTH', k.LIC, steep, 30)
        for m in range(11):                                       # a flower at the true height of each month
            v = float(np.clip((G - m + 0.02) / 0.25, 0, 1)); x, y = X(m) + 3.0 * math.sin(m * 7), Y(SH[m]); big = m in (5, 7, 8)
            if v > 0 and x > 1065 and y < 830: r = (11 if big else 8) * ZV ** 0.6 * float(k.sp(v)); k.bead(x, y, r, k.MI, (1.1 if big else 0.7) * dimv, 1.0); (k.ring(x, y, r + 6, r + 6, k.MI, 0.7 * v * dimv, 1.2) if big else None)
        tg = lambda m, tx, a, dx=0, dy=-52: k.lab(X(m) + dx, Y(SH[m]) + dy, tx, k.LMI, a * float(X(m) > 1130 and Y(SH[m]) < 780), 30 if zi < 0.5 else 38)
        tg(5, '7.6%', k.to('ninety', 0.5, 0.7) * (1 - no) * max(0.0, 1 - 6 * zi), 8, 22); tg(7, '21.5%', k.to('august', 0.5, 0.4) * (1 - no), -66 - 24 * zi, -52 - 6 * zi); tg(8, '34.7%', k.to('three', 0.5, 0.2) * (1 - 0.5 * no), -70 - 30 * zi, -42 - 8 * zi); tg(10, '40.4%', k.w('notonly', 0.4, 1.2) * 0.95, -24, -58)
        sp = k.w('about', 0.6, -0.4) * (1 - k.w('by', 0.6, 0.2))   # one in thirteen, not one in five: two sprigs
        if sp > 0.01:
            for n, x, ky in ((13, 1290, 'about'), (5, 1690, 'not')):
                v = k.w(ky, 0.9, -0.3) * sp; y = 300; wd_ = 26 * n if n > 5 else 34 * n
                if v <= 0: continue
                xx = np.linspace(-wd_ / 2 - 10, wd_ / 2 + 10, 40); k.line(np.stack([x + xx, y + 10 * np.sin(xx / wd_ * 3.0)], 1), (0.14, 0.42, 0.28), 1.5 * v, 2.6)
                for j in range(n): f_ = (j + 0.5) / n - 0.5; sd = -1 if j % 2 else 1; k.leaf(x + f_ * wd_, y + 10 * math.sin(f_ * 3.0), 58 * float(k.sp(np.clip(v * 1.6 - 0.03 * j, 0, 1))), sd * 1.25 + 0.05 * math.sin(t + j), k.GLD if j == n // 2 else k.GRN * 1.5, v); (k.glow(x + f_ * wd_, y + sd * 20, k.GO, 0.20 * v, 34) if j == n // 2 else None)
                k.lab(x, y + 82, '1 IN 13' if n == 13 else 'NOT 1 IN 5', k.LGO if n == 13 else k.LCO, v, 32)
                if n == 5: k.line([(x - 96, y + 58), (x + 96, y - 58)], k.CO, 1.8 * v, 2.6, upto=k.w('not', 0.5, 0.35))
        ma = k.w('mathematics', 0.8, -0.3)                         # mathematics: two reports, April and August; what lies between is only a dashed line
        if ma > 0.01:
            g4, g8 = k.to('four', 0.6, 0.3), k.to('quarter', 1.6, 0.9); A, B = np.array([X(3), Y(4)]), np.array([X(7), Y(25)]); x_ = np.linspace(0, 1, 50); k.line(A[None] + (B - A)[None] * x_[:, None], k.GO, 1.5 * g8, 2.0, upto=g8, dash=16)
            for p_, v, tx, dx, dy in ((A, g4, 'APRIL: 4%', -72, -66), (B, k.to('quarter', 0.4, 0.9), 'AUGUST: 25%', -122, -40)):
                if v > 0: [k.leaf(p_[0], p_[1], 26 * float(k.sp(v)), a_ + 0.2 * math.sin(0.5 * t), k.GLD * 0.8, v) for a_ in np.arange(6) * 1.047]; k.bead(p_[0], p_[1], 9, k.GO, 1.4, v); k.lab(p_[0] + dx, p_[1] + dy, tx, k.LGO, v * (1 - 0.45 * k.w('andpapers', 0.5)), 26)
            mg = 1 - k.w('andpapers', 0.5, -0.4); k.lab(1250, 190, 'MATHEMATICS', k.LGO, ma * mg, 36); k.lab(1250, 238, 'AS EPOCH AI REPORTS', k.LIC, ma * mg, 24)
        es = k.w('andpapers', 0.7, -0.1)
        if es > 0.01:                                             # two shoots that keep step
            g = k.to('fast', 3.0, 0.4); xb, yb = 1268, 424; tip = yb - 262 * max(0.03, g)
            k.fill(k.rect(1062, 90, 440, 400), (0.012, 0.028, 0.030), 0.72 * es)
            for sd, col, lc in ((-1, k.MI, (0.13, 0.52, 0.30)), (1, k.MOO, (0.22, 0.42, 0.50))):
                a = np.linspace(0, 1, 60) * max(0.03, g); Pv = np.stack([xb + sd * 84 + 13 * np.sin(a * 9.5 + (0 if sd > 0 else 1.6)) + 5 * a * math.sin(t), yb - 262 * a], 1); k.line(Pv, col, 1.3 * es, 3.4)
                for j in range(8):
                    if a[-1] > 0.10 + j * 0.115: q_ = Pv[int((0.10 + j * 0.115) / a[-1] * 59)]; k.leaf(q_[0], q_[1], 44 * float(k.sp(np.clip((a[-1] - 0.10 - j * 0.115) * 9, 0, 1))), (0 if j % 2 else math.pi) + (0.5 if j % 2 == 0 else -0.5) + 0.05 * math.sin(t + j), np.array(lc, 'float32'), es)
                k.glow(Pv[-1, 0], Pv[-1, 1], col, 0.25 * es, 30)
            k.line([(xb - 150, tip - 16), (xb + 150, tip - 16)], k.WHT, 0.9 * es, 1.6, dash=12); k.fill(k.rect(xb - 170, yb, 340, 8), wd * 1.6, es); k.lab(xb - 110, yb + 14, 'LONG-ESTABLISHED', k.LMI, es, 24); k.lab(xb - 110, yb + 42, 'AUTHORS', k.LMI, es, 24); k.lab(xb + 104, yb + 14, 'THE REST', k.LIC, es, 24); k.lab(xb, 98, 'IN STEP (NOT TO SCALE)', k.LWH, es, 26)
        k.lab(1470, 50, 'HEIGHT = SHARE OF THE MONTH\'S PAPERS', k.LGR, k.w(0.8, 0.6) * (1 - zi), 22)
        return k.done(1000, 90, 1900, 840)

    def k_elevenchimes(s, cfg, u, tau, t):
        """Eleven glass chimes, each as long as my draw's own range that month, and a light in each at the tracker's number. Ten light. June's is just under the lip. Then forty-three matches, and one takes. Then two trays. Then a ruler with marks too wide apart."""
        k = s._G88(s, cfg, u, tau, t, (0, 40, 985, 880)); k.ef = 20; c = k.cue; X = lambda m: 118 + 79 * m; Y0, PX = 806, 9.7; Y = lambda p: Y0 - PX * p
        if 'cp' not in k.T:                                       # the exact 95 percent range for n of 30, worked out here
            cdf = lambda n, p: sum(math.comb(30, i) * p ** i * (1 - p) ** (30 - i) for i in range(n + 1))
            def cross(g):
                a, b = 0.0, 1.0
                for _ in range(50): a, b = ((a + b) / 2, b) if g((a + b) / 2) else (a, (a + b) / 2)
                return a
            k.T['cp'] = [(100 * cross(lambda p: 1 - cdf(n - 1, p) < 0.025), 100 * cross(lambda p: cdf(n, p) > 0.025)) for n in k.DRAW]; ins = [a <= 100 * x / y <= b for (a, b), (x, y) in zip(k.T['cp'], k.TRK)]; assert ins == [i != 5 for i in range(11)], k.T['cp']; assert abs(k.T['cp'][5][0] - 7.7) < .06 and abs(k.T['cp'][5][1] - 38.6) < .06; p_ = 1 - cdf(5, 95 / 1256); assert 42 < 1 / p_ < 44.5
        CP = k.T['cp']; TR = [100 * a / b for a, b in k.TRK]; a1 = 1 - k.w('ifjunes', 0.5, -0.4)
        if a1 > 0.01:
            zf = k.to('stood', 2.2, -0.5); Z = 1 + 54.0 * zf ** 2.1; ex, ey = X(5), Y(7.6); cx, cy = ex + (400 - ex) * zf, ey + (520 - ey) * zf; pt = lambda x, y: (cx + (x - ex) * Z, cy + (y - ey) * Z); base = a1; nz_ = 1 - min(1.0, zf * 6)
            k.fill(k.rect(40, 134, 905, 14), (0.075, 0.095, 0.088), base * nz_); k.line([(40, 134), (945, 134)], k.MOO, 0.4 * base * nz_, 1.2)
            for p in (0, 20, 40, 60): y = pt(0, Y(p))[1]; k.line([(70, y), (945, y)], k.MOO, 0.16 * base * nz_, 1.0, dash=10); k.lab(74, y - 30, '%d%%' % p, k.LGR, base * nz_ * k.w(0.5, 0.6), 20)
            for m in range(11):
                lo, hi = CP[m]; v = k.w(0.4 + 0.12 * m, 0.7); x, yt = pt(X(m) + math.sin(0.9 * t + 0.7 * m) * nz_, Y(hi)); yb = pt(0, Y(lo))[1]; hw = 17 * (1 + 7.5 * zf); june = m == 5; bad = k.w('notis', 0.6, -0.1) if june else 0.0; ok = 0.0 if june else k.to('ten', 0.4, 0.2 - (10 - m) * 0.22); tcol = k.GO * (1 - bad) + k.CO * bad
                if x < -60 or x > 1040: continue
                k.line([(X(m), 148), (x, yt)], k.MOO, 0.25 * v * base * nz_, 1.0); yv = max(yt, 40.0 + 110 * zf); k.fill(k.rect(x - hw, yv, 2 * hw, yb - yv), tcol * (0.055 + 0.13 * ok), 0.85 * v * base)
                for dx, b, S in ((-hw, 1.0, 1.4), (hw, 0.7, 1.4), (-hw * 0.45, 0.35, 2.4)): k.line([(x + dx, yv), (x + dx, yb)], tcol, b * (0.55 + 0.5 * ok + 0.5 * bad) * v * base, S)
                k.ring(x, yt, hw, 6, tcol, 0.8 * v * base, 1.3); k.ring(x, yb, hw, 6 + 16 * zf, tcol, 0.9 * v * base, 1.3); fy = pt(0, Y(TR[m]))[1]; fv = k.w('small', 0.5, -0.2 + 0.10 * m); k.bead(x + (1.2 + 5 * zf) * math.sin(1.7 * t + m), fy, 8.5 + 13 * zf, k.MI, (0.6 + 0.9 * ok) * fv * (1 + 0.4 * bad * math.sin(4 * t)), fv * base)
                if ok > 0: k.glow(x, 0.5 * (yt + yb), k.GO, 0.16 * ok * base, 30, 0.35 * (yb - yt) + 6)
                k.lab(X(m), 826, k.MON[m], (k.LCO if june and bad > 0.4 else k.LGR), v * base * nz_, 22)
            k.lab(330, 172, 'GLASS: WHAT MY 30 PAPERS ALLOW', k.LGO, k.w('small', 0.5, -0.1) * base * nz_, 22); k.lab(330, 202, 'LIGHT: THE TRACKER\'S SHARE', k.LMI, k.w('tracker', 0.5, -0.1) * base * nz_, 22)
            if zf > 0.45:                                          # close to: a scale in tenths of a point, and a miss of about 0.15
                v = min(1.0, (zf - 0.45) / 0.45) * base; y7, yt7 = pt(0, Y(CP[5][0]))[1], pt(0, Y(TR[5]))[1]; assert abs(CP[5][0] - TR[5] - 0.15) < 0.01
                for i_ in range(72, 84):
                    y_ = pt(0, Y(i_ / 10))[1]
                    if 150 < y_ < 790: k.line([(118, y_), (138 if i_ % 5 else 150, y_)], k.MOO, 0.9 * v, 1.5); k.line([(160, y_), (940, y_)], k.MOO, 0.10 * v, 1.0, dash=8); k.lab(78, y_ - 16, '%.1f%%' % (i_ / 10), k.LWH if i_ in (76, 77) else k.LGR, v * float(170 < y_ < 780), 23)
                k.line([(118, 150), (118, 790)], k.MOO, 0.8 * v, 1.5); k.lab(400, 236, 'JUNE', k.LCO, v, 54); k.lab(400, 306, '6 OF MY 30', k.LGO, v, 28); xg = 625; k.line([(400 + hw * 1.02, y7), (xg + 14, y7)], k.CO, 1.3 * v, 1.6, dash=9); k.line([(440, yt7), (xg + 14, yt7)], k.MI, 1.3 * v, 1.6, dash=9); k.line([(xg, y7), (xg, yt7)], k.WHT, 2.0 * v, 2.6); [k.line([(xg - 9, y_), (xg + 9, y_)], k.WHT, 1.8 * v, 2.4) for y_ in (y7, yt7)]
                k.lab(800, y7 - 96, 'MY JUNE RANGE', k.LCO, v, 28); k.lab(800, y7 - 60, 'STARTS AT 7.7%', k.LCO, v, 28); k.lab(800, yt7 + 26, 'THE TRACKER', k.LMI, v, 28); k.lab(800, yt7 + 62, 'SAYS 7.6%', k.LMI, v, 28); k.lab(540, 800, 'OUTSIDE BY ABOUT 0.15 OF A POINT', k.LWH, k.w('stood', 0.4, -0.3) * base, 31)
        a2 = k.w('ifjunes', 0.5, -0.2) * (1 - k.w('thetracker', 0.7, -0.5))      # forty-three matches
        if a2 > 0.01:
            N = 43; lit = 25; st = k.to('onetime', 0.35, 0.15); gut = k.w('notcertainly', 1.6, -0.2); fl = st * (1 - 0.62 * gut)
            for j in range(N):
                v = float(np.clip((tau - (c['ifjunes'] + 0.05 + (c['adraw'] + 0.6 - c['ifjunes']) * j / 42)) / 0.45, 0, 1)); x = 72 + 20.0 * j; y1 = 770; sel = j == lit; y0 = 470 + 6 * math.sin(j * 2.3) + 40 * (1 - k.sp(v)) - (46 * st if sel else 0); near = math.exp(-((j - lit) / 5.0) ** 2) * fl; al = v * a2
                if al <= 0.01: continue
                k.fill(k.rect(x - 4.5, y0, 9, y1 - y0), np.array([0.20, 0.165, 0.115], 'float32') * (0.55 + 1.5 * near), al); k.line([(x - 4, y0), (x - 4, y1)], k.WHT, (0.20 + 0.5 * near) * al, 1.0); k.tx('ball', k.balltex(), x, y0, 17, 24, (np.array([0.42, 0.11, 0.07], 'float32') if not sel or st < 0.3 else np.array([0.10, 0.05, 0.03], 'float32')) * (0.9 + 1.5 * near), al)
            k.fill([(50, 740), (935, 740), (935, 850), (50, 850)], (0.050, 0.085, 0.075), a2); k.line([(50, 740), (935, 740)], k.MOO, 0.4 * a2, 1.3)
            if st > 0:                                            # the flame
                x = 72 + 20.0 * lit; y = 470 + 6 * math.sin(lit * 2.3) - 46 * st; H_ = 128 * fl * (1 + 0.10 * math.sin(11 * t) + 0.06 * math.sin(17 * t) + 0.25 * gut * math.sin(7 * t)); a = np.linspace(0, 1, 26); ln = (10 + 16 * gut) * np.sin(2.1 * t + 2 * a) * a ** 1.5; wv = np.sin(np.pi * a ** 0.62).clip(0) * 0.25 * H_
                for z_, g_, col, al in ((1.0, 1.0, (1.5, 0.72, 0.16), 0.62), (0.68, 0.55, (2.4, 1.6, 0.6), 0.75)): k.fill(np.concatenate([np.stack([x + ln * z_ - wv * g_, y + 8 - H_ * z_ * a], 1), np.stack([x + ln * z_ + wv * g_, y + 8 - H_ * z_ * a], 1)[::-1]]), col, al * a2)
                k.glow(x, y - 0.4 * H_, k.GO, 0.75 * fl * a2, 60); k.glow(x, y, k.GO, 0.22 * fl * a2, 230, 170); r = s.rnd[:260]; pa = (r[:, 0] + 0.35 * t * (0.5 + r[:, 1])) % 1; k.dots(x + (r[:, 2] - .5) * 50 + 40 * pa * np.sin(3 * t * r[:, 3] + 9 * r[:, 4]), y - H_ * 0.8 - 190 * pa, k.GO, 1.6 * fl * a2 * (1 - pa) * (r[:, 4] > 0.8), 1.3)
            k.lab(492, 778, 'EACH MATCH: 30 PAPERS DRAWN FROM THE TRACKER\'S JUNE', k.LIC, a2 * k.w('ifjunes', 0.6, 0.4), 26); k.lab(300, 200, 'ABOUT 1 TIME IN 43', k.LGO, a2 * k.to('fortythree', 0.4, 0.4), 34); k.lab(300, 246, 'A JUNE LIKE MINE', k.LWH, a2 * k.to('fortythree', 0.4, 0.4), 28)
        a3 = k.w('thetracker', 0.7, 0.0) * (1 - k.w('butthirty', 0.7, -0.4))     # what each one takes in
        if a3 > 0.01:
            own = k.paper('88c1', 104, 140, lambda d, z: k.print_(d, z, np.random.RandomState(2), 12, 46, 80, 7, 12, 5, 0.6, 170), 5, 1.0, (0.34, 0.43, 0.46))
            def tab(x, y, w, col, rol, al): k.tx('88c1', own, x, y, w, w * 1.35, 1.0, al, rol=rol); k.fill(k.sub(k.hom(104, 140, k.q3(x, y, w, w * 1.35, rol=rol)), 2, 2, 100, 28), col, al)
            QC, OC = np.array([0.16, 0.62, 0.38]), [np.array([0.40, 0.36, 0.95]), np.array([0.75, 0.32, 0.65]), np.array([0.22, 0.52, 0.95])]
            # two ways in. Papers slide down ribbons of light: the tracker is fed by one, my draw by both
            road = lambda A, B: (lambda f: np.stack([A[0] + (B[0] - A[0]) * (3 * f ** 2 - 2 * f ** 3), A[1] + (B[1] - A[1]) * f], 1)); wayA, wayB, wayC = road((262, 236), (262, 640)), road((330, 236), (690, 640)), road((770, 236), (760, 640)); m1, m2, m3 = k.w('thetracker', 0.8, 0.1) * a3, k.w('mydraw', 0.9, -0.2) * a3, k.w('cross', 0.7, -0.4) * a3; fl_ = np.linspace(0, 1, 60)
            for wy_, col, v in ((wayA, k.MI, m1), (wayB, k.MI, m2), (wayC, np.array([0.62, 0.52, 1.0], 'float32'), m3)):
                Q_ = wy_(fl_)
                for o_ in (-30, 30): k.line(Q_ + (o_, 0), col, 0.75 * v, 1.6, upto=v)
                k.seg8(Q_[0], Q_[-1], col, 0.05 * v, 34)
            for wy_, v, oth, t0 in ((wayA, m1, 0, 'thetracker'), (wayB, m2, 0, 'mydraw'), (wayC, m3, 1, 'cross')):
                for j in range(6):
                    ph_ = (tau - c[t0] - 0.1) * 0.42 - j / 6.0
                    if ph_ < 0: continue
                    f = (ph_ % 1.0); g_ = f ** 1.4; q_ = wy_(np.array([g_]))[0]; tab(q_[0], q_[1], 44, OC[j % 3] if oth else QC, 0.25 * math.sin(3 * j + 5 * g_), v * min(1, f * 6) * min(1, (1 - f) * 8 + 0.2))
            for side, x0, col, ky in ((0, 262, k.MI, 'thetracker'), (1, 722, k.GO, 'mydraw')):
                e_ = k.w(ky, 0.7, -0.2) * a3; rs_ = np.random.RandomState(40 + side)
                for j in range(16):                                # what has landed
                    oth = side == 1 and j % 4 == 2; v = float(np.clip((tau - c[ky if not oth else 'cross'] - 1.0 - 0.16 * (j if not oth else j / 4)) / 0.35, 0, 1)); x, y = x0 + (j % 8 - 3.5) * 40 + rs_.uniform(-6, 6), 668 - 26 * (j // 8) + rs_.uniform(-6, 6)
                    if v > 0: tab(x, y - 30 * (1 - v), 44, OC[j % 3] if oth else QC, rs_.uniform(-0.5, 0.5), v * a3)
                    else: rs_.uniform(0, 1)
                an_ = np.linspace(0, math.pi, 40); bw_ = np.stack([x0 + 200 * np.cos(an_), 668 + 92 * np.sin(an_) ** 0.8], 1); k.fill(bw_, np.asarray(col) * 0.075 + 0.02, 0.88 * e_); k.line(bw_, col, 1.1 * e_, 1.8); k.ring(x0, 668, 200, 13, col, 0.9 * e_, 1.5); k.lab(x0, 690, 'THE TRACKER' if not side else 'MY DRAW', k.LMI if not side else k.LGO, e_, 30)
            k.lab(262, 166, 'QUANTUM PHYSICS', k.LMI, m1, 27); k.lab(262, 200, 'AS MAIN SUBJECT', k.LMI, k.w('main', 0.4, -0.3) * a3, 22); k.lab(760, 166, 'OTHER FIELDS,', k.LVIO, m3, 27); k.lab(760, 200, 'CROSS-LISTED', k.LVIO, m3, 22); k.lab(492, 806, 'AN ILLUSTRATION, NOT A COUNT', k.LGR, k.w('thetracker', 0.8, 0.6) * a3, 22)
        a4 = k.w('butthirty', 0.8, 0.0)                            # the coarse ruler
        if a4 > 0.01:
            x0, x1 = 66, 918; xm = lambda m: x0 + (m + 0.5) * (x1 - x0) / 11; tu = k.w('cansee', 1.0, -0.2); nm = k.w('cannot', 0.7, -0.2); H_ = 170; g = np.interp(np.arange(x0, x1), [xm(m) for m in range(11)], np.array(TR) / 40.0).astype('float32'); nz = cv2.resize(k.noise(512, 512, 26, 5), (x1 - x0, H_)); yy = np.sin(np.linspace(0, np.pi, H_, dtype='float32')).clip(0)[:, None] ** 0.5; band = (g[None, :, None] ** 0.9 * k.GO * 1.15 * (0.25 + 0.75 * tu) * (1 + 0.35 * np.exp(-((np.arange(x0, x1)[None, :, None] - x0 - (tau - c['butthirty'] - 0.6) * 260) / 60.0) ** 2)) + (1 - g[None, :, None]).clip(0) * np.array([0.035, 0.085, 0.075], 'float32')) * (0.65 + 0.7 * nz[..., None]) * yy[..., None]; k.C[260:430, x0:x1] = k.C[260:430, x0:x1] * (1 - 0.9 * a4 * yy[..., None]) + band * a4; k.glow(xm(9), 345, k.GO, 0.26 * tu * a4, 170, 80)
            for m in range(11): k.lab(xm(m), 206, k.MON[m], k.LCO if m in (5, 6, 7) and nm > 0.4 else k.LGR, a4, 24)
            RY = 470 + 40 * (1 - k.w('butthirty', 1.0, 0.0))        # the ruler: thick wood, four marks
            if '88ru' not in k.T: nzr = cv2.resize(cv2.resize(k.noise(512, 512, 20, 13), (512, 40)), (900, 150)); yy2 = np.linspace(0, 1, 150, dtype='float32')[:, None]; mk = k.mask(900, 150, lambda d, z: [d.rectangle([(24 + 284 * i - 6) * z, 0, (24 + 284 * i + 6) * z, 74 * z], fill=255) for i in range(4)]); mm = k.mask(900, 150, lambda d, z: d.rounded_rectangle([z, z, 899 * z, 149 * z], radius=8 * z, fill=255)); ed = np.clip(mm - cv2.erode(mm, np.ones((7, 7))), 0, 1); k.T['88ru'] = np.dstack([(np.array([0.36, 0.25, 0.135], 'float32')[None, None] * ((1.15 - 0.5 * yy2) * (0.55 + 0.9 * nzr) * (1 - 0.93 * mk))[..., None] + ed[..., None] * np.array([0.30, 0.24, 0.16], 'float32')) * mm[..., None], mm]).astype('float32')
            q = k.rect(52, RY, 880, 150); k.shade(q, 0.6 * a4); k.put(k.T['88ru'], q, 1.0, a4); mt = k.type_([('b', '30 papers a month')], 48, 1); hh, ww = mt.shape; k.lay(mt, k.rect(492 - ww / 2 + 3, RY + 71, ww, hh), (0, 0, 0), 0.0, 0.95 * a4); k.lay(mt, k.rect(492 - ww / 2, RY + 68, ww, hh), (1.0, 0.90, 0.68), 2.2 * a4, 0.9 * a4)
            for m, tx, col, lc in ((1.5, 'BEFORE', k.IC, k.LIC), (9, 'AFTER', k.GO, k.LGO)): k.lab(xm(m), 690, tx, lc, tu * a4, 32); k.line([(xm(m) - 90, 672), (xm(m) + 90, 672)], col, 1.1 * tu * a4, 2.0)
            if nm > 0: xa, xb = xm(4.55), xm(7.45); k.line([(xa, 196), (xb, 196), (xb, 440), (xa, 440), (xa, 196)], k.CO, 1.2 * nm * a4 * (0.8 + 0.2 * math.sin(3 * t)), 1.8, dash=12); k.ink('which one?', xm(6), 705, 46, k.CO, 1.3 * nm * a4)
        k.keep()
        return k.done(40, 130, 960, 840)

    def k_underground(s, cfg, u, tau, t):
        """A bed of flowers cut open. What shows above the ground is what authors say; the bulbs are what they did, and nobody sees them. Two beds then climb to the same six flowers in two different ways, and the ground closes over both."""
        k = s._G88(s, cfg, u, tau, t, (985, 40, 1920, 880)); k.ef = 24; c = k.cue; GY = 500
        sayp, did = k.w('show', 1.6, -0.2), k.w('notwhat', 0.8, -0.2); law = k.w('arxiv', 0.8, -0.1) * (1 - k.w('sopart', 0.6, -0.3)); two = k.w('sopart', 1.0, -0.1); shut = k.w('cannot', 1.1, -0.4); xs8 = [1050 + 114 * i for i in range(8)]
        Yg = np.arange(896, dtype='float32') + 0.5; yi = Yg.astype(int) % 512; nz = k.noise(512, 512, 30, 7); nb = k.noise(512, 512, 120, 9); tx_ = np.arange(985, 1920); edge = GY + 7 * np.sin(tx_ * 0.013) + 4 * np.sin(tx_ * 0.037 + 1); m = np.clip(Yg[:, None] - edge[None], 0, 1); so = 0.35 + 1.45 * nz[yi[:, None], (tx_ % 512)[None]] * nb[yi[:, None], ((tx_ + 200) % 512)[None]]; vis = 1.0 - 0.55 * did * (1 - two) - 0.80 * shut; k.C[:896, 985:] += (m * so * np.exp(-(Yg - GY) / 330).clip(0, 3)[:, None] * (0.35 + 0.65 * vis))[..., None] * np.array([0.080, 0.066, 0.050], 'float32'); k.line(np.stack([tx_[::6], edge[::6]], 1), k.MI, 0.40, 1.6)
        rs = np.random.RandomState(4); gx = np.linspace(990, 1915, 150) + rs.uniform(-3, 3, 150); gh = rs.uniform(8, 26, 150); gy = np.interp(gx, tx_, edge); k.segs(np.stack([gx, gy], 1), np.stack([gx + 4 * np.sin(0.9 * t + gx * 0.02) + rs.uniform(-5, 5, 150), gy - gh], 1), (0.18, 0.55, 0.34), 0.55, 1.2); k.glow(1450, GY - 170, k.MOO, 0.05, 420, 150)
        if 'bulb' not in k.T:
            def bd():
                P = [(60 + 44 * math.sin(v), 70 - 44 * math.cos(v)) for v in np.linspace(0.45, 2 * math.pi - 0.45, 60)] + [(54, 6), (60, 0), (66, 6)]; k.fill(P, (0.62, 0.62, 0.62)); k.fill([(x * 0.55 + 18, y * 0.86 + 6) for x, y in P], (0.95, 0.95, 0.95)); a = np.linspace(0, 1, 30)
                for o in (-30, -15, 0, 15, 30): k.line(np.stack([60 + o * np.sin(np.pi * a).clip(0) ** 0.8 * 1.15, 10 + 102 * a], 1), (0.20, 0.20, 0.20), 0.9, 1.2)
            k.T['bulb'] = k.bake('bulb', 120, 118, bd)
        def bulb(x, y, a, g=1.0, r=1.0):
            if a < 0.01: return
            k.tx('bulb', k.T['bulb'], x, y, 74 * r, 73 * r, np.array([0.62, 0.40, 0.22], 'float32') * g, a); [k.line([(x + 6 * j, y + 32 * r), (x + 9 * j + 3 * math.sin(j), y + 46 * r), (x + 13 * j, y + 62 * r)], (0.6, 0.5, 0.4), 0.45 * a * g, 1.1) for j in (-2, -1, 0, 1, 2)]
        def flower(x, h, g, a=1.0, ph=0.0, root=640):              # g = 0 to 1, how far it has grown
            if g < 0.01 or a < 0.01: return
            y0 = float(np.interp(x, tx_, edge)); e = float(ease(g)); sw = 9 * math.sin(0.8 * t + ph) * e; f = np.linspace(0, 1, 30); P = np.stack([x + sw * f ** 2, y0 - h * e * f], 1); k.line([(x, root - 30), (x, y0)], (0.25, 0.62, 0.40), 0.9 * a * max(0.0, vis) * (1 - shut), 2.4)
            k.line(P, (0.16, 0.58, 0.36), 1.5 * a, 2.8); tp = P[-1]; b = float(k.sp(np.clip(g * 2.5 - 1.5, 0, 1)))
            for sd in (-1, 1): k.leaf(P[11][0], P[11][1], 40 * e, -math.pi / 2 + sd * 0.85, np.array([0.12, 0.48, 0.28], 'float32'), a)
            if b > 0: [k.leaf(tp[0], tp[1], 33 * b, i * 1.0472 + 0.1 * math.sin(0.6 * t + ph), k.GLD * (0.95 if i % 2 else 0.75), a) for i in range(6)]; k.bead(tp[0], tp[1], 9 * b, k.GO, 1.5, a); k.glow(tp[0], tp[1], k.GO, 0.18 * b * a, 40)
        one = 1 - two; l0 = k.w('arxiv', 0.8, -0.1); la = one * (1 - l0)
        if one > 0.01:                                            # eight bulbs, four of them with something to show
            for i, x in enumerate(xs8):
                yb = 640 + 14 * math.sin(i * 2.2); bulb(x, yb, one, 0.95 * (1 - 0.62 * did))
                if i in (1, 3, 4, 6): flower(x, 190 + 26 * math.sin(i * 1.9), float(np.clip(sayp * 1.6 - 0.12 * i, 0, 1)), one * (1 - l0 * (0.92 if i == 1 else 0.20 if i in (3, 4) else 0.15 + 0.72 * k.w('ban', 0.9, -0.4))), i, yb)
            k.lab(1450, 170, 'WHAT AUTHORS SAY', k.LGO, k.w('say', 0.5, -0.4) * la, 34); k.ink('?', 1450, 640, 150, k.IC, 1.2 * did * la); k.lab(1450, 760, 'WHAT THEY DID', k.LIC, k.w('notwhat', 0.35, -0.25) * one * (1 - k.w('arxiv', 0.4, 0.25)), 34)
        if law > 0.01:                                            # a note hung on each flower that tells
            for i in (3, 4, 6):
                v = float(np.clip((tau - (c['declared'] - 2.6 + 0.8 * (i if i < 6 else 5) - 2.4)) / 0.5, 0, 1)); x = xs8[i] + 4 * math.sin(0.8 * t + i); y = GY - 108 + 14 * math.sin(i); fade_ = law * v * (1 - 0.8 * k.w('ban', 0.9, -0.4) * (i == 6))
                if v > 0: ro = 0.12 * math.sin(1.3 * t + i); q = k.q3(x + 34 + 40 * ro, y + 32 + 30 * (1 - float(k.sp(v))), 78, 50, rol=ro); k.line([(x, y - 6), q[0] * 0.6 + q[1] * 0.4], k.GO, 0.8 * fade_, 1.2); k.shade(q, 0.4 * fade_, 3, 5); k.put(k.card('88nt', 156, 100), q, 1.6, fade_); M_ = k.hom(156, 100, q); [k.line(k.at(M_, [(22, 30 + 22 * n_), (22 + w_, 30 + 22 * n_)]), k.GO, 1.5 * fade_, 1.8) for n_, w_ in enumerate((108, 92, 60))]; k.glow(x + 34, y + 32, k.GO, 0.12 * fade_, 44)
        if law > 0.01:                                            # the rule, on a garden sign; and a rope round one bed, for a year
            x, y = 1215, 300 + 60 * (1 - float(k.sp(law))); k.fill(k.rect(x - 9, y + 60, 18, GY - y - 50), (0.16, 0.12, 0.075), law); q = k.q3(x, y, 390, 190, rol=0.012 * math.sin(0.7 * t)); k.shade(q, 0.5 * law)
            k.put(k.paper('88sg', 390, 190, lambda d, z: [d.line([(0, (30 + 38 * i) * z), (390 * z, (30 + 38 * i) * z)], fill=50, width=int(z)) for i in range(5)], 4, 1.0, (0.17, 0.155, 0.11)), q, 1.0, law); k.ink('AI use: allowed', x, y - 34, 44, k.WHT, 1.0 * k.w('allows', 0.5, 0.2) * law); k.ink('if declared', x, y + 28, 50, k.GO, 1.5 * k.w('declared', 0.5, -0.3) * law); b = k.w('inmay', 0.8, -0.1) * law
            if b > 0.01:                                           # the bed that is closed: posts, a rope, a dated tag
                X_ = [1604, 1740, 1884]; hh = 190 * float(k.sp(b))
                for r_ in (0.86, 0.45): [k.line([(X_[i] + (X_[i + 1] - X_[i]) * f_, GY + 6 - hh * r_ + 80 * f_ * (1 - f_)) for f_ in np.linspace(0, 1, 30)], k.CO, 1.2 * b, 2.4, upto=b) for i in (0, 1)]
                [(k.fill(k.rect(xx - 7, GY + 6 - hh, 14, hh), (0.20, 0.10, 0.075), b), k.bead(xx, GY + 4 - hh, 11, k.CO, 0.7, b)) for xx in X_]; tg = k.w('ban', 0.6, -0.5) * law
                if tg > 0: ro = 0.03 * math.sin(1.1 * t); yq = GY - hh * 0.86 + 30 + 24 * (1 - tg); q = k.q3(1744, yq, 262, 150, rol=ro); k.shade(q, 0.6 * tg); k.put(k.card('88bn', 262, 150), q, np.array([1.1, 0.8, 0.8], 'float32'), tg); k.line(np.concatenate([q, q[:1]]), k.CO, 1.6 * tg, 2.4); k.ink('May 2026', 1744, yq - 36, 42, k.WHT, 1.2 * tg); k.ink('one-year ban', 1744, yq + 22, 44, k.CO * 0.8 + 0.2, 1.9 * tg); k.glow(1744, yq, k.CO, 0.16 * tg * (1 + 0.3 * math.sin(2 * t)), 150, 80)
        if two > 0.01:                                            # two ways to the same six
            XA = [1040 + 74 * i for i in range(6)]; XB = [1500 + 74 * i for i in range(6)]; k.line([(1455, 250), (1455, 800)], k.MOO, 0.35 * two, 1.2, dash=12); ga, gb = k.w('telling', 2.0, -0.7), k.w('usingai', 1.8, -0.5)
            for i in range(6):
                hA = 150 + 22 * math.sin(i * 1.7); yb = 640 + 10 * math.sin(i * 2); o = i in (1, 4); gi = 1.0 if o else float(np.clip(gb * 1.6 - 0.10 * i, 0, 1))
                bulb(XA[i], yb, two * (1 - shut), 1.0, 0.86); flower(XA[i], hA, 1.0 if o else float(np.clip(ga * 1.5 - 0.10 * i, 0, 1)), two, i, yb)
                bulb(XB[i], yb, two * (1 - shut) * min(1, gi * 2.5), 1.0, 0.86 * (0.4 + 0.6 * min(1, gi * 2))); flower(XB[i], hA, gi if o else float(np.clip(gi * 1.6 - 0.6, 0, 1)), two, i, yb)
            op_ = 1 - k.w('cannot', 0.5, -0.4); k.lab(1225, 716, 'MORE TELLING', k.LGO, k.w('telling', 0.5, -0.2) * op_, 30); k.lab(1225, 754, 'SAME USE', k.LIC, k.w('telling', 0.5, 0.2) * op_, 26); k.lab(1685, 716, 'MORE USE', k.LMI, k.w('usingai', 0.5) * op_, 30); k.lab(1685, 754, 'EACH ONE TOLD', k.LIC, k.w('usingai', 0.5, 0.4) * op_, 26); k.lab(1450, 640, 'WHICH IS WHICH?', k.LIC, k.w('cannot', 0.5, 0.15), 40); k.lab(1450, 812, 'A DRAWING, NOT A COUNT', k.LGR, two, 22)
        return k.done(1000, 80, 1900, 840)

    def k_moondial(s, cfg, u, tau, t):
        """A dial with the months round its edge, lit by the moon. Its shadow lies on June; the moon moves, and it lies on August, and the line on the stone is cut again. Five pebbles stay where they were put. Then a hundred and twenty seeds are laid on June."""
        k = s._G88(s, cfg, u, tau, t, (0, 40, 1920, 880)); c = k.cue; N = 1100; n2 = N / 2; mv = float(ease((tau - (c['date'] - 0.1)) / (c['august'] + 0.15 - c['date']))); CX, CY = 1500, 508
        if 'dial' not in k.T:
            Y, X = np.mgrid[0:N, 0:N].astype('float32'); X = (X + 0.5 - n2) / n2; Y = (Y + 0.5 - n2) / n2; r = np.sqrt(X * X + Y * Y); m = np.clip((0.985 - r) * n2, 0, 1); L = 0.62 + 0.62 * (cv2.resize(k.noise(512, 512, 14, 3), (N, N)) * 0.35 + cv2.resize(k.noise(512, 512, 90, 6), (N, N)) * 0.65)
            for a, w_, b in ((0.95, 0.006, .6), (0.70, 0.005, .55), (0.67, 0.003, .4), (0.26, 0.004, .4)): L *= 1 - b * np.exp(-((r - a) / w_) ** 2); L += 0.22 * np.exp(-((r - a + 2 * w_) / w_) ** 2)
            lines = np.zeros_like(L)                               # angle 0 = straight at us; it grows to the right
            for i in range(12): a = math.radians(30 * i + 15); d = np.abs(X * math.cos(a) - Y * math.sin(a)); lines = np.maximum(lines, np.exp(-(d / 0.0032) ** 2) * ((X * math.sin(a) + Y * math.cos(a)) > 0) * (r > 0.26) * (r < 0.95))
            L *= 1 - 0.55 * lines; ink = np.zeros((N, N), 'float32'); f_ = k.font('serif', 150)
            for i, nm in enumerate(k.MON):
                a = math.radians(30 * (i - 6)); im = Image.new('L', (420, 220), 0); ImageDraw.Draw(im).text((210, 110), nm.capitalize(), font=f_, fill=255, anchor='mm'); g_ = np.asarray(im, 'float32') / 255; px_, py_ = n2 + 0.815 * n2 * math.sin(a), n2 + 0.815 * n2 * math.cos(a); ro = -a if math.cos(a) > -0.2 else math.pi - a; c_, s_ = math.cos(ro) * 0.62, math.sin(ro) * 0.62; ink = np.maximum(ink, cv2.warpAffine(g_, np.array([[c_, -s_, px_ - 210 * c_ + 110 * s_], [s_, c_, py_ - 210 * s_ - 110 * c_]], 'float32'), (N, N), flags=cv2.INTER_LINEAR))
            L = L * (1 - 0.80 * ink) + 0.35 * np.clip(ink - np.roll(ink, (-3, -2), (0, 1)), 0, 1); k.T['dial'] = np.dstack([np.stack([L * 0.205, L * 0.285, L * 0.315], -1) * m[..., None], m]).astype('float32')
        ob = 0.42 * k.w('augustcut', 5.0, 0.8) * (1 - k.w('next', 1.6, -0.4)) * math.sin(0.42 * (tau - c['augustcut'])); k.eye((2.72 * math.sin(ob * 0.5), 2.05, -2.72 * math.cos(ob * 0.5)), (0, 0, 0.0), 1130, (CX, CY)); F3 = lambda x, z, y=0.0: k.pr(np.array([[x, y, z]], 'float32'))[0][0]; q = k.pr(np.array([[a, 0, b] for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'float32'))[0]; M = k.hom(N, N, q); onq = lambda th_, r_: k.at(M, [(n2 + r_ * n2 * math.sin(th_), n2 + r_ * n2 * math.cos(th_))])[0]
        # the moon crosses behind; the shadow falls away from it
        a_ = math.radians(-30 + 60 * mv + 1.0 * math.sin(0.5 * t)); mx, my = CX - 640 * math.sin(a_), 330; k.glow(mx, my, k.MOO, 0.26, 70); k.glow(mx, my, k.MOO, 0.13, 260, 170)
        if 'moon' not in k.T: n = 160; mt = k.noise(512, 512, 120, 17); Y, X = np.mgrid[0:n, 0:n].astype('float32'); rr = np.hypot((X + .5) / 80 - 1, (Y + .5) / 80 - 1); mk = np.clip((0.96 - rr) * 60, 0, 1); L = (0.70 + 1.3 * (mt[:n, :n] - 0.4)).clip(0.25, 1.3) * np.sqrt(np.clip(1.05 - rr ** 2 * 0.6, 0, 1)) * mk; k.T['moon'] = np.dstack([L * 0.95, L * 1.12, L * 1.22, mk]).astype('float32')
        k.tx('moon', k.T['moon'], mx, my, 82, 82)
        # the stone, and the round of months
        a = np.linspace(-1.75, 1.75, 60) + ob * 0.5; R1 = k.pr(np.stack([0.985 * np.sin(a), 0 * a, -0.985 * np.cos(a)], 1))[0]; R2 = R1 + (0, 34); k.fill(np.concatenate([R1, R2[::-1]]), (0.055, 0.085, 0.095)); k.line(R2, k.MOO, 0.10, 1.2); k.put(k.T['dial'], q, 1.25); k.line(R1, k.MOO, 0.75, 1.5)
        for i, col, v in ((5, k.CO, (1 - mv) * k.w(0.3, 0.8)), (7, k.MI, k.to('august', 0.7, 0.35))):      # which month the shadow is on
            if v > 0.01: th0 = math.radians(30 * (i - 6)); wa = np.linspace(-15, 15, 16) * math.pi / 180; Pw = [onq(th0 + w_, 0.945) for w_ in wa] + [onq(th0 + w_, 0.70) for w_ in wa[::-1]]; k.line(np.array(Pw + Pw[:1]), col, 1.3 * v, 1.8); ct = onq(th0, 0.82); k.glow(ct[0], ct[1], col, 0.24 * v, 90, 44)
        # the shadow, then the blade
        m = np.zeros((896, 1920), 'uint8'); cv2.fillPoly(m, [np.round(np.array([onq(a_ + 1.35, 0.055), onq(a_ + 0.035, 0.66), onq(a_, 0.69), onq(a_ - 0.035, 0.66), onq(a_ - 1.35, 0.055)]) * 16).astype('int32')], 255, cv2.LINE_AA, 4); k.C[:896] *= 1 - 0.90 * cv2.GaussianBlur(m, (0, 0), 1.6).astype('float32')[..., None] / 255
        B0, B1, B2 = F3(0, -0.10), F3(0, 0.16), F3(0, 0.02, 0.62); w3 = np.array([10, 0]); w1 = np.array([3, 0]); k.fill([B0 - w3, B0 + w3, B2 + w1, B2 - w1], (0.20, 0.27, 0.29)); k.fill([B0 + w3, B1 + w3, B2 + w1], (0.08, 0.12, 0.13)); k.line([B0 - w3, B2 - w1], k.MOO, 1.0, 1.6)
        # what is cut in the stone below it
        ys = 812; j1 = 1 - k.w('augustcut', 0.5, -0.1); j2 = k.w('augustcut', 0.7, 0.35); k.ink('The turn:', CX - 84, ys, 46, k.MOO, 0.9 * k.w(0.4, 0.8)); k.ink('June', CX + 86, ys, 48, k.CO, 1.3 * j1 * k.w(0.4, 0.8)); k.ink('August', CX + 110, ys, 48, k.MI, 1.4 * j2); hv = k.w('headline', 0.6, -0.2) * (1 - k.w('passing', 0.8)); k.glow(CX + 110, ys, k.MI, 0.28 * hv, 90, 26)
        if hv > 0: k.line(np.array([onq(math.radians(-30 + 60 * f_), 0.60) for f_ in np.linspace(0, 1, 40)]), k.GO, 1.8 * hv, 2.2, upto=k.w('headline', 1.4, 0.0), dash=14)
        nx = k.w('next', 0.9, -0.3); ps = k.w('passing', 0.8, -0.2) * (1 - nx); rt = k.w('right', 0.7, -0.35) * (1 - nx); th5, th7 = math.radians(-30), math.radians(30); gs = max(hv, ps, k.w('guess', 0.7, -0.4) * (1 - nx))
        if gs > 0: Pg = [onq(th5 + 1.35, 0.055), onq(th5 + 0.05, 0.66), onq(th5, 0.70), onq(th5 - 0.05, 0.66), onq(th5 - 1.35, 0.055)]; k.line(np.array(Pg), k.CO, 0.95 * gs, 1.6, dash=9)      # where the shadow lay
        for j in range(5):                                        # five pebbles, set down along the line the shadow had on June: they stay there
            v = float(np.clip((tau - (c['guess'] - 0.1 + (c['held'] + 0.25 - c['guess']) * j / 4)) / 0.35, 0, 1)); a5 = th5 + (math.radians(180 + (j - 2) * 27) - th5) * nx; r5 = (0.24 + 0.095 * j) * (1 - nx) + 0.47 * nx; p = onq(a5, r5); lit5 = 1.0 + 0.9 * k.ping('held', 0.2, 1.2) + 0.7 * ps * (0.6 + 0.4 * math.sin(3 * t - j))
            if v > 0: y5 = p[1] - 9 - 90 * (1 - v) ** 2; k.glow(p[0], y5, k.GO, 0.09 * lit5 * v, 30); k.tx('ball', k.balltex(), p[0], y5, 25, 25, k.GO * (0.75 + 0.85 * lit5), v)
        if ps > 0.01:                                             # all five on June; the shadow on August
            f_ = 0.5 + 0.5 * math.sin(2.6 * t); ct = onq(th7, 0.82); k.glow(ct[0], ct[1], k.MI, (0.10 + 0.35 * rt) * ps, 110, 54); w7 = [onq(th7 + w_, 0.945) for w_ in np.linspace(-15, 15, 16) * math.pi / 180] + [onq(th7 + w_, 0.70) for w_ in np.linspace(15, -15, 16) * math.pi / 180]; k.line(np.array(w7 + w7[:1]), k.MI, 1.8 * rt, 3.0)
            L5 = onq(th5, 0.66); k.lab(1010, 640, 'MY TESTS:', k.LGO, ps, 30); k.lab(1010, 678, 'FIVE PASSED', k.LGO, ps, 30); k.line([(1118, 688), (L5[0] - 20, L5[1] - 4)], k.GO, 0.9 * ps, 1.5, dash=9); k.lab(1010, 742, 'THE BETTER COUNT:', k.LMI, rt, 30); k.lab(1010, 780, 'AUGUST', k.LMI, rt, 30); k.line([(1086, 798), (CX - 220, 812)], k.MI, 0.9 * rt, 1.5, dash=9)
        if nx > 0.01:                                             # one hundred and twenty seeds on June, inside its name
            if 'seed' not in k.T: rs = np.random.RandomState(2); g = [(-12.6 + 25.2 * (i + 0.5) / nn, r_) for r_, nn in zip(np.linspace(0.29, 0.655, 10), (7, 8, 9, 11, 12, 13, 14, 14, 16, 16)) for i in range(nn)]; assert len(g) == 120, len(g); k.T['seed'] = np.array(g), rs.permutation(120)
            g, od = k.T['seed']; t0, t1 = c['hundred'] - 0.1, c['papers'] + 0.5; lk = k.w('luck', 1.0, -0.5)
            for i in range(120):
                v = float(np.clip((tau - (t0 + (t1 - t0) * od[i] / 119.0)) / 0.45, 0, 1))
                if v > 0: p = onq(th5 + math.radians(g[i, 0]), g[i, 1]); k.tx('ball', k.balltex(), p[0], p[1] - 260 * (1 - v) ** 2 - 2, 9.5, 9.5, k.LWH * (1.1 + 0.8 * lk * (0.5 + 0.5 * math.sin(2.2 * t + i))), min(1, v * 3))
            w5 = [onq(th5 + w_, 0.945) for w_ in np.linspace(-15, 15, 16) * math.pi / 180] + [onq(th5 + w_, 0.70) for w_ in np.linspace(15, -15, 16) * math.pi / 180]; k.line(np.array(w5 + w5[:1]), k.WHT, 1.0 * nx, 1.6); pj = onq(th5 - 0.25, 1.0); k.lab(1040, 660, '120 MORE', k.LWH, k.to('papers', 0.5, 0.3), 34); k.lab(1040, 702, 'JUNE PAPERS', k.LWH, k.to('papers', 0.5, 0.3), 30)
        k.keep()
        return k.done(60, 330, 1880, 850)
    # <<< new_kinds_idea88.py
    def k_twin(s, cfg, u, tau, t):
        """Two columns growing side by side from the same floor over the same years ('grow'): the median paper in pages and the mean abstract in words, each drawn against its own 2019 height, so the two rises can be compared."""
        n, r, g, P, C, S = s.base(); grow = s.kv(cfg, 'grow', u, [0, 1], [0.1, 0.65]); cols = ((-0.5, 11, 18, 'THE PAPER', '%d PAGES', s.CORAL * 2.0), (0.5, 144, 180, 'ITS ABSTRACT', '%d WORDS', np.array([0.4, 1.0, 0.85], 'float32') * 1.5)); m = (n - 2000) // 2; base = -0.62
        for j, (cx, v0, v1, name, fmt, col) in enumerate(cols):
            b = slice(m * j, m * (j + 1)); v = v0 + (v1 - v0) * grow; hh = 0.6 * v / v0; P[b, 0] = cx + (r[b, 1] - 0.5) * 0.34; P[b, 1] = base + r[b, 0] * hh; P[b, 2] = (r[b, 2] - 0.5) * 0.12; C[b] = col[None, :] * (0.35 + 0.65 * r[b, 0])[:, None] * (1.0 - 0.45 * (r[b, 0] * hh < 0.6))[:, None]; S[b] = 0.95
            s.lab += [(cx, base - 0.1, 0.0, name, s.WARM, 1.0), (cx, base + hh + 0.1, 0.0, fmt % round(v), col / float(np.max(col)) * 1.2, 1.0), (cx, base + hh + 0.22, 0.0, '+%d%%' % round(100 * (v / v0 - 1)), s.acc * 1.3, float(np.clip(grow * 2 - 1, 0, 1)))]
        fl = slice(2 * m, 2 * m + 1000); P[fl, 0] = -1.1 + r[fl, 0] * 2.2; P[fl, 1] = base + g[fl, 1] * 0.003; P[fl, 2] = 0; C[fl] = s.BLUE * 0.6; S[fl] = 0.85; dl = slice(2 * m + 1000, n); f = r[dl, 0]; P[dl, 0] = -1.0 + 2.0 * f; P[dl, 1] = base + 0.6 + g[dl, 1] * 0.002; P[dl, 2] = 0; C[dl] = s.BLUE[None, :] * (1.1 * (np.sin(f * 90) > 0))[:, None]; S[dl] = 0.85; s.lab.append((0.0, base + 0.6 + 0.07, 0.0, 'HEIGHT IN 2019', s.BLUE * 1.5, 1.0))
        return P, C, S, 0.03 * math.sin(0.25 * t), 0.0
    def k_lattice(s, cfg, u, tau, t):
        """A five-by-five lattice of qubits. Errors flash coral: each on its own, or spreading to neighbours as a ring when 'corr' is 1."""
        n, r, g, P, C, S = s.base(); jj = np.arange(25); nx = (jj % 5 - 2) * 0.42; nz = (jj // 5 - 2) * 0.42; cr = cfg.get('corr', 0.0)
        ind = np.clip(np.sin(t * s.nw + s.nph), 0, 1) ** 14; T = 2.6; o = s.perm[25][int(t / T) % 25]; d = np.hypot(nx - nx[o], nz - nz[o]); tw = t % T
        F = (1 - cr) * ind + cr * np.exp(-((d - 0.75 * tw) ** 2) / 0.03) * (tw < 1.9)
        a = slice(0, 10000); k = np.arange(10000) // 400; P[a, 0] = nx[k] + s.gn[a, 0] * 0.07; P[a, 1] = s.gn[a, 1] * 0.07; P[a, 2] = nz[k] + s.gn[a, 2] * 0.07
        C[a] = s.acc * 0.85 + s.CORAL[None, :] * (F[k] * 5)[:, None]; S[a] = 1.1 + F[k]
        la = [(i, i + 1) for i in range(25) if i % 5 < 4] + [(i, i + 5) for i in range(20)]; A = np.array([p[0] for p in la]); B = np.array([p[1] for p in la])
        a = slice(10000, 16000); k = np.arange(6000) // 150; f = r[a, 0]; P[a, 0] = nx[A[k]] + f * (nx[B[k]] - nx[A[k]]) + g[a, 0] * 0.007; P[a, 2] = nz[A[k]] + f * (nz[B[k]] - nz[A[k]]) + g[a, 2] * 0.007; P[a, 1] = g[a, 1] * 0.007
        both = np.minimum(F[A[k]], F[B[k]]); C[a] = s.acc * 0.28 + s.CORAL[None, :] * (both * 3)[:, None]; S[a] = 0.9
        a = slice(16000, 22800); k = np.arange(6800) // 272; rad = 0.09 + 0.2 * r[a, 0]; P[a, 0] = nx[k] + s.gn[a, 0] * rad; P[a, 1] = s.gn[a, 1] * rad; P[a, 2] = nz[k] + s.gn[a, 2] * rad; C[a] = s.CORAL[None, :] * (F[k] * 2.0 * (1 - r[a, 0]))[:, None]
        a = slice(22800, n); P[a, 0] = (r[a, 0] * 2 - 1) * 0.95; P[a, 2] = (r[a, 1] * 2 - 1) * 0.95; P[a, 1] = 1.25 - ((t * 0.9 + r[a, 2] * 1.6) % 1.6) * (1.25 / 1.6) * 1.0; C[a] = s.WARM * (1.3 if cfg.get('rain') else 0.0); S[a] = 0.9
        return P, C, S, 0.5 + 0.08 * t, 0.62
    def k_bell(s, cfg, u, tau, t):
        """A pile of grains in the shape of a bell curve, with the two-error-bar lines marked. The share lying outside the lines is 'out', and those grains are coral."""
        n, r, g, P, C, S = s.base(); f = s.kf(cfg, 'out', u, [0.046, 0.046]); sp = s.kf(cfg, 'split', u, [0, 0]); a = slice(0, 22000); out = r[a, 2] < f
        x = np.where(out, s.bxt[a], s.bxn[a]); D = np.where(out, f * 0.5 / 0.6 * np.exp(-(np.abs(x) - 2) / 0.6), (1 - f) * 0.4181 * np.exp(-x * x / 2)); y = r[a, 3] * D * 2.9
        x = x + np.where(out, 0, np.where(np.arange(22000) % 2 == 0, sp, -sp)); fall = (r[a, 4] < 0.12) * np.maximum(0, 1.6 * (1 - ((t * 0.45 + r[a, 0]) % 1) * 2.5))
        P[a, 0] = x / 4.5; P[a, 1] = -0.6 + y + fall; P[a, 2] = g[a, 0] * 0.05; C[a] = np.where(out[:, None], s.CORAL * 3.0, s.acc * 1.5); S[a] = np.where(out, 1.6, 1.1)
        a = slice(22000, 24400); sgn = np.where(np.arange(2400) % 2 == 0, -1, 1); P[a, 0] = sgn * 2 / 4.5; P[a, 1] = -0.6 + r[a, 0] * 1.4; P[a, 2] = g[a, 0] * 0.01; C[a] = np.array([0.9, 0.95, 1.0], 'float32') * 0.9; S[a] = 0.9
        a = slice(24400, n); P[a, 0] = r[a, 0] * 2.1 - 1.05; P[a, 1] = -0.6; P[a, 2] = g[a, 0] * 0.03; C[a] = np.array([0.5, 0.62, 0.7], 'float32') * 0.7; S[a] = 0.9
        return P, C, S, 0.3 * math.sin(0.3 * t), 0.05
    def k_atom(s, cfg, u, tau, t):
        """A nucleus with three electron shells inside a detector sphere. 'decay' is the share of twelve directions in which particles fly out and light the detector."""
        n, r, g, P, C, S = s.base(); dec = s.kf(cfg, 'decay', u, [0, 0]); a = slice(0, 3000); P[a] = g[a] * 0.085 + 0.012 * np.sin(t * 3 + r[a, :3] * 6.28); C[a] = np.where(r[a, 3:4] < 0.5, s.CORAL * 2.6, s.WARM * 2.2); S[a] = 1.3
        for k, (rad, ax, az, om) in enumerate([(0.55, 1.1, 0.3, 1.3), (0.8, 0.5, 1.2, -0.9), (1.0, 1.45, -0.6, 0.7)]):
            M = rot_x(ax) @ rot_z(az); a = slice(3000 + 1500 * k, 4500 + 1500 * k); th = r[a, 0] * 6.2832; P[a] = (np.stack([rad * np.cos(th), rad * np.sin(th), np.zeros(1500)], 1) + g[a] * 0.006) @ M.T; C[a] = s.acc * 0.55; S[a] = 0.9
            a = slice(7500 + 300 * k, 7800 + 300 * k); te = om * t; P[a] = (np.array([rad * math.cos(te), rad * math.sin(te), 0]) + g[a] * 0.022) @ M.T; C[a] = np.array([1.0, 1.0, 1.0], 'float32') * 3.2; S[a] = 1.7
        a = slice(8400, 20400); sh = s.P[:12000]; P[a] = sh * 1.25; lit = np.full(12000, cfg.get('shell', 0.14), 'float32'); hit = np.zeros(12000, 'float32')
        b = slice(20400, n); m = n - 20400; k = np.minimum(np.arange(m) // (m // 12), 11); ph = (t / 2.2 + k * 0.37) % 1; act = (s.perm[12][k] < dec * 12) * (ph < 0.85); rh = 0.1 + 1.15 * np.minimum(1, ph / 0.85); rr = np.maximum(0.08, rh - 0.2 * r[b, 0])
        P[b] = s.sdir[k] * rr[:, None] + g[b] * 0.006; C[b] = s.WARM[None, :] * (act * (1 - r[b, 0]) * 3.4)[:, None]; S[b] = 1.2
        for q in range(12):
            p_ = (t / 2.2 + q * 0.37) % 1
            if s.perm[12][q] < dec * 12 and p_ > 0.8: hit += np.exp(-(1 - sh @ s.sdir[q]) / 0.006) * (1 - abs(p_ - 0.9) / 0.1) * 5
        C[a] = s.BLUE[None, :] * lit[:, None] + s.CORAL[None, :] * hit[:, None]; S[a] = 0.9
        return P, C, S, 0.15 * t, 0.25
    def k_lanes(s, cfg, u, tau, t):
        """Pairs of number sequences running away from the viewer, term by term. They agree up to term 'split'; after it, 'breaks' of the lanes part ways and turn coral."""
        n, r, g, P, C, S = s.base(); Ln = cfg.get('lanes', 20); m = n // (Ln * 48); bid = np.minimum(np.arange(n) // m, Ln * 48 - 1); lane = bid // 48; row = (bid // 24) % 2; term = bid % 24
        wide = Ln == 1; split = cfg.get('split', 12 if wide else 20); nb = s.kf(cfg, 'breaks', u, [0, 0]); rank = s.perm[20][lane % 20] if not wide else np.zeros(n); bl = np.clip(nb - rank, 0, 1)
        dv = bl * np.maximum(0, term - split + 1) * (0.11 if wide else 0.05) * row; x0 = 0 if wide else (lane - (Ln - 1) / 2) * 0.1; off = (0.13 if wide else 0.017) * (row * 2 - 1); sg = 0.019 if wide else 0.011
        z = -1.0 + term * 0.115; P[:, 0] = x0 + off + dv * (1 if wide else np.where(lane % 2 == 0, 1, -1)) + g[:, 0] * sg; P[:, 1] = -0.2 + dv * 0.9 + g[:, 1] * sg; P[:, 2] = z + g[:, 2] * sg
        zw = -1.1 + (t * 0.55) % 3.0; br = 0.5 + 1.8 * np.exp(-((z - zw) / 0.14) ** 2); broke = (dv > 0.01)[:, None]
        C[:] = np.where(broke, s.CORAL * 2.4, np.where((row == 0)[:, None], s.acc * 1.3, np.array([0.7, 0.95, 1.0], 'float32') * 1.0)) * br[:, None]; S[:] = 1.3 if wide else 1.0
        return P, C, S, 0.18 * math.sin(0.25 * t) + (0.35 if wide else 0), 0.5 if not wide else 0.38
    def k_crowd(s, cfg, u, tau, t):
        """Fifty-four figures standing in rows. 'new' is the share of them picked out in coral; 'score' puts a column of light above each head."""
        n, r, g, P, C, S = s.base(); a = slice(0, 23760); pid = np.arange(23760) // 440; px = (pid % 9 - 4) * 0.23 + ((pid // 9) % 2) * 0.06; pz = (pid // 9 - 2.5) * 0.3
        f = s.kf(cfg, 'new', u, [0, 0]); isn = np.clip((f - s.perm[54][pid] / 54) * 54, 0, 1); head = r[a, 3] < 0.3; h = r[a, 2]; ang = r[a, 4] * 6.2832; rad = (0.075 - 0.045 * h) * np.sqrt(r[a, 0])
        bob = 0.012 * np.sin(t * 1.3 + pid) + 0.07 * isn * np.abs(np.sin(t * 2 + pid))
        P[a, 0] = px + np.where(head, s.gn[a, 0] * 0.05, rad * np.cos(ang)); P[a, 2] = pz + np.where(head, s.gn[a, 2] * 0.05, rad * np.sin(ang)); P[a, 1] = -0.2 + bob + np.where(head, 0.42 + s.gn[a, 1] * 0.05, 0.36 * h)
        C[a] = s.acc[None, :] * np.where(head, 1.5, 0.9)[:, None] * (1 - isn)[:, None] + s.CORAL[None, :] * (isn * 2.4)[:, None]; S[a] = 1.1
        b = slice(23760, n); m = n - 23760; q = np.minimum(np.arange(m) // (m // 54), 53); hh = s.hgt[q] * (0.7 + 0.3 * np.sin(t * 0.7 + q * 1.7))
        P[b, 0] = (q % 9 - 4) * 0.23 + ((q // 9) % 2) * 0.06 + g[b, 0] * 0.008; P[b, 2] = (q // 9 - 2.5) * 0.3; P[b, 1] = 0.34 + r[b, 0] * hh; C[b] = s.WARM * (2.4 if cfg.get('score') else 0.0); S[b] = 1.2
        return P, C, S, 0.3 + 0.12 * math.sin(0.3 * t), 0.42
    def k_sand(s, cfg, u, tau, t):
        """An hourglass turning slowly. 'level' is the share of the sand still in the top."""
        n, r, g, P, C, S = s.base(); lv = s.kf(cfg, 'level', u, [0.8, 0.4]); a = slice(0, 7000); y = r[a, 0] * 1.8 - 0.9; rad = 0.08 + 0.55 * np.abs(y) / 0.9; th = r[a, 1] * 6.2832
        P[a, 0] = rad * np.cos(th); P[a, 1] = y; P[a, 2] = rad * np.sin(th); C[a] = np.array([0.6, 0.82, 1.0], 'float32') * 0.3; S[a] = 0.9
        a = slice(7000, 23000); q = r[a, 2]; top = q < lv; yt = 0.9 * q ** (1 / 3); hb = 0.9 * (1 - np.cbrt(np.clip(1 - (1 - q), 0, 1))); y = np.where(top, yt, -0.9 + hb); rad = (0.08 + 0.55 * np.abs(y) / 0.9) * np.sqrt(r[a, 3]) * 0.9; th = r[a, 4] * 6.2832
        P[a, 0] = rad * np.cos(th); P[a, 1] = y; P[a, 2] = rad * np.sin(th); C[a] = np.array([1.0, 0.74, 0.42], 'float32') * 1.5; S[a] = 1.1
        a = slice(23000, n); P[a, 0] = g[a, 0] * 0.012; P[a, 2] = g[a, 2] * 0.012; P[a, 1] = 0.03 - ((t * 1.1 + r[a, 0]) % 1) * 0.85; C[a] = np.array([1.0, 0.8, 0.5], 'float32') * 1.8; S[a] = 1.0
        return P, C, S, 0.25 * t, 0.12
    def k_pages(s, cfg, u, tau, t):
        """Nine written sheets turning past the viewer like a carousel. 'mark' is the share of their lines picked out in coral."""
        n, r, g, P, C, S = s.base(); a = slice(0, 23400); j = np.arange(23400) // 3900; edge = r[a, 0] < 0.16; p = r[a, 1] * 4; w, h = 0.36, 0.48
        ex = np.select([p < 1, p < 2, p < 3], [-w + 2 * w * p, w, w - 2 * w * (p - 2)], -w); ey = np.select([p < 1, p < 2, p < 3], [h, h - 2 * h * (p - 1), -h], -h + 2 * h * (p - 3))
        ln = np.minimum((r[a, 1] * 9).astype(int), 8); lid = j * 9 + ln; lx = -0.29 + r[a, 2] * s.linelen[lid] * 1.45; ly = 0.38 - ln * 0.094 + g[a, 0] * 0.004; mk = s.kf(cfg, 'mark', u, [0, 0]); marked = (s.perm[81][lid] < mk * 81) & ~edge
        x = np.where(edge, ex, lx); y = np.where(edge, ey, ly); an = j * (6.2832 / 6) + 0.2 * t; P[a, 0] = 0.8 * np.sin(an) + x * np.cos(an); P[a, 1] = y + 0.06 * np.sin(j * 2.0); P[a, 2] = 0.55 - 0.8 * np.cos(an) + x * np.sin(an)
        C[a] = np.where(marked[:, None], s.CORAL * 3.0, np.where(edge[:, None], np.array([0.8, 0.9, 1.0], 'float32') * 0.9, s.acc * 1.5)); S[a] = np.where(marked, 1.5, 1.1)
        return P, C, S, 0.0, 0.1
    def k_wave(s, cfg, u, tau, t):
        """Power drawn over time, as a ribbon of grains scrolling past a 'now' line, above a row of racks that glow with the present level. 'ideal' makes a tidy square wave; 'stack' sums racks that are out of step."""
        n, r, g, P, C, S = s.base(); ideal = cfg.get('ideal', False); stack = cfg.get('stack', False)
        def level(ph):
            f = ph % 1.0; base = np.where(f < 0.08, f / 0.08, np.where(f < 0.5, 1.0, np.where(f < 0.58, 1 - (f - 0.5) / 0.08, 0.0)))
            if ideal: return np.where(f < 0.5, 1.0, 0.0) * np.ones_like(ph)
            cyc = np.floor(ph); hi = 0.82 + 0.18 * np.sin(cyc * 12.9898) ** 2; lo = 0.06 + 0.08 * np.sin(cyc * 4.1) ** 2
            return lo + (hi - lo) * base + 0.035 * np.sin(ph * 251.0) * base
        a = slice(0, 20000); x = r[a, 0] * 2.1 - 1.05; ph = x * 1.5 - 0.22 * t
        L = (level(ph) + level(ph * 1.0 + 0.31) + level(ph + 0.63)) / 3 if stack else level(ph)
        fill = r[a, 1] < 0.3; y = -0.3 + 0.85 * L * np.where(fill, r[a, 2], 1.0) + g[a, 1] * (0.004 if ideal else 0.014) * ~fill
        P[a, 0] = x; P[a, 1] = y; P[a, 2] = g[a, 0] * 0.03; C[a] = s.acc[None, :] * np.where(fill, 0.28, 1.5 + 0.8 * L)[:, None]; S[a] = np.where(fill, 0.9, 1.15)
        now = -0.22 * t; a = slice(20000, 26000); k = np.arange(6000) // 500; lk = (level(np.full(6000, now) + (k * 0.31 if stack else 0)))
        P[a, 0] = -0.88 + 0.16 * k + (r[a, 0] - 0.5) * 0.07; P[a, 1] = -0.9 + r[a, 1] * 0.3; P[a, 2] = (r[a, 2] - 0.5) * 0.07; C[a] = s.WARM[None, :] * (0.25 + 2.0 * lk)[:, None]; S[a] = 1.1
        a = slice(26000, n); P[a, 0] = g[a, 0] * 0.004; P[a, 1] = -0.5 + r[a, 0] * 1.2; C[a] = np.array([0.9, 0.95, 1.0], 'float32') * 0.7; S[a] = 0.9
        return P, C, S, 0.12 * math.sin(0.3 * t), 0.05
    def state(s, i, tau, t):
        cfg = s.cfgs[i]; u = tau / s.durs[i]; NB, NS, NT, NG = s.NB, s.NS, s.NT, s.NG; cx, cy = cfg['c']; R = cfg['R'] * s.kf(cfg, 'zoom', u, [1, 1]); n = NB + NS + NT + NG
        X = np.zeros(n, 'float32'); Y = np.zeros(n, 'float32'); S = np.ones(n, 'float32'); C = np.zeros((n, 3), 'float32'); extra = []; s.lab = []; s.labxy = []; s.more = None; s.mout = None; s.lsz = 22; s.lmap = {}
        if cfg['kind'] == 'moon':
            al = math.radians(s.kf(cfg, 'phase', u, [120, 120])); ill = (1 + math.cos(al)) / 2; N = s.P @ rot_y(0.07 * math.sin(0.25 * t)).T
            Ld = np.array([math.sin(al), 0.12, -math.cos(al)], 'float32'); Ld /= np.linalg.norm(Ld); lit = np.clip(N @ Ld, 0, 1) ** 0.85; vis = np.clip(-N[:, 2] * 4, 0, 1)
            b = vis * (0.02 + lit * s.alb) * 26; per = 1 / (1 + 0.15 * N[:, 2]); X[:NB] = cx + R * N[:, 0] * per; Y[:NB] = cy - R * N[:, 1] * per
            C[:NB] = b[:, None] * np.array([1.0, 0.95, 0.84], 'float32'); S[:NB] = 1.5 * R / 300 + 0.3
            limit = 6.0 - (loss(ill * 100) if cfg.get('fade', True) else 0.0)
            X[NB:], Y[NB:], S[NB:], C[NB:] = s.stars(t, slice(0, NS + NT + NG), limit, (cx, cy, R))
            extra.append((cx, cy, R * 0.95, np.array([0.45, 0.62, 1.0]) * ill * 7e4 * (R / 300) ** 2))      # moonlight in the sky around it
            s.hud = (ill, cfg) if cfg.get('hud') else None
        elif cfg['kind'] == 'draw':
            pos, cls = s.draw(cfg, tau, t); dim = cfg.get('dim', 1.0); a = 0.30 * math.sin(0.35 * t); ca, sa = math.cos(a), math.sin(a)
            lx = (pos[:, 0] - 50) / 50; ly = (50 - pos[:, 1]) / 50; x3 = lx * ca + s.zj * sa; z3 = -lx * sa + s.zj * ca; per = 1 / (1 + 0.22 * z3)
            X[:NB] = cx + R * x3 * per; Y[:NB] = cy - R * ly * per; S[:NB] = (1.0 + s.rs) * (0.7 + 0.3 * R / 300)
            pal = np.stack([s.acc * 1.25, np.array([0.5, 0.62, 0.7], 'float32') * 0.5, np.array([1.0, 0.62, 0.42], 'float32') * 1.9, np.array([0.95, 0.97, 1.0], 'float32') * 0.55])
            C[:NB] = pal[cls] * (1.55 * dim * (0.8 + 0.6 * s.rs) * np.where(s.loose, 0.45, 1.0))[:, None]
            extra.append((cx, cy, R * 0.9, s.acc * 1.6e4 * dim * (R / 300) ** 2)); s.hud = None
        elif hasattr(s, 'k_' + cfg['kind']):
            P3, Cc, Sz, yaw, pitch = getattr(s, 'k_' + cfg['kind'])(cfg, u, tau, t); dim = cfg.get('dim', 1.0)
            if cfg.get('scan'): Cc = Cc * (1 + 4 * np.exp(-((P3[:, 0] - 0.95 * math.sin(0.8 * t)) / 0.07) ** 2))[:, None]      # a sheet of light sweeping across: checking
            Q = P3 @ (rot_x(-pitch) @ rot_y(yaw)).T; per = 1 / np.clip(1 + 0.35 * Q[:, 2], 0.4, 3.0)
            X[:] = cx + R * Q[:, 0] * per; Y[:] = cy - R * Q[:, 1] * per; S[:] = Sz * per * (0.6 + 0.4 * R / 300); C[:] = Cc * (np.clip(1 - 0.4 * Q[:, 2], 0.3, 1.5) * dim)[:, None]
            if s.more is not None:
                Pm, Cm, Sm = s.more; Qm = Pm @ (rot_x(-pitch) @ rot_y(yaw)).T; pm = 1 / np.clip(1 + 0.35 * Qm[:, 2], 0.4, 3.0)
                s.mout = (cx + R * Qm[:, 0] * pm, cy - R * Qm[:, 1] * pm, Sm * pm * (0.6 + 0.4 * R / 300), Cm * (np.clip(1 - 0.4 * Qm[:, 2], 0.3, 1.5) * dim)[:, None])
            for lx_, ly_, lz_, txt_, col_, al_ in s.lab:               # small words standing in the picture itself, placed in its own space so they turn with it
                q_ = np.array([lx_, ly_, lz_], 'float32') @ (rot_x(-pitch) @ rot_y(yaw)).T; p_ = 1 / float(np.clip(1 + 0.35 * q_[2], 0.4, 3.0)); s.labxy.append((cx + R * q_[0] * p_, cy - R * q_[1] * p_, txt_, col_, al_))
            extra.append((cx, cy, R * 0.9, s.acc * 1.2e4 * dim * (R / 300) ** 2)); s.hud = None
        else:
            M = rot_x(0.42) @ rot_y(0.22 * t + 1.0); N = s.P @ M.T; On = s.O @ M.T; vis = np.clip(-N[:, 2] * 4, 0, 1)
            Lg = np.array([-0.55, 0.45, -0.7], 'float32'); Lg /= np.linalg.norm(Lg); sh = 0.16 + 0.84 * np.clip(N @ Lg, 0, 1)
            b = vis * sh * np.where(s.land, 8.0, 4.6); per = 1 / (1 + 0.15 * N[:, 2]); X[:NB] = cx + R * N[:, 0] * per; Y[:NB] = cy - R * N[:, 1] * per
            C[:NB] = b[:, None] * np.where(s.land[:, None], np.array([0.22, 0.92, 0.74], 'float32'), np.array([0.14, 0.42, 0.85], 'float32')); S[:NB] = 1.4 * R / 300 + 0.3
            k = np.arange(NS); th = 0.7 * t - k * 0.011; orb = np.stack([1.5 * np.cos(th), np.zeros(NS), 1.5 * np.sin(th)], 1).astype('float32') @ (rot_z(0.3) @ rot_x(0.95)).T
            hid = (orb[:, 2] > 0) & (orb[:, 0] ** 2 + orb[:, 1] ** 2 < 1.0); pe = 1 / (1 + 0.15 * orb[:, 2]); a0, a1 = NB, NB + NS
            X[a0:a1] = cx + R * orb[:, 0] * pe; Y[a0:a1] = cy - R * orb[:, 1] * pe; sb = (1 - k / NS) ** 2 * 6.0 * (1.0 if cfg.get('sat') else 0.0) * ~hid
            sb[0] *= 14; S[a0:a1] = 1.4; S[a0] = 4.2; C[a0:a1] = sb[:, None] * np.array([1.0, 1.0, 1.0], 'float32')
            a0, a1 = NB + NS, NB + NS + NT; frac = s.kf(cfg, 'obs', u, [1, 1]); on = np.clip((frac - s.order) / 0.02, 0, 1); vo = np.clip(-On[:, 2] * 4, 0, 1); po = 1 / (1 + 0.15 * On[:, 2])
            X[a0:a1] = cx + R * On[:, 0] * po; Y[a0:a1] = cy - R * On[:, 1] * po; ob = vo * on * (0.8 + 0.5 * np.sin(t * s.tw_w[NS:NS + NT] + s.tw_p[NS:NS + NT])) * 16.0
            C[a0:a1] = ob[:, None] * np.array([1.0, 0.52, 0.36], 'float32'); S[a0:a1] = 1.8
            X[a1:], Y[a1:], S[a1:], C[a1:] = s.stars(t, slice(NS + NT, NS + NT + NG), 6.3, (cx, cy, R), 0.8)
            extra.append((cx - R * 0.2, cy - R * 0.2, R * 0.9, np.array([0.2, 0.75, 0.8]) * 3e4 * (R / 300) ** 2)); s.hud = None
        return X, Y, S, C, extra
    def layer(s, fr, i, tau, t):
        X, Y, S, C, extra = s.state(i, tau, t); Tm = 1.5; labs = list(getattr(s, 'labxy', [])); mo = [s.mout] if s.mout is not None else []; lsz, lmap = s.lsz, dict(s.lmap)
        if tau < Tm:                                             # the cloud reshapes itself from the last scene's picture
            if i not in s.ends:
                if i == 0: s.ends[i] = (s.start[0], s.start[1], np.full(len(X), 6.0, 'float32'), np.zeros_like(C))
                else:
                    s.ends[i] = s.state(i - 1, s.durs[i - 1], t - tau)[:4]
                    if s.mout is not None: s.mends[i] = s.mout
            mo = [(x_, y_, z_, c_ * float(ease((tau - 0.25) / 1.1))) for x_, y_, z_, c_ in mo] + ([s.mends[i][:3] + (s.mends[i][3] * float(1 - ease(tau / 0.7)),)] if i in s.mends and tau < 0.7 else [])
            pX, pY, pS, pC = s.ends[i]; e = ease((tau / Tm - s.delay) / 0.55).astype('float32'); arc = np.sin(np.pi * e)[:, None] * s.sw
            ent = s.cfgs[i].get('enter'); ecx, ecy = s.cfgs[i]['c']
            if ent == 'burst':                                   # the new picture flies in from all sides and settles
                X = ecx + (X - ecx) * (1 + 3.2 * (1 - e)); Y = ecy + (Y - ecy) * (1 + 3.2 * (1 - e)); C = C * e[:, None]
            elif ent == 'rain':                                  # it falls into place from above
                Y = Y - (1 - e) * (620 + 900 * s.delay); C = C * e[:, None]
            elif ent == 'swirl':                                 # it winds in around its own centre
                an = (1 - e) * 2.4; ca, sa = np.cos(an), np.sin(an); dx_, dy_ = (X - ecx) * (1 + 0.9 * (1 - e)), (Y - ecy) * (1 + 0.9 * (1 - e)); X = ecx + dx_ * ca - dy_ * sa; Y = ecy + dx_ * sa + dy_ * ca; C = C * e[:, None]
            else:
                X = pX + (X - pX) * e + arc[:, 0]; Y = pY + (Y - pY) * e + arc[:, 1]; S = pS + (S - pS) * e; C = pC + (C - pC) * e[:, None]
                if i > 0 and abs(s.cfgs[i]['c'][0] - s.cfgs[i - 1]['c'][0]) > 250: C = C * (0.1 + 0.9 * abs(2 * tau / Tm - 1))      # the picture changes sides: dim it while it crosses the words
            extra = [(x, y, r, c * min(1.0, tau / Tm)) for x, y, r, c in extra]
        if i + 1 < len(s.cfgs) and s.cfgs[i + 1].get('enter'): C = C * min(1.0, max(0.0, (s.durs[i] - tau) / 0.45))                    # the next picture makes its own entrance: let this one go first
        for x_, y_, z_, c_ in mo: X = np.concatenate([X, x_]); Y = np.concatenate([Y, y_]); S = np.concatenate([S, z_]); C = np.concatenate([C, c_])
        d = s.dust; dx = (d['x'] - d['v'] * t - 900) % (W - 840) + 900; dy = d['y'] + 20 * np.sin(0.2 * t + d['p'])
        ex = np.array([[x, y, r] for x, y, r, c in extra], 'float32').reshape(-1, 3); ec = np.array([c for x, y, r, c in extra], 'float32').reshape(-1, 3)
        X = np.concatenate([X, dx, ex[:, 0]]).astype('float32'); Y = np.concatenate([Y, dy, ex[:, 1]]).astype('float32'); S = np.concatenate([S, d['r'], ex[:, 2]]).astype('float32')
        C = np.ascontiguousarray(np.concatenate([C, (d['r'][:, None] ** 2) * 0.16 * s.acc[None, :], ec]).astype('float32'))
        s.buf[:] = 0; LIB.splat(fp(s.buf), W, H, len(X), fp(X), fp(Y), fp(S), fp(C))
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(s.buf, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR)
        base = np.ascontiguousarray(np.asarray(fr, 'uint8'))
        LIB.tone(fp(s.buf), fp(np.ascontiguousarray(glow)), base.ctypes.data_as(UP), s.out.ctypes.data_as(UP), W * H * 3, ctypes.c_float(0.9))
        fr = Image.fromarray(s.out.copy(), 'RGB')
        if labs:
            dr = ImageDraw.Draw(fr); f0_ = s.mono(lsz); fa = min(1.0, max(0.0, (tau - 1.0) / 0.6)) * min(1.0, max(0.0, (s.durs[i] - tau) / 0.4))
            for x_, y_, txt_, col_, al_ in labs:
                a_ = fa * al_; f = s.mono(lmap[txt_]) if txt_ in lmap else f0_
                if a_ > 0.03: w_ = dr.textlength(txt_, font=f); bg_ = fr.getpixel((int(min(W - 1, max(0, x_ - w_ / 2 - 6))), int(min(H - 1, max(0, y_ + 12))))) if lsz != 22 else (0, 0, 0); dr.text((x_ - w_ / 2, y_), txt_, font=f, fill=tuple(int(b_ * (1 - min(1.0, a_)) + 255 * min(1.0, float(c_) * a_)) for c_, b_ in zip(col_, bg_)))
        if s.hud and tau > 0.8:                                  # a small readout beside the Moon, in the test's own numbers
            ill, cfg = s.hud; pct = ill * 100; x, y = cfg.get('hud_xy', [cfg['c'][0], cfg['c'][1] + cfg['R'] + 60]); dr = ImageDraw.Draw(fr); f = s.mono(24); acc = tuple(int(v * 255) for v in s.acc)
            l1 = 'MOON %d%% LIT' % round(pct); l2 = 'FAINTEST STAR: ?' if not cfg.get('fade', True) else 'FAINT STARS LOST: %.2f MAG' % next(v for a, b, v in STEPS if pct <= b or b == 100)
            for k_, (txt, col) in enumerate(((l1, (200, 210, 214)), (l2, acc))): dr.text((x - dr.textlength(txt, font=f) / 2, y + 36 * k_), txt, font=f, fill=col)
        return fr
