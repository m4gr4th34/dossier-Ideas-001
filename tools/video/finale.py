# The ending, drawn as one lit shot: "Roots and Lamplight". The last picture of the film comes apart into its points of light; they become the moon and the stars, and the warmest of them gather at the foot of a tree, where they catch as a lamp. Its light runs down the roots, and the roots are the word.
# It stands in for the earlier finale.py and is called in the same way: Finale(logo, fonts, credit, note), then frame(seconds into the ending, ground, last picture or None) -> a picture of 1920x1080.
# It uses render2.py's Logo5 only for the raven (how it is drawn and how it sits). The lettering is drawn here, stroke by stroke; no font is under it.
# The fixed things (hill, tree, word, clouds, moon) are drawn once and kept in CACHE beside this file. If the cache is missing or belongs to another version it is made again, by a process of its own so that its memory is given back. `python3 finale.py --cache` makes it by hand.
import functools, math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw
W, H = 1920, 1080
LIT = False                                                      # one style only; kept because shared lines below ask for it
NS = 1.36; MOON = (652.0, 262.0); MR = 236.0                     # as in the earlier ending: where the raven stands, where the moon hangs, its radius
MOONC = np.array([0.80, 0.90, 1.0], 'float32')
LEN = 9.9                                                        # render2.py's END: the clouds, the camera and the raven all come to rest on this moment
LAMP = 1.7                                                       # the ending's seconds at which the lamplight's own clock begins; the lamp catches 0.65 s after
HOME = os.path.dirname(os.path.abspath(__file__)); VERSION = 'lamplight-2'; CACHE = os.path.join(HOME, 'finale_lamplight_cache.npz')
V3 = lambda *c: np.array(c, 'float32')
sm = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
def soft(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
half = lambda a: cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
U = lambda *a: np.maximum.reduce(a)
UU = lambda first, *its: functools.reduce(lambda o, m: np.maximum(o, m, out=o), (m for it in its for m in it), first.copy())      # many full-size masks into one, without holding them all
off = lambda m, dx, dy: cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (m.shape[1], m.shape[0]), borderMode=cv2.BORDER_REPLICATE)
def fbm(w, h, beta, seed, stretch=1.0):                          # cloud-like noise, 0 mean, unit spread, seamless
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(h)[:, None] * stretch; fx = np.fft.rfftfreq(w)[None, :]; f = np.hypot(fx, fy); f[0, 0] = 1
    s = np.fft.rfft2(r.standard_normal((h, w))) / f ** (beta / 2); s[0, 0] = 0; n = np.fft.irfft2(s, (h, w)).astype('float32'); return n / n.std()
# ---------------------------------------------------------------- what is drawn once
MX, MY = 1300., 522.                                              # the moon, on the picture of twice the size
def curve(P,step=2.0):
    """P: list of (x,y,halfwidth) in 1920 space -> dense centripetal Catmull-Rom in 2x space: x,y,r,s"""
    P=np.array(P,float)*2; P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1:i+3]; d=lambda a,b: max(1e-3,np.hypot(*(a-b)[:2]))**0.5
        t0=0;t1=t0+d(p0,p1);t2=t1+d(p1,p2);t3=t2+d(p2,p3); n=max(2,int(np.hypot(*(p2-p1)[:2])*1.15/step)); t=np.linspace(t1,t2,n,endpoint=False)[:,None]
        A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
        B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    q=np.vstack(out+[P[-2:-1]]); q[:,2]=np.maximum(q[:,2],0.6); s=np.r_[0,np.cumsum(np.hypot(np.diff(q[:,0]),np.diff(q[:,1])))]; return q[:,0],q[:,1],q[:,2],s
def blur1(a,n=9): k=np.ones(n)/n; return np.convolve(np.pad(a,n//2,mode='edge'),k,'valid')
def normals(h,k=1.0):
    gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0)/8*k,cv2.Sobel(h,cv2.CV_32F,0,1)/8*k; l=np.sqrt(gx*gx+gy*gy+1); return -gx/l,-gy/l,1/l
def draw_plate():                                              # the hill, its tree and the word that is its roots, drawn at twice the size. Its result is kept in the cache
    W,H=3840,2160; yy,xx=np.mgrid[0:H,0:W].astype('float32')
    fib=np.zeros((H,W),'float32'); r=np.random.default_rng(12); im=np.zeros((H,W),'uint8')
    for i in range(15000):
        x,y=r.uniform(0,W),r.uniform(700,H); a=r.uniform(0,6.28); l=r.uniform(14,60); b=r.normal(0,.5); p=np.array([[x+math.cos(a+b*t)*l*t,y+math.sin(a+b*t)*l*t] for t in (0,.33,.66,1)]); cv2.polylines(im,[(p*8).astype('int32')],False,int(r.integers(60,255)),1,cv2.LINE_AA,3)
    fib=blur(im.astype('float32')/255,1.1); tooth=blur(r.standard_normal((H,W)).astype('float32'),1.7); tooth/=tooth.std(); cl=cv2.resize(fbm(W//4,H//4,2.6,13),(W,H))
    def poly(P): m=np.zeros((H,W),'uint8'); cv2.fillPoly(m,[(np.array(P)*2*8).astype('int32')],255,cv2.LINE_AA,3); return m.astype('float32')/255
    def snip(P,every=34):                                     # scissors turn in short straight runs: a curve becomes a few long facets, softly joined
        x,y,rr,s=curve(P); n=max(2,int(s[-1]/2/every)); i=np.linspace(0,len(x)-1,n+1).astype(int); return x[i]/2,y[i]/2,rr[i]/2
    def strip(P,every=34,flat=True):
        x,y,w=snip(P,every); tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty)+1e-6; tx,ty=tx/l,ty/l; A,B=np.c_[x-ty*w,y+tx*w],np.c_[x+ty*w,y-tx*w]; m=np.zeros((H,W),'uint8')
        for i in range(len(x)-1): cv2.fillConvexPoly(m,cv2.convexHull((np.array([A[i],A[i+1],B[i+1],B[i]])*16).astype('int32')),255,cv2.LINE_AA,3)
        return m.astype('float32')/255
    U=lambda *a: np.maximum.reduce(a)
    # the hill
    X=np.linspace(-40,1960,60); rj=np.random.default_rng(3); hy=478-26*np.sin((X-250)/470)+20*np.sin(X/210+1)+.00006*(X-900)**2+rj.normal(0,2.0,60); hyy=lambda q: np.interp(q/2,X,hy).astype('float32'); hill=poly(np.r_[np.c_[X,hy],[[1960,1100],[-40,1100]]])
    # its tree, rooted on the brow, one bough held out under the bird
    T_=lambda P: strip(P,9)
    BR=[[(912,540,64),(896,470,30),(866,410,22),(820,350,17),(744,304,13),(660,284,11),(570,280,9),(490,290,7),(420,314,4),(362,318,1)],[(862,420,16),(890,340,14),(936,260,10),(962,180,7),(966,100,1)],[(922,290,9),(1000,250,7),(1070,196,5),(1130,176,1)],[(812,346,10),(800,290,7),(816,226,5),(806,170,1)],[(890,372,11),(970,346,8),(1060,338,6),(1150,300,1)],[(962,200,6),(910,150,4),(894,96,1)],[(1040,340,5),(1100,360,4),(1170,358,1)],[(1030,226,5),(1046,160,3),(1040,110,1)],[(490,290,5),(452,262,3),(420,256,1)]]
    tree=UU(T_(BR[0]),(T_(p) for p in BR[1:])); lf=np.random.default_rng(17)
    def leaf(x,y,a,l):
        t=np.linspace(0,1,14); w=l*.25*np.sin(np.pi*t**.8)**.9; X_=l*t; c,d=math.cos(a),math.sin(a); b=.18*l*t*t; return np.r_[np.c_[x+X_*c-(w+b)*d,y+X_*d+(w+b)*c],np.c_[x+X_*c-(b-w)*d,y+X_*d+(b-w)*c][::-1]]
    P_=[]
    for n,br in enumerate(BR):
        x,y,w,_=curve(br); x,y=x/2,y/2; N=len(x); st=.30 if n else .97
        if n==8: continue
        for q in np.arange(st,1.0,.085 if n in (1,2,4) else .13):
            i=int(q*(N-1)); a=math.atan2(y[min(i+6,N-1)]-y[i-6],x[min(i+6,N-1)]-x[i-6]); P_.append(leaf(x[i],y[i],a+(1 if len(P_)%2 else -1)*lf.uniform(.6,1.1),lf.uniform(34,52)))
        P_.append(leaf(x[-1],y[-1],math.atan2(y[-1]-y[-9],x[-1]-x[-9]),46))
    tree=UU(tree,(poly(p) for p in P_))
    # under the brow its roots go down, and the roots are the word
    def sw(P): return strip(P,7)
    Lw=[ # letters
     [(604,624,14),(566,590,18),(500,566,19),(434,586,24),(408,634,27),(446,680,28),(514,712,28),(548,754,26),(516,798,22),(446,810,18),(374,786,13),(326,742,6),(312,712,1)],
     [(680,576,15),(664,640,22),(662,720,23),(664,806,23),(668,822,14)],[(668,732,9),(724,694,14),(778,650,20),(800,638,13),(814,622,4)],[(706,698,12),(746,746,21),(796,800,22),(828,812,13),(850,816,6)],
     [(826,630,2),(846,626,9),(862,650,18),(882,696,21),(914,746,17),(944,764,8)],[(1012,646,18),(976,722,19),(926,800,19),(856,836,13),(780,838,6),(728,820,1)],
     [(1086,576,16),(1082,660,22),(1084,744,22),(1112,796,18),(1160,800,10),(1188,782,1)],[(1006,672,15),(1056,662,14),(1120,652,16),(1180,650,11),(1214,636,1)],
     [(1214,636,3),(1234,652,15),(1238,730,21),(1236,800,22),(1236,820,13)],[(1242,716,9),(1274,670,16),(1326,648,19),(1366,662,13),(1374,682,3)]]
    def e(dx,dy,t): return sw([(x+dx,y+dy,w) for x,y,w in [(1376,730,10),(1450,718,13),(1492,694,15),(1486,652,17),(1440,634,18),(1396,662,23),(1380,720,25),(1400,780,23),(1450,806,18)]+t])
    RT=[ # three roots, from the foot of the trunk to the letters
     [(912,456,9),(896,470,19),(864,490,18),(820,506,14),(760,522,11),(714,544,12),(678,582,17)],[(704,548,8),(660,566,8),(622,596,9),(600,628,12)],
     [(908,456,9),(914,474,22),(940,508,17),(978,552,13),(1006,600,14),(1012,650,18)],[(904,456,9),(924,472,19),(964,492,14),(1020,508,11),(1066,534,12),(1086,580,17)],[(958,530,8),(946,566,5),(950,604,1)],[(1040,514,7),(1110,522,5),(1170,548,3),(1196,574,1)],[(800,510,7),(740,506,5),(680,516,3),(630,534,1)]]
    word=UU(np.zeros((H,W),'float32'),(sw(p) for p in Lw),(sw(p) for p in RT),(e(0,0,[(1516,786,11),(1560,742,8)]),e(170,-2,[(1524,786,11),(1578,748,5),(1610,716,1)]))); word*=(yy>2*hyy(xx)+10); word=(blur(word,2.6)+.012*tooth); word=sm((word-.5)/.10+.5)
    paper=np.clip(U(hill,tree),0,1); paper=sm((blur(paper,2.0)+.01*tooth-.5)/.12+.5)
    # what is behind: a warm sheet, a lamp low behind the middle of the word, and the far edge of the paper's own thickness
    lx,ly=(xx-1960)/1250,(yy-1420)/430; lamp=np.exp(-(lx*lx+ly*ly)*.72); sheet=(.56+.72*lamp)*(1+.060*cl-.10*fib+.030*tooth); glow=sheet[...,None]*(V3(1.02,.57,.235)*(1-.7*lamp[...,None])+V3(1.12,.86,.52)*.7*lamp[...,None])
    # the black sheet: matte, with a tooth the moon finds from above, and lamplight leaking through its thin places
    nx,ny,nz=normals(tooth*.55+fib*3.2+cl*1.0); md=np.hypot(xx-MX,yy-MY); k=np.clip(.55-.55*ny-.35*nx,0,1.4)/(1+(md/1500)**2); sheet_c=V3(.040,.062,.078)[None,None]*(.55+1.35*k)[...,None]
    md1=half(md); word,paper,glow,sheet_c,fib,cl,lamp=(half(v) for v in (word,paper,glow,sheet_c,fib,cl,lamp)); G0=V3(.34,.155,.065)*(.8+.5*lamp)[...,None]*(1+.06*cl)[...,None]
    # how far each bit of the cut is from the foot of the trunk, going only through the cut: the light takes that road
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    m=cv2.resize(word,(960,540),interpolation=cv2.INTER_AREA)>.35; id_=np.full(m.shape,-1); id_[m]=np.arange(m.sum()); I,J,D=[],[],[]
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)): A_=id_[:540-dy,max(0,-dx):960-max(0,dx)]; B_=id_[dy:,max(0,dx):960+min(0,dx)]; k=(A_>=0)&(B_>=0); I.append(A_[k]); J.append(B_[k]); D.append(np.full(k.sum(),2*math.hypot(dx,dy)))
    g=coo_matrix((np.concatenate(D),(np.concatenate(I),np.concatenate(J))),shape=(m.sum(),)*2).tocsr(); py,px=np.nonzero(m); dist=dijkstra(g,directed=False,indices=int(np.argmin(np.hypot(px-454,py-233)))); ok=np.isfinite(dist)
    yq,xq=np.mgrid[0:540,0:960]; dm=dist[ok][cKDTree(np.c_[px,py][ok]).query(np.c_[xq.ravel(),yq.ravel()])[1]].reshape(540,960); dm=cv2.resize(blur(dm.astype('float32'),2),(1920,1080)); arr=.75+3.55*(dm/float(dist[ok].max()))**.92
    return dict(word=word,paper=paper,glow=glow,sheet=sheet_c,fib=fib,G0=G0,md=md1,dm=dm,arr=arr)
class Scene:                                                      # the sky, the moon, the clouds and the firs, as they have been since 29 December: the same drawing, seen from where the camera comes to rest
    Z0 = 1.0213981384                                             # the camera at rest: how near (at the plane of the raven), and the middle of its picture is (960, 540)
    def view(s, u, p): z = 1 + (s.Z0 - 1) * (0.30 + 0.70 * p); return z, W / 2 - z * W / 2, H / 2 - z * H / 2
    def lay(s, tex, u, p, x0, y0, sc=1.0):                           # a texture whose corner is at world (x0, y0), sc world pixels to one of its own
        z, tx, ty = s.view(u, p); return cv2.warpAffine(tex, np.float32([[z * sc, 0, z * x0 + tx], [0, z * sc, z * y0 + ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    def sky(s):
        yy, xx = np.mgrid[-200:H + 200:2, -900:W + 500:2].astype('float32'); g = np.clip((yy + 200) / (H + 300), 0, 1)[..., None]; r = np.hypot(xx - MOON[0], (yy - MOON[1]) * 1.12)
        a = V3(0.020, 0.052, 0.080) * (1 - sm(g / 0.55)) + V3(0.035, 0.092, 0.118) * sm(g / 0.55) * (1 - sm((g - 0.55) / 0.45)) + V3(0.028, 0.066, 0.082) * sm((g - 0.55) / 0.45)
        a = a + (0.34 * np.exp(-np.maximum(r - MR, 0) / 80) + 0.20 * np.exp(-r / 420) + 0.014 * np.exp(-((r - MR * 1.95) / 60) ** 2) + 0.05 * np.exp(-r / 1100))[..., None] * V3(0.42, 0.74, 0.92)
        a = a * (1 + 0.10 * fbm(a.shape[1], a.shape[0], 3.2, 3)[..., None]); rs = np.random.default_rng(8); s.starp = []
        for _ in range(620):
            y, x = int(rs.integers(2, a.shape[0] - 2)), int(rs.integers(2, a.shape[1] - 2)); b = min(0.85, float(rs.pareto(2.2) * 0.10 + 0.04) * (0.25 + 0.75 * min(1, r[y, x] / 900)) * (1 - 0.8 * y / a.shape[0])); c = V3(0.8, 0.92, 1.0) if rs.random() < 0.8 else V3(1.0, 0.86, 0.68)
            for dy, dx, k in ((0, 0, 1), (0, 1, 0.3), (1, 0, 0.3), (0, -1, 0.3), (-1, 0, 0.3)): a[y + dy, x + dx] += k * b * c
            s.starp.append((x * 2 - 900, y * 2 - 200, *(b * c * 2.2)))
        dd = (yy - 170 - 0.30 * (1500 - xx) - 60 * np.sin(xx / 500)) / 210; mw = np.exp(-dd ** 2) * sm((xx - 850) / 700); dust = sm((fbm(a.shape[1], a.shape[0], 2.7, 14, 1.0) + 0.9) / 2.4); a = a + (0.055 * mw * dust)[..., None] * V3(0.62, 0.82, 1.0) + (0.03 * mw * dust ** 3)[..., None] * V3(1.0, 0.75, 0.6)
        ny_, nx_ = rs.integers(0, a.shape[0], 9000), rs.integers(0, a.shape[1], 9000); keep = rs.random(9000) < mw[ny_, nx_]; sb_ = (rs.pareto(2.5, keep.sum()) * 0.07 + 0.04).clip(0, 0.5)[:, None] * V3(0.85, 0.93, 1.0); a[ny_[keep], nx_[keep]] += sb_; s.starp = np.concatenate([np.array(s.starp), np.c_[nx_[keep] * 2 - 900, ny_[keep] * 2 - 200, sb_ * 2.2]])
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
        t_ = s.cl[1][0]; g_ = np.clip(t_[..., :3].max(2) - 0.10 * t_[..., 3], 0, 1) ** 1.5; r_ = np.random.default_rng(94); c_ = np.cumsum(g_.ravel()); i_ = np.searchsorted(c_, r_.random(9000) * c_[-1]); y_, x_ = np.divmod(i_, t_.shape[1]); s.edge = np.c_[x_ * 2.0 - 900, y_ * 2.0 + 120, np.tile([0.45, 0.72, 0.95], (9000, 1)) * (0.4 + g_[y_, x_] ** 0.6)[:, None]]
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
    def make(s):
        global W
        s.sky(); s.moonpic(); s.clouds(); s.trees(); u = 7.950081109185081; o = dict(sky=s.lay(s.skyt, u, 0.05, -900, -200, 2.0), moont=s.moont, starp=np.asarray(s.starp, 'float32'), edge=np.asarray(s.edge, 'float32'), vel=np.array([v * s.view(u, p)[0] for t, x, y, p, v in s.cl]))
        for i, r in enumerate(s.rid): o['r%d' % i] = s.lay(r[0], u, r[3], r[1], r[2])[650:]
        view = s.view; s.view = lambda u_, p: view(u_, p); W = 2400
        try:
            s.view = lambda u_, p: (lambda z: (z, 960 - z * 960, H / 2 - z * H / 2))(1 + (s.Z0 - 1) * (0.30 + 0.70 * p))      # a wider strip of each cloud, so that it can drift
            for i, (t, x, y, p, v) in enumerate(s.cl): o['c%d' % i] = s.lay(t, u, p, x + v * u, y, 2.0)
        finally: W = 1920
        return o
def build():                                                      # all that is fixed, in one file
    o = draw_plate(); o.update(Scene().make()); o = {k: (v.astype('float16') if v.size > 2e5 else v) for k, v in o.items()}; o['version'] = np.array(VERSION); return o
def plates():
    def read():
        with np.load(CACHE) as z:
            if str(z['version']) != VERSION: raise ValueError('another version')
            return {k: z[k] for k in z.files if k != 'version'}
    try: o = read()
    except Exception:
        print('NOTE: the ending draws its fixed parts once (about ten seconds)', flush=True)
        try: subprocess.run([sys.executable, os.path.abspath(__file__), '--cache'], check=True, env=dict(os.environ, OPENBLAS_NUM_THREADS='1')); o = read()
        except Exception as e: print('NOTE: the cache could not be kept (%s); drawing in memory instead' % e, flush=True); o = build(); o.pop('version')
    return {k: np.ascontiguousarray(v.astype('float32')) for k, v in o.items()}
def save_cache():
    t = CACHE[:-4] + '.%d.tmp.npz' % os.getpid(); np.savez(t, **build()); os.replace(t, CACHE)
# ---------------------------------------------------------------- the ending
def put(fr, t): fr *= 1 - t[..., 3:]; fr += t[..., :3]
def caps(t):                                                      # the small line comes in capitals; here it is set as a sentence. Anything else is left as it is written
    if not t.isupper(): return t
    keep = {'AI', 'US', 'UK', 'EU', 'UN', 'TV', 'NASA', 'CO2', 'DNA', 'PHD', 'DOI', 'PDF'}; out = []
    for q in t.split('·'):
        w = [x if x.strip(',.;:()') in keep else x.lower() for x in q.split(' ')]; i = next((n for n, x in enumerate(w) if x), None)
        if i is not None: w[i] = w[i][:1].upper() + w[i][1:]
        out.append(' '.join(w))
    return '·'.join(out)
class Finale:
    def __init__(s, logo, fonts, credit, note):
        s.L = logo.L if hasattr(logo, 'L') else [logo]; s.A = s.L[0]; s.credit, s.note, s.fonts = credit, caps(note), fonts; s.cy = 500.0; s.bcov = None
        from viz3 import LIB, fp                                   # the film's own point-of-light routine
        globals().update(LIB=LIB, fp=fp); z = plates(); s.z = z; s.grain = [np.random.default_rng(70 + i).standard_normal((H, W)).astype('float32') for i in range(3)]
        yy, xx = np.mgrid[0:H, 0:W].astype('float32'); s.vig = (1 - 0.42 * np.clip(np.hypot((xx - W / 2) / (W * 0.62), (yy - H * 0.46) / (H * 0.70)) - 0.45, 0, 1) ** 1.6)[..., None]
        s.moont, s.moonsc, s.starp, s.edge = z['moont'], MR / 330, z['starp'], z['edge']; s.moon = s.lay(s.moont, LEN, 0.10, MOON[0] - s.moont.shape[1] / 2 * s.moonsc, MOON[1] - s.moont.shape[0] / 2 * s.moonsc, s.moonsc, rest=True)
        # the hill and its word, split into what never changes and the two places where something moves
        pa = z['paper']; s.R0 = min(H, int(np.nonzero((pa < 0.999).any(1))[0].max()) + 16); w = z['word']; ys, xs = np.nonzero(w > 0.004); s.wr = (slice(ys.min() - 2, ys.max() + 3), slice(xs.min() - 2, xs.max() + 3)); s.lr = (slice(max(0, ys.min() - 180), min(H, ys.max() + 180)), slice(0, W)); s.lo = slice(650, H)
        rim = lambda p, q: np.clip(p - off(p, 1.5, 2.5), 0, 1)[..., None] * (0.50 / (1 + (z['md'][q] / 900) ** 2))[..., None] * V3(.62, .84, 1.); al = (slice(0, H), slice(0, W)); s.still = z['sheet'] + rim(pa, al); s.cr = (slice(40, 460), slice(840, 1260)); s.sheetc = z['sheet'][s.cr].copy(); s.mdc = z['md'][s.cr].copy(); s.crown = (np.clip((432 - yy) / 330, 0, 1) ** 1.4 * sm((xx - 872) / 120))[s.cr]; s.cxy = (xx[s.cr] - s.cr[1].start, yy[s.cr] - s.cr[0].start)
        s.mist = (sm((yy - 715) / 180) * 0.9)[s.lo][..., None]; s.wsoft = blur(w, 3)[s.lo][..., None]; s.flk = (lambda n: n / n.std())(np.convolve(np.random.default_rng(6).standard_normal(404), np.ones(5) / 5, 'valid')); s.wd = {k: z[k][s.wr] for k in ('word', 'glow', 'G0', 'arr', 'dm')}
        yq, xq = np.ogrid[0:270, 0:480]; s.dsk = cv2.resize(np.clip((np.hypot(xq - 162.4, yq - 64.95) - 59.47) / 12, 0, 1).astype('float32'), (W, H))[:s.R0][..., None]; s.perching(); s.text()
        for k in ('glow', 'G0', 'sheet', 'md'): z.pop(k)
    # ---- camera: it starts a little near and draws back all the time, slower and slower; far things move less
    def zoom(s, u, p): return 1 + (0.013 + 0.021 * min(1.0, max(0.0, (p - 0.3) / 0.7))) * (1 - min(1.0, max(0.0, u / LEN))) ** 1.7
    def view(s, u, p, rest=False): z = 1 + (Scene.Z0 - 1) * (0.30 + 0.70 * p); q = 1.0 if rest else s.zoom(u, p); return z * q, (W / 2 - z * W / 2) * q + 960 * (1 - q), (H / 2 - z * H / 2) * q + 500 * (1 - q)
    def lay(s, tex, u, p, x0, y0, sc=1.0, rest=False): z, tx, ty = s.view(u, p, rest); return cv2.warpAffine(tex, np.float32([[z * sc, 0, z * x0 + tx], [0, z * sc, z * y0 + ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    def near(s, tex, q, dx=0.0, y0=0, rows=None, how=cv2.INTER_LINEAR): a = rows or (0, H); return cv2.warpAffine(tex, np.float32([[q, 0, 960 * (1 - q) - q * dx], [0, q, 500 * (1 - q) + q * y0 - a[0]]]), (W, a[1] - a[0]), flags=how, borderMode=cv2.BORDER_REPLICATE)
    def w2x(s, mx, my): return W / 2 + NS * (mx / 2 - s.A.w1 / 2), s.cy + NS * (my / 2 - s.A.h1 / 2)       # the wordmark's own pixels (twice Logo5's) to the world
    # ---- the last picture, taken apart (as in the ending called Gathered) ----
    def points(s, fr, X, Y, S, C):                                     # many soft points at once, added
        ok = (X > -20) & (X < W + 20) & (Y > -20) & (Y < H + 20) & (C.sum(1) > 0.002)
        if not ok.any(): return
        X, Y, S, C = (np.ascontiguousarray(v[ok].astype('float32')) for v in (X, Y, S, C)); LIB.splat(fp(fr), W, H, len(X), fp(X), fp(Y), fp(S), fp(C))
    def take(s, pic, ground):                                         # every point is a piece of the picture: it has that piece's place and colour, a moment to leave, and somewhere to go
        r = np.random.default_rng(91); d = np.clip(pic - ground, 0, 255) / 255; lum = d.max(2); w = np.where(lum > 0.035, lum ** 0.75, 0); w[H - 8:] = 0; c = np.cumsum(w.ravel()); n = 30000; i = np.searchsorted(c, r.random(n) * c[-1]); i = np.minimum(i, W * H - 1); y, x = np.divmod(i, W); col = d[y, x]
        q = 0.5 + 0.5 * np.clip(fbm(480, 270, 3.0, 92) / 2.0, -1, 1); q = cv2.resize(q, (W, H)); yy, xx = np.mgrid[0:H, 0:W].astype('float32'); far = np.hypot(xx - 560, yy - 330) / 1500; v_ = 0.62 * q + 0.55 * far; lo_, hi_ = np.percentile(v_[lum > 0.05], (3, 97)); gn_ = cv2.resize(r.random((H // 2, W // 2)).astype('float32'), (W, H), interpolation=cv2.INTER_LINEAR); s.tr = (0.12 + 0.56 * np.clip((v_ - lo_) / (hi_ - lo_), 0, 1) + 0.34 * (gn_ - 0.5)).astype('float32')      # when each part of the picture lets go: in drifts, the parts nearest the coming moon first
        m = s.pts(); kind = np.concatenate([np.full(len(p), k) for k, (p, *_ ) in enumerate(m)]); P = np.concatenate([p for p, *_ in m]); C = np.concatenate([c_ for _, c_, *_ in m]); D = np.concatenate([d_ for _, _, d_, *_ in m]); GT = np.concatenate([q_[3] if len(q_) > 3 else np.zeros(len(q_[0])) for q_ in m]); k = r.permutation(len(P))[:n]
        if len(k) < n: k = np.concatenate([k, r.integers(0, len(P), n - len(k))])
        # neighbours stay neighbours: points are paired with places by the angle they stand at, so the picture winds in and does not scramble
        a0 = np.arctan2(y - 330.0, x - 560.0); T = P[k]; a1 = np.arctan2(T[:, 1] - MOON[1], T[:, 0] - MOON[0]); o0, o1 = np.argsort(a0 + r.normal(0, 0.35, n)), np.argsort(a1 + r.normal(0, 0.2, n)); j = np.empty(n, int); j[o0] = k[o1]
        t0 = s.tr[y, x] + r.uniform(-0.03, 0.12, n); mx_ = col.max(1, keepdims=True) + 1e-4; col = mx_ * (col / mx_) ** 1.9; s.mt = dict(b=np.minimum(0.42 + r.pareto(1.9, n) * 0.62, 5.0), x=x + r.uniform(-.5, .5, n), y=y + r.uniform(-.5, .5, n), c=col, t=t0, d=np.where(kind[j] == 3, np.maximum(0.7, GT[j] - 0.03 - t0), r.uniform(0.75, 1.25, n)), P=P[j], C=C[j], D=D[j], k=kind[j], a=0.85 * np.sin(q[y, x] * 26 + x / 130.0) + 0.22 * r.normal(0, 1, n), p=r.uniform(0, 6.28, n), s=r.uniform(0.75, 1.25, n) + (r.random(n) < 0.06) * r.uniform(0.5, 1.8, n)); s.mt['v'] = np.minimum(0.85 + r.pareto(3.0, n) * 0.55, 2.3); s.mt['w'] = 1.0 / np.maximum(1, np.bincount(j, minlength=len(P))[j])
        s.mlanded = float((t0 + s.mt['d'])[kind[j] == 0].max())
    def pts(s):                                                   # the places the points go to: the face of the moon, the stars, the cloud's bright edge, the moonlit rim of the hill and the tree, and the foot of the trunk, where they become the lamp. None goes to a place that the hill, the tree or the raven hides
        r = np.random.default_rng(93); t = s.moont[..., :3].max(2); c = np.cumsum((t ** 1.6).ravel()); i = np.searchsorted(c, r.random(17000) * c[-1]); i = np.minimum(i, t.size - 1); y, x = np.divmod(i, t.shape[1]); mp = np.stack([MOON[0] + (x + r.random(len(x)) - t.shape[1] / 2) * s.moonsc, MOON[1] + (y + r.random(len(y)) - t.shape[0] / 2) * s.moonsc], 1); mc = np.array([0.93, 0.97, 1.0]) * (0.35 + 0.75 * t[y, x] ** 2)[:, None]
        st = s.starp; st = st[r.permutation(len(st))[:3400]]; e = s.edge; hide = s.z['paper'].copy(); b = np.zeros((H, W, 3), 'float32'); s.bird(b, LEN); y0, y1, x0, x1, av = s.bcov; hide[y0:y1, x0:x1] = np.maximum(hide[y0:y1, x0:x1], av)
        def clear(P, p): z, tx, ty = s.view(0, p, True); X, Y = (P[:, 0] * z + tx).astype(int), (P[:, 1] * z + ty).astype(int); ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); ok[ok] = hide[Y[ok], X[ok]] < 0.3; return ok
        back = lambda X, Y: (lambda v: np.stack([(X - v[1]) / v[0], (Y - v[2]) / v[0]], 1))(s.view(0, 1.0, True))
        a, sa, ea = clear(mp, .10), clear(st[:, :2], .05), clear(e[:, :2], .30); pa = s.z['paper']; L = np.clip(pa - off(pa, 1.5, 2.5), 0, 1); L[620:] = 0; L /= 1 + (np.hypot(np.arange(W)[None, :] - MX / 2, np.arange(H)[:, None] - MY / 2) / 420) ** 2; c = np.cumsum(L.ravel()); i = np.minimum(np.searchsorted(c, r.random(4200) * c[-1]), L.size - 1); ry, rx = np.divmod(i, W)
        q = s.z['word'] * np.exp(-s.z['dm'] / 62.0); c = np.cumsum(q.ravel()); i = np.minimum(np.searchsorted(c, r.random(6200) * c[-1]), q.size - 1); fy, fx = np.divmod(i, W); ga = s.z['arr'][fy, fx] + LAMP - 0.02 - np.where(s.z['dm'][fy, fx] < 60, r.exponential(0.28, len(fx)), 0.0)
        return [(mp[a], mc[a], np.full(a.sum(), 0.10)), (st[sa, :2], st[sa, 2:5] * 1.6, np.full(sa.sum(), 0.05)), (np.concatenate([e[ea, :2]]), e[ea, 2:5], np.full(ea.sum(), 0.30)), (back(fx + r.random(len(fx)), fy + r.random(len(fy))), np.tile([1.0, 0.70, 0.32], (len(fx), 1)), np.full(len(fx), 1.0), ga), (back(rx + r.random(len(rx)), ry + r.random(len(ry))), np.tile([0.40, 0.58, 0.72], (len(rx), 1)), np.full(len(rx), 1.0))]
    def fly(s, buf, u, w):                                            # the points on their way, and what they are when they arrive; each leaves a short streak, so together they read as currents
        for back, k_ in ((0.0, 0.52), (0.013, 0.28), (0.028, 0.20)) if u < 2.9 else ((0.0, 1.0),): s.fly1(buf, max(0.0, u - back), w, k_)
    def fly1(s, buf, u, w, k_):
        m = s.mt; q = np.clip((u - m['t']) / m['d'], 0, 1); on = np.clip((u - m['t'] + 0.10) / 0.10, 0, 1); e = q * q * (3 - 2 * q); e = 0.35 * e + 0.65 * e * e * (3 - 2 * e); X, Y = np.empty(len(q)), np.empty(len(q))
        for dp in (0.10, 0.05, 0.30, 1.0): k = m['D'] == dp; z, tx, ty = s.view(w, dp); X[k], Y[k] = m['P'][k, 0] * z + tx, m['P'][k, 1] * z + ty
        z, tx, ty = s.view(w, 0.10); cx, cy = MOON[0] * z + tx, MOON[1] * z + ty; r0, r1 = np.hypot(m['x'] - cx, m['y'] - cy), np.hypot(X - cx, Y - cy); a0, a1 = np.arctan2(m['y'] - cy, m['x'] - cx), np.arctan2(Y - cy, X - cx); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; da = np.where(m['k'] == 0, np.where(da < -0.9, da + 2 * math.pi, da), da)      # they wind in round the moon, all the same way about
        rr = r0 + (r1 - r0) * e + 60 * m['a'] * np.sin(math.pi * e); aa = a0 + da * e ** 1.15; arm = np.sin(math.pi * np.clip(e, 0, 1)) ** 0.7; aa = aa - arm * 0.92 / 7 * np.sin(7 * aa + rr / 105.0); x = cx + rr * np.cos(aa); y = cy + rr * np.sin(aa); lin = m['k'] != 0; x = np.where(lin, m['x'] + (X - m['x']) * e + 90 * m['a'] * np.sin(math.pi * e) + 40 * np.sin(math.pi * e) * np.sin(2.1 * u + m['p']), x); y = np.where(lin, m['y'] + (Y - m['y']) * e - 70 * np.sin(math.pi * e) + 40 * np.sin(math.pi * e) * np.cos(1.7 * u + m['p']), y)
        gone = np.where(m['k'] == 3, 1 - np.clip((u - m['t'] - m['d']) / 0.40, 0, 1), np.where(m['k'] == 0, (1 - s.solid(u)) if not LIT else 1.0, (1.0 if LIT else 0.0) + (0 if LIT else 1) * (1 - np.clip((u - m['t'] - m['d']) / 0.7, 0, 1)))); land = np.where((q >= 1) & (m['k'] < 3), m['w'], 1.0); tw = 0.75 + 0.25 * np.sin(5 * u + m['p'])
        y = np.where(lin, y - arm * 27 * np.sin(y / 27.0 + 2.6 * np.sin(x / 390.0 + y / 900.0) + x / 700.0), y); lift = 1 + (m['b'] - 1) * np.clip(arm * 1.4, 0, 1)
        c = (m['c'] ** 0.8 * (1 - e[:, None]) + m['C'] * e[:, None]) * ((0.85 + 0.15 * np.clip((u - m['t']) / 0.10, 0, 1)) * on * gone * land * tw * k_ * lift * 1.25 * (3.4 + 3.4 * np.sin(math.pi * np.clip(e, 0, 1)) + 5.0 * (1 - e)))[:, None]; s.points(buf, x, y, m['s'] * (1 + 0.25 * np.sin(math.pi * e)) * (1 + (m['v'] - 1) * e * (m['k'] == 0)), c * (1 + (m['v'] ** 2.6 * 1.25 - 1) * e * (m['k'] == 0))[:, None] if LIT else c)
    def patch(s, u):                                                  # the moon fills in where the points have settled, in patches, not as a fade
        if not hasattr(s, 'mn'): n = s.moont.shape[0]; s.mn = (0.5 + 0.5 * np.clip(fbm(n, n, 1.7, 95) / 2, -1, 1))[..., None].astype('float32')
        return np.clip(s.solid(u) * 1.5 - 0.5 * s.mn, 0, 1).astype('float32') if hasattr(s, 'mt') else np.float32(s.solid(u))
    def finish(s, out, uw, w, ground, pic):                           # the handover: the film's own ground turns into the night behind, the last picture lets go piece by piece, and its points fly over both
        kg = float(sm((uw - 0.30) / 1.7))
        if kg < 1: out = ground + (out - ground) * kg
        if hasattr(s, 'mt') and uw < 4.6:
            if pic is not None: out = out + np.clip(pic - ground, 0, 255) * (sm((s.tr + 0.24 - uw) / 0.34))[..., None]
            b = np.zeros((H, W, 3), 'float32'); s.fly(b, uw, w); g = cv2.resize(blur(cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA), 7), (W, H)); out = np.clip(out, 0, 255); out = out + (255 - out) * (1 - np.exp(-(b + 0.9 * g)))
        return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))
    def solid(s, u): return float(sm((u - 1.20) / 1.15))                # how far the moon has turned from points into a moon
    # ---- the raven: it sits, breathes, blinks and looks about ----
    def perching(s):
        L = s.A; U0 = 7.950081109185081; act0 = L.act; B = act0(U0); s.cover = np.zeros((H, W), 'float32'); KEY = [(-9, .10), (0.9, -.20), (2.7, .16), (4.1, -.26), (5.5, .05), (7.3, 0.0)]
        def act(u):
            t = u - LEN + 9.0; v = KEY[0][1]
            for (a, h0), (tk, to) in zip(KEY, KEY[1:]):
                q = t - tk
                if q > 0: v = h0 + (to - h0) * (1 - math.exp(-13 * q) * (math.cos(11 * q) + .9 * math.sin(11 * q)))
            A = dict(B); A['hd'] = B['hd'] + v; A['sy'] = B['sy'] + .013 * math.sin(2.1 * (t - 9.0)); A['blink'] = 1.0 if any(a <= t < a + .13 for a in (1.0, 3.4, 5.55, 6.9)) else 0.0; return A
        s.act = act
    def agef(s, u): return 1.0
    def bird(s, fr, u):
        L = s.A; A = s.act(u)
        if A is None: return
        z3 = 3.3; ax, ay, C = 150, 235, (-8, -40); th, lf = A['th'], A['legs']; ct, st = math.cos(th), math.sin(th); M = 1.42; g = 1.3 * A['size']; gx, gy = g * A['sy'] ** -0.6, g * A['sy']; age = s.agef(u); pw = np.array(s.L[0].perch) * (1 - age) + np.array(s.L[-1].perch) * age; px, py = s.w2x(pw[0] * 2, pw[1] * 2)
        def place(v):
            B = s.act(v); k = B['feet']; q = 1.3 * B['size']; qx, qy = B['swing'] * B['legs'] + 8, B['leg'] * B['legs'] + 40; c_, s_ = math.cos(B['th']), math.sin(B['th']); z, tx, ty = s.view(v, 1.0)
            return (px + M * (B['off'][0] - 10.4 * (1 - k) - (qx * c_ - qy * s_) * q * B['sy'] ** -0.6 * k)) * z + tx, (py + M * (B['off'][1] - 50 * (1 - k) + 2 * k + (0.0 * NS / M) * k - (qx * s_ + qy * c_) * q * B['sy'] * k)) * z + ty
        z, tx, ty = s.view(u, 1.0); X, Y = place(u); xb, yb = place(u - 1 / 120); vx, vy = X - xb, Y - yb; k = M * z; hw = int(168 * gx * k) + 8; X0, Y0, X1, Y1 = max(0, int(X) - hw), max(0, int(Y) - hw), min(W, int(X) + hw), min(H, int(Y) + hw)      # vx, vy: how far it moves across the picture while the shutter is open, half a frame
        if X1 - X0 < 8 or Y1 - Y0 < 8: return
        w = [None if A['fd' + c_] > 0.985 else (A['W' + c_], A['o' + c_], A['v' + c_]) for c_ in 'FN']; dr = lambda ww: L.raven(u, th, tuple(ww), lf, 0.0, 0.0, 0.0, A['sy'], (A['fan'], A['droop']), (0, 0), 0.0, A['st'], A['hd'], A['hf'], leg=(A['swing'], A['leg']), blink=A['blink'] > 0.5, fine=True)
        s.bxy = (X, Y); raw, (ex, ey) = dr(w); q = float(np.clip((A['fdN'] - 0.90) / 0.085, 0, 1))
        if 0 < q < 1: raw = cv2.addWeighted(raw, 1 - q, dr((None, None))[0], q, 0)
        dx, dy = MOON[0] - (X - tx) / z, MOON[1] - (Y - ty) / z; dm = math.hypot(dx, dy) + 1e-3; near = min(1.0, dm / 170); dx, dy = dx / dm * near, dy / dm * near - 0.75 * (1 - near); lx, ly = dx * ct + dy * st, -dx * st + dy * ct                    # the way to the moon, as the bird sees it
        al = raw[..., 3] / 255; c = raw[..., :3] * (al[..., None] / 255); G = lambda a, k_: (cv2.Sobel(a, cv2.CV_32F, 1, 0) * k_, cv2.Sobel(a, cv2.CV_32F, 0, 1) * k_); g1, g2 = G(blur(al, 15), 3.4), G(blur(al, 4.5), 1.1); form = np.clip(-(g1[0] * lx + g1[1] * ly), 0, 1); edge = np.clip(-(g2[0] * lx + g2[1] * ly), 0, 1); thin = np.clip(al - cv2.warpAffine(al, np.float32([[1, 0, -lx * 3.6], [0, 1, -ly * 3.6]]), (al.shape[1], al.shape[0])), 0, 1)
        gray = c.sum(2); tex = np.clip((gray - blur(gray, 5)) * 9 + 0.42, 0, 1.3); yy = np.linspace(0, 1, al.shape[0], dtype='float32')[:, None]; ir = np.clip(0.5 + 0.5 * np.sin(yy * 16 + 6.6 * form + 1.0), 0, 1)[..., None]; sheen = (V3(0.10, 0.36, 0.44) * ir + V3(0.15, 0.23, 0.42) * (1 - ir)) * ((form * 1.0 + 0.12) * (0.10 + 1.5 * tex ** 1.5) * al)[..., None]      # black feathers are never black: they turn blue-green and violet where the light slides over them
        back = 0.45 + 0.55 * min(1.0, max(0.0, (dm - 150) / 150)); lit = c * V3(0.30, 0.38, 0.40) + sheen * 0.95 + (back * (edge ** 1.4 * 0.26 * (0.15 + 1.2 * tex) + thin ** 1.2 * 0.72) * al)[..., None] * MOONC + (0.05 * np.clip(g1[1] * 0.8, 0, 1) * al)[..., None] * V3(1.0, 0.6, 0.3); lit = np.ascontiguousarray(lit.astype('float32'))
        if LIT:
            ln_ = np.clip((gray - blur(gray, 2.6)) * 11 - 0.10, 0, 1.2) * (0.22 + 1.9 * form + 1.1 * edge); lit = (V3(0.010, 0.016, 0.024) * al[..., None] + (ln_ * al)[..., None] * V3(0.42, 0.70, 1.0) + ((thin ** 1.1 * 1.25 * back + 0.10 * np.clip(al - blur(al, 2.0), 0, 1) * 4) * al)[..., None] * V3(0.80, 0.92, 1.0)).astype('float32'); lit = np.ascontiguousarray(lit)
        e = lambda r, cc, ox=0, oy=0: cv2.circle(lit, (int((ex + ox * z3) * 8), int((ey + oy * z3) * 8)), int(r * z3 * 8), cc, -1, cv2.LINE_AA, 3); arc = lambda r1, r2, a0, a1, cc, t_: cv2.ellipse(lit, (int(ex), int(ey)), (int(r1 * z3), int(r2 * z3)), 0, a0, a1, cc, t_, cv2.LINE_AA)
        if A['blink'] < 0.5: e(3.7, (0.16, 0.20, 0.28)); e(3.05, (0.012, 0.012, 0.02)); arc(2.5, 2.5, 20, 160, (0.16, 0.13, 0.12), 2); e(0.95, (0.95, 0.98, 1.0), 1.0, -1.1); e(0.45, (0.45, 0.55, 0.7), -1.1, 1.0)
        else: arc(3.5, 3.0, 15, 165, (0.24, 0.29, 0.40), 3)
        im = np.dstack([lit, al]).astype('float32'); YY, XX = np.mgrid[Y0:Y1, X0:X1].astype('float32'); a_, b_ = (XX + 0.5 - X) / (gx * k), (YY + 0.5 - Y) / (gy * k); cx, cy = a_ * ct + b_ * st, -a_ * st + b_ * ct; sl = (cx * 0.848 - cy * 0.530) / 50.0; ds = A['bow'] * sl ** 2 + A['ess'] * sl ** 3; mx, my = ((ax + C[0] + cx - ds * 0.530) * z3).astype('float32'), ((ay + C[1] + cy - ds * 0.848) * z3).astype('float32'); sc = z3 / (g * k)
        if sc > 1.25: im = blur(im, 0.40 * sc)
        t = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); d = math.hypot(vx, vy); q_ = min(1.0, 8.0 / (d + 1e-6)); vx, vy, d = vx * q_, vy * q_, d * q_
        if d > 1.5: r = int(d / 2) + 2; K = np.zeros((2 * r + 1, 2 * r + 1), 'float32'); cv2.line(K, (int((r - vx / 2) * 16), int((r - vy / 2) * 16)), (int((r + vx / 2) * 16), int((r + vy / 2) * 16)), 1.0, 1, cv2.LINE_AA, 4); t = cv2.filter2D(t, -1, K / K.sum(), borderType=cv2.BORDER_CONSTANT)
        if A['feet'] > 0.5: fx, fy = int((px + 4) * z + tx), int((py + 7 + 0.0 * NS) * z + ty); sh = np.zeros((60, 200), 'float32'); cv2.ellipse(sh, (100, 30), (62, 9), 0, 0, 360, 1.0, -1); fr[fy - 30:fy + 30, fx - 100:fx + 100] *= 1 - (0.45 * blur(sh, 7) * s.cover[fy - 30:fy + 30, fx - 100:fx + 100])[..., None]       # its shadow on the letter it stands on
        roi = fr[Y0:Y1, X0:X1]; wrap = cv2.resize(blur(cv2.resize(roi, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), 4), (X1 - X0, Y1 - Y0)); av = t[..., 3]; inn = np.clip(1 - blur(av, 5), 0, 1) * av; s.bcov = (Y0, Y1, X0, X1, av); roi *= 1 - t[..., 3:]; roi += t[..., :3] + wrap * ((0.10 if LIT else 0.34) * inn)[..., None]      # the bright sky behind bleeds round its edge, as it does in a lens
    # ---- words ----
    def text(s):
        s.tx = []
        for tx, size, y, sp, col, t0 in ((s.credit, 92, 922, 1.0, (1.0, .80, .52), 6.05), (s.note, 54, 988, 0.8, (.74, .74, .70), 6.35)):
            f = s.fonts[0].font_variant(size=size); wd = lambda: sum(f.getlength(c) + sp * 2 for c in tx) - sp * 2
            while tx and wd() > 3520 and size > 24: size -= 2; f = s.fonts[0].font_variant(size=size)
            im = Image.new('L', (3840, 200), 0); d = ImageDraw.Draw(im); x = 1920 - wd() / 2
            for c in tx: d.text((x, 130), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + sp * 2
            s.tx.append((half(np.array(im, 'float32') / 255)[..., None] * .96, y - 65, V3(*col), t0))
    def grade(s, fr):                                                 # one film stock for the whole video: the mist is let down to the depth of the film's own ground, and the colours keep to its family: cool blue and teal, and amber for what matters
        l = cv2.transform(fr, V3(0.30, 0.55, 0.15).reshape(1, 3)); l = l if l.ndim == 3 else l[..., None]; low = np.clip(1 - l / 0.42, 0, 1); fr = fr * (1 - 0.30 * low); r, g, b = cv2.split(fr); pink = np.clip(np.minimum(r, b) - g, 0, 1); green = np.clip(g - np.maximum(r, b), 0, 1); red = np.clip(r - np.maximum(g, b * 1.0), 0, 1)
        g = g + 0.55 * pink - 0.10 * green + 0.10 * red; r = r - 0.05 * pink; b = b + 0.75 * green - 0.10 * pink + 0.04 * red; m = cv2.merge([r, g, b]); return l + (m - l) * 0.90
    def flame(s, d): r = d - (LEN - LAMP); e = min(1, max(0, -r / 1.0)); q = d - 4.35; sw = .80 + .20 * (1 - math.exp(-2.4 * q) * math.cos(4.2 * q)) if q > 0 else .80; f = float(np.interp(max(0.0, d) * 9, np.arange(400), s.flk)); return sw + e * (.016 * f + .02 * math.sin(2.1 * d)), 1.6 * math.sin(1.7 * r) + .9 * math.sin(2.9 * r), 1.2 * math.sin(1.3 * r)      # an oil lamp: it catches, flares, draws down, then breathes
    # ---- one frame ----
    def frame(s, uw, ground=None, pic=None):
        ground = np.broadcast_to(V3(14, 26, 32), (H, W, 3)) if ground is None else ground; s.bxy = None
        if pic is not None and not hasattr(s, 'mt'): s.take(pic, ground)
        z = s.z; rem = LEN - uw; d = uw - LAMP; n = s.R0; q0, q1 = s.zoom(uw, 0), s.zoom(uw, 1.0); dr = lambda i: float(z['vel'][i]) * rem
        # the night, as far down as the hill lets it be seen
        fr = s.near(z['sky'], q0, rows=(0, n), how=cv2.INTER_CUBIC)
        if uw < 2.4: k = s.lay(s.moont * s.patch(uw), uw, 0.10, MOON[0] - s.moont.shape[1] / 2 * s.moonsc, MOON[1] - s.moont.shape[0] / 2 * s.moonsc, s.moonsc)[:n]
        else: k = s.near(s.moon, q0, rows=(0, n), how=cv2.INTER_CUBIC)
        put(fr, k); put(fr, s.near(z['c0'], q0, dr(0), rows=(0, n))); put(fr, s.near(z['c1'], q0, dr(1), rows=(0, n)))
        ry = np.zeros((270, 480, 3), 'float32'); ry[:n // 4] = np.clip(cv2.resize(fr[:n // 4 * 4], (480, n // 4), interpolation=cv2.INTER_AREA) - 0.42, 0, 2)
        for k in (1.05, 1.10, 1.21, 1.46): ry = 0.5 * (ry + cv2.warpAffine(ry, np.float32([[k, 0, 162.4 * (1 - k)], [0, k, 64.95 * (1 - k)]]), (480, 270)))
        fr += cv2.resize(blur(ry, 3), (W, H))[:n] * V3(0.30, 0.44, 0.52) * s.dsk
        # the hill and the tree: the crown sways
        pa = z['paper']; C = s.still
        if rem > 0.01: br = s.crown * (5.5 * math.sin(1.15 * -rem) + 2.6 * math.sin(2.05 * -rem)); p_ = cv2.remap(pa[s.cr], (s.cxy[0] - br).astype('float32'), s.cxy[1], cv2.INTER_LINEAR); pa = pa.copy(); pa[s.cr] = p_; C = C.copy(); C[s.cr] = s.sheetc + np.clip(p_ - off(p_, 1.5, 2.5), 0, 1)[..., None] * (0.50 / (1 + (s.mdc / 900) ** 2))[..., None] * V3(.62, .84, 1.)
        elif C is s.still: C = C.copy()
        # the lamp, and its light on the road through the roots
        D = s.wd; L0, sx, sy = s.flame(d); q = d - D['arr']; on = sm((q + .10) / .42); L = on * (L0 + .55 * np.exp(-((q - .16) / .20) ** 2)); em = float(soft((uw - 1.35) / 1.05)); L = np.maximum(L, .62 * em * np.exp(-(D['dm'] / (14 + 26 * em)) ** 2)) if d < 2 else L      # em: the ember that the gathered points make
        w = D['word']; inner = off(w, 4.5 + sx * .5, 6 + sy * .5) * w; edge = np.clip(w - inner, 0, 1)[..., None]; cast = np.clip(blur(off(w, 10 + sx, 13 + sy), 6), 0, 1); gl = (D['glow'] * (.42 + .58 * cast)[..., None] * (1 - edge) + D['G0'] * edge) * L[..., None]; hot = np.exp(-((q - .10) / .16) ** 2) * on; gl += (hot * .30)[..., None] * (1 - edge) * V3(1.0, .80, .48)
        if d > -0.5 or em > 0: lk = np.zeros((270, 480), 'float32'); f_ = np.zeros((H, W), 'float32'); f_[s.wr] = w * L; lk = cv2.resize(blur(cv2.resize(f_, (480, 270), interpolation=cv2.INTER_AREA), 16), (W, H))[s.lr]; C[s.lr] += (lk * .07 * (1 + .9 * z['fib'][s.lr]))[..., None] * V3(1.0, .42, .14)
        gl += (1 - np.clip(L, 0, 1))[..., None] * C[s.wr] * (.90 - .22 * edge); f = np.empty((H, W, 4), 'float32'); f[..., :3] = C * pa[..., None]; f[..., 3] = pa; k = w[..., None]; f[s.wr][..., :3] *= 1 - k; f[s.wr][..., :3] += gl * k
        hs = cv2.resize(blur(cv2.resize(pa, (480, 270), interpolation=cv2.INTER_AREA), 5), (W, H))[:n]; fr *= (1 - .25 * hs * (1 - pa[:n]))[..., None]
        f = s.near(f, q1, how=cv2.INTER_CUBIC) if q1 > 1.00001 else f; out = f[..., :3].copy(); out[:n] += fr * (1 - f[:n, :, 3:])
        # the firs stand in front of its foot, in their mist
        a = s.lo.start; g = s.near(z['r0'], q0, y0=650, rows=(a, H))
        for r in (s.near(z['c2'], q0, dr(2), rows=(a, H)), s.near(z['r1'], q0, y0=650, rows=(a, H))): g *= 1 - r[..., 3:]; g += r
        lw = np.zeros((H, W), 'float32'); lw[s.wr] = np.clip(L, 0, 1); g *= s.mist * (1 - s.wsoft * lw[s.lo][..., None]); put(out[s.lo], g)
        s.bird(out, uw)
        for a, y, col, t0 in s.tx:
            e = float(soft((uw - t0) / 0.9))
            if e > 0.002: r = out[y:y + a.shape[0]]; r *= 1 - a * e; r += a * e * col
        b = np.clip(cv2.resize(out, (W // 2, H // 2), interpolation=cv2.INTER_AREA) - 0.62, 0, 3); out += cv2.resize(blur(b, 4), (W, H)) * 0.26 + cv2.resize(blur(cv2.resize(b, (W // 8, H // 8), interpolation=cv2.INTER_AREA), 6), (W, H), interpolation=cv2.INTER_CUBIC) * 0.42      # the lens: bloom, a curve, a vignette, grain
        out = s.grade(out); out *= s.vig; out = np.clip(out * (1.0 + 0.16 * out) / (1.0 + 0.27 * out * out), 0, 1.0); i = int(round(uw * 30)); out = cv2.pow(out.astype('float32'), 0.90) * 255 + (np.roll(s.grain[i % 3], ((i * 37) % H, (i * 101) % W), (0, 1)) * 1.0)[..., None]
        return s.finish(out, uw, uw, ground, pic)
if __name__ == '__main__':
    if '--cache' in sys.argv: save_cache(); print('kept', CACHE)
    else: print(__doc__ or 'finale.py is used by render2.py; --cache makes its cache')
