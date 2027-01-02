#!/usr/bin/env python3
"""Vraie carte → jeu : tout le district d’Abidjan à l’échelle 1 (Songon à Grand-Bassam, Anyama à la mer).
Usage : abidjan.py <dossier de travail> <étape>   étapes : rues, bati, sol, arbres, eau, lieux, paquet
Sources : Overture Maps / OpenStreetMap (ODbL) ; Open Buildings 2.5D Temporal (Google, CC BY 4.0) pour la hauteur des bâtiments ;
canopée 1 m (Meta et World Resources Institute, CC BY 4.0) ; relief SRTM (Terrain Tiles) ; Copernicus Sentinel-2 (couleurs)."""
import sys, os, math, time, numpy as np, pyarrow.parquet as pq, shapely
from shapely.strtree import STRtree
from pyproj import Transformer
D, ET = sys.argv[1], sys.argv[2]; V, C = D+'/v2/', D+'/c/'; os.makedirs(C, exist_ok=True); T0 = time.time()
LO, LA = -4.02, 5.32; OX, OZ = 0., 22000.; X0, Z0, NX, NZ, CE = -20096, 1920, 434, 280, 128   # cellules de 128 m
X1, Z1 = X0+NX*CE, Z0+NZ*CE
M = Transformer.from_crs('EPSG:4326', f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', always_xy=True)
def J(lon, lat): e, n = M.transform(np.asarray(lon), np.asarray(lat)); return e+OX, OZ-n
def geo(col): 
    g = shapely.from_wkb(np.array(col, dtype=object)); c = shapely.get_coordinates(g); x, z = J(c[:, 0], c[:, 1]); return shapely.set_coordinates(g, np.stack([x, z], 1))
def lire(f, cols): return pq.read_table(V+f+'.parquet', columns=cols)
def dit(*a): print(round(time.time()-T0, 1), *a, flush=True)
CL = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'track', 'pedestrian', 'path', 'footway', 'steps', 'unknown', 'cycleway']
LG = [11, 10, 9.4, 8.6, 7.6, 6.4, 6, 5, 4.6, 3.6, 5, 1.8, 1.9, 2, 4.5, 2]; LMIN = [9, 8, 7, 6.4, 5.6, 4, 3.4, 3.2, 2.8, 2.6, 2.4, 1.2, 1.2, 1.4, 2.8, 1.4]

if ET == 'rues':
    t = lire('routes', ['id', 'names', 'subtype', 'class', 'subclass', 'road_surface', 'road_flags', 'level_rules', 'access_restrictions', 'connectors', 'geometry']).to_pylist(); t = [r for r in t if r['subtype'] in ('road', 'rail')]
    G = geo([r['geometry'] for r in t]); dit('lues', len(t)); nid, NP, E, noms, inom = {}, [], [], [''], {'': 0}
    def noeud(p):
        k = (round(p[0]*2), round(p[1]*2))
        if k not in nid: nid[k] = len(NP); NP.append((p[0], p[1]))
        return nid[k]
    def intervalles(rr, f):
        o = []
        for r in rr or []:
            if f(r): o.append(tuple(r.get('between') or (0., 1.)))
        return o
    for r, g in zip(t, G):
        L = g.length
        if L < .5: continue
        rail = r['subtype'] == 'rail'
        if rail and r['class'] not in ('standard_gauge', 'narrow_gauge', 'light_rail', 'unknown', 'rail'): pass
        c = 16 if rail else CL.index(r['class'] or 'unknown'); su = [(x['value'], x.get('between') or (0, 1)) for x in r['road_surface'] or []]
        pont = intervalles(r['road_flags'], lambda f: 'is_bridge' in f['values']); lien = bool(intervalles(r['road_flags'], lambda f: 'is_link' in f['values'])); chantier = bool(intervalles(r['road_flags'], lambda f: 'is_under_construction' in f['values'])); tun = bool(intervalles(r['road_flags'], lambda f: 'is_tunnel' in f['values']))
        niv = [(x['value'], x.get('between') or (0., 1.)) for x in r['level_rules'] or []]; uni = 0
        for a in r['access_restrictions'] or []:
            w = a.get('when') or {}
            if a['access_type'] == 'denied' and w.get('heading') in ('backward', 'forward') and not w.get('mode') and not w.get('vehicle') and not w.get('using'): uni = 1 if w['heading'] == 'backward' else 2
        n = (r['names'] or {}).get('primary') or ''
        if n not in inom: inom[n] = len(noms); noms.append(n)
        co = [k['at'] for k in r['connectors'] or []]; cut = sorted({0., 1., *[round(x, 9) for x in co], *[round(x, 9) for b in pont for x in b], *[round(x, 9) for v, b in niv for x in b]})
        cut = sorted({*cut, *[k*900/L for k in range(1, int(L//900)+1)]}); cut = [x for i, x in enumerate(cut) if i == 0 or (x-cut[i-1])*L > .4 or x == 1.]
        if len(cut) > 2 and (cut[-1]-cut[-2])*L < .4: cut.pop(-2)
        P = shapely.get_coordinates(g); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])/L
        for a, b in zip(cut, cut[1:]):
            m = (a+b)/2; pa, pb = g.interpolate(a, True), g.interpolate(b, True); q = [(pa.x, pa.y), *map(tuple, P[(d > a+1e-7) & (d < b-1e-7)]), (pb.x, pb.y)]
            s = next((v for v, i in su if i[0] <= m <= i[1]), None); s = {'paved': 1, 'paving_stones': 1, 'unpaved': 2, 'dirt': 2, 'gravel': 2}.get(s, 0); br = any(i[0] <= m <= i[1] for i in pont); nv = max([v for v, i in niv if i[0] <= m <= i[1]] or [0], key=abs)
            l = shapely.LineString(q).simplify(.35); q = shapely.get_coordinates(l); A, B = noeud(q[0]), noeud(q[-1])
            if A == B and l.length < 3: continue
            E.append((A, B, c, s, br, lien, chantier, tun, nv, uni, inom[n], q))
    dit('arêtes', len(E), 'nœuds', len(NP), 'noms', len(noms))
    np.savez(C+'rues.npz', NP=np.array(NP), e=np.array([x[:11] for x in E], np.int32), off=np.cumsum([0]+[len(x[11]) for x in E]), pts=np.concatenate([x[11] for x in E]), noms=np.array(noms, dtype=object)); dit('FIN')

if ET == 'bati':
    from multiprocessing import Pool
    t = lire('bat', ['class', 'subtype', 'num_floors', 'height', 'geometry', 'names']); g = geo(t['geometry'].to_numpy(zero_copy_only=False)); dit('lus', len(g)); g = shapely.make_valid(g) if (~shapely.is_valid(g)).any() else g
    mp = shapely.get_type_id(g) != 3
    for i in np.nonzero(mp)[0]: p = [q for q in shapely.get_parts(g[i]) if q.geom_type == 'Polygon']; g[i] = max(p, key=lambda a: a.area) if p else shapely.Point(0, 0)
    A = shapely.area(g); cl = np.array([x or '' for x in t['class'].to_pylist()], dtype=object); st = np.array([x or '' for x in t['subtype'].to_pylist()], dtype=object); fl = np.array([x or 0 for x in t['num_floors'].to_pylist()]); hh = np.array([x or 0 for x in t['height'].to_pylist()], float); nm = np.array([(x or {}).get('primary') or '' for x in t['names'].to_pylist()], dtype=object)
    ok = A > 5; g, A, cl, st, fl, hh, nm = g[ok], A[ok], cl[ok], st[ok], fl[ok], hh[ok], nm[ok]; mr = shapely.oriented_envelope(g); rt = A/np.maximum(shapely.area(mr), .1); dit('rectangles', len(g), 'peu rectangulaires', (rt < .82).sum())
    def rec(p):   # polygone rectangle → cx, cz, demi-largeur, demi-profondeur, angle
        c = shapely.get_coordinates(p).reshape(-1, 5, 2); a, b, d = c[:, 0], c[:, 1], c[:, 3]; u, v = b-a, d-a; w, h = np.hypot(*u.T), np.hypot(*v.T); m = (c[:, 0]+c[:, 2])/2; return np.stack([m[:, 0], m[:, 1], w/2, h/2, np.arctan2(u[:, 1], u[:, 0])], 1)
    def coupe(wk):   # découpe une forme en L, U, T… en quelques rectangles, dans le repère de son enveloppe
        p = shapely.from_wkb(wk); m = p.minimum_rotated_rectangle; c = np.array(m.exterior.coords); u = c[1]-c[0]; an = math.atan2(u[1], u[0]); o = c[0]; q = shapely.affinity.rotate(p, -an, origin=tuple(o), use_radians=True).simplify(.7); out = []
        def f(q, n):
            x0, y0, x1, y1 = q.bounds; a = q.area; s = (x1-x0)*(y1-y0)
            if a < 6: return
            if n == 0 or a/s > .86: out.append((x0, y0, x1, y1, a)); return
            P = np.array(q.exterior.coords)[:-1]; best = None
            for ax in (0, 1):
                lo, hi = (x0, x1) if ax == 0 else (y0, y1); K = sorted({round(v, 1) for v in P[:, ax] if lo+1.8 < v < hi-1.8})
                if len(K) > 14: K = K[::len(K)//14+1]
                for k in K:
                    b = shapely.box(x0-1, y0-1, k, y1+1) if ax == 0 else shapely.box(x0-1, y0-1, x1+1, k); q1 = q.intersection(b); q2 = q.difference(b); e = sum((z.bounds[2]-z.bounds[0])*(z.bounds[3]-z.bounds[1])-z.area for h in (q1, q2) for z in getattr(h, 'geoms', [h]) if z.area > 4)
                    if best is None or e < best[0]: best = (e, q1, q2)
            if best is None or best[0] > .8*(s-a): out.append((x0, y0, x1, y1, a)); return
            for h in best[1:]:
                for z in getattr(h, 'geoms', [h]):
                    if z.geom_type == 'Polygon' and z.area > 6: f(z, n-1)
        f(q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda a: a.area), 3 if p.area > 250 else 2); r = []
        for x0, y0, x1, y1, a in out:
            k = math.sqrt(min(1, a/((x1-x0)*(y1-y0)))); mx, my = (x0+x1)/2-o[0], (y0+y1)/2-o[1]; r.append((o[0]+mx*math.cos(an)-my*math.sin(an), o[1]+mx*math.sin(an)+my*math.cos(an), (x1-x0)/2*k, (y1-y0)/2*k, an))
        return r
    sim = np.nonzero((rt >= .82) | (A < 70))[0]; dif = np.nonzero(~((rt >= .82) | (A < 70)))[0]; R = rec(mr[sim]); k = np.sqrt(np.minimum(1, rt[sim])); R[:, 2] *= k; R[:, 3] *= k; dit('simples', len(sim), 'à découper', len(dif))
    with Pool(4) as p: Q = p.map(coupe, list(shapely.to_wkb(g[dif])), chunksize=400)
    I = np.concatenate([sim, np.repeat(dif, [len(q) for q in Q])]); R = np.concatenate([R, np.array([r for q in Q for r in q])]); dit('rectangles au total', len(R))
    # hauteur mesurée (4 m de résolution) : le haut des toits
    U = Transformer.from_crs(f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', 'EPSG:32630', always_xy=True); H = np.load(D+'/haut/h.npy'); S = []
    for a, b in ((0, 0), (.5, .5), (-.5, .5), (.5, -.5), (-.5, -.5)):
        x = R[:, 0]+np.cos(R[:, 4])*R[:, 2]*a-np.sin(R[:, 4])*R[:, 3]*b; z = R[:, 1]+np.sin(R[:, 4])*R[:, 2]*a+np.cos(R[:, 4])*R[:, 3]*b; e, n = U.transform(x-OX, OZ-z); i, j = ((608100-n)/4).astype(int).clip(0, H.shape[0]-1), ((e-367000)/4).astype(int).clip(0, H.shape[1]-1); S.append(H[i, j]/2)
    h = np.sort(np.array(S), 0)[3]; cr = [(-4.0205, 5.3235)]; dit('hauteurs', np.percentile(h, [5, 25, 50, 75, 95, 99, 99.9]))
    vrai = np.maximum(hh, fl*3.2)[I]; vrai[vrai > 120] = 0; h = np.where((vrai > 0) & (vrai < 200) & ((vrai > 5) | (h < 2)), vrai, h)
    np.savez(C+'bati.npz', R=R, h=h, cl=cl[I], st=st[I], nm=nm[I], src=I, rt=rt[I], A=A[I]); dit('FIN')

if ET == 'eau':
    t = lire('eau', ['subtype', 'class', 'names', 'geometry']).to_pylist(); g = geo([r['geometry'] for r in t]); W = []; PI = []; RU = []
    for r, q in zip(t, g):
        if q.geom_type in ('Polygon', 'MultiPolygon'):
            if r['class'] == 'swimming_pool': PI += [p for p in getattr(q, 'geoms', [q])]
            elif r['subtype'] == 'physical' or r['class'] in ('fountain',): dit('ignoré', r['class'], (r['names'] or {}).get('primary'), round(q.area/1e6, 2))
            else: W.append(q.buffer(0))
        elif q.geom_type in ('LineString', 'MultiLineString') and r['class'] in ('drain', 'ditch', 'stream', 'canal', 'river'):
            for l in getattr(q, 'geoms', [q]): RU.append((r['class'], l))
    u = shapely.union_all(W).intersection(shapely.box(X0-300, Z0-300, X1+300, Z1+300)); u = shapely.make_valid(u.simplify(.6)); P = [p for p in shapely.get_parts(u) if p.geom_type == 'Polygon' and p.area > 40]; dit('étendues d’eau', len(P), 'km²', round(sum(p.area for p in P)/1e6), 'points', sum(shapely.get_num_coordinates(p) for p in P), 'piscines', len(PI), 'rus', len(RU))
    np.savez(C+'eau.npz', eau=shapely.to_wkb(np.array(P)), pis=shapely.to_wkb(np.array(PI)), ruc=np.array([c for c, _ in RU]), rug=shapely.to_wkb(np.array([l for _, l in RU])))
    from PIL import Image, ImageDraw; k = 25; im = Image.new('RGB', (int((X1-X0)/k), int((Z1-Z0)/k)), 'white'); d = ImageDraw.Draw(im); q = lambda c: [((x-X0)/k, (z-Z0)/k) for x, z in c]
    for p in sorted(P, key=lambda p: -p.area): d.polygon(q(p.exterior.coords), fill='#7ab'); [d.polygon(q(i.coords), fill='white') for i in p.interiors]
    z = np.load(C+'rues.npz', allow_pickle=True)
    for i, c in ((3, '#bbb'), (2, '#444'), (1, '#c0c'), (0, '#d00'), (-1, '#0a0')):
        for j in np.nonzero(z['e'][:, 4] > 0 if i < 0 else z['e'][:, 2] == i)[0]: d.line(q(z['pts'][z['off'][j]:z['off'][j+1]]), fill=c, width=4 if i < 0 else 2)
    im.save(D+'/eau.png'); dit('FIN')

UT = lambda: Transformer.from_crs(f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', 'EPSG:32630', always_xy=True)
if ET == 'relief':   # altitude tous les 64 m, adoucie ; l’eau à 0, les berges basses
    from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, minimum_filter
    from PIL import Image, ImageDraw
    A = np.load(D+'/alt.npy'); A = np.clip(A, 0, 160); W = shapely.from_wkb(np.load(C+'eau.npz', allow_pickle=True)['eau']); s = 16; w, h = (X1-X0)//s, (Z1-Z0)//s
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); q = lambda c: [((x-X0)/s, (z-Z0)/s) for x, z in c.coords]
    for p in sorted(W, key=lambda p: -p.area): d.polygon(q(p.exterior), fill=1); [d.polygon(q(i), fill=0) for i in p.interiors]
    eau = np.array(im) > 0; dr = distance_transform_edt(~eau)*s
    gx, gz = np.meshgrid(X0+(np.arange(w)+.5)*s, Z0+(np.arange(h)+.5)*s); inv = Transformer.from_crs(f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', 'EPSG:4326', always_xy=True); lo, la = inv.transform(gx-OX, OZ-gz); n = 2**13*256; px = (lo+180)/360*n-4000*256-.5; py = (1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-3970*256-.5
    H = map_coordinates(A, [py, px], order=1, mode='nearest').astype(np.float32); m = (~eau).astype(np.float32); H = np.where(eau, 0, H)
    # SRTM voit les toits et les arbres : on garde le bas, puis on adoucit
    Hb = minimum_filter(np.where(eau, 999, H), 5); Hb = np.where(Hb > 900, H, Hb); f = lambda a, k: gaussian_filter(a*m, k)/np.maximum(gaussian_filter(m, k), 1e-3); H = f(H*.45+Hb*.55, 3.4); r = np.clip(dr/150, 0, 1); r = r*r*(3-2*r); H = 1.15+np.maximum(0, H-1.15)*r; H = np.where(eau, 1.15, H); H = gaussian_filter(H, 1.6)
    k = 64//s; nx, nz = NX*2+1, NZ*2+1; X, Z = np.meshgrid(np.arange(nx)*k-.5, np.arange(nz)*k-.5); G = map_coordinates(H, [Z, X], order=1, mode='nearest'); np.savez(C+'relief.npz', G=np.round(G*20).astype(np.int16), dr=dr[::1].astype(np.float32), eau=eau); dit('altitudes', G.min(), np.percentile(G, [25, 50, 75, 95]), G.max(), G.shape)
    pente = np.hypot(*np.gradient(G, 64)); dit('pentes %', np.percentile(pente*100, [50, 90, 99, 99.9])); Image.fromarray(np.clip(G*2.2, 0, 255).astype(np.uint8)).save(D+'/relief.png')

if ET == 'rues2':   # tabliers des ponts et des échangeurs, largeur réelle entre les façades, façades reculées
    z = np.load(C+'rues.npz', allow_pickle=True); E, off, P, NP = z['e'], z['off'], z['pts'], z['NP']; n = len(E); W = shapely.from_wkb(np.load(C+'eau.npz', allow_pickle=True)['eau']); G = np.load(C+'relief.npz')['G']/20
    from scipy.ndimage import map_coordinates; 
    def alt(x, z_): r = map_coordinates(G, [(np.atleast_1d(z_)-Z0)/64, (np.atleast_1d(x)-X0)/64], order=1, mode='nearest'); return r if np.ndim(x) else r[0]
    Li = shapely.linestrings(P, indices=np.repeat(np.arange(n), np.diff(off))); Lg = shapely.length(Li); U = shapely.union_all(W); shapely.prepare(U); lw = np.zeros(n); c = np.nonzero(shapely.intersects(U, Li))[0]; lw[c] = shapely.length(shapely.intersection(Li[c], U))
    br = (E[:, 4] > 0) | ((lw > 7) & (E[:, 2] <= 10)) | ((E[:, 2] == 16) & (lw > 7)); br &= E[:, 7] == 0; dit('ponts', br.sum(), 'sur l’eau', ((lw > 7) & br).sum(), 'longueur km', Lg[br].sum()/1e3)
    adj = [[] for _ in NP]
    for i in range(n): adj[E[i, 0]].append(i); adj[E[i, 1]].append(i)
    # chaînes de ponts → hauteur au-dessus du sol en chaque nœud
    H = np.zeros(len(NP)); vu = np.zeros(n, bool); prof = {}
    for i in np.nonzero(br)[0]:
        if vu[i]: continue
        ch, pile = [], [i]; vu[i] = True
        while pile:
            a = pile.pop(); ch.append(a)
            for q in E[a, :2]:
                for b in adj[q]:
                    if br[b] and not vu[b]: vu[b] = True; pile.append(b)
        L = Lg[ch].sum(); ww = lw[ch].sum(); nd = set(E[ch, :2].ravel()); bord = [q for q in nd if any(not br[b] and E[b, 2] <= 10 for b in adj[q])] or list(nd)[:1]
        # distance de chaque nœud du pont au bord le plus proche, le long du pont
        import heapq; ds = {q: 0. for q in bord}; hp = [(0., q) for q in bord]
        while hp:
            d, q = heapq.heappop(hp)
            if d > ds.get(q, 1e9): continue
            for b in adj[q]:
                if br[b] and vu[b]:
                    v = E[b, 1] if E[b, 0] == q else E[b, 0]
                    if d+Lg[b] < ds.get(v, 1e9): ds[v] = d+Lg[b]; heapq.heappush(hp, (d+Lg[b], v))
        eau = ww > .25*L and ww > 25; top = 6.2 if not eau else (9. if L > 500 else 6. if L > 150 else 2.2); base = 6.2 if not eau else (1.2 if L < 150 else 2.6)
        if not eau and L < 12: top = base = .5   # ponceau sur un caniveau
        for a in ch: prof[a] = (top, base, eau)
        for q in nd: H[q] = max(H[q], base+(top-base)*min(1, ds.get(q, 0)/130)) if eau else max(H[q], top)
    # rampes : la hauteur descend de 5,5 % en s’éloignant du pont, jamais sur la voie qui passe dessous
    hp = [(-h, q) for q, h in enumerate(H) if h > .3]; heapq.heapify(hp)
    while hp:
        h, q = heapq.heappop(hp); h = -h
        if h < H[q]-1e-6: continue
        for b in adj[q]:
            if br[b] or E[b, 2] > 10: continue
            v = E[b, 1] if E[b, 0] == q else E[b, 0]; k = h-Lg[b]*.055
            if k > H[v]+.05: H[v] = k; heapq.heappush(hp, (-k, v))
    # sommets : profil en hauteur, avec des points tous les 12 m sur les parties surélevées
    NPts, NO, TB = [], [0], []; deck = (H[E[:, 0]] > .05) | (H[E[:, 1]] > .05) | br
    for i in range(n):
        q = P[off[i]:off[i+1]]
        if not deck[i]: NPts.append(q); NO.append(NO[-1]+len(q)); TB.append(np.zeros(len(q))); continue
        l = Li[i]; m = max(1, int(Lg[i]//12)); s = np.unique(np.concatenate([np.linspace(0, Lg[i], m+1), [shapely.line_locate_point(l, shapely.Point(p)) for p in q]])); s = s[np.concatenate([[True], np.diff(s) > .5])]; s[-1] = Lg[i]; p = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); a, b = H[E[i, 0]], H[E[i, 1]]; t = s/Lg[i]
        if i in prof:
            top, base, eau = prof[i]; g0, g1 = alt(*p[0])+a, alt(*p[-1])+b
            if eau: mid = np.minimum(1, np.minimum(s, Lg[i]-s)/130); c = np.maximum(g0+(g1-g0)*t, g0+(g1-g0)*t+(max(g0, g1, 1.15+top)-(g0+(g1-g0)*t))*np.sin(np.minimum(1, mid)*np.pi/2)**2 if Lg[i] > 60 else 0)
            else: c = g0+(g1-g0)*t
        else: # rampe : lisse entre les deux nœuds, au plus 5,5 %
            c = alt(p[:, 0], p[:, 1])+np.maximum(0, np.maximum(a-s*.055, b-(Lg[i]-s)*.055)); c[0] = alt(*p[0])+a; c[-1] = alt(*p[-1])+b
        NPts.append(p); NO.append(NO[-1]+len(p)); TB.append(np.maximum(0, c-alt(p[:, 0], p[:, 1])))
    P2 = np.concatenate(NPts); TB = np.concatenate(TB); NO = np.array(NO); dit('surélevés', deck.sum(), 'max', TB.max(), 'points', len(P2))
    # largeur possible entre les bâtiments
    b = np.load(C+'bati.npz', allow_pickle=True); R = b['R']; cs, sn = np.cos(R[:, 4]), np.sin(R[:, 4]); co = np.stack([np.stack([R[:, 0]+cs*R[:, 2]*i-sn*R[:, 3]*j, R[:, 1]+sn*R[:, 2]*i+cs*R[:, 3]*j], 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); B = shapely.polygons(co); tr = STRtree(B); dit('arbre')
    k = np.maximum(1, (Lg/9).astype(int)); I = np.repeat(np.arange(n), k); ss = (np.arange(len(I))-np.repeat(np.cumsum(k)-k, k)+.5)/np.repeat(k, k)*Lg[I]; Q = shapely.line_interpolate_point(Li[I], ss); (qi, bi), dd = tr.query_nearest(Q, max_distance=9, return_distance=True, all_matches=False); cd = np.full(len(I), 9.); cd[qi] = dd; o = np.lexsort((cd, I)); cd = cd[o]; st = np.cumsum(k)-k; p25 = cd[st+(k*.25).astype(int)]
    LGa, LMa = np.array(LG+[4.]), np.array(LMIN+[3.]); cl = E[:, 2]; w = np.clip(2*p25-.7, LMa[cl], LGa[cl]); w[deck] = np.maximum(w[deck], LGa[cl[deck]]*.92); lien = E[:, 5] > 0; w[lien] = np.minimum(w[lien], 6.4); dit('largeurs', [(CL[c], round(w[cl == c].mean(), 1)) for c in range(10)])
    np.savez(C+'rues2.npz', e=E, off=NO, pts=P2, tb=TB, w=w, H=H, deck=deck, br=br, noms=z['noms'], NP=NP); dit('FIN')

if ET == 'bati2':   # recule les façades hors des rues, oriente chaque bâtiment vers sa rue, couleur du toit
    z = np.load(C+'rues2.npz', allow_pickle=True); E, off, P, w, deck = z['e'], z['off'], z['pts'], z['w'], z['deck']; n = len(E); Li = shapely.linestrings(P, indices=np.repeat(np.arange(n), np.diff(off))); b = np.load(C+'bati.npz', allow_pickle=True); R = b['R'].copy(); h = b['h']; A = R[:, 2]*R[:, 3]*4
    use = np.nonzero((E[:, 2] <= 10) & (E[:, 7] == 0))[0]; LU = Li[use]; WU = w[use]; tr = STRtree(LU)
    def poly(R): cs, sn = np.cos(R[:, 4]), np.sin(R[:, 4]); return shapely.polygons(np.stack([np.stack([R[:, 0]+cs*R[:, 2]*i-sn*R[:, 3]*j, R[:, 1]+sn*R[:, 2]*i+cs*R[:, 3]*j], 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1))
    mort = np.zeros(len(R), bool)
    for it in range(4):
        B = poly(R); bi, li = tr.query(B, predicate='dwithin', distance=5.6); d = shapely.distance(B[bi], LU[li]); pen = WU[li]/2+.45-d; k = pen > .05; bi, li, pen = bi[k], li[k], pen[k]
        if it == 0: dit('débordent', len(np.unique(bi)))
        if not len(bi): break
        c = shapely.points(R[bi, :2]); s = shapely.line_locate_point(LU[li], c); q = shapely.get_coordinates(shapely.line_interpolate_point(LU[li], s)); v = R[bi, :2]-q; l = np.hypot(*v.T); v /= np.maximum(l, .01)[:, None]
        if it == 3:   # encore dans la rue : on rogne ou on retire
            mort[bi[pen > .5]] = True; break
        o = np.argsort(pen); D2 = np.zeros((len(R), 2)); D2[bi[o]] = (v*np.minimum(pen, 2.2)[:, None])[o]; R[:, :2] += D2
    dit('retirés', mort.sum())
    # côté rue : la face qui regarde la rue la plus proche
    use2 = np.nonzero((E[:, 2] <= 8) & (E[:, 7] == 0))[0]; t2 = STRtree(Li[use2]); c = shapely.points(R[:, :2]); (qi, li), dd = t2.query_nearest(c, max_distance=70, return_distance=True, all_matches=False); dr = np.full(len(R), 99.); ir = np.full(len(R), -1); dr[qi] = dd; ir[qi] = use2[li]
    q = np.zeros((len(R), 2)); k = ir >= 0; q[k] = shapely.get_coordinates(shapely.line_interpolate_point(Li[ir[k]], shapely.line_locate_point(Li[ir[k]], c[k])))-R[k, :2]; a = R[:, 4]; best = np.full(len(R), -1e9); F = np.zeros(len(R), int)
    for f in range(4):   # normales : 0:+z' 1:+x' 2:-z' 3:-x'
        an = a+np.pi/2-f*np.pi/2; de = np.where(f % 2 == 0, R[:, 3], R[:, 2]); s = np.where(k, (q[:, 0]*np.cos(an)+q[:, 1]*np.sin(an))-de, 0)+np.where(f % 2 == 0, R[:, 2], R[:, 3])*.25; m = s > best; best[m] = s[m]; F[m] = f
    # angle du jeu : +z local = façade ; x = largeur
    fa = a+np.pi/2-F*np.pi/2; yaw = np.arctan2(np.cos(fa), np.sin(fa)); hw = np.where(F % 2 == 0, R[:, 2], R[:, 3]); hd = np.where(F % 2 == 0, R[:, 3], R[:, 2]); esp = np.where(k, dr-hd-np.where(k, w[ir], 0)/2, 99)
    u = UT(); V = np.load(D+'/s2.npy'); e, nn = u.transform(R[:, 0]-OX, OZ-R[:, 1]); i, j = ((608100-nn)/10).astype(int).clip(0, V.shape[0]-1), ((e-367000)/10).astype(int).clip(0, V.shape[1]-1); rgb = V[i, j]
    np.savez(C+'bati2.npz', x=R[:, 0], z=R[:, 1], hw=hw, hd=hd, yaw=yaw, h=h, esp=esp, rue=np.where(k, E[ir, 2], 99), rgb=rgb, mort=mort, cl=b['cl'], st=b['st'], nm=b['nm'], src=b['src'], A=b['A']); dit('FIN', len(R))

if ET == 'arbres':   # sommets des couronnes dans la canopée à 1 m
    from scipy.ndimage import maximum_filter, uniform_filter
    from multiprocessing import Pool
    A = np.load(D+'/chm.npy', mmap_mode='r'); t = np.load(D+'/chm_tr.npy'); inv = Transformer.from_crs('EPSG:3857', f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', always_xy=True)
    def bloc(i):
        a = np.asarray(A[max(0, i-8):i+1008]); o = min(i, 8); from scipy.ndimage import gaussian_filter; g = gaussian_filter(a.astype(np.float32), 1.3)+np.random.default_rng(i+1).random(a.shape, np.float32)*.02; m = maximum_filter(g, 9) == g; m &= a >= 3; f = uniform_filter((a > 3).astype(np.float32), 9)
        r, c = np.nonzero(m[o:o+1000]); rng = np.random.default_rng(i); k = rng.random(len(r)); a2, f2 = a[o:o+1000][r, c], f[o:o+1000][r, c]
        x = t[2]+(c+.5+(k-.5)*.8)*t[0]; y = t[5]+(r+i+.5)*t[4]; e, n = inv.transform(x, y); return np.stack([e+OX, OZ-n, a2, f2*100], 1).astype(np.float32)
    with Pool(3) as p: Q = np.concatenate(p.map(bloc, range(0, A.shape[0], 1000), chunksize=1))
    dit('sommets', len(Q)); np.save(C+'arbres0.npy', Q); dit('FIN')

COM = ['', 'Songon', 'Yopougon', 'Abobo', 'Anyama', 'Attécoubé', 'Adjamé', 'Le Plateau', 'Treichville', 'Cocody', 'Marcory', 'Koumassi', 'Port-Bouët', 'Bingerville', 'Grand-Bassam']
HAB = dict(nature=0, foret=1, sable=2, precaire=3, cour=4, eco=5, villa=6, immeuble=7, affaires=8, industrie=9, marche=10, equip=11, aero=12, champ=13, cimetiere=14, parc=15)
if ET == 'cellules':   # commune, quartier et manière d’habiter de chaque carré de 128 m
    from scipy.ndimage import uniform_filter
    t = pq.read_table(D+'/communes.parquet').to_pylist(); g = geo([r['geometry'] for r in t]); gx, gz = np.meshgrid(X0+(np.arange(NX)+.5)*CE, Z0+(np.arange(NZ)+.5)*CE); pt = shapely.points(gx.ravel(), gz.ravel()); com = np.zeros(len(pt), np.uint8); qua = np.zeros(len(pt), np.uint16); QN = ['']
    CO = []
    for r, q in zip(t, g):
        n = r['names']['primary'].replace('Commune de ', ''); 
        if n in COM and n: CO.append((q.area, COM.index(n), q))
    for _, i, q in sorted(CO, key=lambda a: -a[0]): shapely.prepare(q); com[shapely.contains(q, pt)] = i
    for a, n, q in sorted([(q.area, r['names']['primary'], q) for r, q in zip(t, g) if r['subtype'] in ('neighborhood', 'locality', 'macrohood', 'microhood') and r['names']['primary'].replace('Commune de ', '') not in COM and q.area > 3e4], key=lambda a: -a[0]):
        shapely.prepare(q); m = shapely.contains(q, pt)
        if m.any(): QN.append(n); qua[m] = len(QN)-1
    b = np.load(C+'bati2.npz', allow_pickle=True); ok = ~b['mort']; cx, cz = ((b['x']-X0)//CE).astype(int), ((b['z']-Z0)//CE).astype(int); ok &= (cx >= 0) & (cx < NX) & (cz >= 0) & (cz < NZ); ci = (cz*NX+cx)[ok]; ar = (b['hw']*b['hd']*4)[ok]; hh = b['h'][ok]; S = lambda v: uniform_filter(np.bincount(ci, v, NX*NZ).reshape(NZ, NX), 3)
    nb, su, h2, s2, haut = S(None), S(ar), S(ar*hh), S(ar*ar), S((hh > 9)*ar); moy = su/np.maximum(nb, .1); grand = s2/np.maximum(su, 1); couv = su/CE**2; hm = h2/np.maximum(su, 1)
    A = np.load(C+'arbres0.npy'); ax, az = ((A[:, 0]-X0)//CE).astype(int), ((A[:, 1]-Z0)//CE).astype(int); k = (ax >= 0) & (ax < NX) & (az >= 0) & (az < NZ); veg = uniform_filter(np.bincount((az*NX+ax)[k], np.minimum(A[k, 2], 12)**1.3, NX*NZ).reshape(NZ, NX), 3)/CE**2
    u = UT(); S2 = np.load(D+'/s2.npy').astype(np.float32); vv = np.stack([uniform_filter(S2[:, :, c], 12) for c in range(3)], -1); e, n = u.transform(gx-OX, OZ-gz); rgb = vv[((608100-n)/10).astype(int).clip(0, S2.shape[0]-1), ((e-367000)/10).astype(int).clip(0, S2.shape[1]-1)]; vert = (2*rgb[..., 1]-rgb[..., 0]-rgb[..., 2])
    H = np.zeros((NZ, NX), np.uint8); H[(veg > .10) & (couv < .04)] = 1; H[(couv < .04) & (veg <= .10)] = 0
    bati = couv >= .04; c2 = com.reshape(NZ, NX); H[bati] = 4; aise = np.isin(c2, [9, 13, 10, 12, 14, 4, 1]); H[bati & (couv < .30) & (moy > 65)] = 5; H[bati & (couv < .30) & (moy > 65) & np.isin(c2, [9, 10, 13, 14])] = 6; H[bati & (c2 == 9) & (moy > 95) & (couv < .46)] = 6; H[bati & (couv < .2) & (moy <= 65)] = 5; H[bati & (moy < 64) & (couv > .36)] = 3; H[bati & (haut > .22*su) & (couv > .14)] = 7; H[(c2 == 7) & bati] = 8
    # occupation du sol relevée
    so = lire('sol', ['subtype', 'class', 'geometry']).to_pylist(); sg = geo([r['geometry'] for r in so]); P2 = pt; te = lire('terre', ['subtype', 'class', 'geometry']).to_pylist(); tg = geo([r['geometry'] for r in te]); Hf = H.ravel()
    def pose(R, G, cond, code, cc=None):
        q = shapely.union_all([x for r, x in zip(R, G) if cond(r) and x.geom_type in ('Polygon', 'MultiPolygon')]).buffer(0); shapely.prepare(q); m = shapely.contains(q, pt); m = m if cc is None else m & cc.ravel(); Hf[m] = code; dit('occupation', code, m.sum())
    pose(te, tg, lambda r: r['subtype'] == 'forest', 1, couv < .06); pose(te, tg, lambda r: r['subtype'] == 'sand', 2, couv < .1); pose(so, sg, lambda r: r['class'] in ('farmland', 'orchard', 'farmyard', 'meadow', 'plant_nursery'), 13, couv < .12); pose(so, sg, lambda r: r['class'] in ('industrial', 'works'), 9); pose(so, sg, lambda r: r['class'] in ('retail',), 10, couv > .1); pose(so, sg, lambda r: r['class'] in ('school', 'university', 'college', 'hospital'), 11); pose(so, sg, lambda r: r['class'] in ('cemetery', 'grave_yard'), 14, couv < .2); pose(so, sg, lambda r: r['class'] in ('park', 'golf_course', 'zoo', 'nature_reserve', 'green', 'village_green'), 15, couv < .12); pose(so, sg, lambda r: r['class'] in ('military', 'base', 'barracks'), 12)
    inf = lire('infra', ['subtype', 'class', 'names', 'geometry']).to_pylist(); ig = geo([r['geometry'] for r in inf]); pose(inf, ig, lambda r: r['class'] in ('international_airport', 'airport', 'municipal_airport', 'regional_airport', 'runway', 'taxiway'), 12); dit([(r['class'], (r['names'] or {}).get('primary')) for r in inf if r['subtype'] == 'airport' and r['class'] not in ('taxiway', 'helipad', 'airport_gate')][:12])
    np.savez(C+'cellules.npz', com=com, qua=qua, QN=np.array(QN, dtype=object), hab=H, vert=vert, couv=couv, moy=moy, nb=nb, veg=veg, rgb=rgb)
    from collections import Counter; inv = {v: k for k, v in HAB.items()}
    for i in range(1, len(COM)): m = com.reshape(NZ, NX) == i; c = Counter(H[m].tolist()); dit(COM[i], m.sum(), [(inv[a], round(100*n/m.sum())) for a, n in c.most_common(6)], 'bât/ha', round(nb[m & bati].mean()/1.638, 1), 'moy m²', round(np.median(moy[m & bati])), 'couvert', round(couv[m & bati].mean(), 2))
    from PIL import Image; pal = np.array([(170, 190, 130), (30, 90, 40), (240, 220, 160), (200, 40, 40), (225, 150, 90), (240, 210, 120), (110, 170, 230), (150, 90, 200), (60, 60, 160), (120, 120, 120), (255, 0, 255), (255, 255, 255), (90, 90, 90), (190, 200, 80), (0, 120, 120), (100, 220, 100)], np.uint8); im = pal[H]; im[np.load(C+'relief.npz')['eau'][4::8, 4::8]] = (120, 170, 190); Image.fromarray(im).resize((NX*3, NZ*3), 0).save(D+'/hab.png'); dit('FIN')

if ET == 'reperes':   # où sont vraiment les monuments : cherche par nom
    import re; b = np.load(C+'bati2.npz', allow_pickle=True); mot = re.compile(sys.argv[3], re.I)
    for i in np.nonzero([bool(mot.search(n)) for n in b['nm']])[0][:60]: print('bât', b['nm'][i], round(b['x'][i]), round(b['z'][i]), 'l/2', round(b['hw'][i], 1), round(b['hd'][i], 1), 'cap', round(b['yaw'][i], 2), 'h', b['h'][i], 'mort' if b['mort'][i] else '')
    for f in ('lieux', 'infra', 'sol', 'terre', 'eau'):
        t = pq.read_table(V+f+'.parquet').to_pylist(); g = geo([r['geometry'] for r in t])
        for r, q in zip(t, g):
            n = (r['names'] or {}).get('primary') or ''
            if mot.search(n): c = q.centroid; print(f, r.get('basic_category') or r.get('class'), '|', n, '|', round(c.x), round(c.y), q.geom_type, round(q.area))
    z = np.load(C+'rues2.npz', allow_pickle=True)
    for i in [i for i, n in enumerate(z['noms']) if mot.search(n)][:12]: k = np.nonzero(z['e'][:, 10] == i)[0]; p = np.concatenate([z['pts'][z['off'][j]:z['off'][j+1]] for j in k]); print('rue', z['noms'][i], len(k), p.min(0).round(), p.max(0).round(), 'tablier', max(z['tb'][z['off'][j]:z['off'][j+1]].max() for j in k).round(1))

TB = dict(cour=0, villa=1, immeuble=2, boutiques=3, entrepot=4, ecole=5, hopital=6, eglise=7, mosquee=8, bureaux=9, annexe=10, baraque=11, hotel=12, halle=13, station=14, eco=15)
CAT = ['ecole', 'universite', 'hopital', 'eglise', 'mosquee', 'mairie', 'police', 'marche', 'gare', 'bateau', 'stade', 'hotel', 'station', 'pharmacie', 'maquis', 'restaurant', 'boutique', 'banque', 'plage', 'parc', 'musee', 'monument', 'galerie', 'spectacle', 'garage', 'coiffure', 'aeroport', 'atelier']
if ET == 'lieux':
    import json, re, unicodedata; B2C = {'elementary_school': 0, 'middle_school': 0, 'high_school': 0, 'preschool': 0, 'place_of_learning': 0, 'college_university': 1, 'campus_building': 1, 'hospital': 2, 'health_care': 2, 'outpatient_care_facility': 2, 'christian_place_of_worship': 3, 'muslim_place_of_worship': 4, 'government_office': 5, 'courthouse': 5, 'community_center': 5, 'police_station': 6, 'stadium_arena': 10, 'hotel': 11, 'resort': 11, 'lodging': 11, 'gas_station': 12, 'pharmacy_and_drug_store': 13, 'bar': 14, 'lounge': 14, 'dance_club': 14, 'restaurant': 15, 'casual_eatery': 15, 'fast_food_restaurant': 15, 'fashion_and_apparel_store': 16, 'shopping': 16, 'electronics_store': 16, 'food_and_beverage_store': 16, 'hardware_home_and_garden_store': 16, 'convenience_store': 16, 'bank_or_credit_union': 17, 'financial_service': 17, 'beach': 18, 'park': 19, 'museum': 20, 'art_gallery': 20, 'monument': 21, 'cultural_center': 23, 'theatre_venue': 23, 'movie_theater': 23, 'shopping_mall': 22, 'automotive_service': 24, 'vehicle_parts_store': 24, 'personal_or_beauty_service': 25, 'building_or_construction_service': 27, 'home_service': 27}
    PUB = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 18, 19, 20, 21, 23, 26}; t = lire('lieux', ['names', 'basic_category', 'confidence', 'operating_status', 'geometry']).to_pylist(); g = geo([r['geometry'] for r in t]); L = []
    for r, q in zip(t, g):
        n = re.sub(r'\s+', ' ', (r['names'] or {}).get('primary') or '').strip(); c = B2C.get(r['basic_category']); low = n.lower()
        if re.match(r'(grand |petit |nouveau )?march[ée]\b', low): c = 7
        elif re.match(r'(gare|gbaka|w[ôo]r[ôo])', low): c = 9 if 'lagunaire' in low else 8
        elif re.search(r'commissariat|gendarmerie', low): c = 6
        elif re.match(r'(mairie|pr[ée]fecture|sous-pr)', low): c = 5
        elif re.match(r'pharmacie', low): c = 13
        elif re.match(r'(chu|chr|h[ôo]pital|centre hospitalier|csu|formation sanitaire|dispensaire|maternit)', low): c = 2
        elif re.match(r'(lyc[ée]e|coll[èe]ge|epp|epv|[ée]cole|gs |groupe scolaire)', low): c = 0
        elif re.match(r'(mosqu[ée]e)', low): c = 4
        elif re.match(r'(paroisse|[ée]glise|temple|cath[ée]drale|chapelle)', low): c = 3
        elif re.match(r'(stade|complexe sportif|terrain)', low): c = 10
        if c is None or r['operating_status'] == 'permanently_closed' or (r['confidence'] or 0) < (.45 if c in PUB else .3): continue
        L.append((c, n if c in PUB and 3 < len(n) < 60 and not re.search(r'(.)\1{3}|\d{5}|@|http', n) else '', q.x, q.y, r['confidence'] or 0))
    for r, q in zip(*(lambda i: (i, geo([r['geometry'] for r in i])))(lire('infra', ['class', 'names', 'geometry']).to_pylist())):
        n = (r['names'] or {}).get('primary') or ''; p = q.centroid
        if r['class'] == 'bus_station': L.append((8, n, p.x, p.y, 1))
        if r['class'] == 'ferry_terminal': L.append((9, n or 'Gare lagunaire', p.x, p.y, 1))
    L = [l for l in L if X0+80 < l[2] < X1-80 and Z0+80 < l[3] < Z1-80]; L.sort(key=lambda l: (-(l[1] != ''), -l[4])); K = []; vus = {}
    for l in L:
        k = [(int(l[2]//60)+i, int(l[3]//60)+j, l[0]) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        if any((l[2]-o[2])**2+(l[3]-o[3])**2 < (55**2 if l[0] in PUB else 14**2) for q in k for o in vus.get(q, ())): continue
        vus.setdefault((int(l[2]//60), int(l[3]//60), l[0]), []).append(l); K.append(l)
    from collections import Counter; dit(len(L), '→', len(K), Counter(CAT[k[0]] for k in K)); json.dump([[k[0], k[1], round(k[2], 1), round(k[3], 1)] for k in K], open(C+'lieux.json', 'w'), ensure_ascii=False); dit([k[1] for k in K if k[0] == 7][:40]); dit([k[1] for k in K if k[0] == 6][:30])

if ET == 'paquet':
    import json, struct; O = sys.argv[3]; os.makedirs(O, exist_ok=True); S = {}; J_ = {}
    ce = np.load(C+'cellules.npz', allow_pickle=True); hab, com = ce['hab'], ce['com'].reshape(NZ, NX); veg = ce['veg']
    # --- bâtiments
    b = np.load(C+'bati2.npz', allow_pickle=True); x, z, hw, hd, yaw, h, esp, rue, rgb, cl, nm = [b[k] for k in ('x', 'z', 'hw', 'hd', 'yaw', 'h', 'esp', 'rue', 'rgb', 'cl', 'nm')]; mort = b['mort'].copy(); eau = np.load(C+'relief.npz')['eau']; s = 16
    lieux = json.load(open(C+'lieux.json')); ix, iz = ((x-X0)//CE).astype(int), ((z-Z0)//CE).astype(int); mort |= (ix < 0) | (ix >= NX) | (iz < 0) | (iz >= NZ); ok0 = ~mort; e = np.zeros(len(x), bool); e[ok0] = eau[((z[ok0]-Z0)//s).astype(int), ((x[ok0]-X0)//s).astype(int)]; mort |= e & (hw*hd*4 < 400)
    try: import importlib.util as iu; sp = iu.spec_from_file_location('reperes_v', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monuments.py')); mo = iu.module_from_spec(sp); sp.loader.exec_module(mo); m2 = mo.efface(x, z, hw, hd, nm); mort |= m2; dit('sous les monuments', m2.sum())
    except FileNotFoundError: pass
    V_ = ~mort; ix, iz = ix.clip(0, NX-1), iz.clip(0, NZ-1); H = hab[iz, ix]; co = com[iz, ix]; A = hw*hd*4; sA = b['A']
    T = np.zeros(len(x), np.uint8); T[H == 5] = 15; T[H == 6] = 1; T[H == 3] = 11; T[(H == 9) & (A > 180)] = 4; T[(A > 900) & (h > 3.5) & (h < 14) & (H != 8)] = 4; T[(h >= 8.6)] = 2; T[(H == 8) & (h >= 6)] = 9; T[(h >= 24) & np.isin(co, [7, 9, 10, 8])] = 9; T[(A < 15) & (h < 5)] = 10; T[(H == 11) & (A > 90) & (h < 8.6)] = 5; T[(H == 10) & (A > 250) & (h < 8)] = 13
    cm = {'school': 5, 'kindergarten': 5, 'college': 5, 'university': 5, 'hospital': 6, 'clinic': 6, 'church': 7, 'chapel': 7, 'cathedral': 7, 'mosque': 8, 'warehouse': 4, 'industrial': 4, 'hangar': 4, 'factory': 4, 'office': 9, 'government': 9, 'commercial': 3, 'retail': 3, 'hotel': 12, 'apartments': 2, 'hut': 11}
    for k, v in cm.items(): m = cl == k; T[m & (A > 20)] = v
    T[(T == 2) & (h < 5.5)] = 15; T[(T == 9) & (h < 5.5)] = 3
    cx = np.floor(x/50).astype(int); cz = np.floor(z/50).astype(int); D2 = {}
    for i in np.nonzero(V_)[0]: D2.setdefault((cx[i], cz[i]), []).append(i)
    pose = {0: 5, 1: 5, 2: 6, 3: 7, 4: 8, 11: 12, 12: 14}
    for c, n, lx, lz in lieux:
        if c not in pose: continue
        k = [i for a in (-1, 0, 1) for d in (-1, 0, 1) for i in D2.get((int(lx//50)+a, int(lz//50)+d), ())]; best, bd = None, 45
        for i in k:
            q = math.hypot(x[i]-lx, z[i]-lz)-min(hw[i], hd[i]); 
            if A[i] < (110 if c in (3, 4, 2) else 60) or T[i] == 9 or c == 12: continue
            if q < bd: best, bd = i, q
        if best is not None: T[best] = pose[c]
    com_rue = np.isin(rue, [1, 2, 3, 4]) & (esp < 14) | (H == 10) | (np.isin(H, [4, 7]) & (rue <= 5) & (esp < 6)); f2 = np.where(esp > 40, 0, np.where(com_rue & (A > 18), 2, 1)).astype(np.uint32); T[(f2 == 2) & np.isin(T, [0, 15]) & (A > 60) & (np.random.default_rng(3).random(len(x)) < .5)] = 3
    o = np.nonzero(V_)[0]; o = o[np.argsort((iz*NX+ix)[o], kind='stable')]; ci = (iz*NX+ix)[o]; S['bc'] = np.searchsorted(ci, np.arange(NX*NZ+1)).astype(np.uint32); q10 = lambda v: np.clip(np.round(v*8), 0, 1023).astype(np.uint32)
    S['ba'] = q10(x[o]-X0-ix[o]*CE) | q10(z[o]-Z0-iz[o]*CE) << 10 | (np.round(yaw[o]/(2*np.pi)*1024).astype(int) % 1024).astype(np.uint32) << 20 | f2[o] << 30
    S['bb'] = np.clip(np.round(hw[o]*8), 6, 511).astype(np.uint32) | np.clip(np.round(hd[o]*8), 6, 511).astype(np.uint32) << 9 | np.clip(np.round(np.clip(h[o], 2.6, 126)*2), 5, 255).astype(np.uint32) << 18 | T[o].astype(np.uint32) << 26
    # couleur du toit vue du ciel → palette
    c = rgb[o].astype(float); lum = c.mean(1); r, g_, b_ = c.T; sat = c.max(1)-c.min(1); pal = np.full(len(o), 1, np.uint8); pal[(r-b_ > 22) & (lum < 118)] = 0; pal[(r-b_ > 30) & (r-g_ > 22) & (lum >= 90)] = 3; pal[(b_-r > 4)] = 2; pal[lum > 150] = 4; pal[(lum < 66)] = 5; pal[(g_-r > 6) & (lum < 110)] = 6; S['bt'] = pal; dit('toits', np.bincount(pal), 'types', [(k, int((T[o] == v).sum())) for k, v in TB.items()])
    # --- rues
    R = np.load(C+'rues2.npz', allow_pickle=True); E, off, P, tb, w, NP, deck = R['e'], R['off'], R['pts'], R['tb'], R['w'], R['NP'], R['deck'].copy(); n = len(E); deck = np.array([tb[off[i]:off[i+1]].max() > .05 for i in range(n)]); od = np.concatenate([np.nonzero(deck)[0], np.nonzero(~deck)[0]]); A_, B_ = E[od, 0], E[od, 1]; used = np.unique(np.concatenate([A_, B_])); mp = np.full(len(NP), -1); mp[used] = np.arange(len(used)); S['nx'] = np.round(NP[used, 0]*10).astype(np.int32); S['nz'] = np.round(NP[used, 1]*10).astype(np.int32)
    S['ea'], S['eb'] = mp[A_].astype(np.uint32), mp[B_].astype(np.uint32); S['ec'] = E[od, 2].astype(np.uint8); S['ef'] = (E[od, 3] | (deck[od] << 2) | (R['br'][od] << 3) | (E[od, 5] << 4) | (E[od, 6] << 5) | (E[od, 9] << 6)).astype(np.uint8); S['ew'] = np.round(w[od]*10).astype(np.uint8); S['en'] = E[od, 10].astype(np.uint16)
    lp = [P[off[i]:off[i+1]]-NP[E[i, 0]] for i in od]; S['eo'] = np.concatenate([[0], np.cumsum([len(q) for q in lp])]).astype(np.uint32); pp = np.concatenate(lp); dit('arêtes', n, 'tabliers', deck.sum(), 'portée max', np.abs(pp).max()); S['ep'] = np.clip(np.round(pp*8), -32767, 32767).astype(np.int16).ravel(); S['et'] = np.round(np.concatenate([tb[off[i]:off[i+1]] for i in od[:deck.sum()]])*50).clip(0, 65535).astype(np.uint16); J_['noms'] = [str(q) for q in R['noms']]
    # --- relief
    G = np.load(C+'relief.npz')['G']; S['re'] = G.ravel().astype(np.int16)
    # --- arbres : jamais dans un mur ni sur une rue
    Q = np.load(C+'arbres0.npy'); ax, az = ((Q[:, 0]-X0)//CE).astype(int), ((Q[:, 1]-Z0)//CE).astype(int); k = (ax >= 0) & (ax < NX) & (az >= 0) & (az < NZ); Q, ax, az = Q[k], ax[k], az[k]; pt = shapely.points(Q[:, :2]); oo = o; cs, sn = np.cos(yaw[oo]), np.sin(yaw[oo]); BP = shapely.polygons(np.stack([np.stack([x[oo]+cs*hw[oo]*i+sn*hd[oo]*j, z[oo]-sn*hw[oo]*i+cs*hd[oo]*j], 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)); tr = STRtree(BP); i, _ = tr.query(pt, predicate='dwithin', distance=.35); mo2 = np.zeros(len(Q), bool); mo2[i] = True
    Li = shapely.linestrings(np.concatenate([P[off[i]:off[i+1]] for i in range(n)]), indices=np.repeat(np.arange(n), np.diff(off))); us = np.nonzero(E[:, 2] <= 10)[0]; t2 = STRtree(Li[us]); i, j = t2.query(pt, predicate='dwithin', distance=6.2); d = shapely.distance(pt[i], Li[us[j]]); mo2[i[d < w[us[j]]/2+.5]] = True; ea = eau[((Q[:, 1]-Z0)//s).astype(int), ((Q[:, 0]-X0)//s).astype(int)]; mo2 |= ea; dit('arbres', len(Q), 'gênants', mo2.sum())
    k = np.nonzero(~mo2)[0]; cc = az[k]*NX+ax[k]; rg = np.random.default_rng(5); oq = np.lexsort((-Q[k, 2]-rg.random(len(k)), cc)); k, cc = k[oq], cc[oq]; rk = np.arange(len(k))-np.searchsorted(cc, cc); mx = np.where(hab.ravel()[cc] == 1, 95, 64); k, cc = k[rk < mx], cc[rk < mx]
    zone = com.ravel()[cc]; hq = Q[k, 2]; al = rg.random(len(k)); cote = np.isin(zone, [12, 14]) & (Q[k, 1] > 26000); esp_ = np.zeros(len(k), np.uint32)  # 0 manguier, 1 cocotier, 2 palmier à huile, 3 grand arbre de forêt, 4 flamboyant, 5 bananier, 6 arbuste, 7 palmier royal
    esp_[al < .16] = 2; esp_[cote & (al < .72)] = 1; esp_[(~cote) & (al > .16) & (al < .24)] = 1; esp_[(al > .9)] = 4; esp_[hq < 4.5] = np.where(al[hq < 4.5] < .4, 5, 6); esp_[(hab.ravel()[cc] == 1) & (al > .12)] = 3; esp_[(hq > 15) & (esp_ != 1) & (esp_ != 2)] = 3; esp_[(zone == 7) & (al < .14)] = 7
    S['ac'] = np.searchsorted(cc, np.arange(NX*NZ+1)).astype(np.uint32); S['aa'] = q10(Q[k, 0]-X0-ax[k]*CE) | q10(Q[k, 1]-Z0-az[k]*CE) << 10 | np.clip(np.round(hq*2), 4, 63).astype(np.uint32) << 20 | esp_ << 26 | (np.clip(Q[k, 3]/100*4, 0, 7).astype(np.uint32)) << 29; dit('arbres gardés', len(k))
    # --- eau : contours découpés par cellule
    W = shapely.from_wkb(np.load(C+'eau.npz', allow_pickle=True)['eau']); U = shapely.union_all(W); st = np.zeros(NX*NZ, np.uint8); gx, gz = np.meshgrid(np.arange(NX), np.arange(NZ)); bx = shapely.box(X0+gx.ravel()*CE-6, Z0+gz.ravel()*CE-6, X0+(gx.ravel()+1)*CE+6, Z0+(gz.ravel()+1)*CE+6); trw = STRtree(W); wi, bi = STRtree(bx).query(W, predicate='intersects') if False else (None, None); q = trw.query(bx, predicate='intersects'); par = {}
    for c_, w_ in zip(*q): par.setdefault(c_, []).append(w_)
    for q_ in W: shapely.prepare(q_)
    wo, wp, wr = [0], [], []   # par cellule : anneaux
    for c_ in range(NX*NZ):
        if c_ in par:
            if any(shapely.contains_properly(W[a], bx[c_]) for a in par[c_]): st[c_] = 1
            else:
                y = shapely.union_all([shapely.intersection(W[a], bx[c_]) for a in par[c_]]); an = [r_ for p in shapely.get_parts(y) if p.geom_type == 'Polygon' and p.area > 6 for r_ in (p.exterior, *p.interiors)]
                if an:
                    st[c_] = 2; cx0, cz0 = X0+(c_ % NX)*CE, Z0+(c_//NX)*CE
                    for r_ in an: v = np.array(r_.coords)[:-1]-(cx0, cz0); wr.append(len(v)); wp.append(np.round(v*50).astype(np.int16).ravel())
        wo.append(len(wr))
    S['es'] = st; S['wo'] = np.array(wo, np.uint32); S['wr'] = np.array(wr, np.uint16); S['wp'] = np.concatenate(wp); dit('eau', np.bincount(st))
    S['co'], S['ha'], S['qu'] = com.ravel().astype(np.uint8), hab.ravel(), ce['qua'].astype(np.uint16); S['ve'] = np.clip(ce['vert']+128, 0, 255).astype(np.uint8).ravel(); S['vt'] = np.load(C+'couvert.npy').ravel(); J_['quartiers'] = [str(q) for q in ce['QN']]; J_['communes'] = COM
    J_['lieux'] = lieux; inf = lire('infra', ['class', 'height', 'geometry']).to_pylist(); ig = geo([r['geometry'] for r in inf]); I = {}
    for r, q in zip(inf, ig):
        k = {'bus_stop': 'arret', 'traffic_signals': 'feu', 'power_tower': 'pylone', 'water_tower': 'chateau', 'communication_tower': 'antenne', 'storage_tank': 'cuve', 'minaret': 'minaret', 'silo': 'silo', 'pier': 'ponton'}.get(r['class'])
        if k: p = q.centroid; v = [round(p.x, 1), round(p.y, 1)]; v += [round(math.sqrt(q.area/math.pi), 1)] if q.area > 1 else []; I.setdefault(k, []).append(v)
    PI = shapely.from_wkb(np.load(C+'eau.npz', allow_pickle=True)['pis']); mr = shapely.oriented_envelope(PI); I['piscine'] = [[round(float(v), 2) for v in ((c_[0]+c_[2])/2).tolist()+[np.hypot(*(c_[1]-c_[0]))/2, np.hypot(*(c_[3]-c_[0]))/2, math.atan2(*(c_[1]-c_[0])[::-1])]] for c_ in [np.array(m.exterior.coords) for m in mr] if m is not None]; J_['infra'] = I
    J_['meta'] = dict(x0=X0, z0=Z0, nx=NX, nz=NZ, ce=CE, lon=LO, lat=LA, ox=OX, oz=OZ, classes=CL+['rail'], cat=CAT)
    tete, buf, pos = {}, [], 0
    for k, a in S.items(): a = np.ascontiguousarray(a); tete[k] = [a.dtype.name, pos, int(a.size)]; d = a.tobytes(); d += b'\0'*(-len(d) % 4); buf.append(d); pos += len(d)
    open(O+'/ville.bin', 'wb').write(b''.join(buf)); json.dump(dict(tableaux=tete, **J_), open(O+'/ville.json', 'w'), ensure_ascii=False, separators=(',', ':')); dit('écrit', pos/1e6, 'Mo', os.path.getsize(O+'/ville.json')/1e6, {k: round(len(d)/1e6, 2) for k, d in zip(S, buf)}); dit('FIN')

if ET == 'image':   # sol vu du ciel (16 m) et masque de l’eau, pour le lointain et la carte du jeu
    from PIL import Image; O = sys.argv[3]; V2 = np.load(D+'/s2.npy'); s = 16; w, h = (X1-X0)//s, (Z1-Z0)//s; gx, gz = np.meshgrid(X0+(np.arange(w)+.5)*s, Z0+(np.arange(h)+.5)*s); u = UT(); e, n = u.transform(gx-OX, OZ-gz); i, j = ((608100-n)/10-.5), ((e-367000)/10-.5)
    from scipy.ndimage import map_coordinates; A = np.stack([map_coordinates(V2[:, :, c].astype(np.float32), [i, j], order=1, mode='nearest') for c in range(3)], -1); eau = np.load(C+'relief.npz')['eau']; dit('moyenne terre', A[~eau].mean(0), np.percentile(A[~eau], [5, 50, 95]))
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(O+'/ciel.jpg', quality=84); Image.fromarray((eau*255).astype(np.uint8)).convert('1').save(O+'/eau.png', optimize=True); dit(os.path.getsize(O+'/ciel.jpg'), os.path.getsize(O+'/eau.png'))

if ET == 'couvert':  # part du sol sous les arbres et hauteur moyenne, par carreau de 32 m (canopée à 1 m)
    A = np.load(D+'/chm.npy', mmap_mode='r'); t = np.load(D+'/chm_tr.npy'); k = 8; H, W = A.shape[0]//k*k, A.shape[1]//k*k; F = np.zeros((H//k, W//k), np.float32); M_ = np.zeros_like(F)
    for i in range(0, H, 800): a = np.asarray(A[i:min(H, i+800), :W]); h = a.shape[0]//k; b = a[:h*k].reshape(h, k, W//k, k); m = b > 3; F[i//k:i//k+h] = m.mean((1, 3)); M_[i//k:i//k+h] = (b*m).sum((1, 3))/np.maximum(1, m.sum((1, 3)))
    tr = Transformer.from_crs(f'+proj=tmerc +lat_0={LA} +lon_0={LO} +k=1 +ellps=WGS84', 'EPSG:3857', always_xy=True); s = 32; w, h = NX*4, NZ*4; c, hh = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); pd = np.zeros((h, w), np.float32)
    for u in (4, 12, 20, 28):
        for v in (4, 12, 20, 28): gx, gz = np.meshgrid(X0+np.arange(w)*s+u, Z0+np.arange(h)*s+v); e, n = tr.transform(gx-OX, OZ-gz); j = ((e-t[2])/t[0]/k).astype(int); i = ((n-t[5])/t[4]/k).astype(int); ok = (i >= 0) & (j >= 0) & (i < F.shape[0]) & (j < F.shape[1]); i, j = i.clip(0, F.shape[0]-1), j.clip(0, F.shape[1]-1); f = np.where(ok, F[i, j], 0); c += f/16; hh += f*M_[i, j]; pd += f
    hh = hh/np.maximum(pd, 1e-3); q = (np.round(c*15).clip(0, 15).astype(np.uint8) << 4) | np.round(hh/2).clip(0, 15).astype(np.uint8); np.save(C+'couvert.npy', q); dit('couvert moyen', c.mean(), np.percentile(c, [25, 50, 75, 95]), 'hauteur', np.percentile(hh[c > .1], [10, 50, 90]))
