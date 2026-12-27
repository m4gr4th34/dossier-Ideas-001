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
    def state(s, i, tau, t):
        cfg = s.cfgs[i]; u = tau / s.durs[i]; NB, NS, NT, NG = s.NB, s.NS, s.NT, s.NG; cx, cy = cfg['c']; R = cfg['R']; n = NB + NS + NT + NG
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
            nf = NS + NT; th = s.fth + s.fom * t; rr = R * s.fr * (1 + 0.06 * np.sin(0.4 * t + s.fp)); fx = cx + rr * np.cos(th) * 1.25; fy = cy + rr * np.sin(th) * 0.9
            glow_ = np.clip(np.sin(t * s.fw + s.fp), 0, 1) ** 3; left = 0.2 + 0.8 * np.clip((fx - 640) / 420, 0, 1)
            X[NB:NB + nf] = fx; Y[NB:NB + nf] = fy; S[NB:NB + nf] = 1.6 + 1.6 * glow_; C[NB:NB + nf] = (glow_ * left * 30.0 * (0.4 + 0.6 * dim) * (np.arange(nf) % 12 == 0))[:, None] * s.fcol
            X[NB + nf:], Y[NB + nf:], S[NB + nf:], C[NB + nf:] = s.stars(t, slice(nf, nf + NG), 6.3, (cx, cy, 0), 0.7)
            extra.append((cx, cy, R * 0.9, s.acc * 1.6e4 * dim * (R / 300) ** 2)); s.hud = None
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
            X = pX + (X - pX) * e + arc[:, 0]; Y = pY + (Y - pY) * e + arc[:, 1]; S = pS + (S - pS) * e; C = pC + (C - pC) * e[:, None]; extra = [(x, y, r, c * min(1.0, tau / Tm)) for x, y, r, c in extra]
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
