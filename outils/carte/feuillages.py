"""Babi Libre — planche de feuillages (4096²) composée à partir de feuilles photographiées (Poly Haven, CC0).
usage : feuillages.py <dossier des cartes *_diff/_alpha> <sortie.webp>"""
import sys, math, numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as nd
M, SORTIE = sys.argv[1], sys.argv[2]; rg = np.random.default_rng(225); Q = 1024; U = rg.uniform
def lit(n, d, a):
    c = Image.open(f'{M}/{n}.{d}.png').convert('RGB'); m = Image.open(f'{M}/{n}.{a}.png').convert('L').resize(c.size); return np.dstack([np.asarray(c), np.asarray(m)])
def sprites(n, d, a, mini=2500, sauf=()):
    I = lit(n, d, a); l, k = nd.label(I[..., 3] > 110); R = []
    for i, s in enumerate(nd.find_objects(l)):
        if s is None: continue
        ok = l[s] == i+1; 
        if ok.sum() < mini: continue
        c = I[s].copy(); c[..., 3] = np.where(nd.binary_dilation(ok, iterations=2), c[..., 3], 0); c[c[..., 3] < 20, :3] = 0; R.append((ok.sum(), s, Image.fromarray(c)))
    R.sort(key=lambda r: -r[0]); return [r[2] for i, r in enumerate(R) if i not in sauf]
def tourne(L, ang): return [s.rotate(a, expand=True, resample=Image.BICUBIC) for s, a in zip(L, ang)]
def teinte(s, k, sat=1., lum=1.):
    a = np.asarray(s).astype(np.float32); g = a[..., :3].mean(-1, keepdims=True); a[..., :3] = np.clip((g+(a[..., :3]-g)*sat)*np.array(k)*lum, 0, 255); return Image.fromarray(a.astype(np.uint8))
def neuf(w=Q, h=Q): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def pose(C, s, x, y, ang, L, larg=1.):
    """pose une feuille : pied en (x, y), pointe vers ang (0 = haut, sens horaire), longueur L"""
    k = L/s.height; w, h = max(2, int(s.width*k*larg)), max(2, int(L)); t = s.resize((w, h), Image.LANCZOS); R = int(math.hypot(w, h))+2; T = Image.new('RGBA', (2*R, 2*R), (0, 0, 0, 0)); T.paste(t, (R-w//2, R-h)); T = T.rotate(-math.degrees(ang), resample=Image.BICUBIC); C.alpha_composite(T.crop((max(0, R-int(x)), max(0, R-int(y)), min(2*R, R-int(x)+C.width), min(2*R, R-int(y)+C.height))), (max(0, int(x)-R), max(0, int(y)-R)))
def tige(C, pts, w, c): ImageDraw.Draw(C).line([tuple(p) for p in pts], fill=c, width=w, joint='curve')
ile = sprites('island_tree_01', 'leaves_diff', 'leaves_alpha', 6000); pac = sprites('pachira_aquatica_01', 'leaves_diff', 'leaves_alpha', 9000)[:3]; jac = sprites('jacaranda_tree', 'leaves_diff', 'leaves_alpha', 4000); sh1 = sprites('shrub_01', 'Diffuse', 'Alpha', 1500); ant = sprites('anthurium_botany_01', 'Diffuse', 'Alpha', 9000); ber = sprites('grass_bermuda_01', 'Diffuse', 'Alpha', 700); fou = sprites('fern_02', 'Diffuse', 'Alpha', 5000); gm = lit('grass_medium_01', 'Diffuse', 'Alpha')
print(len(ile), len(pac), len(jac), len(sh1), len(ant), len(ber), len(fou), [s.size for s in jac], [s.size for s in ant])
def net(s, k=1): # rogne le liseré clair des découpes
    a = np.asarray(s).copy(); m = nd.binary_erosion(a[..., 3] > 100, iterations=k); a[..., 3] = np.where(m, a[..., 3], 0); return Image.fromarray(a)
ber = [net(s) for i, s in enumerate(ber) if s.width > s.height*.12]; f0 = np.asarray(sh1[2]).copy(); h0, w0 = f0.shape[:2]; f0[int(h0*.80):, :, 3] = 0; yy0, xx0 = np.mgrid[0:h0, 0:w0]; f0[(xx0 < w0*.17) & (yy0 > h0*.5), 3] = 0; f0 = Image.fromarray(f0); f0 = f0.crop(f0.getbbox()); large = [f0]+[s.resize((int(s.width*1.5), s.height)) for s in ile[:3]]
if len(sys.argv) > 3: # planche de contrôle des feuilles isolées
    P = Image.new('RGB', (1500, 1100), (90, 90, 120)); y = 0
    for L in (ile, pac, jac, sh1, ant, ber, fou):
        x = 0
        for s in L[:12]: t = s.copy(); t.thumbnail((120, 150)); P.paste(t, (x, y), t); x += 125
        y += 155
    P.save(sys.argv[3])
def droit(L): # met le pied en bas d’après la largeur du pétiole : l’extrémité la plus fine
    return L
def grappe(feuilles, n, L, larg, cols, bord=Q, r0=.10, tombe=.35, br=(70, 58, 40, 255)):
    """bouquet de feuilles : quelques rameaux partant du centre, feuilles en rosette au bout ; les plus sombres au fond"""
    C = neuf(); c = bord/2; pieds = []
    for i in range(n): a = i/n*2*math.pi+U(-.3, .3); r = bord*(r0+U(.02, .10)*(i % 3)); pieds.append((c+math.sin(a)*r, c-math.cos(a)*r, a))
    for x, y, a in pieds: tige(C, [(c, c), ((c+x)/2+U(-12, 12), (c+y)/2+U(-12, 12)), (x, y)], 4, br)
    for couche in range(3):
        lum = [.62, .84, 1.08][couche]
        for x, y, a in pieds:
            m = 7 if couche < 2 else 5
            for j in range(m): b = a+(j-(m-1)/2)*(.62 if couche < 2 else .8)+U(-.25, .25); b += tombe*math.sin(b)*.5; l = L*U(.75, 1.12)*(1 if couche < 2 else .8); s = feuilles[rg.integers(len(feuilles))]; k = cols[rg.integers(len(cols))]; pose(C, teinte(s, k, 1., lum*U(.88, 1.12)), x+U(-6, 6), y+U(-6, 6), b, min(l, (bord/2-6-abs(x-c)*abs(math.sin(b))-abs(y-c)*abs(math.cos(b))) if 0 else l), larg)
    return borne(C)
def borne(C, m=5): # rien ne touche le bord de la case
    a = np.asarray(C).copy(); a[:m, :, 3] = 0; a[-m:, :, 3] = 0; a[:, :m, 3] = 0; a[:, -m:, 3] = 0; return Image.fromarray(a)
def ramure(feuilles, n, L, larg, cols, m=7, R0=.44, br=(74, 62, 44, 255), roug=0.):
    """extrémité de branche : n rosettes de petites feuilles à leur vraie taille, semées dans une tache irrégulière, du fond sombre vers la lumière ; des jours entre elles"""
    C = neuf(); c = Q/2; P = []; ph = U(0, 6.28, 3)
    while len(P) < n:
        a = U(0, 2*math.pi); bo = 1+.16*math.sin(a*2+ph[0])+.12*math.sin(a*3+ph[1])+.08*math.sin(a*7+ph[2]); r = Q*R0*bo*math.sqrt(U(0, 1)); x, y = c+math.sin(a)*r, c-math.cos(a)*r
        if all(math.hypot(x-p[0], y-p[1]) > L*.62*(.55 if len(P) > n*.6 else 1) for p in P[-14:]) and L*1.05 < x < Q-L*1.05 and L*1.05 < y < Q-L*1.05: P.append((x, y, a, r))
    mt = [(c+math.sin(a)*Q*.17, c-math.cos(a)*Q*.17, a) for a in np.arange(5)*1.2566+U(-.3, .3, 5)]
    for x, y, a in mt: tige(C, [(c, c), (x, y)], 9, br)
    for x, y, a, r in P: q = min(mt, key=lambda t: math.hypot(t[0]-x, t[1]-y)); tige(C, [(q[0], q[1]), ((q[0]+x)/2+U(-14, 14), (q[1]+y)/2+U(-14, 14)), (x, y)], 4, br)
    for i, (x, y, a, r) in enumerate(P):
        t = i/n; lum = .56+.56*t; jeune = U(0, 1) < roug
        for j in range(m):
            b = a+j/m*2*math.pi*(.86)+U(-.3, .3); s = feuilles[rg.integers(len(feuilles))]; k = (1.25, .80, .52) if jeune else cols[rg.integers(len(cols))]; pose(C, teinte(s, k, .92, lum*U(.80, 1.18)), x+U(-5, 5), y+U(-5, 5), b, L*U(.70, 1.12), larg*U(.85, 1.1))
    return borne(C)
V = [(.66, .84, .50), (.58, .78, .46), (.76, .90, .54), (.70, .80, .44)]; A = {}
A[0, 0] = ramure(ile, 46, 118, .62, V)
A[1, 0] = ramure(ile, 44, 116, .62, V, roug=.16)
A[2, 0] = ramure(pac+ile, 74, 84, .92, [(.78, .92, .66), (.68, .85, .56), (.84, .92, .60)], 6)
jd = tourne(jac, [90, 90, -90][:len(jac)]) if len(jac) >= 3 else jac
def plumes(fleurs):
    C = neuf(); c = Q/2
    for couche in range(3):
        for i in range(17): a = i/17*4*math.pi+couche*.35+U(-.2, .2); r = U(8, 190); s = jd[rg.integers(len(jd))]; pose(C, teinte(s, (.88, 1.02, .62), 1.25, [.62, .85, 1.05][couche]), c+math.sin(a)*r, c-math.cos(a)*r, a+U(-.5, .5), U(215, 300), U(.8, 1.05))
    if fleurs:
        pe = [teinte(Image.fromarray(np.dstack([np.repeat(np.asarray(s.convert('L'))[..., None], 3, -1), np.asarray(s)[..., 3]])), (1, 1, 1)) for s in large]
        for i in range(150):
            a = U(0, 2*math.pi); r = math.sqrt(U(0, 1))*400; x, y = c+math.sin(a)*r, c-math.cos(a)*r; lum = U(.8, 1.35); k = (1.9, .26, .10) if U(0, 1) < .8 else (2., .62, .14)
            for j in range(5): pose(C, teinte(pe[rg.integers(len(pe))], k, 1., lum*U(.85, 1.1)), x, y, a+j*1.257+U(-.2, .2), U(26, 38), .8)
    return borne(C)
A[3, 0] = plumes(0); A[0, 1] = plumes(1)
pet = large; A[1, 1] = ramure(pet, 90, 72, .85, [(.62, .90, .42), (.52, .80, .36), (.78, 1., .46)], 6)
def bougain():
    C = ramure(pet, 70, 70, .8, [(.55, .80, .38), (.66, .90, .44)], 6); c = Q/2; pe = [Image.fromarray(np.dstack([np.repeat(np.asarray(s.convert('L'))[..., None], 3, -1), np.asarray(s)[..., 3]])) for s in pet]
    for i in range(330):
        a = U(0, 2*math.pi); r = math.sqrt(U(0, 1))*425; x, y = c+math.sin(a)*r, c-math.cos(a)*r; lum = U(.75, 1.3)
        for j in range(3): pose(C, teinte(pe[rg.integers(len(pe))], (1.45, .22, .95), 1., lum), x, y, a+j*2.09+U(-.25, .25), U(28, 42), .95)
    return borne(C)
A[2, 1] = bougain()
def touffe():
    C = neuf()
    for i in range(26): s = ber[rg.integers(len(ber))]; pose(C, teinte(s, [(.95, 1.05, .6), (.8, .95, .5), (1.1, 1.02, .66)][i % 3], 1.1, U(.8, 1.25)), U(220, 800), Q-16, U(-.35, .35), U(340, 860)*(.6+.4*math.sin(i)), 1.)
    a = np.asarray(C).copy(); a[:5, :, 3] = 0; a[:, :5, 3] = 0; a[:, -5:, 3] = 0; return Image.fromarray(a)
A[3, 1] = touffe()
def palme(dense, irr, vert, larg):
    """palme pennée : rachis horizontal, folioles longues et étroites des deux côtés"""
    W, H = Q*4, Q*2; larg *= 2; C = neuf(W, H); D = ImageDraw.Draw(C); y0 = H/2; n = dense
    for couche in range(2):
        for i in range(n):
            t = (i+.5)/n; x = 120+t*(W-300)
            for co in (-1, 1):
                l = H*.47*math.sin(math.pi*min(1, .16+t*.92))**.62*U(.86, 1.05); a = (.42+.75*t)+U(-irr, irr); ex, ey = x+math.sin(a)*l*.62, y0+co*math.cos(a)*l*.98; ey = min(H-28, max(28, ey)); mx, my = (x+ex)/2-U(0, 28), (y0+ey)/2+co*U(8, 40); w = larg*U(.8, 1.15); k = U(.72, 1.12)*(.7 if couche == 0 else 1.); jaune = U(0, 1) < .07; g = np.array([.92, .80, .42] if jaune else vert)*k; P0, P1, P2 = np.array([x, y0]), np.array([mx, my]), np.array([ex, ey]); av = None
                for q in range(13):
                    u = q/12; p = P0*(1-u)**2+2*P1*u*(1-u)+P2*u*u; d = 2*(P1-P0)*(1-u)+2*(P2-P1)*u; d = np.array([-d[1], d[0]])/(np.hypot(*d)+1e-6)*w*(math.sin(math.pi*min(1, u*.92+.10)))**.7
                    if av is not None:
                        s = (150+40*u); D.polygon([tuple(av[0]), tuple(p+d), tuple(p), tuple(av[2])], fill=tuple(int(min(255, v*s*1.12)) for v in g)+(255,)); D.polygon([tuple(av[2]), tuple(p), tuple(p-d), tuple(av[1])], fill=tuple(int(min(255, v*s*.86)) for v in g)+(255,))
                    av = (p+d, p-d, p)
    for i in range(40): t = i/40*.93; D.line([(40+t*(W-240), y0), (40+(t+1/38)*(W-240), y0)], fill=(int(150-30*t), int(140-10*t), 72, 255), width=int(48*(1-t)+10))
    a = np.asarray(C.resize((Q*2, Q), Image.LANCZOS)).astype(np.float32); b = nd.gaussian_filter(rg.normal(0, 1, (Q, Q*2)), 1.2); a[..., :3] *= (1+b*.16)[..., None]; return borne(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
A[0, 2] = palme(74, .05, (.60, .74, .30), 9.5); A[2, 2] = palme(96, .20, (.44, .62, .26), 9.)
def banane():
    s = ant[0]; s = s if s.width > s.height else s.rotate(90, expand=True); a = teinte(s, (1.02, 1.35, .72), 1.2, 1.35); I = np.asarray(a.resize((960, 330), Image.LANCZOS)).copy(); al = np.zeros((330, 960), bool); xs = np.arange(960)/959; larg = 158*np.clip(np.sin(np.pi*np.clip(xs**.9, 0, 1)), 0, 1)**.5; yy = np.abs(np.arange(330)-165)[:, None]; al = yy < larg[None, :]
    base = np.asarray(ant[0].convert('RGB')).reshape(-1, 3); col = np.array([92, 128, 46], np.float32); nr = np.sin((np.arange(960)[None, :]-yy*.35)*.55)*.05; bru = nd.gaussian_filter(rg.normal(0, 1, (330, 960)), 5)*.55+nd.gaussian_filter(rg.normal(0, 1, (330, 960)), 1)*.10; sec = np.clip((yy/(larg[None, :]+1)-.93)*14, 0, 1)*.7
    c = col*(1+nr+bru)[..., None]*(1.08-.22*(yy/165))[..., None]; c = c*(1-sec[..., None])+np.array([128, 98, 52])*sec[..., None]; c[yy[:, 0] < 5] = (176, 178, 104); O = np.zeros((330, 960, 4), np.float32); O[..., :3] = c; O[..., 3] = al*255
    for i in range(26):
        x = U(70, 900); co = 1 if U(0, 1) < .5 else -1; w = U(2, 9); p = U(.2, .92)
        for r in range(int(165*(1-p)), 165): xx = int(x-r*.35); ww = w*(r-165*(1-p))/165+1; O[165+co*r if 0 <= 165+co*r < 330 else 0, max(0, int(xx-ww)):int(xx+ww), 3] = 0
    C = neuf(1024, 512); C.paste(Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)), (30, 91)); D = ImageDraw.Draw(C); D.line([(4, 256), (60, 256)], fill=(150, 160, 86, 255), width=16); return borne(C.resize((Q*2, Q), Image.BICUBIC), 3)
A[0, 3] = banane()
def ecorce(f, palmier):
    I = np.asarray(Image.open(f).convert('RGB').resize((Q, Q), Image.LANCZOS)).astype(np.float32); m = I.mean((0, 1)); I = I/m*np.array([116, 104, 88])
    if palmier: # cicatrices annulaires des palmes
        y = np.arange(Q)/Q; an = np.zeros(Q); n = 18
        for i in range(n): d = np.abs((y*n-i-.5)); an += np.exp(-(d*7)**2)
        w = nd.gaussian_filter(rg.normal(0, 1, (Q, Q)), (6, 80)); w = (w/w.std()*8).astype(int); Y = np.clip(np.arange(Q)[:, None]+w, 0, Q-1); I = I*.55+I.mean((0, 1))*.55; I *= (1-.24*an[Y])[..., None]; I = I*np.array([1.18, 1.16, 1.10])
    return Image.fromarray(np.dstack([np.clip(I, 0, 255), np.full((Q, Q), 255)]).astype(np.uint8))
A[2, 3] = ecorce(M+'/tree_small_02.branch_diff.png', 0); A[3, 3] = ecorce(M+'/tree_small_02.branch_diff.png', 1)
F = Image.new('RGBA', (Q*4, Q*4), (0, 0, 0, 0))
for (x, y), im in A.items(): # la couleur déborde sous la transparence : pas de liseré sombre au loin
    a = np.asarray(im).astype(np.float32); al = a[..., 3:]/255; c = a[..., :3]*al; w = al.copy(); r, rw = c.copy(), w.copy()
    for s in (3, 10, 30, 90): cc = nd.gaussian_filter(c, (s, s, 0)); ww = nd.gaussian_filter(w, (s, s, 0)); k = rw < .9; f = np.where(ww > 1e-4, cc/np.maximum(ww, 1e-4), 0); r = np.where(k, r+f*(1-rw)*np.minimum(1, ww*40), r); rw = np.where(k, rw+(1-rw)*np.minimum(1, ww*40), rw)
    o = np.dstack([np.clip(r/np.maximum(rw, 1e-3), 0, 255), a[..., 3]]).astype(np.uint8); F.paste(Image.fromarray(o), (x*Q, y*Q))
F.save(SORTIE, quality=84, method=5, exact=True); import os; print(os.path.getsize(SORTIE)); fond = Image.new('RGB', F.size, (150, 170, 200)); fond.paste(F, (0, 0), F); fond.resize((1200, 1200)).save(SORTIE.rsplit('/', 1)[0]+'/_f.jpg', quality=88)
