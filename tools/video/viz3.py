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
        X = np.zeros(n, 'float32'); Y = np.zeros(n, 'float32'); S = np.ones(n, 'float32'); C = np.zeros((n, 3), 'float32'); extra = []; s.lab = []; s.labxy = []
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
        X, Y, S, C, extra = s.state(i, tau, t); Tm = 1.5; labs = list(getattr(s, 'labxy', []))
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
        if labs:
            dr = ImageDraw.Draw(fr); f = s.mono(22); fa = min(1.0, max(0.0, (tau - 1.0) / 0.6)) * min(1.0, max(0.0, (s.durs[i] - tau) / 0.4))
            for x_, y_, txt_, col_, al_ in labs:
                a_ = fa * al_
                if a_ > 0.03: w_ = dr.textlength(txt_, font=f); dr.text((x_ - w_ / 2, y_), txt_, font=f, fill=tuple(int(255 * min(1.0, float(c_) * a_)) for c_ in col_))
        if s.hud and tau > 0.8:                                  # a small readout beside the Moon, in the test's own numbers
            ill, cfg = s.hud; pct = ill * 100; x, y = cfg.get('hud_xy', [cfg['c'][0], cfg['c'][1] + cfg['R'] + 60]); dr = ImageDraw.Draw(fr); f = s.mono(24); acc = tuple(int(v * 255) for v in s.acc)
            l1 = 'MOON %d%% LIT' % round(pct); l2 = 'FAINTEST STAR: ?' if not cfg.get('fade', True) else 'FAINT STARS LOST: %.2f MAG' % next(v for a, b, v in STEPS if pct <= b or b == 100)
            for k_, (txt, col) in enumerate(((l1, (200, 210, 214)), (l2, acc))): dr.text((x - dr.textlength(txt, font=f) / 2, y + 36 * k_), txt, font=f, fill=col)
        return fr
