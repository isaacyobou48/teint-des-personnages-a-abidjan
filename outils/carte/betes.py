#!/usr/bin/env python3
"""Babi Libre — les vraies bêtes : prépare les animaux numérisés (et la chèvre et le mouton sculptés ici) pour le jeu.
Usage : betes.py <dossier des maillages bruts> <dossier de sortie babi-libre/assets/betes> [espèces…]
Chaque animal sort en deux finesses, avec une peau cuite (couleur, relief, brillance) et des poids d’articulation doux :
les pattes plient au coude, au genou et au boulet, le cou descend jusqu’à l’herbe, la queue bat. Repère : +z devant, y en haut, mètres."""
import json, base64, os, sys, io
import numpy as np, xatlas, fast_simplification as fs
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import distance_transform_edt, map_coordinates
from PIL import Image

BR, SO = sys.argv[1], sys.argv[2]
nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mix = lambda a, b, t: a+(b-a)*t

# ---------------------------------------------------------------- lecture des scans
def brut(k, noms=None):
    P, C, I, M, n = [], [], [], [], 0
    for o in json.load(open(f'{BR}/{k}/g.json')):
        if noms and o['n'] not in noms: continue
        f = lambda a, t: np.frombuffer(base64.b64decode(o[a]), t)
        p, uv, i = f('p', 'f4').reshape(-1, 3).astype(float), f('uv', 'f4').reshape(-1, 2).astype(float), f('i', 'u4').reshape(-1, 3).astype(int)
        im = np.asarray(Image.open(f"{BR}/{k}/{o['map']}.png").convert('RGBA')).astype(np.float32)/255 if o['map'] >= 0 else None
        P.append(p); C.append(uv); I.append(i+n); M.append((n, n+len(p), im)); n += len(p)
    return np.concatenate(P), np.concatenate(C), np.concatenate(I), M

def lire(im, uv):
    h, w = im.shape[:2]; u = uv%1; c = np.stack([u[:, 1]*h-.5, u[:, 0]*w-.5]); return np.stack([map_coordinates(im[..., j], c, order=1, mode='wrap') for j in range(im.shape[2])], 1)

def soude(P, F, eps):
    q = np.round(P/eps).astype(np.int64); _, a, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return P[a], F, inv

def morceaux(n, F):
    g = coo_matrix((np.ones(len(F)*3), (F[:, [0, 1, 2]].ravel(), F[:, [1, 2, 0]].ravel())), shape=(n, n)); return connected_components(g, directed=False)

def garde(P, F, seuil=.02):
    """ne garde que les vrais morceaux de l’animal"""
    k, l = morceaux(len(P), F); t = np.bincount(l[F[:, 0]], minlength=k); ok = t > seuil*len(F); F = F[ok[l[F[:, 0]]]]; u, inv = np.unique(F, return_inverse=True); return u, inv.reshape(-1, 3)

def normales(P, F):
    n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, F[:, i], n)
    return nrm(N)

def nuage(P, F, uv, M, n):
    """des millions de points sur la peau d’origine : position, normale, couleur"""
    a = np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1); r = np.random.default_rng(3); t = r.choice(len(F), n, p=a/a.sum()); u, v = r.random(n), r.random(n); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]; w = np.stack([1-u-v, u, v], 1)
    Ps, Fs, inv = soude(P, F, 1e-5*np.ptp(P, 0).max()); N = normales(Ps, Fs)[inv]
    p = (P[F[t]]*w[..., None]).sum(1); nn = nrm((N[F[t]]*w[..., None]).sum(1)); q = (uv[F[t]]*w[..., None]).sum(1); c = np.zeros((n, 3), np.float32)
    for a0, b0, im in M:
        s = (F[t, 0] >= a0) & (F[t, 0] < b0)
        if s.any() and im is not None: c[s] = lire(im, q[s])[:, :3]
    return p, nn, c

# ---------------------------------------------------------------- chair sculptée (chèvre, mouton)
def bruit(p, g=11):
    """bruit de valeur 3D lissé, déterministe"""
    i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = ((i[..., 0]+a)*374761393+(i[..., 1]+b)*668265263+(i[..., 2]+c)*1274126177+g*974711) & 0x7fffffff; h = ((h ^ (h >> 13))*1274126177) & 0x7fffffff; h = ((h ^ (h >> 16)) & 0xffff)/65535.
                o = o+h*(f[..., 0] if a else 1-f[..., 0])*(f[..., 1] if b else 1-f[..., 1])*(f[..., 2] if c else 1-f[..., 2])
    return o

class Chair:
    def __init__(s): s.P = []
    def cone(s, a, b, ra, rb, k=.03): s.P.append(('c', np.array(a, 'f4'), np.array(b, 'f4'), ra, rb, k)); return s
    def oeuf(s, c, r, k=.03, R=None): s.P.append(('o', np.array(c, 'f4'), np.array(r, 'f4'), R, 0, k)); return s
    def f(s, p):
        d = np.full(p.shape[:-1], 1e3, 'f4')
        for t, a, b, ra, rb, k in s.P:
            if t == 'c':
                ab = b-a; h = np.clip(((p-a)@ab)/(ab@ab), 0, 1); q = np.linalg.norm(p-a-h[..., None]*ab, axis=-1)-(ra+(rb-ra)*h)
            else:
                x = p-a; x = x@ra if ra is not None else x; u = np.linalg.norm(x/b, axis=-1); v = np.linalg.norm(x/(b*b), axis=-1); q = np.where(v < 1e-6, -b.min(), u*(u-1)/np.maximum(v, 1e-6))
            h = np.maximum(k-np.abs(d-q), 0)/k; d = np.minimum(d, q)-h*h*k*.25
        return d
def base(x, y=(0, 1, 0)):
    """repère dont le premier axe suit x : pour coucher une oreille"""
    x = nrm(np.array(x, float)); y = np.array(y, float); z = nrm(np.cross(x, y)); y = np.cross(z, x); return np.stack([x, y, z], 1).astype('f4')

def sculpte(C, lo, hi, c):
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b, c, dtype='f4') for a, b in zip(lo, hi)]; D = np.empty([len(a) for a in ax], 'f4')
    for i, x in enumerate(ax[0]):
        g = np.stack(np.meshgrid([abs(x)], ax[1], ax[2], indexing='ij'), -1)[0]; D[i] = C.f(g.astype('f4'))
    V, F, N, _ = marching_cubes(D, 0, spacing=(c, c, c)); V = V+np.array(lo); return V, F

# ---------------------------------------------------------------- articulations
def poids(P, F, R):
    """poids harmoniques : la chaleur part des pieds, le ventre reste froid ; ce qui est entre les deux plie en douceur"""
    n = len(P); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); w = 1/np.maximum(np.linalg.norm(P[e[:, 0]]-P[e[:, 1]], axis=1), 1e-4); A = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); L = (diags(np.asarray(A.sum(1)).ravel()+1e-7)-A).tocsr()
    def chaleur(un, zero):
        zero = zero & ~un; fixe = un | zero; libre = np.where(~fixe)[0]; x = un.astype(float)
        if len(libre): B = L[libre]; x[libre] = spsolve(B[:, libre].tocsc(), -B[:, np.where(fixe)[0]]@x[fixe])
        return np.clip(x, 0, 1)
    X, Y, Z = P.T; W = np.zeros((n, 4)); Q = R.get('queue'); qu = Q['w'](X, Y, Z) > .001 if Q else np.zeros(n, bool)
    if 'av' in R:
        zm = R['zm'] if 'zm' in R else (R['av'][0][1]+R['ar'][0][1])/2; best = np.zeros(n)
        for i in range(4 if 'ar' in R else 2):
            j = R['av'] if i < 2 else R['ar']; r = i//2; cote = X > 0 if i%2 == 0 else X <= 0; un = cote & ((Z > zm) == (i < 2)) & (Y < R['bas'][r]) & ~qu
            h = sm(.04, .92, chaleur(un, (Y > R['haut'][r]) | (abs(Z-j[0][1]) > R['ecart'][r]) | (~cote & (abs(X) > .004)) | qu)); m = h > best; best[m] = h[m]; W[m, 0] = h[m]; W[m, 1] = i
    if 'cou' in R: t, c = R['cou']; W[:, 2] = chaleur(t(X, Y, Z), ~c(X, Y, Z)); W[:, 0] *= 1-sm(.35, .8, W[:, 2])
    if Q: W[:, 3] = Q['w'](X, Y, Z)
    return W

# ---------------------------------------------------------------- cuisson de la peau
def cuit(V, uv, F, T, src, arbre, N):
    """position de chaque pixel de la peau → couleur, relief et brillance lus sur l’original"""
    pos = np.zeros((T, T, 3)); nn = np.zeros((T, T, 3)); tt = np.zeros((T, T, 3)); ok = np.zeros((T, T), bool); q = uv*T
    for f in F:
        a, b, c = q[f]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)-1).astype(int).clip(0); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)+1).astype(int); x1, y1 = min(x1, T), min(y1, T); d = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); u = ((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/d; v = ((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/d; e = .75/max(abs(d)**.5, 1); s = (u >= -e) & (v >= -e) & (u+v <= 1+e); s &= ~ok[y0:y1, x0:x1] | ((u >= 0) & (v >= 0) & (u+v <= 1))
        if not s.any(): continue
        w = np.stack([1-u-v, u, v], -1)[s]; A = V[f]; E1, E2 = A[1]-A[0], A[2]-A[0]; du, dv = (b-a), (c-a); tg = (E1*dv[1]-E2*du[1])/d
        yy, xx = np.nonzero(s); yy += y0; xx += x0; pos[yy, xx] = w@A; nn[yy, xx] = w@N[f]; tt[yy, xx] = tg; ok[yy, xx] = 1
    p, n = pos[ok], nrm(nn[ok]); C, NO, RO = src(p, n, arbre); t = nrm(tt[ok]-n*(tt[ok]*n).sum(-1, keepdims=True)); b = np.cross(n, t); nt = np.stack([(NO*t).sum(-1), (NO*b).sum(-1), np.maximum((NO*n).sum(-1), .25)], -1); nt = nrm(nt)
    # sens du bitangent : celui de la peau (v descend dans l’image)
    IA = np.zeros((T, T, 3), 'f4'); IN = np.zeros((T, T, 3), 'f4'); IA[ok] = C; IN[ok] = np.stack([nt[:, 0]*.5+.5, nt[:, 1]*.5+.5, RO], -1)
    i = distance_transform_edt(~ok, return_distances=False, return_indices=True); return IA[i[0], i[1]], IN[i[0], i[1]], ok.mean()

def de_nuage(p, n, A):
    ar, pp, nn, cc = A['ar'], A['p'], A['n'], A['c']; d, i = ar.query(p, k=6, workers=4); w = 1/(d+A['pas']*.35)**2; al = (nn[i]*n[:, None]).sum(-1); w = w*np.where(al > .1, 1, .02); w /= w.sum(1, keepdims=True); c = (cc[i]*w[..., None]).sum(1); no = nrm((nn[i]*w[..., None]).sum(1)); return A['teinte'](p, c, no) if A.get('teinte') else (c, no, np.full(len(p), A.get('ru', .85)))

def allege(P, F, n):
    if len(F) <= n: return P, F
    v, f = fs.simplify(P.astype('f4'), F.astype('i4'), target_reduction=1-n/len(F), agg=4); return np.asarray(v, float), np.asarray(f, int)

def sort(k, P, F, R, src, A, tailles, OUT):
    lods = []
    for q, (nf, T) in enumerate(tailles):
        v, f = allege(P, F, nf); v, f, _ = soude(v, f, 1e-5); N = normales(v, f); W = poids(v, f, R); at = xatlas.Atlas(); at.add_mesh(v.astype('f4'), f.astype('u4'), N.astype('f4')); o = xatlas.PackOptions(); o.resolution = T; o.padding = 3 if T > 400 else 2; o.bilinear = True; co = xatlas.ChartOptions(); co.max_iterations = 2; at.generate(co, o); m, g, uv = at[0]; g = g.astype(int); m = m.astype(int)
        ia, ino, pl = cuit(v[m], uv, g, T, src, A, N[m]); Image.fromarray((np.clip(ia, 0, 1)*255+.5).astype('u1')).save(f'{SO}/{k}{q}_a.webp', quality=88, method=6); Image.fromarray((np.clip(ino, 0, 1)*255+.5).astype('u1')).save(f'{SO}/{k}{q}_n.webp', quality=86, method=6)
        lods.append((v[m], N[m], uv, W[m], g)); print(f'  {k} finesse {q} : {len(g)} triangles, {len(m)} sommets, peau {T} px remplie à {pl:.0%}', flush=True)
    OUT[k] = (lods, R)

# ---------------------------------------------------------------- mise d’aplomb
def aplomb(P, haut, devant, H, tronc=None, zdos=0):
    """tourne l’animal : y vers le haut, museau vers +z, pieds à 0 ; H = hauteur du dos en mètres ; tronc = (bas, haut, arrière, avant) en parts, pour trouver l’axe du corps"""
    u = nrm(np.array(haut, float)); f = np.array(devant, float); f = nrm(f-u*(f@u)); P = P@np.stack([np.cross(u, f), u, f], 1); P[:, 1] -= np.quantile(P[:, 1], .0005); h = P[:, 1].max()
    if tronc:
        B = (P[:, 1] > tronc[0]*h) & (P[:, 1] < tronc[1]*h)
        for _ in range(8): z = P[:, 2]; L = np.quantile(z[B], [tronc[2], tronc[3]]); q = P[B & (z > L[0]) & (z < L[1])][:, [0, 2]]; g = np.linspace(*L, 9); m = np.array([[(np.quantile(q[k, 0], .03)+np.quantile(q[k, 0], .97))/2, (a+b)/2] for a, b in zip(g, g[1:]) for k in [(q[:, 1] >= a) & (q[:, 1] < b)] if k.sum() > 20]); a, c = np.polyfit(m[:, 1], m[:, 0], 1); d = nrm(np.array([a, 1.])); P[:, 0] -= c; P[:, [0, 2]] = P[:, [0, 2]]@np.array([[d[1], d[0]], [-d[0], d[1]]])
    z = P[:, 2]; z -= np.mean(np.quantile(z, [.02, .98])); m = abs(z-zdos*np.ptp(z)) < .05*np.ptp(z); P *= H/np.quantile(P[m, 1], .985); return P

def redresse(P, W, piv, a):
    """remet la tête dans l’axe : rotation autour du garrot, dosée par le poids du cou"""
    t = a*W; x, z = P[:, 0]-piv[0], P[:, 2]-piv[1]; c, s = np.cos(t), np.sin(t); Q = P.copy(); Q[:, 0] = piv[0]+x*c+z*s; Q[:, 2] = piv[1]-x*s+z*c; return Q

# ---- espèces
def couleurs(uv, M):
    C = np.zeros((len(uv), 3))
    for a, b, im in M:
        if im is not None: C[a:b] = lire(im, uv[a:b])[:, :3]
    return C

def scan(k, noms, haut, devant, H, tronc=None, oter=None, mini=.02, zdos=0):
    P, uv, F, M = brut(k, noms); C = couleurs(uv, M)
    if callable(haut): haut = haut(P, C)
    if oter: F = F[~(oter(P, C, F) if oter is sol_plat else oter(P, C))[F].any(1)]
    Ps, Fs, inv = soude(P, F, 1e-5*np.ptp(P, 0).max()); n, l = morceaux(len(Ps), Fs); t = np.bincount(l[Fs[:, 0]], minlength=n); F = F[(t > mini*len(Fs))[l[inv[F[:, 0]]]]]; return aplomb(P, haut, devant, H, tronc, zdos), uv, F, M

def plan_vert(P, C):
    g = (C[:, 1] > C[:, 0]*1.18) & (C[:, 1] > C[:, 2]*1.25); q = P[g]; c = q.mean(0); n = np.linalg.eigh(np.cov((q-c).T))[1][:, 0]; n = n*np.sign((P.mean(0)-c)@n); plan_vert.r = (c, n); return n

def droit(P, F, R, tete=None, pas=None):
    """tête dans l’axe et sabots sous le corps : l’animal numérisé au milieu d’un pas repart d’aplomb"""
    v, f = allege(*soude(P, F, 2e-4)[:2], 16000); W = poids(v, f, R); a = cKDTree(v); d, i = a.query(P, k=4); w = 1/(d+1e-4); w /= w.sum(1, keepdims=True); W4 = (W[i]*w[..., None]).sum(1); lg = W[i[:, 0], 1]
    if tete: b = np.linspace(-1.9, 1.9, 77); m = W4[:, 2] > .97; q = P[m]; e = [abs(np.mean(o[:, 0]))+9*(np.mean(o[:, 2]) < tete[1]) for t in b for o in [redresse(q, W4[m, 2], tete, t)]]; t = b[int(np.argmin(e))]; print('   tête redressée de', round(np.degrees(t)), 'degrés'); P = redresse(P, W4[:, 2], tete, t)
    if pas:
        for i in range(4):
            y0, z0 = (R['av'] if i < 2 else R['ar'])[0]; m = (lg == i) & (W4[:, 0] > .5); m &= P[:, 1] < np.quantile(P[m, 1], .10); t = np.arctan2(pas[i//2]-z0, y0)-np.arctan2(np.median(P[m, 2])-z0, y0); w = np.where(lg == i, W4[:, 0], 0)*-t; y, z = P[:, 1]-y0, P[:, 2]-z0; c, s = np.cos(w), np.sin(w); P[:, 1], P[:, 2] = y0+y*c-z*s, z0+y*s+z*c
            q = (lg == i) & (W4[:, 0] > .5); P[:, 1] -= np.where(lg == i, W4[:, 0], 0)*np.quantile(P[q, 1], .002)
    return P

def sol_plat(P, C, F):
    """le sol numérisé avec l’animal : clair, bas et à plat"""
    N = np.abs(normales(*soude(P, F, 1e-5*np.ptp(P, 0).max())[:2])[soude(P, F, 1e-5*np.ptp(P, 0).max())[2]][:, 1]); return (P[:, 1] < .34) & (C.min(1) > .55) & (N > .72) | (P[:, 1] < .02)

def axe(P, H):
    """les quatre pattes trouvées au ras du sol donnent l’axe du corps : on le ramène au milieu"""
    m = (P[:, 1] > .15*H) & (P[:, 1] < .20*H); q = P[m][:, [0, 2]]; t = cKDTree(q); n, l = connected_components(t.sparse_distance_matrix(t, .035), directed=False); C = np.array(sorted([q[l == i].mean(0) for i in range(n) if (l == i).sum() > 25], key=lambda c: c[1])); print('   pattes', C.round(2).tolist()); a, b = C[:2].mean(0), C[2:].mean(0); k = (b[0]-a[0])/(b[1]-a[1]); P[:, 0] -= a[0]+k*(np.clip(P[:, 2], a[1]-.2, b[1]+.05)-a[1]); return P

def tube(pts, r, n=14):
    pts = np.array(pts, float); u = np.linspace(0, len(pts)-1, 26); q = np.stack([np.interp(u, range(len(pts)), pts[:, i]) for i in range(3)], 1); q[1:-1] = (q[:-2]+2*q[1:-1]+q[2:])/4; R = np.interp(u, np.linspace(0, len(pts)-1, len(r)), r); V, F = [], []
    for i, p in enumerate(q):
        d = nrm(q[min(i+1, 25)]-q[max(i-1, 0)]); a = np.array([1., 0, 0]); b = np.cross(d, a)
        for j in range(n): t = 2*np.pi*j/n; V.append(p+R[i]*(np.cos(t)*a+np.sin(t)*b))
        if i: F += [f for j in range(n) for f in ((n*(i-1)+j, n*i+j, n*(i-1)+(j+1)%n), (n*(i-1)+(j+1)%n, n*i+j, n*i+(j+1)%n))]
    V.append(q[-1]); F += [(n*25+j, len(V)-1, n*25+(j+1)%n) for j in range(n)]; return np.array(V), np.array(F)

def source(P, F, uv, M, n=2500000, ru=.85, teintes=None, plus=None):
    p, no, c = nuage(P, F, uv, M, n)
    if plus: V, G, f = plus; q, m, _ = nuage(V, G, np.zeros((len(V), 2)), [(0, len(V), None)], 200000); p, no, c = np.r_[p, q], np.r_[no, m], np.r_[c, f(q)]
    a = np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1).sum()/2; return dict(p=p, n=no, c=c, ar=cKDTree(p), pas=(a/n)**.5, ru=ru, teintes=teintes or [None])

lum = lambda c: c@np.array([.3, .59, .11])
def poils(p, d, fin=.0016, long=.016, g=5):
    """mèches couchées dans le sens d : bruit étiré, de −1 à 1"""
    d = nrm(d); a = nrm(np.cross(d, np.array([.31, .22, .93]))); b = np.cross(d, a); q = np.stack([(p*d).sum(-1)/long, (p*a).sum(-1)/fin, (p*b).sum(-1)/fin], -1); return (bruit(q, g)+.6*bruit(q*[2.1, 2.3, 2.3], g+7))/1.6*2-1
def pousse(f, p, s, k):
    """la terre rouge qui s’accroche au ventre, aux cuisses et là où la bête se couche"""
    q = bruit(p*11+5.1)+.5*bruit(p*31+2.); t = sm(.62, 1.02, q+.55*sm(.46, .30, p[:, 1]/s))*k; g = lum(f)[:, None]; return mix(f, np.array([.52, .33, .21])*(.35+.9*g), t[:, None])
def relief_poils(p, n, d, f, k):
    e = .0011; d = nrm(d); a = nrm(np.cross(n, d)); h = (f(p+a*e)-f(p-a*e))/(2*e); return nrm(n-a*(h*k)[:, None])

# ---------------------------------------------------------------- export
def ecris(OUT):
    b, J = io.BytesIO(), {}
    if os.path.exists(SO+'/betes.json') and len(sys.argv) > 3:
        J0 = json.load(open(SO+'/betes.json')); B0 = open(SO+'/betes.bin', 'rb').read()
        for k, e in J0.items():
            if k in OUT: continue
            for l in e['lod']:
                for q in 'pnuwi': o, t = l[q]; l[q] = [b.tell(), t]; b.write(B0[o:o+t]); b.write(b'\0'*(-t%4))
            J[k] = e
    for k, (lods, R) in OUT.items():
        L = []
        for v, n, uv, w, f in lods:
            e = {'v': len(v), 't': len(f)}; s = float(np.abs(v).max()*1.02); D = {'p': np.c_[np.round(v/s*32767), np.zeros(len(v))].astype('<i2'), 'n': np.c_[np.round(n*127), np.zeros(len(v))].astype('i1'), 'u': np.round(np.clip(uv, 0, 1)*65535).astype('<u2'), 'w': np.round(np.c_[w[:, 0]*255, w[:, 1]*85, w[:, 2:]*255]).clip(0, 255).astype('u1'), 'i': f.astype('<u2')}; e['s'] = round(s, 5)
            for q, a in D.items(): t = a.tobytes(); e[q] = [b.tell(), len(t)]; b.write(t); b.write(b'\0'*(-len(t)%4))
            L.append(e)
        J[k] = {'lod': L, 'var': R.get('var', 1), 'coupe': R.get('coupe', 0), **{q: np.round(R[q], 4).tolist() for q in ('av', 'ar', 'pc', 'pt', 'pq', 'couche', 'H', 'xp') if q in R}}
    open(SO+'/betes.bin', 'wb').write(b.getvalue()); json.dump(J, open(SO+'/betes.json', 'w'), separators=(',', ':')); print('betes.bin', b.tell()//1024, 'Ko')

def peau(ia, f): Image.fromarray((np.clip(ia, 0, 1)*255+.5).astype('u1')).save(f, quality=88, method=6)
def fabrique(k, P, F, R, A, tailles, OUT):
    lods = []
    for q, (nf, T) in enumerate(tailles):
        v, f = allege(*soude(P, F, 2e-5)[:2], nf); v, f, _ = soude(v, f, 1e-5); N = normales(v, f); W = poids(v, f, R); at = xatlas.Atlas(); at.add_mesh(v.astype('f4'), f.astype('u4'), N.astype('f4')); o = xatlas.PackOptions(); o.resolution = T; o.padding = 3 if T > 400 else 2; o.bilinear = True; o.bruteForce = T < 1200; co = xatlas.ChartOptions(); co.max_iterations = 3; at.generate(co, o); m, g, uv = at[0]; g = g.astype(int); m = m.astype(int); uv = uv/max(uv.max(), 1)
        for i, te in enumerate(A['teintes']):
            A['teinte'] = te; ia, ino, pl = cuit(v[m], uv, g, T, A.get('src', de_nuage), A, N[m]); peau(ia, f'{SO}/{k}{q}_{"abc"[i]}.webp')
            if i == 0: peau(ino, f'{SO}/{k}{q}_n.webp')
        R['var'] = len(A['teintes']); lods.append((v[m], N[m], uv, W[m], g)); print(f'  {k} finesse {q} : {len(g)} triangles, {len(m)} sommets, peau {T} px remplie à {pl:.0%}', flush=True)
    OUT[k] = (lods, R)
def direct(k, P, F, uv, im, no, R, T, OUT, teintes=(None,), ru=.8):
    """garde le maillage et la peau d’origine (plumes découpées)"""
    N = normales(*soude(P, F, 1e-6)[:2])[soude(P, F, 1e-6)[2]]; W = poids_direct(P, F, R); im = im.convert('RGBA').resize((T, T), Image.LANCZOS); x = np.asarray(im).astype('f4')/255
    for i, te in enumerate(teintes): y = x.copy(); y[..., :3] = te(y[..., :3]) if te else y[..., :3]; Image.fromarray((np.clip(y, 0, 1)*255+.5).astype('u1')).save(f'{SO}/{k}0_{"abc"[i]}.webp', quality=88, method=6)
    q = np.asarray(no.convert('RGB').resize((T, T), Image.LANCZOS)).copy() if no else np.full((8, 8, 3), 128, 'u1'); q[..., 2] = int(ru*255); Image.fromarray(q).save(f'{SO}/{k}0_n.webp', quality=86, method=6); R['var'] = len(teintes); OUT[k] = ([(P, N, uv%1 if uv.min() < 0 or uv.max() > 1 else uv, W, F)], R); print(f'  {k} direct : {len(F)} triangles', flush=True)
def poids_direct(P, F, R):
    v, f, inv = soude(P, F, 1e-5); W = poids(v, f, R); return W[inv]

def eclair(c, g): return np.clip(c, 0, 1)**g
E, veut = {}, sys.argv[3:]
def esp(f): E[f.__name__] = f; return f

@esp
def vache(k, OUT):
    P, uv, F, M = scan('29f7d53e', None, (0, 1, 0), (-.78, 0, .62), 1.24, (.5, .95, .15, .55), sol_plat)
    R0 = dict(av=[(.92, .45), (.64, .40), (.35, .44)], ar=[(.94, -.58), (.65, -.50), (.41, -.78)], bas=(.44, .42), haut=(.96, 1.0), ecart=(.30, .33), zm=0, cou=(lambda X, Y, Z: (X > .42) & (Z > .1), lambda X, Y, Z: (Z > .1) & ((Z > .52) | (X > .30))))
    P = axe(P, 1.24); P = droit(P, F, R0, (0, .50), (.45, -.70)); w = lambda X, Y, Z: np.where(Z < -.80, sm(1.12, .72, Y), 0)*(Y > .42)*(X > -.5)
    R = dict(R0, cou=(lambda X, Y, Z: Z > 1.02, lambda X, Y, Z: Z > .50), pc=(1.0, .55), pt=(1.12, .98), queue=dict(w=lambda X, Y, Z: w(X, Y, Z)*(np.hypot(Z+.90, 0) < .16)), pq=(1.15, -.86), H=1.24, couche=.50, xp=.17)
    def fauve(p, c, n):
        l = lum(c); b = sm(.26, .10, (c[:, 0]-c[:, 2])/(c[:, 0]+.05)); l = l/mix(.40, .80, b); f = np.array([.56, .35, .19])*(.40+.62*l.clip(0, 1.5)[:, None]); f = f*mix(1., .62, sm(.52, .12, p[:, 1]))[:, None]; g = mix(c*.9, f, sm(.06, .12, p[:, 1])[:, None]); g = mix(g, c*[.9, .8, .72], (sm(.86, .93, p[:, 2])*sm(1.0, .9, p[:, 1])*.6)[:, None]); return g, n, np.where(p[:, 1] < .07, .6, .82)
    def pie(p, c, n): return np.clip(c*1.02, 0, 1), n, np.where(p[:, 1] < .07, .6, .82)
    fabrique(k, P, F, R, source(P, F, uv, M, teintes=[pie, fauve]), [(9000, 1024), (1700, 256)], OUT)

@esp
def zebu(k, OUT):
    P, uv, F, M = scan('edcd0d2b', None, plan_vert, (-.87, .5, 0), 1.10, (.45, .75, .15, .6), lambda P, C: ((C[:, 1] > C[:, 0]*1.10) & (C[:, 1] > C[:, 2]*1.10) & ((P-plan_vert.r[0])@plan_vert.r[1] < 1.2)) | ((P-plan_vert.r[0])@plan_vert.r[1] < .25), zdos=-.12); P *= 1.12/1.10
    R0 = dict(av=[(.84, .14), (.55, .12), (.30, .11)], ar=[(.88, -.70), (.60, -.60), (.36, -.90)], bas=(.34, .36), haut=(.88, .95), ecart=(.28, .30), zm=-.35, cou=(lambda X, Y, Z: (Z > .74) & (Y > .80), lambda X, Y, Z: Z > .36))
    P = droit(P, F, R0, (0, .40)); R = dict(R0, pc=(.98, .42), pt=(1.12, .70), H=1.12, couche=.46, xp=.14)
    G = lambda p: .93+.14*bruit(p*[90, 24, 90])
    def gris(p, c, n): l = lum(c)[:, None]; c = mix(c, l*np.array([1.02, 1., .96]), .55); return np.clip(c**.80*1.12, 0, 1)*G(p)[:, None], n, np.where(p[:, 1] < .06, .6, .84)
    def roux(p, c, n): l = lum(c)[:, None]; f = np.array([.62, .33, .17])*(.30+1.15*l**.8); r = sm(.0, .10, c[:, 0]-c[:, 1])[:, None]*sm(.85, .95, p[:, 1])[:, None]; return np.clip(mix(f, c, r*.6), 0, 1)*G(p)[:, None], n, np.where(p[:, 1] < .06, .6, .84)
    fabrique(k, P, F, R, source(P, F, uv, M, teintes=[gris, roux]), [(9000, 1024), (1700, 256)], OUT)

@esp
def chien(k, OUT):
    P, uv, F, M = scan('2f9986e6', ['Object_7'], (0, 1, 0), (-1, 0, -.3), .50, (.5, .70, .1, .7), mini=0); V, G = tube([(0, .425, -.255), (0, .455, -.305), (0, .52, -.355), (0, .60, -.365), (0, .650, -.325), (0, .655, -.275)], [.024, .021, .018, .015, .011, .004])
    R = dict(av=[(.40, .17), (.27, .14), (.115, .175)], ar=[(.41, -.22), (.27, -.19), (.12, -.385)], bas=(.24, .17), haut=(.41, .43), ecart=(.14, .21), zm=0, cou=(lambda X, Y, Z: (Z > .30) & (Y > .55), lambda X, Y, Z: Z > .19), pc=(.47, .20), pt=(.60, .315), queue=dict(w=lambda X, Y, Z: sm(-.265, -.37, Z)*(Y > .40)+0*X+np.where((Y > .58) & (Z < -.2), sm(.58, .66, Y), 0)*.4), pq=(.44, -.27), H=.50, couche=.20, xp=.07)
    def base_c(p, c): l = lum(c); return l, sm(.05, .22, c[:, 0]-c[:, 2])
    def meche(p): d = np.where(p[:, 1:2] < .27, np.array([[0, -1., .05]]), np.array([[0, -.35, -1.]])); return poils(p, d, .0018, .014)
    def rel(p, n): d = np.where(p[:, 1:2] < .27, np.array([[0, -1., .05]]), np.array([[0, -.35, -1.]])); return relief_poils(p, n, d, meche, .0011)
    yeux = lambda p, l: (abs(p[:, 2]-.375) < .02) & (p[:, 1] > .615) & (p[:, 1] < .66) & (l < .06)
    def sable(p, c, n):
        l, t = base_c(p, c); m = meche(p); f = np.array([.66, .46, .27])*(1+.13*m+.25*(bruit(p*14)-.5))[:, None]; f = mix(f, np.array([.80, .66, .48])*(1+.1*m)[:, None], (sm(.36, .28, p[:, 1])*(p[:, 1] > .24)*.7+t*.55).clip(0, 1)[:, None]); f = mix(f, f*.55, (sm(.41, .46, p[:, 2])*.75)[:, None]); nez = (p[:, 2] > .435) & (p[:, 1] > .595); f = np.where(nez[:, None], .05, f); f = mix(f, np.array([.86, .78, .66]), (sm(.07, .02, p[:, 1])*.7)[:, None]); return np.clip(f, 0, 1), rel(p, n), np.where(nez, .35, .86)
    def noir(p, c, n): l, t = base_c(p, c); m = meche(p); f = mix(np.array([.085, .075, .07])*(1+.4*m)[:, None], np.array([.55, .31, .14])*(1+.12*m)[:, None], t[:, None]); f = mix(f, np.array([.84, .80, .74]), (sm(.035, .0, abs(p[:, 0]))*sm(.17, .24, p[:, 2])*sm(.50, .42, p[:, 1])*sm(.25, .32, p[:, 1])+sm(.05, .02, p[:, 1])*.9).clip(0, 1)[:, None]); return np.clip(f, 0, 1), rel(p, n), np.full(len(p), .8)
    def pie(p, c, n): l, t = base_c(p, c); m = meche(p); q = bruit(p*[7, 6, 7]+3.3)+.25*bruit(p*30); f = mix(np.array([.86, .82, .75])*(1+.07*m)[:, None], np.array([.46, .29, .16])*(1+.14*m)[:, None], (sm(.60, .68, q)+sm(.30, .34, p[:, 2])*sm(.60, .63, p[:, 1])).clip(0, 1)[:, None]); f = np.where(((p[:, 2] > .435) & (p[:, 1] > .595))[:, None], .06, f); return np.clip(f, 0, 1), rel(p, n), np.full(len(p), .86)
    P2, F2 = np.r_[P, V], np.r_[F, G+len(P)]; A = source(P, F, uv, M, 1500000, teintes=[sable, noir, pie], plus=(V, G, lambda q: np.full((len(q), 3), .03))); fabrique(k, P2, F2, R, A, [(5200, 1024), (1300, 256)], OUT)

@esp
def berger(k, OUT):
    P, uv, F, M = scan('c421cc55', None, (0, 1, 0), (1, 0, 0), .56, mini=.001); m = (P[:, 1] > .35) & (abs(P[:, 2]) < .2); P[:, 0] -= (P[m, 0].min()+P[m, 0].max())/2; q = .56/.60
    R = dict(av=[(.47*q, .18*q), (.34*q, .155*q), (.16*q, .175*q)], ar=[(.47*q, -.28*q), (.33*q, -.21*q), (.19*q, -.36*q)], bas=(.25, .25), haut=(.45, .46), ecart=(.14, .19), zm=-.05, cou=(lambda X, Y, Z: (Z > .34) & (Y > .58), lambda X, Y, Z: Z > .24), pc=(.50, .25), pt=(.62, .36), queue=dict(w=lambda X, Y, Z: sm(-.365, -.56, Z)*(Y > .205)), pq=(.46, -.36), H=.56, couche=.24, xp=.07)
    fabrique(k, P, F, R, source(P, F, uv, M, 2500000, teintes=[lambda p, c, n: (np.clip(c*1.05, 0, 1), n, np.full(len(p), .86))]), [(7000, 1024), (1300, 256)], OUT)

@esp
def chat(k, OUT):
    P, uv, F, M = scan('0ab14bf9', ['Object_7', 'Object_9'], (0, -1, 0), (-.8, 0, -.6), .255, (.5, .8, .3, .75), mini=0)
    R0 = dict(av=[(.17, .12), (.115, .11), (.05, .12)], ar=[(.19, -.11), (.12, -.10), (.07, -.14)], bas=(.09, .09), haut=(.185, .205), ecart=(.07, .09), zm=0, cou=(lambda X, Y, Z: (Z > .165) & (Y > .215), lambda X, Y, Z: Z > .115)); P = droit(P, F, R0, None, (.12, -.125))
    R = dict(R0, pc=(.215, .125), pt=(.245, .175), queue=dict(w=lambda X, Y, Z: sm(-.155, -.29, Z)*(Y > .085)), pq=(.215, -.155), H=.255, couche=.10, xp=.035)
    def gris(p, c, n): l = lum(c)[:, None]; s = np.clip((c.max(1)-c.min(1))/(c.max(1)+1e-3), 0, 1)[:, None]; t = (np.sin(p[:, 2]*150+3*np.sin(p[:, 1]*50)+4*bruit(p*30)) > .15)[:, None]*sm(.09, .16, p[:, 1])[:, None]; f = np.array([.52, .46, .38])*(.55+.75*l)*(1-.58*t); return np.clip(mix(c, f, sm(.18, .40, s)), 0, 1), n, np.full(len(p), .85)
    fabrique(k, P, F, R, source(P, F, uv, M, 1500000, teintes=[None, gris]), [(6000, 1024), (1000, 256)], OUT)

@esp
def poule(k, OUT):
    P, uv, F, M = scan('fef7c196', None, (0, 1, 0), (1, 0, 0), .235, mini=0); q = .235/.27; P[:, 2] += .002
    R = dict(av=[(.13*q, 0), (.09*q, 0), (.045*q, 0)], bas=(.066*q, 0), haut=(.12*q, 0), ecart=(.05, 0), zm=-9, cou=(lambda X, Y, Z: (Y > .385*q) & (Z > .10*q), lambda X, Y, Z: (Z > .05*q) & (Y > .24*q)), pc=(.24*q, .09*q), pt=(.36*q, .16*q), H=.235, couche=.06, xp=.022)
    direct(k, P, F, uv, Image.open(BR+'/fef7c196/0.png'), None, R, 1024, OUT, [lambda c: np.clip(mix(c, lum(c)[..., None]*np.array([1.1, .95, .8]), .18)*.95, 0, 1), lambda c: np.where((c[..., 0]-c[..., 1] > .45)[..., None] & (c[..., 1:2] < .30), c, np.clip(lum(c)[..., None]**.55*np.array([1.05, 1.0, .92])*.95, 0, 1))])

@esp
def coq(k, OUT):
    P, uv, F, M = scan('f0acb761', None, (0, 1, 0), (0, 0, 1), .27, mini=0); P[:, 0] -= np.median(P[:, 0]); R = dict(av=[(.16, .04), (.115, .04), (.065, .045)], bas=(.075, 0), haut=(.15, 0), ecart=(.09, 0), zm=-9, cou=(lambda X, Y, Z: (Y > .33) & (Z > .14), lambda X, Y, Z: (Z > .07) & (Y > .22)), pc=(.25, .09), pt=(.34, .17), H=.27, couche=.09, xp=.03, coupe=.42)
    direct(k, P, F, uv, Image.open(BR+'/f0acb761/0.png'), Image.open(BR+'/f0acb761/1.png'), R, 1024, OUT, [None, lambda c: np.clip(mix(c, lum(c)[..., None]*np.array([1.5, .72, .30]), .55), 0, 1)], .62)

@esp
def margouillat(k, OUT):
    P, uv, F, M = scan('22f56f22', None, (0, 1, 0), (0, 0, -1), .05, mini=0); P *= .30/np.ptp(P[:, 2]); P[:, 1] -= P[:, 1].min(); z1 = P[:, 2].max(); m = P[:, 2] > z1-.05; P[:, 0] -= np.median(P[m, 0]); P[:, 2] -= z1-.10; L = P[:, 2].min()
    R = dict(cou=(lambda X, Y, Z: (Z > .070) & (abs(X) < .022), lambda X, Y, Z: (Z > .038) & (abs(X) < .03)), pc=(.016, .035), pt=(.03, .06), queue=dict(w=lambda X, Y, Z: sm(-.03, L, Z)*(abs(X) < .2)), pq=(.01, -.03), H=.05, couche=0, xp=.02)
    def male(p, c, n):
        l = lum(c)[:, None]*1.7; z = p[:, 2]+.10*0; t = sm(.028, .046, z); q = (z-L)/(-.035-L); c1 = np.array([.17, .21, .40])*(.45+l); c2 = np.array([.93, .40, .10])*(.50+.75*l); f = mix(c1, c2, t[:, None]); qu = sm(-.03, -.045, z); f = mix(f, np.where((q < .28)[:, None], np.array([.07, .07, .10])*(.6+l), np.where((q < .66)[:, None], np.array([.90, .42, .14])*(.5+.7*l), np.array([.62, .68, .78])*(.5+.7*l))), qu[:, None]); return np.clip(f, 0, 1), n, np.full(len(p), .62)
    def femelle(p, c, n): return np.clip(c*np.array([1.06, .98, .86])*1.15, 0, 1), n, np.full(len(p), .68)
    fabrique(k, P, F, R, source(P, F, uv, M, 1500000, teintes=[male, femelle]), [(4200, 512), (700, 128)], OUT)

# chèvre et mouton : sculptés à la main, faute de scan libre convaincant
def ongule(H, L, o):
    """squelette d’un petit ruminant : H garrot, L demi-longueur ; o = proportions"""
    C = Chair(); g, s = o.get('gros', 1), H/.60; y = lambda v: v*H/.60; z = lambda v: v*L/.27
    C.oeuf((0, y(.425), z(.05)), (.108*g*s, .140*g*s, z(.215)), .05).oeuf((0, y(.405), z(-.08)), (.118*g*s, .138*g*s, z(.19)), .06).oeuf((0, y(.468), z(-.215)), (.088*g*s, .104*s, z(.115)), .06).cone((0, y(.548), z(.13)), (0, y(.548), z(-.25)), .044*s, .040*s, .05).oeuf((0, y(.560), z(.145)), (.040*s, .050*s, z(.075)), .05).oeuf((0, y(.365), z(.19)), (.068*s, .095*s, z(.075)), .06)
    C.oeuf((.070*s, y(.445), z(.165)), (.034*s, .108*s, z(.060)), .05).oeuf((.074*s, y(.405), z(-.205)), (.044*s, .118*s, z(.082)), .05).cone((.052*s, y(.545), z(-.175)), (.040*s, y(.515), z(-.292)), .021*s, .018*s, .035)
    # membre avant
    C.cone((.082*s, y(.40), z(.205)), (.078*s, y(.315), z(.160)), .044*s, .035*s, .035).cone((.078*s, y(.315), z(.160)), (.070*s, y(.200), z(.182)), .032*s, .0185*s, .022).oeuf((.070*s, y(.190), z(.186)), (.0205*s, .025*s, .0215*s), .014).cone((.070*s, y(.180), z(.183)), (.068*s, y(.078), z(.180)), .0142*s, .0122*s, .012).oeuf((.068*s, y(.068), z(.180)), (.0160*s, .0175*s, .0178*s), .010).cone((.068*s, y(.062), z(.181)), (.068*s, y(.034), z(.192)), .0128*s, .0135*s, .010)
    # membre arrière : grasset, tibia, jarret pointu, canon
    C.cone((.082*s, y(.42), z(-.20)), (.084*s, y(.325), z(-.150)), .066*s, .040*s, .045).cone((.082*s, y(.325), z(-.152)), (.070*s, y(.225), z(-.262)), .038*s, .0175*s, .028).oeuf((.068*s, y(.210), z(-.276)), (.0170*s, .0265*s, .0205*s), .014).cone((.068*s, y(.236), z(-.294)), (.068*s, y(.205), z(-.284)), .0095*s, .013*s, .012).cone((.068*s, y(.203), z(-.274)), (.066*s, y(.078), z(-.258)), .0148*s, .0122*s, .012).oeuf((.066*s, y(.067), z(-.257)), (.0160*s, .0175*s, .0178*s), .010).cone((.066*s, y(.060), z(-.256)), (.066*s, y(.034), z(-.244)), .0128*s, .0135*s, .010)
    for x, zz in ((.068, .207), (.066, -.229)):
        for e in (-.0085, .0085): C.oeuf(((x+e)*s, y(.015), z(zz)), (.0086*s, .0195*s, .0235*s), .004)
        C.cone(((x)*s, y(.028), z(zz)-.010*s), ((x)*s, y(.012), z(zz)-.012*s), .012*s, .013*s, .008)
    return C, s, y, z

def tete_poil(p, n, piv): return None
def cuit_sculpte(couleur, C, sens, k=.0010, fin=.0015, long=.013):
    """peau d’un animal sculpté : couleur écrite, mèches et relief des poils"""
    def src(p, n, A):
        d = sens(p); m = lambda q: poils(q, d, fin, long); r = m(p); te = A['teinte']; c, ru, fl = te(p, r); no = relief_poils(p, n, d, m, 1.)*0+nrm(n-0); no = relief_poils(p, n, d, m, k)*fl[:, None]+n*(1-fl[:, None]); return np.clip(c, 0, 1), nrm(no), ru
    return src

@esp
def chevre(k, OUT):
    C, s, y, z = ongule(.58, .265, dict(gros=1.04)); hy, hz = y(.735), z(.350); T = lambda a, b, c: (a*s, hy+b*s, hz+c*s)
    C.cone((0, y(.475), z(.185)), (0, y(.665), z(.315)), .078*s, .047*s, .06).cone((0, y(.40), z(.215)), (0, y(.60), z(.325)), .050*s, .034*s, .05)
    C.oeuf(T(0, .0, .005), (.042*s, .047*s, .060*s), .03).cone(T(0, -.010, .035), T(0, -.082, .150), .036*s, .0225*s, .025).oeuf(T(0, -.090, .157), (.0245*s, .0205*s, .0225*s), .014).cone(T(0, -.045, .012), T(0, -.098, .130), .030*s, .0150*s, .022).oeuf(T(.022, -.040, .025), (.018*s, .032*s, .034*s), .02).cone(T(.028, .012, .052), T(.030, .006, .022), .0125*s, .012*s, .012)
    B = base((1, -.28, -.18), (.1, .25, 1)); C.oeuf(T(.083, -.006, -.018), (.054*s, .0062*s, .0205*s), .012, B)
    H1 = [T(.018, .038, .020), T(.024, .085, .000), T(.032, .122, -.032), T(.042, .143, -.078), T(.052, .146, -.122)]; rr = [.0155, .0130, .0105, .0075, .0030]
    for i in range(4): C.cone(H1[i], H1[i+1], rr[i]*s, rr[i+1]*s, .008)
    C.oeuf(T(.0350, .000, .054), (.0068*s, .0090*s, .0105*s), .006).cone(T(0, -.112, .120), T(0, -.176, .108), .0125*s, .0035*s, .014)
    C.cone((0, y(.530), z(-.312)), (0, y(.600), z(-.372)), .020*s, .010*s, .02).cone((.004, y(.40), z(-.245)), (.004, y(.36), z(-.215)), .03*s, .02*s, .03)
    V, F = sculpte(C, (-.16*s-.02, -.012, z(-.42)), (.16*s+.02, hy+.19*s, hz+.21*s), .0042); eye = np.array(T(.0385, 0, .054))
    def zones(p):
        q = np.abs(p[:, :1]); u = np.c_[q, p[:, 1:]]-np.array([0, hy, hz]); u = u/s; oe = np.linalg.norm((np.c_[q, p[:, 1:]]-eye)/np.array([.0115, .0125, .0140])/s, axis=1); corne = (u[:, 1] > .040+.0*u[:, 0]) & (u[:, 0] < .062); oreille = (u[:, 0] > .046) & (u[:, 1] > -.06) & (u[:, 2] < .04) & (u[:, 1] < .04); sab = p[:, 1] < .034*s; nez = (u[:, 2] > .160) & (u[:, 1] < -.066) & (u[:, 1] > -.100); return u, oe, corne, oreille, sab, nez
    def sens(p): j = sm(.36, .28, p[:, 1]/s)[:, None]; t = sm(.0, .03, p[:, 2]-hz+.02)[:, None]*(p[:, 1:2] > hy-.16*s); d = mix(np.array([[0, -.45, -1.]]), np.array([[0, -1., 0.02]]), j); return mix(d, np.array([[0, .45, -1.]]), t)
    def fini(p, f, m):
        u, oe, co, orr, sab, nez = zones(p); x = np.abs(p[:, 0])
        f = f*(1+.36*m)[:, None]*(.80+.40*bruit(p*22))[:, None]*(.82+.36*bruit(p*6.5+1.7))[:, None]; f = pousse(f, p, s, .30); f = f*mix(.60, 1., sm(.30, .42, p[:, 1]/s+.20*(np.abs(p[:, 0])/s)))[:, None]
        an = .5+.5*np.sin((u[:, 1]-u[:, 2]*.6)*480); f = np.where(co[:, None], np.array([.36, .30, .24])*(.55+.45*an+.35*u[:, 1]*3)[:, None], f); f = np.where(sab[:, None], np.array([.13, .11, .10])*(.8+.4*bruit(p*90))[:, None], f); f = np.where(nez[:, None], f*.42, f); na = np.linalg.norm((np.c_[x/s, u[:, 1:]]-np.array([.0125, -.082, .172]))/np.array([.0055, .0045, .007]), axis=1); f = mix(f, .03, sm(1.3, .8, na)[:, None]); bo = sm(.0028, .0008, np.abs(u[:, 1]+.100+(.172-u[:, 2])*.10))*(u[:, 2] > .115)*(u[:, 1] < -.08); f = mix(f, f*.25, bo[:, None])
        pau = sm(1.55, 1.05, oe); f = mix(f, f*.45, pau[:, None]); e = oe < 1.0; ir = np.where((abs(p[:, 1]-eye[1]) < .0022*s)[:, None], .015, np.array([.30, .19, .07])); f = np.where(e[:, None], ir, f); ru = np.where(e, .06, np.where(co, .50, np.where(sab, .55, np.where(nez, .5, .84)))); return f, ru, np.where(e | co | sab, 0., 1.)*(1-.6*nez)
    def brune(p, m): u = zones(p)[0]; f = np.tile(np.array([.50, .30, .16]), (len(p), 1)); f = mix(f, np.array([.075, .06, .05]), (sm(.022, .010, np.abs(p[:, 0])/s)*sm(.52, .56, p[:, 1]/s)*(p[:, 2] < z(.24))+sm(.23, .17, p[:, 1]/s)+sm(.05, .11, u[:, 2])*sm(.019, .010, np.abs(u[:, 0]))*(u[:, 1] > -.09)+(p[:, 1] < hy-.1*s)*sm(z(.24), z(.30), p[:, 2])*sm(.035, .015, np.abs(p[:, 0]))).clip(0, 1)[:, None]*.92); f = mix(f, np.array([.74, .60, .42]), (sm(.345, .30, p[:, 1]/s)*sm(.25, .28, p[:, 1]/s)*.6)[:, None]); return fini(p, f, m)
    def pie(p, m): q = bruit(p*[6.5, 7.5, 6.5]+8.1)+.22*bruit(p*34); u = zones(p)[0]; t = np.maximum(sm(.56, .60, q), sm(.02, -.02, u[:, 2]*0-(p[:, 2]-z(.20)))*0); t = np.maximum(t*(p[:, 1] > .20*s), sm(z(.18), z(.205), p[:, 2]+.02*(q-.5))*(p[:, 1] > .32*s)); t = t*(1-sm(.016, .010, np.abs(u[:, 0])+.02*(q-.6))*(u[:, 2] > .0)); return fini(p, mix(np.array([.88, .85, .79]), np.array([.10, .085, .075]), t[:, None]), m)
    def noire(p, m): u = zones(p)[0]; f = np.tile(np.array([.115, .095, .085]), (len(p), 1)); f = mix(f, np.array([.84, .80, .73]), (sm(.13, .09, p[:, 1]/s)+(zones(p)[3])*.55+sm(.345, .31, p[:, 1]/s)*sm(.27, .30, p[:, 1]/s)*.6).clip(0, 1)[:, None]); return fini(p, f, m)
    j = lambda l: [(y(a), z(b)) for a, b in l]; R = dict(av=j([(.475, .175), (.325, .160), (.190, .185)]), ar=j([(.475, -.215), (.335, -.150), (.215, -.275)]), bas=(.24*s, .24*s), haut=(.475*s, .495*s), ecart=(.13, .15), zm=0, cou=(lambda X, Y, Z: (Z > hz-.03*s) & (Y > hy-.13*s) | (Y > hy+.03*s), lambda X, Y, Z: (Z > z(.205)) & (Y > y(.43))), pc=(y(.53), z(.20)), pt=(hy-.03*s, hz-.02*s), queue=dict(w=lambda X, Y, Z: sm(z(-.315), z(-.365), Z)*(Y > y(.48))), pq=(y(.53), z(-.30)), H=.58, couche=.265*s, xp=.07*s)
    A = dict(teintes=[brune, pie, noire], src=cuit_sculpte(None, C, sens, .0017, .0018, .020)); fabrique(k, V, F, R, A, [(8000, 1024), (1500, 256)], OUT)

@esp
def mouton(k, OUT):
    C, s, y, z = ongule(.76, .325, dict(gros=.96)); hy, hz = y(.725), z(.350); T = lambda a, b, c: (a*s, hy+b*s, hz+c*s)
    C.cone((0, y(.475), z(.185)), (0, y(.650), z(.310)), .084*s, .052*s, .06).cone((0, y(.39), z(.215)), (0, y(.585), z(.325)), .054*s, .038*s, .05)
    C.oeuf(T(0, .0, .0), (.042*s, .046*s, .058*s), .03).cone(T(0, .002, .035), T(0, -.066, .118), .036*s, .0285*s, .028).cone(T(0, -.066, .118), T(0, -.098, .146), .0280*s, .0215*s, .02).oeuf(T(0, -.100, .148), (.0240*s, .0200*s, .0215*s), .014).cone(T(0, -.048, .010), T(0, -.108, .122), .031*s, .0155*s, .022).oeuf(T(.021, -.042, .022), (.018*s, .033*s, .033*s), .02).cone(T(.028, .010, .048), T(.030, .006, .018), .012*s, .012*s, .012)
    B = base((.42, -1, -.12), (1, .3, .2)); C.oeuf(T(.066, -.052, -.010), (.066*s, .0062*s, .0220*s), .012, B)
    # cornes en spirale du bélier
    n = 15; H1 = []
    for i in range(n): t = i/(n-1)*2*np.pi*.92; r = .040*(1+.10*i/n); H1.append(T(.026+.050*i/n, .018+r*np.sin(t+.9)-.012, -.028+r*np.cos(t+.9)*-1*-1*(1)-.0))
    for i in range(n-1): C.cone(H1[i], H1[i+1], (.0165-.0125*i/n)*s, (.0165-.0125*(i+1)/n)*s, .004)
    C.oeuf(T(.0350, .000, .046), (.0066*s, .0088*s, .0102*s), .006)
    q = [(0, y(.545), z(-.285)), (0, y(.505), z(-.325)), (0, y(.40), z(-.335)), (0, y(.27), z(-.328)), (0, y(.20), z(-.322))]; rq = [.022, .019, .014, .012, .009]
    for i in range(4): C.cone(q[i], q[i+1], rq[i]*s, rq[i+1]*s, .012)
    C.cone((.012, y(.36), z(-.235)), (.012, y(.315), z(-.225)), .024*s, .022*s, .02)
    V, F = sculpte(C, (-.15*s-.02, -.012, z(-.40)), (.15*s+.02, hy+.10*s, hz+.20*s), .0050); eye = np.array(T(.0385, 0, .046)); HC = np.array(H1)
    def zones(p):
        q = np.c_[np.abs(p[:, :1]), p[:, 1:]]; u = (q-np.array([0, hy, hz]))/s; oe = np.linalg.norm((q-eye)/np.array([.0115, .0125, .0140])/s, axis=1); d, i = cKDTree(HC).query(q); corne = d < np.array([(.0165-.0125*j/n)*s*1.14+.001 for j in range(n)])[i]; oreille = (u[:, 0] > .046) & (u[:, 1] < .012) & (u[:, 1] > -.13) & (u[:, 2] < .03) & ~corne; sab = p[:, 1] < .034*s; nez = (u[:, 2] > .150) & (u[:, 1] < -.080) & (u[:, 1] > -.112); return u, oe, corne, oreille, sab, nez, i
    def sens(p): j = sm(.36, .28, p[:, 1]/s)[:, None]; t = sm(.0, .03, p[:, 2]-hz+.02)[:, None]*(p[:, 1:2] > hy-.16*s); d = mix(np.array([[0, -.65, -1.]]), np.array([[0, -1., 0.02]]), j); return mix(d, np.array([[0, .45, -1.]]), t)
    def fini(p, f, m):
        u, oe, co, orr, sab, nez, ih = zones(p); x = np.abs(p[:, 0]); f = f*(1+.34*m)[:, None]*(.80+.40*bruit(p*18))[:, None]*(.82+.36*bruit(p*5.2+1.7))[:, None]; f = pousse(f, p, s, .42); f = f*mix(.62, 1., sm(.29, .42, p[:, 1]/s+.20*x/s))[:, None]; f = mix(f, f*np.array([.80, .62, .46]), (sm(.20, .02, p[:, 1]/s)*.45)[:, None])
        an = .5+.5*np.sin(np.arctan2(p[:, 1]-HC[:, 1].mean(), p[:, 2]-HC[:, 2].mean())*34); f = np.where(co[:, None], np.array([.60, .50, .36])*(.55+.5*an)[:, None], f); f = np.where(sab[:, None], np.array([.14, .12, .10])*(.8+.4*bruit(p*90))[:, None], f); f = np.where(nez[:, None], f*np.array([.70, .52, .46]), f); na = np.linalg.norm((np.c_[x/s, u[:, 1:]]-np.array([.0125, -.092, .160]))/np.array([.0055, .0045, .007]), axis=1); f = mix(f, .04, sm(1.3, .8, na)[:, None]); bo = sm(.0028, .0008, np.abs(u[:, 1]+.110+(.160-u[:, 2])*.08))*(u[:, 2] > .105)*(u[:, 1] < -.09); f = mix(f, f*.25, bo[:, None])
        pau = sm(1.55, 1.05, oe); f = mix(f, f*.5, pau[:, None]); e = oe < 1.0; ir = np.where((abs(p[:, 1]-eye[1]) < .0024*s)[:, None], .015, np.array([.24, .15, .06])); f = np.where(e[:, None], ir, f); return f, np.where(e, .06, np.where(co, .55, np.where(sab, .55, np.where(nez, .55, .90)))), np.where(e | co | sab, 0., 1.)*(1-.6*nez)
    def blanc(p, m): u = zones(p)[0]; f = np.tile(np.array([.87, .82, .73]), (len(p), 1)); t = (sm(.035, .015, np.linalg.norm((u-np.array([.03, .0, .046]))*[1, 1, .8], axis=1))*.9+zones(p)[3]*.5); return fini(p, mix(f, np.array([.20, .13, .09]), t.clip(0, 1)[:, None]), m)
    def oudah(p, m): q = bruit(p*7+2.2)+.45*bruit(p*21+.7)-.22; t = sm(-.012, .012, p[:, 2]-z(.045)+.30*(q-.5)+.018*m); return fini(p, mix(np.array([.88, .84, .76]), np.array([.36, .19, .10]), t[:, None]), m)
    def tache(p, m): q = bruit(p*[5.5, 6.5, 5.5]+4.4)+.22*bruit(p*30); u = zones(p)[0]; t = np.maximum(sm(.66, .70, q), sm(.0, .03, u[:, 2]+.03)*(p[:, 1] > y(.60))); return fini(p, mix(np.array([.86, .81, .72]), np.array([.13, .10, .085]), t[:, None]), m)
    j = lambda l: [(y(a), z(b)) for a, b in l]; R = dict(av=j([(.475, .175), (.325, .160), (.190, .185)]), ar=j([(.475, -.215), (.335, -.150), (.215, -.275)]), bas=(.24*s, .24*s), haut=(.475*s, .495*s), ecart=(.16, .16), zm=0, cou=(lambda X, Y, Z: (Z > hz-.03*s) & (Y > hy-.13*s) | (Y > hy+.0*s), lambda X, Y, Z: (Z > z(.205)) & (Y > y(.43))), pc=(y(.53), z(.20)), pt=(hy-.03*s, hz-.02*s), queue=dict(w=lambda X, Y, Z: (Z < z(-.300))*sm(y(.50), y(.24), Y)*(abs(X) < .028*s)), pq=(y(.52), z(-.31)), H=.76, couche=.27*s, xp=.07*s)
    A = dict(teintes=[blanc, oudah, tache], src=cuit_sculpte(None, C, sens, .0021, .0024, .022)); fabrique(k, V, F, R, A, [(8000, 1024), (1500, 256)], OUT)

if __name__ == '__main__':
    os.makedirs(SO, exist_ok=True); OUT = {}
    for n, f in E.items():
        if not veut or n in veut: print(n, flush=True); f(n, OUT)
    ecris(OUT)
