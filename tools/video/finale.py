# The ending, drawn as one lit shot: "Roots and Lamplight". The last picture of the film comes apart into its points of light; they become the moon and the stars, and the warmest of them gather at the foot of a tree, where they catch as a lamp. Its light runs down the roots, and the roots are the word.
# It stands in for the earlier finale.py and is called in the same way: Finale(logo, fonts, credit, note), then frame(seconds into the ending, ground, last picture or None) -> a picture of 1920x1080.
# This is the version with the Ink raven, which is drawn here (class Raven); render2.py's Logo5 is used only for the place where it stands. The lettering is drawn here, stroke by stroke; no font is under it.
# The fixed things (hill, tree, word, clouds, moon) are drawn once and kept in CACHE beside this file. If the cache is missing or belongs to another version it is made again, by a process of its own so that its memory is given back. `python3 finale.py --cache` makes it by hand.
import functools, math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw
W, H = 1920, 1080
LIT = False                                                      # one style only; kept because shared lines below ask for it
NS = 1.36; MOON = (652.0, 262.0); MR = 236.0                     # as in the earlier ending: where the raven stands, where the moon hangs, its radius
MOONC = np.array([0.80, 0.90, 1.0], 'float32')
LEN = 9.9                                                        # render2.py's END: the clouds, the camera and the raven all come to rest on this moment
SEAT = (46.0, 3.0)                                                # the raven's feet, moved from where the earlier raven stood, in pixels
LAMP = 1.7                                                       # the ending's seconds at which the lamplight's own clock begins; the lamp catches 0.65 s after
HOME = os.path.dirname(os.path.abspath(__file__)); VERSION = 'lamplight-3-finest-1'; CACHE = os.path.join(HOME, 'finale_lamplight_finest_cache.npz')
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
# how fine the drawing is. THICK and THIN: half the breadth of a stroke pulled down and of one pushed up, in pixels; NIB: the way the pen opens most, in degrees from level; DEEP: how thick the black sheet is that the word is cut through
THICK, THIN, NIB, DEEP = 12.5, 2.9, 74.0, 0.40
ROOT, GIRTH, LEAF, FLOW = 0.60, 0.48, (16, 31, .19), 1.0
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
    # ---- the hand. A stroke is a path and a pressure; how broad the line is comes from the way the pen is going: it opens as it is pulled down and closes as it is pushed up or along, so thick and thin fall where a hand would put them
    def gsm(a,sg): n=int(3*sg)+1; k=np.exp(-.5*(np.arange(-n,n+1)/sg)**2); k/=k.sum(); return np.convolve(np.r_[2*a[0]-a[n:0:-1],a,2*a[-1]-a[-2:-n-2:-1]],k,'valid')
    def path(P,sg):                                                # P: x, y, and one more number, in 1920 space -> the same, close together and without corners
        P=[p if len(p)>2 else (*p,1.) for p in P]; x,y,w,s=curve([(a,b,c*100) for a,b,c in P]); s=s/2; sg=min(sg,s[-1]/8); return gsm(x/2,sg),gsm(y/2,sg),gsm(w/200,sg*1.3),s
    def ribbon(m,x,y,w):                                           # a line of changing breadth, laid on m
        tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty)+1e-6; tx,ty=tx/l,ty/l; i=np.unique(np.r_[np.arange(0,len(x),4),len(x)-1]); A,B=(np.round(np.c_[x+k*-ty*w,y+k*tx*w][i]*32).astype('int32') for k in (1,-1)); t=np.zeros((H,W),'uint8')
        for n in range(len(i)-1): cv2.fillConvexPoly(t,cv2.convexHull(np.array([A[n],A[n+1],B[n+1],B[n]])),255,cv2.LINE_AA,4)
        for n in (0,-1): cv2.circle(t,(int(x[n]*32),int(y[n]*32)),max(8,int(w[n]*32)),255,-1,cv2.LINE_AA,4)
        np.maximum(m,t,out=m)
    def pen(m,P,a=1.,b=1.,sg=9.,ends=(60.,80.)):                    # a, b: how fine the line starts and ends, as a part of its breadth there. A point may carry a fourth number: a breadth of its own, as in the roots, which swell and thin as roots do; the line passes from the one to the other without a seam
        x,y,p,s=path([q[:3] for q in P],sg); th=np.arctan2(gsm(np.gradient(y),8),gsm(np.gradient(x),8)); pr=np.clip(np.cos(th-math.radians(NIB)),0,1)**1.35; w=(THIN+(THICK-THIN)*gsm(pr,14.))*p
        if any(len(q)>3 for q in P): g=path([(*q[:2],1. if len(q)>3 else 0.) for q in P],sg)[2]; e=path([(*q[:2],q[3]*ROOT if len(q)>3 else THIN) for q in P],sg)[2]; g=sm(gsm(np.clip(g,0,1),26.)); w=w*(1-g)+e*g
        w=w*(a+(1-a)*sm(s/ends[0]))*(b+(1-b)*sm((s[-1]-s)/ends[1])**.8); ribbon(m,x,y,np.maximum(w,1.15))
    def wood(m,P,sg=7.): x,y,w,s=path(P,sg); ribbon(m,x,y,np.maximum(w,.75))
    # its tree, rooted on the brow: one long bough held out under the bird, a crown that rises from it, and twigs that thin to nothing
    mt=np.zeros((H,W),'uint8'); gi=GIRTH; top=lambda x,y,w: (x,y+w*gi,w*gi)                                                          # top: a place on the bough given by its upper edge, where the raven stands
    BR=[[(916,560,50*gi),(914,490,37*gi),(907,444,26*gi),(884,396,19.5*gi),(834,343,15.5*gi),top(760,295,13),top(680,271,11.3),top(618,267.5,10.2),top(560,272,8.8),top(496,284,6.8),top(430,303,4.6),top(376,312,2.6),top(340,309,1.2)],
        [(903,432,17*gi),(908,372,12.5*gi),(930,304,10*gi),(962,238,7.5*gi),(979,172,5*gi),(980,120,3*gi),(973,80,1)],
        [(930,304,9*gi),(980,262,7*gi),(1036,224,5*gi),(1088,178,3.4*gi),(1142,150,1)],
        [(836,350,10*gi),(812,300,6.6*gi),(812,248,4.8*gi),(824,198,3*gi),(820,150,1)],
        [(905,400,11*gi),(950,362,8*gi),(1012,344,6*gi),(1078,330,4.4*gi),(1142,300,3*gi),(1196,262,1)],
        [(966,226,5.6*gi),(938,182,4*gi),(914,142,2.6*gi),(904,98,1)],[(1030,341,4.6*gi),(1086,356,3.4*gi),(1146,358,2.2*gi),(1196,344,1)],[(1034,226,4.4*gi),(1052,176,3*gi),(1048,126,2*gi),(1058,88,1)],[(502,283+6*gi,4.4*gi),(470,258,3*gi),(440,246,1.8*gi),(414,248,1)]]
    lf=np.random.default_rng(23); ld=[]
    def leaf(x,y,a,l):                                             # a slim blade on a stalk, bent to one side, no two the same
        t=np.linspace(0,1,18); w=l*LEAF[2]*lf.uniform(.82,1.15)*np.sin(np.pi*t**.78)**1.05; b=lf.uniform(-.22,.22)*l*t*t; c,d=math.cos(a),math.sin(a); st=.24*l; X_=st+l*t; ld.append(np.r_[np.c_[x+X_*c-(w+b)*d,y+X_*d+(w+b)*c],np.c_[x+X_*c-(b-w)*d,y+X_*d+(b-w)*c][::-1]]); wood(mt,[(x,y,1.3),(x+.5*st*c,y+.5*st*d,1.1),(x+st*1.3*c,y+st*1.3*d,1.0)],2.)
    for n,br in enumerate(BR):
        wood(mt,br,9. if n==0 else 7.); x,y,w,s=path(br,7.); N=len(x); an=lambda i: math.atan2(y[min(i+9,N-1)]-y[max(i-9,0)],x[min(i+9,N-1)]-x[max(i-9,0)])
        leaf(x[-1],y[-1],an(N-1),lf.uniform(*LEAF[:2])); sd=1
        if n==0: leaf(x[int(.965*N)],y[int(.965*N)],an(int(.965*N))-.75,LEAF[0]*1.1); leaf(x[int(.93*N)],y[int(.93*N)],an(int(.93*N))+.8,LEAF[0]); continue
        if n==8: continue
        q=s[-1]*(.34 if n in (1,2,4) else .30)
        while q<s[-1]*.96:                                         # leaves by turns to either side, closer and smaller towards the tip; now and then a little twig of its own instead
            i=int(q/s[-1]*(N-1)); k=q/s[-1]; a=an(i)+sd*lf.uniform(.55,.95); l=lf.uniform(*LEAF[:2])*(1.12-.34*k)
            if lf.random()<.40 and k<.80:
                L=lf.uniform(24,42); e=a-sd*.30; p=[(x[i],y[i],max(1.,w[i]*.55)),(x[i]+.5*L*math.cos(a),y[i]+.5*L*math.sin(a),1.3),(x[i]+.5*L*math.cos(a)+.5*L*math.cos(e),y[i]+.5*L*math.sin(a)+.5*L*math.sin(e),.9)]; wood(mt,p,3.); leaf(p[2][0],p[2][1],e,l*.92); leaf(p[1][0],p[1][1],a+sd*.75,l*.72)
            else: leaf(x[i],y[i],a,l)
            q+=lf.uniform(17,30)*(1.1-.3*k); sd=-sd
    for p in ld: cv2.fillPoly(mt,[np.round(p*32).astype('int32')],255,cv2.LINE_AA,4)
    tree=mt.astype('float32')/255; del mt
    # under the brow its roots go down, and the roots are the word: each letter is the end of a root, drawn in one stroke with it
    mw=np.zeros((H,W),'uint8'); L=lambda *a,**k: pen(mw,*a,**k); R=lambda P: wood(mw,[(a,b,c*ROOT) for a,b,c in P],8.); f=FLOW
    c=26*GIRTH/ROOT; R([(908,430,c),(909,450,c*.98),(905,474,c*.80),(890,491,c*.45)]); R([(908,430,c),(912,452,c*.96),(922,474,c*.80),(944,489,c*.45)]); R([(909,440,c*.9),(911,470,c*.8),(914,496,c*.35)])                     # the foot of the trunk
    L([(908,446,1,16),(890,478,1,15),(854,496,1,12.5),(802,508,1,9.5),(742,517,1,7.4),(682,526,1,6.4),(624,535,1,6),(566,545,1),(506,552,1),(456,574),(424,616),(428,662),(466,698),(516,728),(548,764),(540,806),(496,832),(434,836),(370,814),(322,776),(290,728)]+([(274,688),(276,646)] if f else []),b=.25,ends=(1,170))      # the long root to the left is the S
    L([(620,626,.7),(618,598,.8),(596,568,.9),(560,552),(520,550)],a=.5,b=1.,ends=(40,1))                                                  # and its ear
    L([(842,500,1,8),(790,510,1,8),(742,530,1,8.4),(710,566,1,9.5),(696,614),(687,672),(680,734),(672,790),(654,830),(630,848)],b=.16,ends=(1,105))      # a fork of it stands up as the k
    L([(681,752),(704,716),(742,676),(780,651),(808,646),(824,655)],a=.6,b=.5,ends=(40,36)); L([(712,708,.5),(734,742),(766,784),(806,815),(850,818),(886,788)],a=.5,b=.25,ends=(50,90))
    L([(848,676),(858,658),(872,666),(884,702),(904,744),(932,760),(966,738),(999,690)],a=.3,b=1.,ends=(40,1))                             # the middle one is the y
    L([(912,452,1,18),(922,484,1,16),(946,516,1,12),(978,552,1,10.5),(1002,596,1,11.5),(1011,642),(1004,696),(980,752),(936,808),(876,846),(806,856),(752,842),(720,814),(708,788)],b=.2,ends=(1,170))
    L([(914,448,1,17),(934,474,1,15),(976,493,1,11),(1022,508,1,9.5),(1060,534,1,9.5),(1080,578,1,11),(1087,630),(1084,690),(1082,744),(1094,792),(1126,810),(1164,792),(1194,752)],b=.22,ends=(1,110))      # the right one the t, and its bar, which goes on into the r
    L([(1044,678),(1068,662),(1106,655),(1158,656),(1204,646),(1226,654),(1236,690),(1235,744),(1226,796),(1206,836),(1186,852)],a=.3,b=.16,ends=(50,100))
    L([(1237,750),(1254,702),(1288,664),(1326,650),(1350,660),(1361,684)],a=.6,b=.4,ends=(40,40))                                         # r
    L([(1376,748),(1426,734),(1470,704),(1478,666),(1448,646),(1410,664),(1386,710),(1386,764),(1414,804),(1462,812),(1512,786),(1548,744)],a=.5,b=1.,ends=(40,1))      # e, e: no two alike
    L([(1540,752),(1594,738),(1642,704),(1652,660),(1620,636),(1578,654),(1552,704),(1552,764),(1584,810),(1638,820),(1700,794),(1752,742),(1790,682),(1808,630)]+([(1815,588),(1812,552)] if f else []),a=.6,b=.22,ends=(40,190))
    R([(1036,512,6.5),(1096,514,4.8),(1160,528,3.6),(1216,554,2.6),(1262,596,1.3)]); R([(955,524,6),(942,556,4),(944,590,2.6),(934,624,1.2)]); R([(806,508,6),(764,500,4),(716,494,2.8),(668,496,1.2)]); R([(1118,516,3.6),(1148,542,2.4),(1158,572,1.1)]); R([(884,486,6),(872,520,4),(876,556,2.6),(862,592,1.2)])
    q=mw[840:1030,1700:1960]; q[:]=cv2.morphologyEx(q,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))                        # where roots part, the crotch is round
    word=mw.astype('float32')/255; del mw; word*=(yy>2*hyy(xx)+4); word=(blur(word,1.5)+.008*tooth); word=sm((word-.5)/.16+.5)
    paper=np.clip(U(hill,tree),0,1); paper=sm((blur(paper,1.1)+.006*tooth-.5)/.20+.5)
    # what is behind: a warm sheet, a lamp low behind the middle of the word, and the far edge of the paper's own thickness
    lx,ly=(xx-1960)/1250,(yy-1420)/430; lamp=np.exp(-(lx*lx+ly*ly)*.72); sheet=(.56+.72*lamp)*(1+.060*cl-.10*fib+.030*tooth); glow=sheet[...,None]*(V3(1.02,.57,.235)*(1-.7*lamp[...,None])+V3(1.12,.86,.52)*.7*lamp[...,None]); del hill,tree,im,lx,ly,sheet; glow=half(glow); word,paper,lamp=half(word),half(paper),half(lamp)
    # the black sheet: matte, with a tooth the moon finds from above, and lamplight leaking through its thin places
    nx,ny,nz=normals(tooth*.55+fib*3.2+cl*1.0); md=np.hypot(xx-MX,yy-MY); k=np.clip(.55-.55*ny-.35*nx,0,1.4)/(1+(md/1500)**2); del nx,ny,nz,yy,xx,tooth; md1=half(md); del md; fib,cl=half(fib),half(cl); sheet_c=V3(.040,.062,.078)[None,None]*(.55+1.35*k)[...,None]
    sheet_c=half(sheet_c); G0=V3(.34,.155,.065)*(.8+.5*lamp)[...,None]*(1+.06*cl)[...,None]
    # how far each bit of the cut is from the foot of the trunk, going only through the cut: the light takes that road
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    m=cv2.resize(word,(960,540),interpolation=cv2.INTER_AREA)>.30; m=m.astype('uint8'); cv2.line(m,(678,338),(696,354),1,2); m=m>0; id_=np.full(m.shape,-1); id_[m]=np.arange(m.sum()); I,J,D=[],[],[]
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
# ---------------------------------------------------------------- the raven
class Raven:
    """A raven of our own, built in depth: a body and head of rings, wings with an upper arm, a forearm and a hand, nine long finger feathers and nine inner ones on each, a wedge of tail, legs that reach and grip.
    It is posed and turned in space and only then drawn, in flat shapes, so a wing beats up and down as a wing does and grows short and long as it should. Units are centimetres of a real raven, near enough. In the body: x forward, y to the side nearer us, z up."""
    PX = 4.6                                                       # pixels to a centimetre on its branch
    WIDE = dict(el=-68.0, e1=-68.0, e2=-68.0, ex=0.0, tw=0.0, t2=0.0, pr=0.0, fi=0.0, ld=0.0)                                                    # both wings, folded
    # the sitting, by seconds of the ending. It looks along the branch; as the lamp catches it looks down at the light; it lifts its head, shakes its feathers out, turns to look at us sideways, and tips its head
    KEYS = dict(hp=((0, 2), (2.45, 2), (2.66, -19), (3.85, -17), (4.05, 5), (4.9, 3), (6.35, 3), (6.52, -6), (7.95, -5), (8.15, -2), (12, -2)),
                hy=((0, 8), (2.45, 8), (2.68, 16), (3.85, 14), (4.05, 4), (6.35, 4), (6.55, 34), (7.95, 34), (8.15, 26), (12, 26)),
                hr=((0, 0), (2.45, 0), (2.70, 5), (3.85, 5), (4.08, 0), (6.35, 0), (6.58, -7), (7.95, -7), (8.18, 9), (12, 9)),
                lid=((0, 0.34), (2.45, 0.34), (2.6, 0.18), (3.9, 0.30), (6.3, 0.36), (6.8, 0.46), (12, 0.46)))
    BLINK = ((1.15, .07, .03, .12), (3.90, .07, .03, .12), (4.98, .12, .26, .16), (6.38, .07, .03, .12), (8.02, .10, .10, .20))
    SHAKE = 5.10
    def __init__(s):
        from scipy.interpolate import PchipInterpolator as PC
        dt = 1 / 240; t = s.t = np.arange(-1.0, 11.0, dt); n = len(t); s.dt = dt; K = lambda k: PC([a for a, _ in k], [b for _, b in k])(np.clip(t, k[0][0], k[-1][0])); c = {k: K(v) for k, v in s.KEYS.items()}
        def spring(g, hz, z):                                        # something loose, hung on its goal: it follows late, goes a little past and settles
            w = 2 * math.pi * hz; p, v = float(g[0]), 0.0; o = np.empty(n)
            for i in range(n): v += (w * w * (g[i] - p) - 2 * z * w * v) * dt; p += v * dt; o[i] = p
            return o
        hp, hy, hr = spring(c['hp'], 5.2, 0.62), spring(c['hy'], 3.6, 0.72), spring(c['hr'], 3.4, 0.68); shake = np.exp(-((t - s.SHAKE) / 0.13) ** 2); q = 2 * math.pi * 8.5 * t; br = np.sin(2.1 * t)
        lid = np.maximum(c['lid'], np.maximum.reduce([sm((t - a) / b) * (1 - sm((t - a - b - h) / d)) for a, b, h, d in s.BLINK])); o = np.ones(n); up = s.PX / 3.75
        s.c = dict(x=0 * o, y=-57 * up * o, pit=37 * o, yaw=18 * o, rol=13 + 5 * shake * np.sin(q), hp=hp + 1.6 * np.sin(1.05 * t) + np.sin(2.1 * t + 0.6), hy=hy, hr=hr + 7 * shake * np.sin(q + 1), nx=14.3 * o, nz=6.0 + 0.28 * np.sin(2.1 * t + 0.7), fan=0.35 * shake, drp=0 * o, reach=o, size=o, pb=0 * o, hb=0 * o, twt=0 * o, lid=lid, br=br, shake=shake)
    def at(s, u):                                                   # everything about the pose at u
        i = min(max((u - s.t[0]) / s.dt, 0), len(s.t) - 1.001); j = int(i); r = i - j; A = {k: float(a[j] * (1 - r) + a[j + 1] * r) for k, a in s.c.items()}; A['w'] = {1: dict(s.WIDE), -1: dict(s.WIDE)}; A['tau'] = 2.0 + u; return A
    # ---- the bird in space ----
    @staticmethod
    def turn(pit, yaw, rol, pb=0.0):                                        # the body's own directions as they stand on the screen (right, down, towards us), in columns: forward, near side, up
        a, b, c = (math.radians(v) for v in (pit, yaw, rol)); X = np.array([1.0, 0, 0]); S = np.array([0, math.sin(c), math.cos(c)]); Z = np.array([0, -math.cos(c), math.sin(c)]); Y_ = np.array([[math.cos(b), 0, -math.sin(b)], [0, 1, 0], [math.sin(b), 0, math.cos(b)]]); R_ = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); e = math.radians(pb); B_ = np.array([[math.cos(e), math.sin(e), 0], [-math.sin(e), math.cos(e), 0], [0, 0, 1]]); return (R_ @ Y_ @ B_) @ np.stack([X, S, Z], 1)
    PRI = np.array([32.0, 37, 39.5, 39.5, 37, 33, 29.5, 27, 25])
    def wing(s, sg, w):                                             # the feathers of one wing, in the body's own space
        rad = math.radians; S, Z, X = np.array([0, sg, 0.0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0]); e = min(1.0, max(0.0, w['ex'])); mix = lambda f, x: f + (x - f) * e
        def fr(el, tw, p): el, tw, p = rad(el), rad(tw), rad(p); U = math.cos(el) * S + math.sin(el) * Z; N = -math.sin(el) * S + math.cos(el) * Z; V = -math.sin(p) * U + math.cos(p) * X; return math.cos(p) * U + math.sin(p) * X, math.cos(tw) * V + math.sin(tw) * N, -math.sin(tw) * V + math.cos(tw) * N
        F1, F2 = fr(w['e1'], w['tw'], w['pr']), fr(w['e2'], w['t2'], w['pr'] * 1.25); D = lambda F, a: math.cos(rad(a)) * F[0] - math.sin(rad(a)) * F[1]; Vd = lambda F, a: math.sin(rad(a)) * F[0] + math.cos(rad(a)) * F[1]; aH = mix(98, 10)
        A0 = np.array([7.2, sg * 4.6, 3.6]); E = A0 + 10.5 * D(F1, mix(82, 30)); Wr = E + mix(12.5, 15) * D(F1, mix(-60, -16)); T = Wr + 9 * D(F2, aH); R_ = []
        add = lambda b, F, a, l, w1, w2, bn, k: R_.append((b, D(F, a), Vd(F, a), F[2], l, w1, w2, bn, k)); mixF = lambda k: tuple((lambda q: q / (np.linalg.norm(q) + 1e-9))(F1[c] * (1 - k) + F2[c] * k) for c in range(3)); ld = -w['ld']; f = w['fi']
        for i in range(9): k = i / 8; add(T + (Wr - T) * k, F2, aH + mix(1.0 + 0.9 * i, -5 + (7.4 + 2.2 * f) * i), s.PRI[i] * mix(0.86, 1.0), 1.35, 2.75 + 0.10 * i, ld * (0.42 - 0.030 * i) + 0.10 * e, 0)
        for j in range(9): k = j / 8; b = Wr + (E - Wr) * min(1, k * 1.25) if k < 0.8 else E + (A0 - E) * (k - 0.8) * 2.6; add(b, mixF(max(0.0, 0.5 - k)), mix(98 - 0.8 * j, 84 + 2.0 * j), 24.5 - 0.7 * j, 2.3, 3.0, ld * 0.16 + 0.05 * e, 1)
        for i in range(5): k = i / 4; add(T + (Wr - T) * k, F2, aH + mix(1 + 1.5 * i, 2 + 15 * i), 15 - 0.6 * i, 1.7, 2.5, ld * 0.10, 2)
        for j in range(7): k = j / 6; b = Wr + (E - Wr) * min(1, k * 1.2) if k < 0.84 else E + (A0 - E) * 0.35; add(b, mixF(max(0.0, 0.4 - k)), mix(96 - j, 80 + 3 * j), 13.0, 2.4, 2.8, ld * 0.05, 3)
        for j in range(6): k = j / 5; b = Wr + (E - Wr) * min(1, k * 1.25) if k < 0.8 else E + (A0 - E) * (0.2 + (k - 0.8) * 2.4); add(b, F1, mix(94 - j, 74 + 5 * j), 8.0, 2.4, 2.7, 0.0, 4)
        Q = {k: np.array([r[i] for r in R_], float) for i, k in enumerate(('B', 'd', 'v', 'n', 'L', 'wl', 'wt', 'bend', 'kind'))}; Q['J'] = np.array((A0, E, Wr, T)); Q['V1'] = F1[1]; return Q
    SV = np.array([0, 0.10, 0.24, 0.40, 0.56, 0.70, 0.82, 0.91, 0.965, 1.0])
    PL = ((np.array([.5, .9, 1, 1, .96, .80, .70, .58, .36, .03]), np.array([.6, 1, 1.05, 1.02, .92, .62, .50, .42, .28, .03])), (np.array([.6, .9, 1, 1, 1, .98, .92, .76, .52, .06]), np.array([.6, .95, 1, 1, 1, 1, .95, .80, .55, .06])), (np.array([.7, .95, 1, .95, .82, .62, .42, .24, .12, .02]),) * 2)
    def blades(s, Q, R):                                            # feathers as outlines on the screen: the middle line and both edges
        S_ = s.SV[None, :, None]; b, d, v, n = (Q[k] @ R.T for k in ('B', 'd', 'v', 'n')); L_ = Q['L'][:, None, None]; mid = b[:, None] + d[:, None] * S_ * L_ + n[:, None] * (Q['bend'][:, None, None] * S_ ** 2 * L_) - v[:, None] * (0.05 * S_ ** 2 * L_)
        pl, pt = (np.stack([s.PL[0 if k == 0 else 2 if k == 6 else 1][c] for k in Q['kind']]) for c in (0, 1)); Q['m'], Q['l'], Q['t'], Q['N'], Q['VS'] = mid, mid + v[:, None] * (pl * Q['wl'][:, None])[..., None], mid - v[:, None] * (pt * Q['wt'][:, None])[..., None], n, v; return Q
    HEAD = ((-6.0, -.4, 1.3, 1.6, 1.6), (-4.8, -.3, 2.6, 2.8, 2.7), (-2.6, .0, 3.45, 3.5, 3.3), (-.2, .0, 3.7, 3.5, 3.4), (2.4, .0, 3.45, 3.3, 3.0), (4.4, -.1, 2.9, 2.8, 2.3), (6.0, -.2, 2.55, 2.4, 1.8))       # along the head: height of the middle, how far up, down and out
    BUP = ((4.0, 2.35, -.7, 1.75), (6.2, 2.55, -.75, 1.6), (8.4, 2.25, -.8, 1.35), (10.4, 1.5, -.85, 1.1), (12.2, .3, -1.05, .8), (13.4, -1.1, -1.6, .5), (13.9, -2.35, -2.75, .16)); BLO = ((4.0, -.6, -2.75, 1.6), (6.4, -.7, -2.65, 1.45), (8.8, -.78, -2.2, 1.15), (10.8, -.85, -1.65, .8), (12.3, -1.0, -1.25, .3))     # the beak: top, bottom, half as wide
    HACK = ((3.4, 0.0, -2.9, 5.4), (1.6, 1.4, -3.0, 6.4), (1.6, -1.4, -3.0, 6.4), (0.2, 2.2, -2.8, 6.6), (-1.0, 0.0, -3.2, 7.4), (-1.6, 2.4, -2.7, 6.6), (-1.6, -2.4, -2.7, 6.6), (-3.6, 1.2, -3.0, 7.4), (-3.6, -1.2, -3.0, 7.4))      # the shaggy feathers of its throat: where on the head, and how long
    BODY = ((-20, 1.6, 1.0, 1.0, 1.8), (-17, 1.2, 2.3, 2.3, 3.2), (-12, .5, 4.2, 4.2, 4.6), (-6, 0, 5.8, 6.2, 5.9), (0, 0, 6.7, 7.3, 6.6), (4.5, .3, 6.7, 7.3, 6.5), (8.5, .7, 5.9, 6.5, 5.7), (11.3, 1.0, 4.4, 4.9, 4.3), (12.9, 1.2, 2.4, 2.7, 2.4), (13.5, 1.3, .3, .3, .3))       # and the round of its chest
    @staticmethod
    def rest(A): return float(sm((A['tau'] + 0.9) / 0.9))                # 0 in the air, 1 on its feet
    def build(s, A):                                                # the whole pose on the screen, in centimetres from the middle of the body (right, down, towards us)
        Rb, Rh = s.turn(A['pit'], A['yaw'], A['rol'], A['pb']), s.turn(A['hp'], A['hy'], A['hr'], A['hb']); G = dict(Rb=Rb, Rh=Rh, A=A, W={}); unit = lambda q: q / (np.linalg.norm(q) + 1e-9)
        for sg in (1, -1): w = dict(A['w'][sg]); w['e1'] += 5 * A['shake'] * math.sin(53 * A['tau'] + sg); w['ex'] += 0.05 * A['shake']; Q = s.blades(s.wing(sg, w), Rb); Q['Js'] = Q['J'] @ Rb.T; Q['V1'] = Q['V1'] @ Rb.T; G['W'][sg] = Q
        hc = Rb @ np.array([A['nx'], 0, A['nz']]); br = 1 + 0.022 * A['br'] + 0.05 * A['shake']; rings = [(Rb @ np.array([x, 0, z]), Rb[:, 2] * u * br, Rb[:, 2] * dn * br, Rb[:, 1] * wd * br) for x, z, u, dn, wd in s.BODY]
        G['chest'] = rings; rings = [(Rb @ np.array([4.5, 0, 0.9]), Rb[:, 2] * 5.6 * br, Rb[:, 2] * 6.2 * br, Rb[:, 1] * 5.6 * br)]; p0, p3 = rings[0][0], hc + Rh @ np.array([-2.6, 0, -0.5]); f0, f1 = Rb[:, 0] * 11, unit(Rh[:, 0] + 0.9 * s.rest(A) * unit(hc - p0)) * 6
        for k in (0.2, 0.4, 0.6, 0.8, 1.0):                             # the neck: a curve from the chest to the head
            c = p0 * (2 * k ** 3 - 3 * k ** 2 + 1) + f0 * (k ** 3 - 2 * k ** 2 + k) + p3 * (-2 * k ** 3 + 3 * k ** 2) + f1 * (k ** 3 - k ** 2); tg = unit(p0 * (6 * k ** 2 - 6 * k) + f0 * (3 * k ** 2 - 4 * k + 1) + p3 * (6 * k - 6 * k ** 2) + f1 * (3 * k ** 2 - 2 * k)); sd = Rb[:, 1] * (1 - k) + Rh[:, 1] * k; sd = unit(sd - tg * (sd @ tg)); up = np.cross(tg, sd); up = up if up @ (Rb[:, 2] * (1 - k) + Rh[:, 2] * k) > 0 else -up; q = lambda a, b: a + (b - a) * k; rings.append((c, up * (q(5.9, 3.6) + 0.9 * math.sin(math.pi * k) * s.rest(A)), up * (q(6.4, 2.5) + (0.9 * math.sin(math.pi * k) - 0.5 * k) * s.rest(A)), sd * (q(5.6, 3.3) + 0.5 * math.sin(math.pi * k))))
        hs = s.HS; H_ = G['H'] = lambda x, y, z: hc + Rh @ (np.array([x, y, z]) * hs); up, sd = Rh[:, 2] * hs, Rh[:, 1] * hs; G['body'] = rings; G['head'] = [(H_(x, 0, z), up * u, up * dn, sd * wd) for x, z, u, dn, wd in s.HEAD]; G['bup'], G['blo'] = ([(H_(x, 0, (a + b) / 2), up * (a - b) / 2, up * (a - b) / 2, sd * wd) for x, a, b, wd in T_] for T_ in (s.BUP, s.BLO))
        f = A['fan']; dr = math.radians(A['drp'] + 3); R_ = []; ax_ = np.array([-math.cos(dr), 0, -math.sin(dr)]); at = math.radians(A['twt']); tw_ = lambda q: q * math.cos(at) + np.cross(ax_, q) * math.sin(at) + ax_ * (ax_ @ q) * (1 - math.cos(at))      # the tail can turn about its own length, as it does when a bird brakes                                                                    # the tail: a wedge of seven, opening to brake
        for i in (0, 6, 1, 5, 2, 4, 3): a = math.radians((i - 3) * (2.6 + 10.5 * f)); dd = np.array([-math.cos(a) * math.cos(dr), math.sin(a), -math.cos(a) * math.sin(dr)]); up = np.array([-math.sin(dr), 0, math.cos(dr)]); up = unit(up - dd * (up @ dd)); sd_ = np.cross(up, dd); ro = -0.30 * (i - 3) * (1 - min(1.0, f)); up = unit(up * math.cos(ro) - sd_ * math.sin(ro)); dd, up = tw_(dd), tw_(up); R_.append(([-17.5, (i - 3) * 0.55, 1.3 - 0.34 * abs(i - 3)], dd, np.cross(up, dd), up, 26 - 1.05 * abs(i - 3) ** 1.35, 2.35 + 0.5 * f, 2.35 + 0.5 * f, 0.05 + 0.004 * A['drp'], 5))
        G['tail'] = s.blades({k: np.array([r[i] for r in R_], float) for i, k in enumerate(('B', 'd', 'v', 'n', 'L', 'wl', 'wt', 'bend', 'kind'))}, Rb)
        R_ = []; dn = -Rh[:, 2]; bk_ = -Rb[:, 0]
        for x, y_, z, l in s.HACK: l = l * s.rest(A); q = 0.42 + 0.5 * (1 - s.rest(A)); dd = unit(dn * (1 - q) + bk_ * (q + 0.12) + Rh[:, 1] * 0.10 * y_); nn = unit(Rh[:, 1] * (1 if y_ >= 0 else -1) + 0.25 * Rh[:, 0]); nn = unit(nn - dd * (nn @ dd)); R_.append((H_(x, y_, z), dd, np.cross(nn, dd), nn, l * (1 + 0.25 * A['shake']), 1.25, 1.25, 0.05, 6))
        G['hack'] = s.blades({k: np.array([r[i] for r in R_], float) for i, k in enumerate(('B', 'd', 'v', 'n', 'L', 'wl', 'wt', 'bend', 'kind'))}, np.eye(3))
        # legs: tucked along the belly, then thrown forward with the claws open, then planted; the knee bends as the weight comes down
        G['legs'] = []; r = A['reach']
        for sg in (-1, 1):
            hip = Rb @ np.array([-1.5, 2.6 * sg, -4.6]); tuck = Rb @ np.array([-13.0, 2.2 * sg, -5.0]); out = Rb @ np.array([6.0 + 1.2 * sg, 3.0 * sg, -14.5]); foot = tuck * (1 - r) + out * r
            if A['tau'] > -0.10: g = float(sm((A['tau'] + 0.10) / 0.10)); foot = foot * (1 - g) + np.array([(-A['x']) / (s.PX * A['size']) + (2.6 if sg > 0 else -1.2), (-A['y']) / (s.PX * A['size']) - (0.0 if sg > 0 else 0.25), 2.4 * sg]) * g
            v = foot - hip; dl = np.linalg.norm(v); a, b = 6.6, 7.4; dl2 = min(dl, a + b - 0.05); h = math.sqrt(max(0.0, a * a - ((dl2 * dl2 + a * a - b * b) / (2 * dl2)) ** 2)); u = v / (dl + 1e-9); back = -Rb[:, 0] - u * (-Rb[:, 0] @ u); knee = hip + u * ((dl2 * dl2 + a * a - b * b) / (2 * dl2)) + unit(back) * h; G['legs'].append((hip, knee, foot, sg))
        return G
    HS = 1.10
    RT = np.random.default_rng(17).uniform(-0.10, 0.30, (40, 8))

    AN = np.linspace(0, 2 * math.pi, 41)
    def tube(s, ch, cam, D, sub=4):                                  # a chain of rings as one smooth skin: its normals and cover, softened so no facet shows
        c, u, dn, sd = (np.array([r[i] for r in ch]) for i in range(4)); k = np.linspace(0, len(ch) - 1, (len(ch) - 1) * sub + 1); i = np.minimum(k.astype(int), len(ch) - 2); f = (k - i)[:, None]
        def cr(P): p0, p1, p2, p3 = P[np.maximum(i - 1, 0)], P[i], P[i + 1], P[np.minimum(i + 2, len(ch) - 1)]; return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
        c, u, dn, sd = cr(c), cr(u), cr(dn), cr(sd); ca, sa = np.cos(s.AN)[None, :, None], np.sin(s.AN)[None, :, None]; V = c[:, None] + ca * sd[:, None] + np.where(sa > 0, sa * u[:, None], sa * dn[:, None]); Pp = cam(V); N = np.cross(V[1:, :-1] - V[:-1, :-1], V[:-1, 1:] - V[:-1, :-1]); mid = (V[1:, :-1] + V[:-1, 1:]) / 2 - (c[1:, None] + c[:-1, None]) / 2; N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9); N = N * np.sign((N * mid).sum(2, keepdims=True) + 1e-9)
        nb = np.full(D.shape[:2] + (3,), 128, 'uint8'); mk = np.zeros(D.shape[:2], 'uint8'); order = np.argwhere(N[..., 2] > -0.05); order = order[np.argsort((V[1:, :-1] + V[:-1, 1:])[order[:, 0], order[:, 1], 2])]
        for a, b in order: q = Pp[[a, a, a + 1, a + 1], [b, b + 1, b + 1, b]]; col = tuple(int(v) for v in N[a, b] * 127 + 128); cv2.fillConvexPoly(nb, q, col, cv2.LINE_8, 4); cv2.fillConvexPoly(mk, q, 255, cv2.LINE_8, 4)
        return nb, mk
    def paint(s, G, shape, cam, px, ink=0.0, seed=0):                # the pose into four layers: how it faces (two), how light the shape is, and a crisp line of light; tone 0 is empty. px: picture pixels to a centimetre
        D = np.zeros(shape + (4,), 'uint8'); RT = s.RT; w1 = max(1, int(round(0.16 * px))); enc = lambda n, tone, ed: (int(n[0] * 127 + 128), int(n[1] * 127 + 128), int(tone), int(ed)); unit = lambda q: q / (np.linalg.norm(q) + 1e-9)
        def feathers(Q, tones, order=None, far=False):
            Lp, Tp, Mp = cam(Q['l']), cam(Q['t']), cam(Q['m'])
            for i in (range(len(Q['L'])) if order is None else order):
                n = Q['N'][i]; n = n if n[2] > 0 else -n; v = Q['VS'][i]; k = int(Q['kind'][i]); tn = tones[k] * (0.72 if far else 1.0) * (1 + 0.07 * (i % 2)); a, b = unit(n + 0.20 * v), unit(n - 0.26 * v); outer = k in (0, 1, 5)
                cut = 10
                if ink > 0.02 and outer:                            # a loaded brush: the body of the stroke is solid, its end splits into bristles of uneven length
                    cut = 8 if k == 1 else 7; m_ = 7 if k == 0 else 6
                    for q in range(m_):
                        h = (q + 0.5) / m_ * 2 - 1; e = RT[i % 40, q] * (0.35 + ink) + (0.10 if abs(h) < 0.4 else 0.0); side = Q['l'][i] if h < 0 else Q['t'][i]; st_ = Q['m'][i] * (1 - abs(h)) + side * abs(h); base = st_[cut - 3:cut]; t0 = base[-1]; end = t0 + (Q['m'][i][-1] - Q['m'][i][cut - 1]) * (0.80 + 1.5 * e) + (t0 - Q['m'][i][cut - 1]) * 0.35; w_ = 0.30 * (Q['wl'][i] + Q['wt'][i]) / m_ * 2.0; pt = np.array([base[0], base[1], t0, (t0 + end) / 2 + 0.02 * (end - t0), end]); nv = Q['VS'][i]; ws = np.array([1.0, 1.0, 1.0, 0.72, 0.05])[:, None] * w_; cv2.fillPoly(D, [cam(np.concatenate([pt + nv * ws, (pt - nv * ws)[::-1]]))], enc(a if h < 0 else b, tn, 0), cv2.LINE_8, 4)
                cv2.fillPoly(D, [np.concatenate([Lp[i][:cut], Mp[i][:cut][::-1]])], enc(a, tn * 1.10, 0), cv2.LINE_8, 4); cv2.fillPoly(D, [np.concatenate([Mp[i][:cut], Tp[i][:cut][::-1]])], enc(b, tn * 0.92, 0), cv2.LINE_8, 4)
                cv2.polylines(D, [Tp[i][:cut]], False, enc(b, tn * 0.45, 0), w1, cv2.LINE_8, 4); cv2.polylines(D, [Lp[i][1:cut]], False, enc(a, tn * 1.2, 0 if far else (150 if outer else 90)), w1, cv2.LINE_8, 4)
        A = G['A']; tones = {0: 92, 1: 100, 2: 116, 3: 120, 4: 136, 5: 92, 6: 120}
        def wing(sg):
            Q = G['W'][sg]; far = sg < 0; k = Q['kind']; ids = lambda c: [i for i in range(len(k)) if k[i] == c]; top = Q['N'][12][2] > 0; pr, se = ids(0), ids(1); feathers(Q, tones, (se[::-1] + pr[::-1]) if not top else (pr + se), far); feathers(Q, tones, ids(2)[::-1] + ids(3)[::-1], far); feathers(Q, tones, ids(4)[::-1], far)
            J, V1 = Q['Js'], Q['V1']; path = [J[0]]; [path.extend([J[a] + (J[a + 1] - J[a]) * f for f in (0.33, 0.67, 1.0)]) for a in range(3)]; path = np.array(path); path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4; wd = np.array([3.6, 3.4, 3.1, 2.9, 2.7, 2.5, 2.3, 1.9, 1.5, 0.7])[:, None]; n = Q['N'][30]; n = n if n[2] > 0 else -n; V_ = V1[None] * wd; cv2.fillPoly(D, [cam(np.concatenate([path + 0.75 * V_, (path - V_)[::-1]]))], enc(unit(n + 0.35 * V1), 140 * (0.72 if far else 1), 0), cv2.LINE_8, 4); cv2.polylines(D, [cam(path + 0.75 * V_)], False, enc(unit(n + 0.6 * V1), 150 * (0.72 if far else 1), 60 if far else 190), w1, cv2.LINE_8, 4)
        def put(nb, mk, tone, sg_, edge=0):
            bl_ = max(0.6, sg_ * px); bx, by, bw, bh = cv2.boundingRect(mk); g_ = int(4 * bl_) + 2
            if not bw: return
            sl = (slice(max(0, by - g_), by + bh + g_), slice(max(0, bx - g_), bx + bw + g_)); nb, mk, D_ = nb[sl], mk[sl], D[sl]; m = cv2.GaussianBlur((mk > 0).astype('float32'), (0, 0), bl_) + 1e-3; q = cv2.GaussianBlur(nb.astype('float32') * (mk > 0)[..., None], (0, 0), bl_) / m[..., None]; on = mk > 0; D_[on, 0] = q[on, 0]; D_[on, 1] = q[on, 1]; D_[on, 2] = tone; D_[on, 3] = edge
        def legs(sgs):
            for hip, kn, ft, sg in G['legs']:
                if sg not in sgs or A['reach'] < 0.06: continue
                g = 0.7 if sg < 0 else 1.0; q = cam(np.array([hip, hip * 0.35 + kn * 0.65, kn, ft])); th = unit(kn - hip); pv = unit(np.array([-th[1], th[0], 0])); 
                fw = unit(G['Rb'][:, 0] * (1 - s.rest(A)) + np.array([1.0, 0.10, 0.15]) * s.rest(A)); open_ = A['reach'] * (1 - float(sm((A['tau'] + 0.05) / 0.1))); dn = unit(ft - kn)
                cv2.fillPoly(D, [cam(np.array([hip + pv * 3.1, hip * 0.4 + kn * 0.6 + pv * 1.9, kn + th * 0.8 + pv * 0.75, kn + th * 0.8 - pv * 0.75, hip * 0.4 + kn * 0.6 - pv * 1.9, hip - pv * 3.1]))], enc(unit(np.array([-0.2, -0.3, 0.9])), 96 * g, 0), cv2.LINE_8, 4); cv2.line(D, tuple(int(v) for v in q[2]), tuple(int(v) for v in q[3]), enc((-.3, -.2), 120 * g, 70), max(1, int(1.05 * px)), cv2.LINE_8, 4)
                if A['reach'] > 0.12:
                    for a_, l, x_ in ((-0.9, 3.6, -0.2), (math.pi, 3.0, -1.3), (-0.3, 4.4, 1.3), (0.35, 4.6, 2.9)):                          # each toe goes over the top of the branch and down its near side; the claw hooks under
                        p_ = np.array([ft, ft + np.array([x_ * 0.55, -0.25, 0.5]), ft + np.array([x_ * 0.95, 0.35, 1.3]), ft + np.array([x_ * 1.05, 1.25, 1.5])]); tip = ft + np.array([x_ * 1.05 - 0.4, 2.15, 1.1]); q_ = cam(p_)
                        for n_, w_ in ((0, 1.0), (1, 1.0), (2, 0.88)): cv2.line(D, tuple(int(v) for v in q_[n_]), tuple(int(v) for v in q_[n_ + 1]), enc((-.3, -.45) if n_ < 2 else (-.1, .1), (122 if n_ < 2 else 112) * g, 60 if n_ < 2 else 30), max(1, int(w_ * px)), cv2.LINE_8, 4)
                        cv2.fillPoly(D, [cam(np.array([p_[3] + np.array([-.42, 0, 0]), tip, p_[3] + np.array([.42, 0, 0])]))], enc((-.2, 0), 70 * g, 0), cv2.LINE_8, 4)
        back = G['Rb'][2, 2] > 0.25                                   # do we see its back?
        wing(-1); legs((-1,)); feathers(G['tail'], tones); nb, mk = s.tube(G['chest'], cam, D); put(nb, mk, 118, 0.55); nb, mk = s.tube(G['body'], cam, D); put(nb, mk, 118, 0.55); legs((1,)); wing(1)
        if G['W'][1]['Js'][2][2] < 0: put(nb, mk, 118, 0.55)
        # shoulder and head over the wing
        nb, mk = s.tube(G['body'], cam, D); front = mk.copy(); put(nb, front, 118, 0.55); s.rest(A) > 0.25 and feathers(G['hack'], tones); nb, mk = s.tube(G['head'], cam, D); put(nb, mk, 118, 0.5)
        for ch, tone, ed in (('blo', 84, 0), ('bup', 104, 0)): nb, mk = s.tube(G[ch], cam, D, 5); put(nb, mk, tone, 0.16, ed)
        H_ = G['H']; near = 1 if G['Rh'][2, 1] > 0 else -1; q = lambda *p: cam(np.array(p)); L_ = lambda pts, tone, ed, w: cv2.polylines(D, [q(*pts)], False, enc((-.2, -.5), tone, ed), max(1, int(w * px)), cv2.LINE_8, 4)
        L_([H_(x, near * 0.55 * wd, a - 0.10) for x, a, b, wd in s.BUP[1:]], 130, 120, 0.22); L_([H_(x, near * wd * 1.02, b) for x, a, b, wd in s.BUP[:-1]], 26, 0, 0.22)                                  # light along the ridge of the beak, and the line where it closes
        for x, z_, l, w_ in ((3.2, 1.75, 5.4, 0.75), (3.0, 0.75, 4.7, 0.70)): cv2.fillPoly(D, [q(H_(x - 1, near * 2.4, z_ - w_), H_(x + l * 0.6, near * 1.95, z_ - w_ * 0.75), H_(x + l, near * 1.62, z_ - 0.1), H_(x + l * 0.55, near * 1.8, z_ + w_ * 0.8), H_(x - 1, near * 2.3, z_ + w_))], enc((-.25, -.45), 112, 0), cv2.LINE_8, 4)       # the bristles over the base of the beak
        return D
    def eye(s, G, out, cam, px, dark):                                # one sharp eye: gold, cut off above by a brow that slopes to the beak
        H_ = G['H']; Rh = G['Rh']; lid = G['A']['lid']
        for sg in (-1, 1):
            nrm = Rh @ np.array([0.42, 0.90 * sg, 0.08]); fc = nrm[2]
            if fc < 0.16: continue
            c0 = H_(2.35, 3.02 * sg, 0.95); ex_ = Rh @ np.array([0.90, -0.42 * sg, 0]) * s.HS; ez = Rh @ np.array([0, 0, 1.0]) * s.HS; P = lambda pts: cam(np.array([c0 + ex_ * a + ez * b for a, b in pts])); ell = lambda cx, cy, rx, ry, n=30: [(cx + rx * math.cos(v), cy + ry * math.sin(v)) for v in np.linspace(0, 2 * math.pi, n, endpoint=False)]; fill = lambda im, pts, col: cv2.fillPoly(im, [P(pts)], col, cv2.LINE_AA, 4)
            sock = [(-2.05, -0.10), (-1.25, 1.02), (0.0, 1.30), (1.3, 0.72), (2.15, -0.42), (1.2, -0.98), (0.0, -1.22), (-1.2, -0.92)]; m = np.zeros(out.shape[:2], 'uint8'); fill(m, sock, 255); m = cv2.GaussianBlur(m, (0, 0), 0.10 * px).astype('float32') / 255; out[...] = out * (1 - m[..., None]) + V3(0.006, 0.008, 0.014) * m[..., None]
            top = lambda x: 1.18 - 0.16 * x - (2.25 * lid + 0.10) + 0.0 * x; bot = lambda x: -1.0 + 0.30 * x * x + 0.25 * max(0.0, lid - 0.45)      # the upper lid comes down straight, lower towards the beak
            xs = np.linspace(-1.55, 1.55, 17); lens = [(x, min(max(bot(x), min(top(x), 1.05 - 0.42 * x * x)), 1.05 - 0.42 * x * x)) for x in xs] + [(x, bot(x)) for x in xs[::-1]]; op = max(0.0, top(0) - bot(0))
            if op > 0.10:
                lm = np.zeros(out.shape[:2], 'uint8'); fill(lm, lens, 255); lm = lm.astype('float32') / 255; ir = np.zeros(out.shape[:2] + (3,), 'float32'); ir[:] = V3(0.62, 0.30, 0.05); g = np.zeros(out.shape[:2], 'uint8'); fill(g, ell(0.15, -0.45, 1.15, 0.75), 255); g = cv2.GaussianBlur(g, (0, 0), 0.22 * px).astype('float32')[..., None] / 255; ir = ir * (1 - g) + V3(1.15, 0.78, 0.26) * g; p = np.zeros(out.shape[:2], 'uint8'); fill(p, ell(0.22, 0.02, 0.56, 0.60), 255); p = p.astype('float32')[..., None] / 255; ir = ir * (1 - p) + V3(0.004, 0.005, 0.01) * p; h = np.zeros(out.shape[:2], 'uint8'); fill(h, ell(0.52, 0.12 if op > 1.1 else -0.12, 0.21, 0.21, 16), 255); h = h.astype('float32')[..., None] / 255; ir = ir * (1 - h) + V3(1.3, 1.3, 1.25) * h; out[...] = out * (1 - lm[..., None]) + ir * lm[..., None]
            ln = np.zeros(out.shape[:2], 'uint8'); lx_ = [(x, max(min(top(x), 1.05 - 0.42 * x * x), bot(x))) for x in xs]; cv2.polylines(ln, [P([(a, b + 0.10) for a, b in lx_])], False, 255, max(1, int(0.26 * px)), cv2.LINE_AA, 4); ln = ln.astype('float32')[..., None] / 255; out[...] = out * (1 - ln) + V3(0.10, 0.15, 0.21) * ln
            br = np.zeros(out.shape[:2], 'uint8'); fill(br, [(-2.3, 1.15), (-0.8, 1.95), (0.9, 1.60), (2.75, 0.30), (1.5, 0.82), (0.2, 1.28), (-1.1, 1.38)], 255); br = br.astype('float32')[..., None] / 255; out[...] = out * (1 - 0.85 * br) + V3(0.045, 0.070, 0.105) * 0.85 * br       # the brow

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
    # ---- the raven on its branch ----
    def perching(s): s.rv = Raven(); p = s.L[-1].perch; s.foot = s.w2x(p[0] * 2, p[1] * 2)
    PER = 330.0                                                       # how strongly near things loom: the eye is this many centimetres away
    def bird(s, fr, u):
        rv = s.rv; A = rv.at(u); z, tx, ty = s.view(u, 1.0); X, Y, k = (s.foot[0] + A['x'] + SEAT[0]) * z + tx, (s.foot[1] + A['y'] + SEAT[1]) * z + ty, rv.PX * z; G = rv.build(A); pj = lambda Q: Q[..., :2] / (1 - Q[..., 2:3] / s.PER)
        ext = pj(np.concatenate([G['W'][q]['m'][:9, -1] for q in (1, -1)] + [G['tail']['m'][:, -1], G['bup'][-1][0][None], G['legs'][0][2][None], G['legs'][1][2][None], [G['H'](x_, 0, 4.5) for x_ in (-5, 0, 5)], [r_[0] + r_[1] for r_ in G['chest']]])) * k; mg = 10 * k
        x0, y0, x1, y1 = max(0, int(X + ext[:, 0].min() - mg)), max(0, int(Y + ext[:, 1].min() - mg)), min(W, int(X + ext[:, 0].max() + mg)), min(H, int(Y + ext[:, 1].max() + mg)); ss = 3; hh, ww = y1 - y0, x1 - x0
        cam = lambda Q: np.round((pj(np.asarray(Q)) * k + (X - x0, Y - y0)) * ss * 16).astype('int32'); D = rv.paint(G, (hh * ss, ww * ss), cam, k * ss, 0.0); dx, dy = MOON[0] - (X - tx) / z, MOON[1] - (Y - ty) / z; dm = math.hypot(dx, dy) + 1e-3; near = min(1.0, dm / 170)
        acc = s.bird_light(D, G, rv, cam, k * ss, dx / dm * near, dy / dm * near - 0.8 * (1 - near), 0.40 + 0.60 * float(sm((dm - 150) / 170)), (ww, hh))
        roi = fr[y0:y1, x0:x1]; av = acc[..., 3]; wrap = cv2.resize(blur(cv2.resize(roi, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), 4), (ww, hh)); inn = np.clip(1 - blur(av, 4), 0, 1) * av; s.bcov = (y0, y1, x0, x1, av); roi *= 1 - acc[..., 3:]; roi += acc[..., :3] + wrap * (0.16 * inn)[..., None]      # the bright sky behind bleeds a little round its edge, as it does in a lens
    def bird_light(s, D, G, rv, cam, px, lx, ly, back, size):          # black, with the night sliding on it: two flat steps of sheen, and the moon along its edge
        al = (D[..., 2] > 0).astype('float32'); nx, ny = (D[..., :2].astype('float32') - 128).transpose(2, 0, 1) / 127; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.0, 1)); tn = D[..., 2].astype('float32') / 112; h = -0.36 * nx - 0.60 * ny + 0.71 * nz; st1, st2 = sm((h - 0.56) / 0.16), sm((h - 0.86) / 0.05); tq = np.clip(tn, 0, 1.4)
        c = V3(0.0085, 0.0120, 0.0200) * tq[..., None] + (st1 * tq ** 2)[..., None] * V3(0.013, 0.021, 0.036) + (st2 * tq ** 3)[..., None] * V3(0.020, 0.052, 0.072); low = np.clip(ny, 0, 1) ** 2 * nz; c += (0.014 * low)[..., None] * V3(1.0, 0.62, 0.34); face = np.clip(nx * lx + ny * ly, 0, 1); c += (back * 0.55 * face ** 1.5 * np.clip(1 - nz, 0, 1) ** 1.3)[..., None] * MOONC + (D[..., 3].astype('float32') / 255 * (0.45 + 0.55 * st1))[..., None] * V3(0.054, 0.094, 0.132)
        d_ = 0.36 * px; thin = np.clip(al - cv2.warpAffine(al, np.float32([[1, 0, -lx * d_], [0, 1, -ly * d_]]), (al.shape[1], al.shape[0])), 0, 1); c += (thin * back * 0.55)[..., None] * MOONC; c = np.ascontiguousarray(c.astype('float32')); ex, ey = (int(v) // 16 for v in cam(G['H'](2.35, 0, 0.95)[None])[0]); q = int(9 * px); x0, y0 = max(0, ex - q), max(0, ey - q); rv.eye(G, c[y0:ey + q, x0:ex + q], lambda Q: cam(Q) - np.array([x0 * 16, y0 * 16], 'int32'), px, al); return cv2.resize(np.dstack([c * al[..., None], al]).astype('float32'), size, interpolation=cv2.INTER_AREA)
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
        w = D['word']; inner = off(w, DEEP * 4.5 + sx * .5 * DEEP, DEEP * 6 + sy * .5 * DEEP) * w; edge = np.clip(w - inner, 0, 1)[..., None]; cast = np.clip(blur(off(w, DEEP * 10 + sx * DEEP, DEEP * 13 + sy * DEEP), 6 * DEEP), 0, 1); gl = (D['glow'] * (.42 + .58 * cast)[..., None] * (1 - edge) + D['G0'] * edge) * L[..., None]; hot = np.exp(-((q - .10) / .16) ** 2) * on; gl += (hot * .30)[..., None] * (1 - edge) * V3(1.0, .80, .48)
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
