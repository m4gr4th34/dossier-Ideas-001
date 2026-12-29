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
        s.ends = {}; s.buf = np.zeros((H, W, 3), 'float32'); s.out = np.zeros((H, W, 3), 'uint8')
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
        X = np.zeros(n, 'float32'); Y = np.zeros(n, 'float32'); S = np.ones(n, 'float32'); C = np.zeros((n, 3), 'float32'); extra = []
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
        X, Y, S, C, extra = s.state(i, tau, t); Tm = 1.5
        if tau < Tm:                                             # the cloud reshapes itself from the last scene's picture
            if i not in s.ends:
                if i == 0: s.ends[i] = (s.start[0], s.start[1], np.full(len(X), 6.0, 'float32'), np.zeros_like(C))
                else: s.ends[i] = s.state(i - 1, s.durs[i - 1], t - tau)[:4]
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
        d = s.dust; dx = (d['x'] - d['v'] * t - 900) % (W - 840) + 900; dy = d['y'] + 20 * np.sin(0.2 * t + d['p'])
        ex = np.array([[x, y, r] for x, y, r, c in extra], 'float32').reshape(-1, 3); ec = np.array([c for x, y, r, c in extra], 'float32').reshape(-1, 3)
        X = np.concatenate([X, dx, ex[:, 0]]).astype('float32'); Y = np.concatenate([Y, dy, ex[:, 1]]).astype('float32'); S = np.concatenate([S, d['r'], ex[:, 2]]).astype('float32')
        C = np.ascontiguousarray(np.concatenate([C, (d['r'][:, None] ** 2) * 0.16 * s.acc[None, :], ec]).astype('float32'))
        s.buf[:] = 0; LIB.splat(fp(s.buf), W, H, len(X), fp(X), fp(Y), fp(S), fp(C))
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(s.buf, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR)
        base = np.ascontiguousarray(np.asarray(fr, 'uint8'))
        LIB.tone(fp(s.buf), fp(np.ascontiguousarray(glow)), base.ctypes.data_as(UP), s.out.ctypes.data_as(UP), W * H * 3, ctypes.c_float(0.9))
        fr = Image.fromarray(s.out.copy(), 'RGB')
        if s.hud and tau > 0.8:                                  # a small readout beside the Moon, in the test's own numbers
            ill, cfg = s.hud; pct = ill * 100; x, y = cfg.get('hud_xy', [cfg['c'][0], cfg['c'][1] + cfg['R'] + 60]); dr = ImageDraw.Draw(fr); f = s.mono(24); acc = tuple(int(v * 255) for v in s.acc)
            l1 = 'MOON %d%% LIT' % round(pct); l2 = 'FAINTEST STAR: ?' if not cfg.get('fade', True) else 'FAINT STARS LOST: %.2f MAG' % next(v for a, b, v in STEPS if pct <= b or b == 100)
            for k_, (txt, col) in enumerate(((l1, (200, 210, 214)), (l2, acc))): dr.text((x - dr.textlength(txt, font=f) / 2, y + 36 * k_), txt, font=f, fill=col)
        return fr
