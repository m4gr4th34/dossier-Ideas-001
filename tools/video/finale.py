# The ending, drawn as one lit shot: a moonlit night with depth, a moving camera, and one light that acts on everything.
# render2.py owns the lettering (Logo5: its shape, the pen's order, the places of leaves) and the raven's performance (Logo5.act, Logo5.raven). This file is the camera, the light and the air.
# Units: "world" is the final 1920x1080 frame with the camera at rest. depth 0 is infinitely far, 1 is the plane of the name, more than 1 is nearer than that.
import math, numpy as np, cv2
from PIL import Image, ImageDraw
W, H = 1920, 1080
NS = 1.36                                                        # the name, against the size Logo5 draws it at
MOON = (652.0, 262.0); MR = 236.0                                # where the moon hangs, and its radius
MOONC = np.array([0.80, 0.90, 1.0], 'float32'); GOLD = np.array([1.0, 0.70, 0.30], 'float32')
V3 = lambda *c: np.array(c, 'float32')
sm = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def fbm(w, h, beta, seed, stretch=1.0):                          # cloud-like noise, 0 mean, unit spread, seamless
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(h)[:, None] * stretch; fx = np.fft.rfftfreq(w)[None, :]; f = np.hypot(fx, fy); f[0, 0] = 1
    s = np.fft.rfft2(r.standard_normal((h, w))) / f ** (beta / 2); s[0, 0] = 0; n = np.fft.irfft2(s, (h, w)).astype('float32'); return n / n.std()
def pchip(*k):
    from scipy.interpolate import PchipInterpolator as PC
    f = PC([a for a, _ in k], [b for _, b in k]); return lambda u: float(f(min(max(u, k[0][0]), k[-1][0])))

class Finale:
    def __init__(s, logo, fonts, credit, note):
        s.L = logo.L if hasattr(logo, 'L') else [logo]; s.A = s.L[0]; s.credit, s.note, s.fonts = credit, note, fonts; s.age0, s.aged = (logo.t0, logo.dur) if hasattr(logo, 'L') else (99.0, 1.0)
        s.cam = (pchip((0, 445), (1.6, 412), (2.5, 510), (3.4, 730), (4.3, 895), (5.3, 960), (99, 960)), pchip((0, 415), (1.4, 420), (2.6, 440), (3.8, 505), (4.9, 540), (99, 540)), pchip((0, 1.38), (1.5, 1.34), (2.6, 1.25), (3.8, 1.085), (5.3, 1.0), (9.4, 1.03), (99, 1.03)))
        s.cy = 500.0; s.grain = [np.random.default_rng(70 + i).standard_normal((H, W)).astype('float32') for i in range(3)]
        yy, xx = np.mgrid[0:H, 0:W].astype('float32'); s.vig = (1 - 0.42 * np.clip(np.hypot((xx - W / 2) / (W * 0.62), (yy - H * 0.46) / (H * 0.70)) - 0.45, 0, 1) ** 1.6)[..., None]
        s.sky(); s.moonpic(); s.clouds(); s.trees(); s.letters(); s.sprites(); s.foliage(); s.airborne(); s.text()
    # ---- camera ----
    def view(s, u, p):                                              # world to screen at depth p: x' = z * x + tx
        cx, cy, z = (c(u) for c in s.cam); z = 1 + (z - 1) * (0.30 + 0.70 * p); return z, W / 2 - z * (W / 2 + p * (cx - W / 2)), H / 2 - z * (H / 2 + p * (cy - H / 2))
    def lay(s, tex, u, p, x0, y0, sc=1.0):                           # a texture whose corner is at world (x0, y0), sc world pixels to one of its own
        z, tx, ty = s.view(u, p); return cv2.warpAffine(tex, np.float32([[z * sc, 0, z * x0 + tx], [0, z * sc, z * y0 + ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    # ---- the world ----
    def sky(s):
        yy, xx = np.mgrid[-200:H + 200:2, -900:W + 500:2].astype('float32'); g = np.clip((yy + 200) / (H + 300), 0, 1)[..., None]; r = np.hypot(xx - MOON[0], (yy - MOON[1]) * 1.12)
        a = V3(0.020, 0.052, 0.080) * (1 - sm(g / 0.55)) + V3(0.035, 0.092, 0.118) * sm(g / 0.55) * (1 - sm((g - 0.55) / 0.45)) + V3(0.028, 0.066, 0.082) * sm((g - 0.55) / 0.45)
        a = a + (0.34 * np.exp(-np.maximum(r - MR, 0) / 80) + 0.20 * np.exp(-r / 420) + 0.014 * np.exp(-((r - MR * 1.95) / 60) ** 2) + 0.05 * np.exp(-r / 1100))[..., None] * V3(0.42, 0.74, 0.92)
        a = a * (1 + 0.10 * fbm(a.shape[1], a.shape[0], 3.2, 3)[..., None]); rs = np.random.default_rng(8)
        for _ in range(620):
            y, x = int(rs.integers(2, a.shape[0] - 2)), int(rs.integers(2, a.shape[1] - 2)); b = min(0.85, float(rs.pareto(2.2) * 0.10 + 0.04) * (0.25 + 0.75 * min(1, r[y, x] / 900)) * (1 - 0.8 * y / a.shape[0])); c = V3(0.8, 0.92, 1.0) if rs.random() < 0.8 else V3(1.0, 0.86, 0.68)
            for dy, dx, k in ((0, 0, 1), (0, 1, 0.3), (1, 0, 0.3), (0, -1, 0.3), (-1, 0, 0.3)): a[y + dy, x + dx] += k * b * c
        dd = (yy - 170 - 0.30 * (1500 - xx) - 60 * np.sin(xx / 500)) / 210; mw = np.exp(-dd ** 2) * sm((xx - 850) / 700); dust = sm((fbm(a.shape[1], a.shape[0], 2.7, 14, 1.0) + 0.9) / 2.4); a = a + (0.055 * mw * dust)[..., None] * V3(0.62, 0.82, 1.0) + (0.03 * mw * dust ** 3)[..., None] * V3(1.0, 0.75, 0.6)
        ny_, nx_ = rs.integers(0, a.shape[0], 9000), rs.integers(0, a.shape[1], 9000); keep = rs.random(9000) < mw[ny_, nx_]; a[ny_[keep], nx_[keep]] += (rs.pareto(2.5, keep.sum()) * 0.07 + 0.04).clip(0, 0.5)[:, None] * V3(0.85, 0.93, 1.0)
        s.skyt = a.astype('float32')
    def moonpic(s):                                                  # a moon with seas, craters and rays, lit almost full
        R = 330; M = 2 * R + 8; yy, xx = np.mgrid[0:M, 0:M].astype('float32'); X, Y = (xx - M / 2) / R, (yy - M / 2) / R; rr = np.hypot(X, Y); Zz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); rs = np.random.default_rng(21); sea = np.zeros((M, M), 'float32')
        w1, w2 = 0.085 * fbm(M, M, 3.2, 41) + 0.02 * fbm(M, M, 2.2, 43), 0.085 * fbm(M, M, 3.2, 42) + 0.02 * fbm(M, M, 2.2, 44); XW, YW = X + w1, Y + w2
        for cx, cy, r, d in ((-0.38, -0.40, 0.30, 1), (-0.02, -0.34, 0.20, 0.95), (0.22, -0.12, 0.22, 0.95), (-0.52, 0.02, 0.36, 0.85), (-0.28, 0.30, 0.24, 0.8), (0.46, 0.02, 0.17, 0.9), (0.62, -0.28, 0.12, 1), (0.40, 0.26, 0.13, 0.6)): sea = np.maximum(sea, d * np.clip(1.25 - np.hypot(XW - cx, (YW - cy) * 1.1) / (r * 1.22), 0, 1))
        sea = sm((sea + 0.12 * fbm(M, M, 3.3, 22) + 0.05 * fbm(M, M, 2.7, 23) - 0.16) / 0.75); hgt = 0.05 * fbm(M, M, 2.2, 24); alb = 0.86 + 0.050 * fbm(M, M, 2.6, 25) + 0.010 * fbm(M, M, 1.8, 28) - sea * (0.27 + 0.05 * fbm(M, M, 2.0, 26))
        for k in range(900):
            a, q = rs.uniform(0, 6.283), math.sqrt(rs.uniform(0, 0.97)); cx, cy = q * math.cos(a), q * math.sin(a); r = min(0.045, 0.0045 * rs.pareto(1.7) + 0.004); f = max(0.25, math.sqrt(max(0, 1 - q * q))); px, py, pr = int((cx + 1) * R + 4), int((cy + 1) * R + 4), int(r * R * 1.6) + 2; sl = (slice(max(0, py - pr), py + pr + 1), slice(max(0, px - pr), px + pr + 1)); q = max(q, 1e-3)
            dx, dy = X[sl] - cx, Y[sl] - cy; rd = (dx * cx + dy * cy) / q; td = np.hypot(dx - rd * cx / q, dy - rd * cy / q); d = np.hypot(rd / f, td) / r; hgt[sl] += (r * 3.5) * (0.8 * np.exp(-((d - 1) / 0.16) ** 2) - 0.9 * np.clip(1 - d ** 2, 0, 1)); alb[sl] += 0.05 * np.clip(1.3 - d, 0, 1) * (rs.random() < 0.5)
        for cx, cy, r in ((-0.10, 0.70, 0.05), (0.30, 0.52, 0.025)):                       # young craters with bright rays
            dx, dy = X - cx, Y - cy; d = np.hypot(dx, dy) + 1e-4; an = np.arctan2(dy, dx); ray = np.clip(np.sin(an * 7 + 1.7 * np.sin(an * 3 + cx * 9)) * 0.5 + 0.5, 0, 1) ** 3; alb += 0.20 * ray * np.exp(-d / (r * 7)) + 0.16 * np.exp(-(d / r) ** 2)
        hb = blur(hgt.astype('float32'), 0.9); hx, hy = cv2.Sobel(hb, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(hb, cv2.CV_32F, 0, 1) / 8; rel = np.clip(1 + 1.1 * (hx * 0.75 + hy * 0.55), 0.55, 1.4)
        lum = 1.20 * np.clip(alb, 0.2, 1.1) * rel * (0.70 + 0.30 * Zz ** 0.55) * (0.92 + 0.10 * (-X * 0.6 - Y * 0.5)); a = np.clip((1 - rr) * R / 1.4, 0, 1); col = V3(0.95, 0.97, 0.98) * (1 - 0.35 * sea[..., None]) + V3(0.62, 0.78, 0.92) * 0.35 * sea[..., None]
        s.moont = np.dstack([lum[..., None] * col * a[..., None], a]).astype('float32'); s.moonsc = MR / R
    def cloudtex(s, w, h, prof, seed, x0, y0, beta, soft, k, stretch, step, base=(0.040, 0.088, 0.112), glow=1.0):      # clouds lit from behind by the moon: the light that reaches each point is what the cloud between it and the moon lets through
        n = fbm(w, h, beta, seed, stretch); wx, wy = (fbm(w, h, 3.4, seed + i) for i in (1, 2)); yy, xx = np.mgrid[0:h, 0:w].astype('float32'); n = cv2.remap(n, xx + 16 * wx, yy + 10 * wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); d = sm((n + prof(yy * 2 + y0, xx * 2 + x0)) / soft).astype('float32')
        dx, dy = (MOON[0] - x0) / 2 - xx, (MOON[1] - y0) / 2 - yy; ds = np.hypot(dx, dy) + 1; ux, uy = dx / ds, dy / ds; tau = np.zeros((h, w), 'float32')
        for i in range(1, 8): st = np.minimum(step * 0.275 * i, ds); tau += cv2.remap(d, xx + ux * st, yy + uy * st, cv2.INTER_LINEAR)
        T = np.exp(-0.62 * tau); near = np.exp(-ds / 280) * 1.1 + 0.20 * np.exp(-ds / 750); li = glow * near * (0.12 + 1.25 * T) * (0.55 + 0.45 * (1 - d)); c = V3(*base) * (0.75 + 0.5 * (1 - yy / h))[..., None] + li[..., None] * V3(0.60, 0.82, 0.96); a = np.clip(d * k, 0, 1); return np.dstack([c * a[..., None], a]).astype('float32')
    def clouds(s):
        s.cl = []                                                       # texture, world corner, depth, drift in pixels a second
        hi = lambda y, x: -0.55 - ((y - 120) / 330) ** 2 + 0.35 * np.sin(x / 420.0); s.cl.append((s.cloudtex(1800, 420, hi, 40, -900, -180, 2.9, 1.7, 0.60, 3.2, 20), -900, -180, 0.16, 15.0))
        bank = lambda y, x: np.clip((y - 455 - 70 * np.sin(x / 260.0 + 0.6) - 50 * np.sin(x / 117.0)) / 120, -2.4, 1.9) - 1.6 * np.clip((y - 720) / 260, 0, 1); s.cl.append((s.cloudtex(1800, 520, bank, 51, -900, 120, 2.75, 1.15, 0.95, 1.35, 26), -900, 120, 0.30, 22.0))
        low = lambda y, x: np.clip((y - 700 - 60 * np.sin(x / 330.0 + 2)) / 150, -2.4, 0.9); s.cl.append((s.cloudtex(1800, 420, low, 62, -900, 470, 3.15, 1.6, 0.80, 3.0, 30, (0.040, 0.092, 0.116), 0.95), -900, 470, 0.55, 34.0))
        f = blur((np.clip(fbm(1100, 420, 3.6, 77, 2.6) - 0.55, 0, 2) * 0.30).astype('float32'), 7); yy = np.linspace(-1, 1, 420)[:, None]; f = np.clip(f * np.clip(1.0 - yy ** 2, 0, 1), 0, 0.42); s.fore = np.dstack([f[..., None] * V3(0.30, 0.46, 0.55), f]).astype('float32')
    def trees(s):                                                    # two ridges of dark firs, standing in the mist
        s.rid = []
        for seed, y0, hgt, dep, col, n in ((5, 975, 95, 0.62, (0.020, 0.050, 0.064), 190), (6, 1050, 150, 0.95, (0.008, 0.021, 0.028), 105)):
            r = np.random.default_rng(seed); im = Image.new('L', (3400, 620), 0); d = ImageDraw.Draw(im); X = np.arange(-900, 2500); rg = y0 + 26 * np.sin(X / 310.0 + seed) + 12 * np.sin(X / 97.0) - 40 * ((X - 960) / 1500.0) ** 2; ox, oy = 900, -640
            d.polygon([(int(x + ox), float(y + oy)) for x, y in zip(X[::4], rg[::4])] + [(3400, 620), (0, 620)], fill=255)
            for x in np.sort(r.uniform(-880, 2480, n)):
                yb = float(np.interp(x, X, rg)) + 10; h_ = hgt * r.uniform(0.45, 1.15) * (0.7 + 0.6 * min(1.0, abs(x - 960) / 900)); w_ = h_ * r.uniform(0.19, 0.27); m = int(h_ / 8.5) + 4; sides = []
                for sd in (-1, 1):
                    q = []
                    for j in range(m + 1): v = j / m; yj = yb + oy - h_ * (1 - v); q += [(x + ox + sd * w_ * v ** 0.85 * r.uniform(0.62, 1.2), yj + 5 + 4 * v), (x + ox + sd * w_ * v * 0.40, yj + 1)]
                    sides.append(q)
                d.polygon([(x + ox, yb + oy - h_ - 4)] + sides[0] + sides[1][::-1], fill=255)
            a = blur(np.array(im, 'float32') / 255, 0.9 if dep > 0.8 else 1.3); yy = np.linspace(0, 1, 620)[:, None]; c = V3(*col)[None, None] * (1 + 0.8 * (1 - yy))[..., None]; rim = np.clip(a - np.roll(a, (3, -1), (0, 1)), 0, 1) * np.exp(-np.abs(np.arange(3400) - 900 - MOON[0]) / 700)[None, :]; c = c + (rim * 0.03)[..., None] * MOONC; s.rid.append((np.dstack([c * a[..., None], a]).astype('float32'), -900, 640, dep))
    # ---- the name ----
    def w2x(s, mx, my): return W / 2 + NS * (mx / 2 - s.A.w1 / 2), s.cy + NS * (my / 2 - s.A.h1 / 2)       # the wordmark's own pixels (twice Logo5's) to the world
    def letters(s):                                                  # every stroke is a rounded branch: its height is worked out from its outline, and the light falls on that
        s.sdf, s.rgb = [], []; h, w = s.A.wordf.shape; yy, xx = np.mgrid[0:h, 0:w].astype('float32'); wx, wy = s.w2x(xx, yy); mx, my = MOON[0] - wx, MOON[1] - wy; md = np.hypot(mx, my) + 1; fall = 1 / (1 + (md / 620) ** 2); lx, ly = mx / md, my / md; sob = lambda a: (cv2.Sobel(a, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(a, cv2.CV_32F, 0, 1) / 8)
        F = lambda c: sm((xx / 2 - 60 - c * (w / 2 - 120)) / 110 + 0.5); q1, q2, q3 = F(0.33), F(0.575), F(0.775); nz = np.random.default_rng(9); G = blur(nz.standard_normal((256, 4096)).astype('float32'), 1.3); G /= G.std(); G2 = fbm(w, h, 2.6, 31)
        for i, L in enumerate(s.L):
            ag = i / max(1, len(s.L) - 1); m = (L.wordf > 118).astype('uint8'); di, do = cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE), cv2.distanceTransform(1 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE); s0 = np.clip(di, 0, 60) - np.clip(do, 0, 60); sd = blur(s0, 1.5); hair = sm((3.2 - cv2.dilate(di, np.ones((9, 9), 'uint8'))) / 1.4); sd = sd * (1 - hair) + (blur(s0, 0.7) + 0.9) * hair      # the finest tendrils keep their line
            hw = blur(cv2.dilate(di, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))), 7) + 0.8; e = np.clip(sd / hw, 0, 1); ht = hw * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)); al = (np.clip(L.tau, 0, 1.6) * 9000).astype('float32')
            gr = cv2.remap(G, (al * 0.55) % 4095, 20 + e * 34 + G2 * 2, cv2.INTER_LINEAR); gr2 = cv2.remap(G, (al * 0.16) % 4095, 120 + e * 60, cv2.INTER_LINEAR); fm = ht; ht = (1.0 + 0.7 * ag) * (0.55 * gr + 0.45 * gr2) * np.clip(sd / 4, 0, 1)
            fx1, fy1 = sob(blur(fm.astype('float32'), 4.2)); fx2, fy2 = sob(blur(fm.astype('float32'), 1.4)); fx3, fy3 = sob(blur(ht.astype('float32'), 1.1)); nx, ny = -(0.95 * fx1 + 0.30 * fx2 + fx3), -(0.95 * fy1 + 0.30 * fy2 + fy3); ln = np.sqrt(nx ** 2 + ny ** 2 + 0.55); nx, ny, nzz = nx / ln, ny / ln, math.sqrt(0.55) / ln
            alb = sum(V3(*c)[None, None] * k[..., None] for c, k in (((0.95, 0.86, 0.66), 1 - q1), ((0.96, 0.76, 0.42), q1 - q2), ((0.93, 0.53, 0.25), q2 - q3), ((0.58, 0.68, 0.80), q3))); alb = alb * (1 - 0.15 * (0.85 + 0.45 * ag) * np.clip(gr * 0.6 + gr2 * 0.7, -1.2, 1.6))[..., None] * (1 + 0.05 * G2)[..., None]
            rimd = np.clip((nx * lx + ny * ly + 0.05) / 1.05, 0, 1) ** 1.25; keyd = np.clip((nx * -0.40 + ny * -0.55 + nzz * 0.74 + 0.22) / 1.22, 0, 1); und = np.clip(ny, 0, 1); spec = np.clip(nx * -0.30 + ny * -0.42 + nzz * 0.86, 0, 1) ** 26
            c = alb * (0.13 + 0.80 * keyd[..., None] ** 1.35) * V3(1.0, 0.95, 0.88) + (rimd ** 1.3 * (0.28 + 1.5 * fall))[..., None] * MOONC * (0.35 + 0.65 * alb) + (0.13 * spec)[..., None] * V3(1.0, 0.95, 0.85) + (0.09 * und)[..., None] * V3(0.25, 0.62, 0.72)
            ins = sm((MR + 10 - md) / 40)[..., None]; c = c * (1 - 0.42 * ins) + (0.40 * ins[..., 0] * np.clip(1 - nzz, 0, 1) ** 2)[..., None] * MOONC
            a0, a1 = L.sx; sn = np.zeros((h, w), 'float32'); sn[:, a0:a1] = L.snow; sx, sy = sob(blur(sn, 3.0)); up = np.clip(0.70 + 8.0 * sy + 3.5 * sx + 0.05 * G2, 0.0, 1.0)[..., None]; sc = V3(0.26, 0.42, 0.60) * (1 - up) + V3(0.95, 0.98, 1.0) * up + blur((nz.random((h, w)) > 0.9985).astype('float32'), 0.9)[..., None] * 3.0      # snow: a soft body lit from above, blue in its own shadow, with a glint here and there
            s.rgb.append((c.astype('float32'), sn, sc.astype('float32'))); s.sdf.append(sd)
        s.tau = s.A.tau.astype('float32')
        nx_, ny_, nt_ = (np.asarray(v, 'float32') for v in (s.A.nx, s.A.ny, s.A.nt)); jp = np.nonzero(np.hypot(np.diff(nx_), np.diff(ny_)) > 20)[0]; s.nend = int(jp[3]) + 1 if len(jp) > 4 else len(nx_); s.tend = float(nt_[s.nend - 1])      # where the letters end and the boughs, which only come with age, begin
        from scipy.spatial import cKDTree
        ly_, lx_ = np.nonzero((s.sdf[0] > -5) & (s.tau > s.tend)); s.tau[ly_, lx_] = nt_[cKDTree(np.c_[nx_[:s.nend], ny_[:s.nend]]).query(np.c_[lx_, ly_])[1]]      # no part of a letter waits for a stroke that is not written yet
        B = s.L[-1]; near = cv2.dilate((s.sdf[0] > -1).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); ex = ((s.sdf[-1] > -3) & (near == 0)).astype('uint8'); n_, lab = cv2.connectedComponents(cv2.dilate(ex, np.ones((5, 5), 'uint8'))); s.boughs = np.zeros((h, w), 'float32')      # what age adds: the boughs. They grow out along their length, they do not fade in
        for j in range(1, n_):
            k = lab == j
            if k.sum() < 500: continue
            lo, hi = np.percentile(B.tau[k], (1, 99)); X_ = xx[k]; m0, m1 = (0.32, 0.0) if X_.min() > 1380 and X_.max() < 1840 else (0.68, 0.32) if X_.min() > 1600 and yy[k].mean() < 600 else (1.0, 0.0); s.boughs[k] = 0.001 + m1 + m0 * (np.clip((B.tau[k] - lo) / max(hi - lo, 1e-4), 0, 1) if hi - lo > 0.02 else (X_ - X_.min()) / (np.ptp(X_) + 1))
        bx, by, bt = (np.asarray(v, 'float32') for v in (B.nx, B.ny, B.nt)); jp = np.nonzero(np.hypot(np.diff(bx), np.diff(by)) > 20)[0] + 1
        if len(jp) > 4:                                                # along the pen's own path where there is one, so a bough never shows its end before its middle
            a_ = int(jp[3]); y_, x_ = np.nonzero(((s.sdf[-1] > -16) | (s.rgb[-1][1] > 0.01)) & (s.sdf[0] < -5) & (cv2.dilate(s.rgb[0][1], np.ones((17, 17), 'uint8')) < 0.02)); db_ = cKDTree(np.c_[bx[:a_], by[:a_]]).query(np.c_[x_, y_])[0]; dd_, ii_ = cKDTree(np.c_[bx[a_:], by[a_:]]).query(np.c_[x_, y_]); prog = np.concatenate([(bt[p:q] - bt[p]) / max(1e-6, float(bt[q - 1] - bt[p])) for p, q in zip(jp[3:], list(jp[4:]) + [len(bt)])]); ok_ = (dd_ < 60) & ((dd_ < db_) | (dd_ < 24)); s.boughs[y_[ok_], x_[ok_]] = 0.001 + prog[ii_[ok_]]
        bo = s.boughs > 0; root = cv2.dilate(bo.astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))) > 0; rt = root & ~bo & (s.sdf[-1] > -3) & (s.sdf[0] < 1); y_, x_ = np.nonzero(rt); near_ = cKDTree(np.argwhere(bo)[::7]).query(np.c_[y_, x_])[1]; src_ = np.argwhere(bo)[::7][near_]; s.boughs[y_, x_] = np.maximum(0.0015, s.boughs[src_[:, 0], src_[:, 1]] - 0.01)      # where a bough leaves a letter it belongs to the bough
        s.colx = s.w2x(np.arange(w, dtype='float32'), 0)[0]
    def name(s, u):                                                   # the name at u: premultiplied colour and cover, in its own pixels
        fr = (u - s.A.T0) / s.A.TW
        if fr <= 0: return None
        g = float(np.clip((u - s.age0) / s.aged, 0, 1)); q = g * g * (3 - 2 * g) * (len(s.L) - 1); i = min(max(0, len(s.L) - 2), int(q)); f = q - i; gg = min(1.0, max(0.0, (g - 0.05) / 0.90)) * 1.45; bo = s.boughs > 0
        if f < 1e-3: sd, (c, sn, sc) = s.sdf[i], s.rgb[i]
        elif f > 1 - 1e-3: sd, (c, sn, sc) = s.sdf[i + 1], s.rgb[i + 1]
        else: sd = cv2.addWeighted(s.sdf[i], 1 - f, s.sdf[i + 1], f, 0); c, sn, sc = (cv2.addWeighted(a, 1 - f, b, f, 0) for a, b in zip(s.rgb[i], s.rgb[i + 1]))
        if g < 1 and len(s.L) > 1: sd = np.where(bo, s.sdf[-1] - 9 * (1 - np.clip((gg - s.boughs) / 0.40, 0, 1)), sd); c = c if g == 0 else np.where(bo[..., None], s.rgb[-1][0], c); sn = np.where(bo, s.rgb[-1][1], sn); v = sn      # a bough grows from its root, thin at the tip and filling out behind
        if g < 1 and len(s.L) > 1: sd = np.where(bo & (s.boughs >= gg), -99.0, sd).astype('float32')
        a = np.clip(sd / 1.7 + 0.5, 0, 1); hot = None; v = sn
        if fr < 1.45: a = a * blur(np.clip((fr - s.tau) / 0.012, 0, 1).astype('float32'), 2.4); hot = np.exp(-np.clip(fr - s.tau, 0, 3) * s.A.TW / 0.30) * a; pass
        ks = np.clip((u - s.A.T0 - s.A.TW * np.minimum(s.tau, 1) - 0.55) / 1.3, 0, 1)
        if u < 6.5: v = sn * np.clip((ks * 70 - np.maximum(0, 2 - s.sdf[0]) + 1) / 3.5, 0, 1) * np.clip(ks * 5, 0, 1)      # snow gathers: thin on the bough first, then deeper
        if g < 1 and len(s.L) > 1:
            a = a * np.where(bo, np.clip((gg - s.boughs) / 0.035, 0, 1), 1.0); v = v * np.where(bo, np.clip((gg - s.boughs - 0.12) / 0.10, 0, 1), 1.0)
            if g > 0: tip = 0.7 * np.exp(-np.clip(gg - s.boughs, 0, 1) / 0.05) * bo * a; hot = tip if hot is None else np.maximum(hot, tip)
        if 0 < g < 1: xs = -100 + 2150 * g; c = c * (1 + 0.85 * math.sin(math.pi * g) ** 0.5 * np.exp(-((s.colx - xs) / 170) ** 2))[None, :, None]      # the years go over it as a slow band of light, and leave it deeper in grain and colour
        rgb = c * (1 - v[..., None]) + sc * v[..., None]; a = np.maximum(a, v); out = np.dstack([rgb * a[..., None], a]).astype('float32')
        if hot is not None: out[..., :3] += (hot[..., None] * GOLD * 1.25 * (0.55 + 0.9 * c.max(2)[..., None]) + hot[..., None] ** 5 * V3(0.55, 0.55, 0.48)).astype('float32')
        return out
    def agef(s, u): g = float(np.clip((u - s.age0) / s.aged, 0, 1)); return g * g * (3 - 2 * g)
    # ---- leaves, blossom, berries: little pictures, lit once ----
    def leafpic(s, c1, c2, seed=0, wide=0.30, n=192):
        r = np.random.default_rng(seed); h = n // 2; yy, xx = np.mgrid[0:h, 0:n].astype('float32'); t = xx / (n - 1); y = (yy - h / 2) / n - 0.05 * np.sin(math.pi * t) * r.uniform(-1, 1); w = wide * 0.80 * np.sin(math.pi * t ** 0.80) .clip(0) ** 0.85 * (1 - 0.30 * t) * (1 + 0.035 * np.sin(t * 60 + 2 * np.sign(y))) + 1e-4; v = y / w; av = np.abs(v); up = v < 0; a = np.clip((1 - av) * w * n / 1.3, 0, 1) * (t > 0.01); c1, c2 = V3(*c1), V3(*c2)
        vein = np.exp(-((((t * 9.0 - av * 2.2) % 1.0) - 0.5) / 0.09) ** 2) * np.clip(1 - av, 0, 1) ** 0.5; mid = np.exp(-(y * n / 1.5) ** 2); shade = np.where(up, 1.0, 0.66) * (0.72 + 0.42 * np.minimum(av, 1.2) ** 1.5 * up + 0.10 * np.minimum(av, 1.2)) * (1 + 0.06 * fbm(n, h, 2.6, 100 + seed)); rim = np.clip(1 - (1 - av) * w * n / 4.0, 0, 1) * up * a
        c = (c1 * (1 - t[..., None]) + c2 * t[..., None]) * shade[..., None] + (0.22 * vein * np.where(up, 0.8, 0.5))[..., None] * c2 + (0.35 * mid)[..., None] * V3(0.9, 0.9, 0.6) * c2 + (0.42 * rim)[..., None] * MOONC * V3(0.8, 1.0, 0.95); return np.dstack([c * a[..., None], a]).astype('float32')
    def bloompic(s, seed, tilt, n=160):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:n, 0:n].astype('float32'); X, Y = (xx - n / 2) / (n * 0.46), (yy - n / 2) / (n * 0.46 * tilt); out = np.zeros((n, n, 4), 'float32'); a0 = r.uniform(0, 6)
        for p in (0, 2, 4, 1, 3):
            an = a0 + p * 1.2566 + r.uniform(-0.09, 0.09); ca, sa = math.cos(an), math.sin(an); q, v = X * ca + Y * sa, -X * sa + Y * ca; L_ = 0.97 * r.uniform(0.92, 1.0); t = q / L_; w = 0.42 * np.sin(math.pi * np.clip(t, 0, 1) ** 0.72 * 0.93 + 0.02).clip(0) ** 0.75; notch = np.clip((L_ - 0.10 * np.exp(-(v / 0.07) ** 2) - q) * n * 0.30, 0, 1); a = (np.clip((w - np.abs(v)) * n * 0.30, 0, 1) * notch * (t > 0.02)).astype('float32')
            k = sm((t - 0.05) / 0.62)[..., None]; c = V3(0.80, 0.30, 0.46) * (1 - k) + V3(1.0, 0.86, 0.90) * k; sh = 0.74 + 0.26 * sm(np.abs(v) / (w + 1e-3) * 0.9 + 0.1) + 0.08 * np.sin(v * 60) * (1 - k[..., 0]); lit = 0.90 - 0.16 * sa - 0.05 * ca + 0.25 * v; c = c * (sh * lit)[..., None]; out[..., :3] *= (1 - 0.45 * blur(a, 4) * (1 - a))[..., None]; out = np.dstack([c * a[..., None] + out[..., :3] * (1 - a[..., None]), a + out[..., 3] * (1 - a)]).astype('float32')
        out = np.ascontiguousarray(out); c = n // 2
        for j in range(13): an, q = r.uniform(0, 6.283), r.uniform(0.12, 0.34); p = (int(c + q * n * 0.46 * math.cos(an)), int(c + q * n * 0.46 * tilt * math.sin(an))); cv2.line(out, (c, c), p, (0.98, 0.72, 0.70, 1.0), 1, cv2.LINE_AA); cv2.circle(out, p, 3, (1.0, 0.80, 0.34, 1.0), -1, cv2.LINE_AA)
        cv2.circle(out, (c, c), 5, (0.78, 0.62, 0.26, 1.0), -1, cv2.LINE_AA); return out
    def sprites(s):
        s.pics = {'spring': [s.leafpic((0.30, 0.46, 0.16), (0.62, 0.80, 0.34), i) for i in range(3)], 'summer': [s.leafpic((0.07, 0.24, 0.13), (0.24, 0.52, 0.25), 3 + i, 0.34) for i in range(4)],
                  'autumn': [s.leafpic(a, b, 8 + i, 0.36) for i, (a, b) in enumerate((((0.50, 0.14, 0.05), (0.92, 0.42, 0.12)), ((0.62, 0.28, 0.06), (1.0, 0.66, 0.20)), ((0.34, 0.10, 0.07), (0.70, 0.25, 0.12)), ((0.55, 0.20, 0.05), (0.95, 0.52, 0.14))))], 'bloom': [s.bloompic(i, t) for i, t in enumerate((1.0, 0.86, 0.72, 0.94, 0.80))]}
        n = 96; yy, xx = np.mgrid[0:n, 0:n].astype('float32'); X, Y = (xx - n / 2) / (n * 0.42), (yy - n / 2) / (n * 0.42); r = np.hypot(X, Y); a = np.clip((1 - r) * n * 0.42 / 1.4, 0, 1); k = np.clip(-X * 0.45 - Y * 0.6 + np.sqrt(np.clip(1 - r * r, 0, 1)) * 0.66, 0, 1); c = V3(0.75, 0.07, 0.06) * (0.18 + 0.95 * k)[..., None] + (0.9 * k ** 40)[..., None] + (0.35 * np.clip(r - 0.75, 0, 1) * np.clip(-Y, 0, 1))[..., None] * MOONC; s.pics['berry'] = [np.dstack([c * a[..., None], a]).astype('float32')]
        n = 120; yy, xx = np.mgrid[0:n, 0:n].astype('float32'); t = xx / n; y = (yy - n / 2) / n; w = 0.34 * np.sin(math.pi * t ** 0.72 * 0.95) ** 0.8 + 1e-3; a = np.clip((w - np.abs(y)) * n / 2, 0, 1) * np.clip((0.95 - 0.12 * np.exp(-(y / 0.06) ** 2) - t) * n / 2, 0, 1); c = (V3(0.86, 0.42, 0.55) * (1 - t[..., None]) + V3(1.0, 0.84, 0.88) * t[..., None]) * (0.80 + 0.35 * y / 0.3)[..., None]; s.pics['petal'] = [np.dstack([c * a[..., None], a]).astype('float32')]
        for k_ in list(s.pics): s.pics[k_] = [[p] + [cv2.resize(p, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) for f in (0.5, 0.25)] for p in s.pics[k_]]
    def stamp(s, fr, mip, M, alpha=1.0, light=1.0, soft=0.0):             # one little picture onto the frame; M is its 2x3 matrix from its own full-size pixels
        big = max(math.hypot(M[0][0], M[1][0]), math.hypot(M[0][1], M[1][1])); l = 0 if big > 0.55 else 1 if big > 0.27 else 2; p = mip[l]; M = np.array(M, 'float32'); M[:, :2] *= 2 ** l; h, w = p.shape[:2]; c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], 'float32'); e = 2 + int(3 * soft); X0, Y0, X1, Y1 = max(0, int(c[0].min()) - e), max(0, int(c[1].min()) - e), min(W, int(c[0].max()) + e + 1), min(H, int(c[1].max()) + e + 1)
        if X1 <= X0 or Y1 <= Y0: return
        M[0, 2] -= X0; M[1, 2] -= Y0; t = cv2.warpAffine(p, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR)
        if soft > 0.4: t = blur(t, soft)
        if alpha < 0.999: t = t * alpha
        r = fr[Y0:Y1, X0:X1]; r *= 1 - t[..., 3:]
        if r.shape[2] == 4: t = t * V3(light, light, light, 1)
        else: t = t[..., :3] * light
        r += t
    def foliage(s):
        r = np.random.default_rng(12); s.lv = []; L = s.A
        for n, q in enumerate(L.leaf):
            x, y, ang, ln, tq = q[:5]; kd = L.kind[n]
            if kd[0] == 'none': continue
            x2, y2 = s.L[-1].leaf[n][:2]; f = x / 2 / L.w1; sea = 'spring' if f < 0.36 else 'summer' if f < 0.60 else 'autumn'; add = lambda **k: s.lv.append(dict(n=n, **k))
            if kd[0] == 'bloom':
                for j in range(1 + int(r.integers(1, 3))): d = 34 if j else 0; an = r.uniform(0, 6.28); cx, cy = d * math.cos(an), d * math.sin(an); add(k='bloom', i=int(r.integers(5)), a=(x + cx, y + cy), b=(x2 + cx, y2 + cy), ang=r.uniform(0, 360), ln=(r.uniform(22, 36) if j else r.uniform(42, 56)), t=tq + 0.05 * j, z=(0.80 if j else 1.0) * r.uniform(0.92, 1.04))
            elif kd[0] == 'berry':
                for j in range(4): an = math.radians(ang + (j - 1.5) * 34); d = r.uniform(26, 50); cx, cy = d * math.cos(an), d * math.sin(an); add(k='berry', i=0, a=(x + cx, y + cy), b=(x2 + cx, y2 + cy), root=(x, y, x2, y2), ang=0, ln=r.uniform(13, 17), t=tq + 0.03 * j, z=1.0)
            else:
                for j in range(3): add(k=sea, i=int(r.integers(len(s.pics[sea]))), a=(x, y), b=(x2, y2), ang=ang + (0, 46, -52)[j] + r.uniform(-12, 12), ln=ln * (1.0 if sea != 'spring' else 0.8) * (1.0, 0.72, 0.50)[j] * r.uniform(0.9, 1.1) * NS / 2 * 1.05, t=tq + 0.03 * j, z=(1.0, 0.86, 0.76)[j], fl=-1 if r.random() < 0.5 else 1)
        s.lv.sort(key=lambda q: (q['k'] in ('bloom', 'berry'), q['z']))
    def leaves(s, fr, u, age):
        out = fr; fr = np.zeros((H, W, 4), 'float32'); z, tx, ty = s.view(u, 1.0); L = s.A; gust = lambda x: 7 * math.exp(-((u - 5.4 - x / 1500) / 0.55) ** 2) * math.sin(9 * u + x / 90)
        for q in s.lv:
            v = min(9, (u - (L.T0 + L.TW * q['t'] + 0.10)) / 0.62)
            if v <= 0: continue
            e = 1 - math.exp(-5.2 * v) * math.cos(7.0 * v); mix = lambda i: q['a'][i] + (q['b'][i] - q['a'][i]) * age; xw, yw = s.w2x(mix(0), mix(1)); st = L.stir(q['n'], q['a'][0] / 2, q['a'][1] / 2, u); sw = 3.2 * math.sin(1.5 * u + 1.7 * q['n'] + q['ln']) + st + gust(xw); X, Y = xw * z + tx, yw * z + ty; d = math.hypot(xw - MOON[0], yw - MOON[1]); li = q['z'] * (0.80 + 0.45 / (1 + (d / 420) ** 2)); ln = q['ln'] * z * max(0.03, e)
            if q['k'] in ('bloom', 'berry'):
                if q['k'] == 'berry': R = q['root']; rx, ry = s.w2x(R[0] + (R[2] - R[0]) * age, R[1] + (R[3] - R[1]) * age); cv2.line(fr, (int((rx * z + tx) * 8), int((ry * z + ty) * 8)), (int(X * 8), int(Y * 8)), (0.16, 0.10, 0.08, 1.0), 2, cv2.LINE_AA, 3)
                n = s.pics[q['k']][0][0].shape[0]; k = ln / n; an = math.radians(q['ang'] + sw * 1.4 + 40 * (1 - e)); ca, sa = math.cos(an) * k, math.sin(an) * k; s.stamp(fr, s.pics[q['k']][q['i']], [[ca, -sa, X - (ca - sa) * n / 2], [sa, ca, Y - (sa + ca) * n / 2]], 1.0, li)
            else: an = math.radians(q['ang'] + sw + (1 - e) * 30 * q['fl']); k = ln / 192; fo = q['fl'] * (0.80 + 0.20 * math.cos(0.9 * u + q['n']) - 0.010 * abs(st)); ca, sa = math.cos(an) * k, math.sin(an) * k; s.stamp(fr, s.pics[q['k']][q['i']], [[ca, -sa * fo, X + sa * fo * 48], [sa, ca * fo, Y - ca * fo * 48]], 1.0, li)
        sh = blur(cv2.resize(fr[..., 3], (W // 2, H // 2), interpolation=cv2.INTER_AREA), 2.6); sh = cv2.resize(cv2.warpAffine(sh, np.float32([[1, 0, 2.2], [0, 1, 3.6]]), (W // 2, H // 2)), (W, H)); out *= (1 - 0.62 * sh * s.cover)[..., None]; out *= 1 - fr[..., 3:]; out += fr[..., :3]      # leaves and blossom throw a small shadow on the wood
    # ---- things in the air ----
    def airborne(s):
        r = np.random.default_rng(33); U = r.uniform
        s.pet = [dict(x=U(120, 900), y=U(-60, 620), v=U(34, 62), w=U(20, 46), p=U(0, 6.28), q=U(1.4, 3.0), z=(1.0 if r.random() < 0.75 else U(1.5, 2.3)), s=U(12, 19), t=U(1.3, 3.0), k='petal', i=0) for _ in range(34)] + [dict(x=U(980, 1400), y=U(180, 520), v=U(46, 78), w=U(14, 40), p=U(0, 6.28), q=U(1.0, 2.2), z=(1.0 if r.random() < 0.7 else 1.7), s=U(20, 32), t=U(3.6, 6.4), k='autumn', i=int(r.integers(4))) for _ in range(12)]
        tp = s.A.flight()[6]; px, py = s.w2x(s.A.perch[0] * 2, s.A.perch[1] * 2); s.pet += [dict(x=px + U(-70, 90), y=py + U(-10, 14), v=U(40, 80), w=U(-60, 80), p=U(0, 6.28), q=U(2.0, 3.6), z=1.0, s=U(12, 18), t=tp + U(0, 0.08), k='petal', i=0, up=U(60, 130)) for _ in range(14)]
        n = 230; s.sn = dict(x=U(1040, 2050, n), y=U(0, 1, n), v=U(34, 70, n), p=U(0, 6.28, n), z=np.where(r.random(n) < 0.86, U(0.6, 1.1, n), U(1.7, 3.2, n)), b=U(0.35, 1.0, n)); s.ff = [dict(x=U(740, 1330), y=U(300, 770), p=U(0, 6.28), q=U(0.5, 1.1), z=U(0.9, 1.35), r=U(1.6, 3.0), t=U(2.6, 4.6)) for _ in range(17)]
        L = s.A; n = 9000; my, mx = np.nonzero((s.sdf[0] > 0) & (s.tau <= s.tend)); k = r.integers(0, len(my), n); s.gx, s.gy = s.w2x(mx[k] + r.normal(0, 3, n), my[k] + r.normal(0, 3, n)); s.gt = L.T0 + L.TW * s.tau[my[k], mx[k]] - 0.02; s.ga, s.gr, s.go, s.gp = U(0, 6.283, n), U(60, 560, n), U(0.5, 1.2, n), U(0, 6.283, n); s.gl = U(0.7, 1.5, n); s.gb = r.pareto(2.5, n) * 0.25 + 0.25; s.gk = r.random(n); s.dr = U(-1, 1, (n, 2))
    def dot(s, fr, x, y, rad, col, a, edge=0.0):                      # a soft round light, added; with an edge, an out-of-focus disc
        R = int(math.ceil(rad * (3 if not edge else 1) + edge * 2)) + 1; xi, yi = int(math.floor(x)), int(math.floor(y)); X0, Y0, X1, Y1 = max(0, xi - R), max(0, yi - R), min(W, xi + R + 1), min(H, yi + R + 1)
        if X1 <= X0 or Y1 <= Y0: return
        if edge: m = np.clip((rad - np.hypot(np.arange(X0, X1)[None, :] - x, np.arange(Y0, Y1)[:, None] - y)) / edge + 0.5, 0, 1)
        else: m = np.exp(-((np.arange(Y0, Y1) - y) / rad) ** 2)[:, None] * np.exp(-((np.arange(X0, X1) - x) / rad) ** 2)[None, :]
        fr[Y0:Y1, X0:X1] += m.astype('float32')[..., None] * (V3(*col) * float(a))
    def air(s, fr, u, front):                                         # what floats behind the bird (front False) and before it (front True)
        for q in s.pet:
            if (q['z'] > 1.2) != front or u < q['t']: continue
            w_ = u - q['t']; g = max(0.0, u - 5.2); x = q['x'] + q['w'] * w_ + 26 * math.sin(q['q'] * w_ + q['p']) + 60 * g * math.exp(-0.5 * g); y = q['y'] + q['v'] * w_ - q.get('up', 0) * w_ * math.exp(-1.6 * w_) * 1.6 + 10 * math.cos(2 * q['q'] * w_ + q['p']); tp, k = s.A.wake((q['x'] - W / 2) / NS + s.A.w1 / 2, (q['y'] + 40 - s.cy) / NS + s.A.h1 / 2); d = max(0.0, u - tp); k *= (1 - math.exp(-3 * d)) * math.exp(-0.3 * d); x += 120 * k; y -= 60 * k
            z, tx, ty = s.view(u, q['z']); X, Y = x * z + tx, y * z + ty; a = min(1.0, w_ / (0.5 if 'up' not in q else 0.06)) * float(np.clip((880 - y) / 160, 0, 1)); c1, c2 = math.cos(q['q'] * 1.7 * w_ + q['p']), math.cos(q['q'] * 1.1 * w_ + 2 * q['p']); pic = s.pics[q['k']][q['i']]; h, n = pic[0].shape[:2]; near = q['z'] > 1.2; k_ = q['s'] * z * (q['z'] * 1.25 if near else 1) / n; an = q['p'] + 0.5 * w_ * q['q']; ca, sa = math.cos(an) * k_, math.sin(an) * k_; f1, f2 = 0.35 + 0.65 * abs(c1), (0.55 + 0.45 * abs(c2)) * (1 if c1 > 0 else -1)
            if near and u > 2.0 and s.bxy is not None: a *= float(sm((math.hypot(X - s.bxy[0], Y - s.bxy[1]) - 150) / 90))      # nothing out of focus drifts across the raven
            if a > 0.02: s.stamp(fr, pic, [[ca * f2, -sa * f1, X - ca * f2 * n / 2 + sa * f1 * h / 2], [sa * f2, ca * f1, Y - sa * f2 * n / 2 - ca * f1 * h / 2]], a * (0.72 if near else 1.0), 0.72 + 0.4 * abs(c1), 1.6 * q['z'] if near else 0.0)
        S = s.sn; on = float(sm((u - 3.4) / 1.4))
        for i in range(len(S['x']) if on > 0.01 else 0):
            zz = S['z'][i]
            if (zz > 1.2) != front: continue
            y = (S['y'][i] * 900 + S['v'][i] * zz ** 0.5 * u) % 900 - 20; x = S['x'][i] - 9 * u + 14 * math.sin(0.8 * u + S['p'][i]); a = on * S['b'][i] * min(1, (y + 20) / 90) * float(np.clip((880 - y) / 260, 0, 1)) * float(sm((x - 1040) / 260))
            if a < 0.03: continue
            z, tx, ty = s.view(u, min(zz, 1.8)); X, Y = x * z + tx, y * z + ty
            if zz < 1.2: s.dot(fr, X, Y, 1.3 + 1.5 * zz, (0.72, 0.84, 0.95), 0.9 * a)
            else: s.dot(fr, X, Y, 3.2 * zz, (0.60, 0.74, 0.88), 0.17 * a, 2.0)
        for q in (s.ff if front else ()):
            if u < q['t']: continue
            x = q['x'] + 34 * math.sin(q['q'] * u + q['p']) + 15 * math.sin(1.9 * q['q'] * u); y = q['y'] + 22 * math.cos(1.2 * q['q'] * u + 2 * q['p']); b = min(1, (u - q['t']) / 0.6) * (0.25 + 0.75 * max(0.0, math.sin(1.7 * q['q'] * u + q['p'])) ** 1.5); z, tx, ty = s.view(u, q['z']); X, Y = x * z + tx, y * z + ty
            for k, c, a in ((7, (1.0, 0.62, 0.20), 0.10), (2.2, (1.0, 0.74, 0.30), 0.42), (0.8, (1.0, 0.95, 0.75), 1.1)): s.dot(fr, X, Y, q['r'] * k, c, a * b)
    def grains(s, fr, u):                                             # the points of light the whole film is made of: they gather into the line just ahead of the pen, and a few drift off it
        z, tx, ty = s.view(u, 1.0); lead = u - s.gt; on = (lead > -1.5) & (lead < s.gl) & (u > 0.12)
        if not on.any(): return
        l = lead[on]; e = np.clip((l + 1.05) / 1.05, 0, 1); e = e ** 2.2 * (3.2 - 2.2 * e); an = s.ga[on] + s.go[on] * (l + 1.5) * 1.5; rr = s.gr[on] * (1 - e); af = np.clip(l, 0, 9); x = s.gx[on] + rr * np.cos(an) * 1.25 + 60 * (1 - e) + s.dr[on, 0] * 34 * af + 16 * af; y = s.gy[on] + rr * 0.55 * np.sin(an) + s.dr[on, 1] * 24 * af - 34 * af * af
        a = np.where(l < 0, np.clip((l + 1.5) / 0.5, 0, 1) * (0.35 + 0.65 * e), np.where(s.gk[on] < 0.30, np.exp(-2.6 * af), np.exp(-22 * af))) * s.gb[on] * (0.6 + 0.4 * np.sin(5 * u + s.gp[on])); X, Y = x * z + tx, y * z + ty; ok = (X > 1) & (X < W - 3) & (Y > 1) & (Y < H - 3); X, Y, a = X[ok], Y[ok], np.minimum(a[ok], 1.6); k = np.clip(e[ok], 0, 1)[:, None]; col = (np.array([0.35, 0.80, 0.85]) * (1 - k) + np.array([1.0, 0.74, 0.36]) * k) * a[:, None]
        buf = np.zeros((H, W, 3), 'float32'); xi, yi = X.astype(int), Y.astype(int); fx, fy = X - xi, Y - yi
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): np.add.at(buf, (yi + dy, xi + dx), (col * w[:, None]).astype('float32'))
        fr += blur(buf, 0.8) * 2.6; q = (u - s.A.T0) / s.A.TW
        if 0 < q < s.tend:
            m = min(int(np.searchsorted(s.A.nt, q)), s.nend - 1); X, Y = s.w2x(float(s.A.nx[m]), float(s.A.ny[m])); X, Y = X * z + tx, Y * z + ty
            for r, c, a in ((95, (1.0, 0.58, 0.20), 0.20), (22, (1.0, 0.72, 0.34), 0.50), (5.0, (1.0, 0.96, 0.84), 1.6)): s.dot(fr, X, Y, r, c, a)
    def splat(s, fr, X, Y, col, k=2.6, soft=0.8):
        ok = (X > 1) & (X < W - 3) & (Y > 1) & (Y < H - 3); X, Y, col = X[ok], Y[ok], col[ok]
        if not len(X): return
        x0, y0, x1, y1 = max(0, int(X.min()) - 6), max(0, int(Y.min()) - 6), min(W, int(X.max()) + 8), min(H, int(Y.max()) + 8); buf = np.zeros((y1 - y0, x1 - x0, 3), 'float32'); xi, yi = X.astype(int), Y.astype(int); fx, fy = X - xi, Y - yi
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): np.add.at(buf, (yi + dy - y0, xi + dx - x0), (col * w[:, None]).astype('float32'))
        fr[y0:y1, x0:x1] += blur(buf, soft) * k
    def tipat(s, v):                                                  # where the two wing tips and the tail are, in the world, at moment v
        A = s.A.act(v); th = A['th']; ct, st = math.cos(th), math.sin(th); g = 1.42 * 1.3 * A['size']; px, py = s.w2x(s.A.perch[0] * 2, s.A.perch[1] * 2); cx, cy = px + 1.42 * (A['off'][0] - 10.4), py + 1.42 * (A['off'][1] - 50); out = []
        for q in (A['WF'][2] * 1.45, A['WN'][2] * 1.45, np.array([-88.0, 0, 0])): x, y = q[0] * 0.848 - q[2] * 0.530, -q[0] * 0.530 - q[2] * 0.848; x, y = x + (10 if q[0] > -87 else 0), y - (10 if q[0] > -87 else 0); out.append((cx + (x * ct - y * st) * g, cy + (x * st + y * ct) * g))
        return out
    def wakes(s, fr, u):                                              # the air made visible: points of light shed from the wing tips, left hanging along the curve it has flown
        if not hasattr(s, 'wk'):
            r = np.random.default_rng(55); f = s.A.flight(); tp = f[6]; T = np.linspace(f[0] + 0.1, tp + 0.02, 170); P = np.array([s.tipat(v) for v in T]); n = 7000; te = r.uniform(T[0], T[-1], n); w = r.choice(3, n, p=(0.42, 0.42, 0.16)); s.wk = (te, np.stack([np.array([np.interp(te[w == 0], T, P[:, 0, c]) for c in (0,)])[0] if False else np.choose(w, [np.interp(te, T, P[:, j, c]) for j in range(3)]) for c in (0, 1)], 1), r.normal(0, 1, (n, 2)), r.pareto(2.4, n) * 0.22 + 0.16, r.uniform(0, 6.28, n), r.uniform(1.1, 2.6, n), w)
        te, P, J, b, ph, dk, w = s.wk; a = u - te; on = (a > 0) & (a < 2.6)
        if not on.any(): return
        a, J, ph = a[on], J[on], ph[on]; sp = 2.5 + 26 * a ** 0.8; x = P[on, 0] + J[:, 0] * sp + 18 * a + 10 * a * np.sin(3 * a + ph); y = P[on, 1] + J[:, 1] * sp * 0.8 + 10 * a * a + 8 * a * np.cos(2.6 * a + ph); br = b[on] * np.exp(-dk[on] * a) * np.clip(a / 0.05, 0, 1) * (0.55 + 0.45 * np.sin(9 * u + ph)); z, tx, ty = s.view(u, 1.0); s.splat(fr, x * z + tx, y * z + ty, np.minimum(br, 1.3)[:, None] * np.array([0.55, 0.86, 1.0]), 6.0)
    # ---- the raven, lit ----
    def bird(s, fr, u):
        L = s.A; A = L.act(u)
        if A is None: return
        z3 = 3.3; ax, ay, C = 150, 235, (-8, -40); th, lf = A['th'], A['legs']; ct, st = math.cos(th), math.sin(th); M = 1.42; g = 1.3 * A['size']; gx, gy = g * A['sy'] ** -0.6, g * A['sy']; age = s.agef(u); pw = np.array(s.L[0].perch) * (1 - age) + np.array(s.L[-1].perch) * age; px, py = s.w2x(pw[0] * 2, pw[1] * 2)
        def place(v):
            B = L.act(v) or A; k = B['feet']; q = 1.3 * B['size']; qx, qy = B['swing'] * B['legs'] + 8, B['leg'] * B['legs'] + 40; c_, s_ = math.cos(B['th']), math.sin(B['th']); z, tx, ty = s.view(v, 1.0)
            return (px + M * (B['off'][0] - 10.4 * (1 - k) - (qx * c_ - qy * s_) * q * B['sy'] ** -0.6 * k)) * z + tx, (py + M * (B['off'][1] - 50 * (1 - k) + 2 * k + (L.dip(v) * NS / M) * k - (qx * s_ + qy * c_) * q * B['sy'] * k)) * z + ty
        z, tx, ty = s.view(u, 1.0); X, Y = place(u); xb, yb = place(u - 1 / 120); vx, vy = X - xb, Y - yb; k = M * z; hw = int(168 * gx * k) + 8; X0, Y0, X1, Y1 = max(0, int(X) - hw), max(0, int(Y) - hw), min(W, int(X) + hw), min(H, int(Y) + hw)      # vx, vy: how far it moves across the picture while the shutter is open, half a frame
        if X1 - X0 < 8 or Y1 - Y0 < 8: return
        w = [None if A['fd' + c_] > 0.985 else (A['W' + c_], A['o' + c_], A['v' + c_]) for c_ in 'FN']; dr = lambda ww: L.raven(u, th, tuple(ww), lf, 0.0, 0.0, 0.0, A['sy'], (A['fan'], A['droop']), (0, 0), 0.0, A['st'], A['hd'], A['hf'], leg=(A['swing'], A['leg']), blink=A['blink'] > 0.5, fine=True)
        s.bxy = (X, Y); raw, (ex, ey) = dr(w); q = float(np.clip((A['fdN'] - 0.90) / 0.085, 0, 1))
        if 0 < q < 1: raw = cv2.addWeighted(raw, 1 - q, dr((None, None))[0], q, 0)
        dx, dy = MOON[0] - (X - tx) / z, MOON[1] - (Y - ty) / z; dm = math.hypot(dx, dy) + 1e-3; near = min(1.0, dm / 170); dx, dy = dx / dm * near, dy / dm * near - 0.75 * (1 - near); lx, ly = dx * ct + dy * st, -dx * st + dy * ct                    # the way to the moon, as the bird sees it
        al = raw[..., 3] / 255; c = raw[..., :3] * (al[..., None] / 255); G = lambda a, k_: (cv2.Sobel(a, cv2.CV_32F, 1, 0) * k_, cv2.Sobel(a, cv2.CV_32F, 0, 1) * k_); g1, g2 = G(blur(al, 15), 3.4), G(blur(al, 4.5), 1.1); form = np.clip(-(g1[0] * lx + g1[1] * ly), 0, 1); edge = np.clip(-(g2[0] * lx + g2[1] * ly), 0, 1); thin = np.clip(al - cv2.warpAffine(al, np.float32([[1, 0, -lx * 3.6], [0, 1, -ly * 3.6]]), (al.shape[1], al.shape[0])), 0, 1)
        gray = c.sum(2); tex = np.clip((gray - blur(gray, 5)) * 9 + 0.42, 0, 1.3); yy = np.linspace(0, 1, al.shape[0], dtype='float32')[:, None]; ir = np.clip(0.5 + 0.5 * np.sin(yy * 16 + 6.6 * form + 1.0), 0, 1)[..., None]; sheen = (V3(0.10, 0.36, 0.44) * ir + V3(0.15, 0.23, 0.42) * (1 - ir)) * ((form * 1.0 + 0.12) * (0.10 + 1.5 * tex ** 1.5) * al)[..., None]      # black feathers are never black: they turn blue-green and violet where the light slides over them
        back = 0.45 + 0.55 * min(1.0, max(0.0, (dm - 150) / 150)); lit = c * V3(0.30, 0.38, 0.40) + sheen * 0.95 + (back * (edge ** 1.4 * 0.26 * (0.15 + 1.2 * tex) + thin ** 1.2 * 0.72) * al)[..., None] * MOONC + (0.05 * np.clip(g1[1] * 0.8, 0, 1) * al)[..., None] * V3(1.0, 0.6, 0.3); lit = np.ascontiguousarray(lit.astype('float32'))
        e = lambda r, cc, ox=0, oy=0: cv2.circle(lit, (int((ex + ox * z3) * 8), int((ey + oy * z3) * 8)), int(r * z3 * 8), cc, -1, cv2.LINE_AA, 3); arc = lambda r1, r2, a0, a1, cc, t_: cv2.ellipse(lit, (int(ex), int(ey)), (int(r1 * z3), int(r2 * z3)), 0, a0, a1, cc, t_, cv2.LINE_AA)
        if A['blink'] < 0.5: e(3.7, (0.16, 0.20, 0.28)); e(3.05, (0.012, 0.012, 0.02)); arc(2.5, 2.5, 20, 160, (0.16, 0.13, 0.12), 2); e(0.95, (0.95, 0.98, 1.0), 1.0, -1.1); e(0.45, (0.45, 0.55, 0.7), -1.1, 1.0)
        else: arc(3.5, 3.0, 15, 165, (0.24, 0.29, 0.40), 3)
        im = np.dstack([lit, al]).astype('float32'); YY, XX = np.mgrid[Y0:Y1, X0:X1].astype('float32'); a_, b_ = (XX + 0.5 - X) / (gx * k), (YY + 0.5 - Y) / (gy * k); cx, cy = a_ * ct + b_ * st, -a_ * st + b_ * ct; sl = (cx * 0.848 - cy * 0.530) / 50.0; ds = A['bow'] * sl ** 2 + A['ess'] * sl ** 3; mx, my = ((ax + C[0] + cx - ds * 0.530) * z3).astype('float32'), ((ay + C[1] + cy - ds * 0.848) * z3).astype('float32'); sc = z3 / (g * k)
        if sc > 1.25: im = blur(im, 0.40 * sc)
        t = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); d = math.hypot(vx, vy); q_ = min(1.0, 8.0 / (d + 1e-6)); vx, vy, d = vx * q_, vy * q_, d * q_
        if d > 1.5: r = int(d / 2) + 2; K = np.zeros((2 * r + 1, 2 * r + 1), 'float32'); cv2.line(K, (int((r - vx / 2) * 16), int((r - vy / 2) * 16)), (int((r + vx / 2) * 16), int((r + vy / 2) * 16)), 1.0, 1, cv2.LINE_AA, 4); t = cv2.filter2D(t, -1, K / K.sum(), borderType=cv2.BORDER_CONSTANT)
        if A['feet'] > 0.5: fx, fy = int((px + 4) * z + tx), int((py + 7 + L.dip(u) * NS) * z + ty); sh = np.zeros((60, 200), 'float32'); cv2.ellipse(sh, (100, 30), (62, 9), 0, 0, 360, 1.0, -1); fr[fy - 30:fy + 30, fx - 100:fx + 100] *= 1 - (0.45 * blur(sh, 7) * s.cover[fy - 30:fy + 30, fx - 100:fx + 100])[..., None]       # its shadow on the letter it stands on
        roi = fr[Y0:Y1, X0:X1]; wrap = cv2.resize(blur(cv2.resize(roi, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), 4), (X1 - X0, Y1 - Y0)); av = t[..., 3]; inn = np.clip(1 - blur(av, 5), 0, 1) * av; roi *= 1 - t[..., 3:]; roi += t[..., :3] + wrap * (0.34 * inn)[..., None]      # the bright sky behind bleeds round its edge, as it does in a lens
    # ---- words ----
    def text(s):
        s.tx = []
        for tx, f, y, sp, col, t0 in ((s.credit, s.fonts[0], 893, 1.5, (1.0, 0.93, 0.82), 5.0), (s.note, s.fonts[1], 978, 3.2, (0.66, 0.77, 0.80), 5.5)):
            w = sum(f.getlength(c) + sp * 2 for c in tx) - sp * 2; im = Image.new('L', (int(w) + 160, 200), 0); d = ImageDraw.Draw(im); x = 80.0
            for c in tx: d.text((x, 100), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + sp * 2
            a = cv2.resize(np.array(im, 'float32') / 255, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); s.tx.append((a, blur(a, 14), y - 50, V3(*col), t0))
    # ---- one frame ----
    def frame(s, u, first=None):
        s.bxy = None
        fr = s.lay(s.skyt, u, 0.05, -900, -200, 2.0)
        def over(t, k=1.0): m = t[..., 3:] * k; np.multiply(fr, 1 - m, out=fr); np.add(fr, t[..., :3] * k, out=fr)
        mz, mtx, mty = s.view(u, 0.10); mxs, mys = MOON[0] * mz + mtx, MOON[1] * mz + mty; over(s.lay(s.moont, u, 0.10, MOON[0] - s.moont.shape[1] / 2 * s.moonsc, MOON[1] - s.moont.shape[0] / 2 * s.moonsc, s.moonsc))
        for t, x, y, p, v in s.cl[:2]: over(s.lay(t, u, p, x + v * u, y, 2.0))
        Q = (W // 4, H // 4); ry = np.clip(cv2.resize(fr, Q, interpolation=cv2.INTER_AREA) - 0.42, 0, 2); yq, xq = np.ogrid[0:H // 4, 0:W // 4]; dsk = np.clip((np.hypot(xq - mxs / 4, yq - mys / 4) - MR * mz / 4) / 12, 0, 1).astype('float32'); dsk = cv2.resize(dsk, (W, H))[..., None]                            # shafts of moonlight: the bright sky drawn out away from the moon
        for k in (1.05, 1.10, 1.21, 1.46): ry = 0.5 * (ry + cv2.warpAffine(ry, np.float32([[k, 0, mxs / 4 * (1 - k)], [0, k, mys / 4 * (1 - k)]]), Q))
        fr += cv2.resize(blur(ry, 3), (W, H)) * V3(0.30, 0.44, 0.52) * dsk
        for r in (s.rid[0], None, s.rid[1]):
            if r is None: t, x, y, p, v = s.cl[2]; over(s.lay(t, u, p, x + v * u, y, 2.0))
            else: over(s.lay(r[0], u, r[3], r[1], r[2]))
        s.air(fr, u, False); nm = s.name(u); s.cover = np.zeros((H, W), 'float32'); age = s.agef(u)
        if nm is not None:
            dp = s.A.dip(u)
            if abs(dp) > 0.2: h, w = nm.shape[:2]; col = (dp * 2 * np.exp(-((np.arange(w) / 2 - s.A.perch[0]) / 150.0) ** 2)).astype('float32'); yy, xx = np.mgrid[0:h, 0:w].astype('float32'); nm = cv2.remap(nm, xx, yy - col[None, :], cv2.INTER_LINEAR)
            x, y = s.w2x(0, 0); t = s.lay(nm, u, 1.0, x, y, NS / 2); s.cover = t[..., 3].copy(); sh = cv2.warpAffine(blur(cv2.resize(t[..., 3], Q, interpolation=cv2.INTER_AREA), 5), np.float32([[1, 0, 1.5], [0, 1, 3]]), Q); fr *= (1 - 0.42 * cv2.resize(sh, (W, H)))[..., None]; hz = cv2.resize(t[..., :3], (W // 8, H // 8), interpolation=cv2.INTER_AREA); fr += cv2.resize(blur(hz, 9) * 0.20 + blur(hz, 26) * 0.30, (W, H), interpolation=cv2.INTER_CUBIC) * V3(1.0, 0.80, 0.62); over(t); s.leaves(fr, u, age)
        s.grains(fr, u); s.wakes(fr, u); s.bird(fr, u); s.air(fr, u, True); over(s.lay(s.fore, u, 1.7, -1400 + 60 * u, 60, 3.4), float(1 - sm((u - 3.2) / 1.6)) * 1.25 + 0.12)
        for a, hz, y, col, t0 in s.tx:
            e = float(sm((u - t0) / 0.9))
            if e > 0.004: h, w = a.shape; x0 = (W - w) // 2; r = fr[y:y + h, x0:x0 + w]; r *= (1 - 0.35 * e * np.clip(hz * 2.2, 0, 1))[..., None]; r *= (1 - a * e)[..., None]; r += (a * e)[..., None] * col * 0.96 + (hz * e * 0.10)[..., None] * col
        b = np.clip(cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA) - 0.62, 0, 3); fr += cv2.resize(blur(b, 4), (W, H)) * 0.26 + cv2.resize(blur(cv2.resize(b, (W // 8, H // 8), interpolation=cv2.INTER_AREA), 6), (W, H), interpolation=cv2.INTER_CUBIC) * 0.42      # the lens: bloom, a curve, a vignette, grain
        fr *= s.vig; fr = np.clip(fr * (1.0 + 0.16 * fr) / (1.0 + 0.27 * fr * fr), 0, 1.0); i = int(round(u * 30)); out = cv2.pow(fr.astype('float32'), 0.90) * 255 + (np.roll(s.grain[i % 3], ((i * 37) % H, (i * 101) % W), (0, 1)) * 1.15)[..., None]
        if u < 0.75: k = float(sm(u / 0.75)); out = (np.array(first, 'float32') if first is not None else V3(14, 26, 32)) * (1 - k) + out * k
        return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))
