#!/usr/bin/env python3
"""Vraie carte → jeu : rues et bâtiments réels de Blanchon (Bingerville), à l’échelle 1.
Données : Overture Maps (OpenStreetMap et contributeurs, ODbL). Usage : blanchon.py <dossier des .parquet> <sortie .js>
Le quartier est tourné de 5,3° pour que la rue détaillée soit droite ; toutes les distances sont vraies."""
import sys, math, json, random, pyarrow.parquet as pq, shapely
from shapely import affinity
from shapely.ops import unary_union, linemerge
from shapely.strtree import STRtree
D, OUT = sys.argv[1], sys.argv[2]; random.seed(7)
C = (-3.88079, 5.35791); KX = 111320*math.cos(math.radians(C[1])); KY = 110580
A = math.atan2(15, 161); ca, sa = math.cos(A), math.sin(A); PX, PZ = -301, -116; OX, OZ = 562, -1216   # pivot réel → jeu
def J(lon, lat):
    x, z = (lon-C[0])*KX-PX, -(lat-C[1])*KY-PZ
    return OX+x*ca+z*sa, OZ-x*sa+z*ca
def T(g):
    g = shapely.from_wkb(g); import numpy as np
    return shapely.transform(g, lambda a: np.array([J(x, y) for x, y in a]))
zone = shapely.Polygon([(348, -1300), (348, -912), (712, -912), (712, -862), (985, -862), (985, -1300)])   # terre ferme du quartier dans le jeu
main = shapely.box(566.5, -1251, 701, -1184)   # rue détaillée, bâtie à la main sur la vraie rue
nom = lambda n: (n or {}).get('primary')
# ---- rues
LG = {'secondary': 4.6, 'tertiary': 4.2, 'unclassified': 3.6, 'residential': 3.3, 'service': 2.5}
R = []
for r in pq.read_table(D+'/routes.parquet').to_pylist():
    if r['class'] not in LG: continue
    g = T(r['geometry'])
    if not g.intersects(zone): continue
    g = g.intersection(zone.buffer(-3))
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'LineString' and q.length > 4: R.append([r['class'], nom(r['names']), q])
def droit(q):   # la rue principale devient exactement droite
    c = [(x, OZ) if 560 < x < 725 and abs(z-OZ) < 3.2 else (x, z) for x, z in q.coords]; return shapely.LineString(c)
R = [[c, n, droit(q)] for c, n, q in R]
# raccord vers la rue du bord de Bingerville (seul tronçon ajouté)
av = max((r for r in R if r[0] == 'secondary'), key=lambda r: max(p[0] for p in r[2].coords) if max(p[1] for p in r[2].coords) > -900 else -1)
rac = shapely.LineString([(843, -900), (843, -806), (845.5, -798), (853, -791)])
p = min((q for r in R if r[0] == 'secondary' for q in [r[2].interpolate(r[2].project(shapely.Point(843, -893)))]), key=lambda q: q.distance(shapely.Point(843, -893)))
rac = shapely.LineString([(p.x, p.y), (843, p.y+16)]+[c for c in rac.coords if c[1] > p.y+18]); R.append(['raccord', None, rac]); LG['raccord'] = 4.2
RB = [(LG[c], q) for c, n, q in R]; route = unary_union([q.buffer(w) for w, q in RB])
# ---- bâtiments
B = []; T0 = pq.read_table(D+'/bat.parquet').to_pylist()
for r in T0:
    g = T(r['geometry'])
    if g.geom_type != 'Polygon': g = max(g.geoms, key=lambda a: a.area)
    g = shapely.Polygon(g.exterior).buffer(0)
    if not zone.buffer(-2).contains(g.centroid) or g.area < 9 or g.intersects(main.buffer(.5)): continue
    # l’image satellite décale parfois une maison sur la rue : on la recule
    for _ in range(12):
        i = g.intersection(route.buffer(1.0))
        if i.is_empty or i.area < .3: break
        n = min((q for w, q in RB), key=lambda q: q.distance(g.centroid)); c = g.centroid; h = n.interpolate(n.project(c)); d = math.hypot(c.x-h.x, c.y-h.y) or 1
        g = affinity.translate(g, (c.x-h.x)/d*.45, (c.y-h.y)/d*.45)
    else: 
        if g.intersection(route.buffer(.6)).area > 1.5: continue
    B.append([g, r['num_floors'], r['class']])
B.sort(key=lambda b: -b[0].area); K = []; 
for b in B:
    if any(k[0].intersection(b[0]).area > .18*b[0].area for k in K if k[0].intersects(b[0])): continue
    K.append(b)
def rect(g):
    m = g.minimum_rotated_rectangle; c = list(m.exterior.coords)[:4]; e = [math.hypot(c[(i+1)%4][0]-c[i][0], c[(i+1)%4][1]-c[i][1]) for i in (0, 1)]
    return m, c, e
F = []
for g, fl, cl in K:
    m, c, e = rect(g)
    if g.area/m.area > .80:
        # serré : même surface que l’empreinte réelle
        k = math.sqrt(g.area/m.area); m = affinity.scale(m, k, k, origin=m.centroid); F.append(['r', m, fl, cl])
    else:
        s = g.simplify(.9)
        if len(s.exterior.coords) > 13: s = g.simplify(2)
        F.append(['p', shapely.geometry.polygon.orient(s, 1), fl, cl])
polys = [f[1] for f in F]; tree = STRtree(polys)
def libre(p0, p1, i):   # espace libre devant une façade, 0 à 9 m ; -1 : rue en face
    mx, mz = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; dx, dz = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dx, dz) or 1; nx, nz = dz/l, -dx/l
    ray = shapely.LineString([(mx+nx*.05, mz+nz*.05), (mx+nx*12, mz+nz*12)]); d = 12
    for j in tree.query(ray):
        if j != i and polys[j].intersects(ray): d = min(d, polys[j].intersection(ray).distance(shapely.Point(mx, mz)))
    if polys[i].buffer(-.2).intersects(ray): d = 0
    r = route.intersection(ray); rd = r.distance(shapely.Point(mx, mz)) if not r.is_empty else 99
    return round(min(d, 12), 1), rd
out = []
for i, (t, g, fl, cl) in enumerate(F):
    c = list(g.exterior.coords)[:-1]; ar = sum(c[k][0]*c[(k+1) % len(c)][1]-c[(k+1) % len(c)][0]*c[k][1] for k in range(len(c)))
    if ar < 0: c = c[::-1]      # sens donnant l’extérieur par (dz, -dx)
    L = [libre(c[k], c[(k+1) % len(c)], i) for k in range(len(c))]
    # façade principale : celle qui voit la rue de plus près, sinon la plus dégagée et la plus longue
    lg = [math.hypot(c[(k+1) % len(c)][0]-c[k][0], c[(k+1) % len(c)][1]-c[k][1]) for k in range(len(c))]
    sc = [(40-min(rd, 30) if rd <= d+.5 and d > .8 else min(d, 8)*2)+lg[k]*.4-(60 if d < .9 else 0) for k, (d, rd) in enumerate(L)]; f = sc.index(max(sc)); c = c[f:]+c[:f]; L = L[f:]+L[:f]
    out.append([t == 'r' and 1 or 0, [round(v*10) for p in c for v in p], [min(99, round(d*10)) for d, _ in L], fl or 0, 1 if L[0][1] < 9 else 0])
# ---- clôtures le long des rues
bat = unary_union([p.buffer(.35) for p in polys]); CL = []
for w, q in RB[:-1]:
    if w < 3: continue
    q = q.simplify(.7)
    for s in (1, -1):
        o = q.offset_curve(s*(w+2.3))
        if o.is_empty: continue
        o = o.difference(unary_union([k.buffer(v+1.9) for v, k in RB])).difference(bat).difference(main.buffer(1.2)).intersection(zone.buffer(-4))
        for l in (o.geoms if hasattr(o, 'geoms') else [o]):
            if l.geom_type != 'LineString' or l.length < 3: continue
            c = list(l.simplify(.5).coords)
            for a, b in zip(c, c[1:]):
                if math.hypot(a[0]-b[0], a[1]-b[1]) < 1.2: continue
                # l’extérieur (côté rue) à droite du sens de marche
                CL.append([round(v*10) for v in (*(a if s > 0 else b), *(b if s > 0 else a))])
# ---- arbres : dans l’espace libre, jamais contre un mur
occ = unary_union([bat.buffer(1.6), route.buffer(2.9), main.buffer(1.5)]); AR = []
while len(AR) < 330:
    x, z = random.uniform(352, 981), random.uniform(-1296, -866); q = shapely.Point(x, z)
    if zone.buffer(-4).contains(q) and not occ.contains(q) and all((x-a)**2+(z-b)**2 > 30 for a, b in AR): AR.append((x, z))
# ---- lieux publics (positions vraies)
LI = [[n, *map(lambda v: round(v, 1), J(lo, la))] for n, lo, la in [('Marché de Bingerville', C[0]-95/KX, C[1]-190/KY), ('Paroisse Saint-Augustin', C[0]-487/KX, C[1]-60/KY)]]
data = {'zone': [[round(a), round(b)] for a, b in list(zone.exterior.coords)[:-1]], 'rues': [[c, LG[c], [round(v*10) for p in q.simplify(.25).coords for v in p]] for c, n, q in R], 'bat': out, 'murs': CL, 'arbres': [[round(x, 1), round(z, 1)] for x, z in AR], 'lieux': LI}
open(OUT, 'w').write('/* Babi Libre — vraie carte de Blanchon (Bingerville) : rues et bâtiments réels. Produit par outils/carte/blanchon.py. © contributeurs OpenStreetMap (ODbL), Overture Maps Foundation */\nwindow.G.CARTE = '+json.dumps(data, separators=(',', ':'), ensure_ascii=False)+';\n')
print('rues', len(R), 'bâtiments', len(out), 'rectangles', sum(o[0] for o in out), 'clôtures', len(CL), 'lieux', LI)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fg, a = plt.subplots(figsize=(13, 9.4), dpi=90)
for p in polys: a.fill(*p.exterior.xy, color='#c9a37a')
for w, q in RB: x, z = q.xy; a.plot(x, z, 'k', lw=w*.9)
for x0, z0, x1, z1 in CL: a.plot([x0/10, x1/10], [z0/10, z1/10], 'r', lw=1)
a.plot(*main.exterior.xy, 'b'); a.plot(*zone.exterior.xy, 'g'); [a.plot(x, z, 'g.', ms=3) for x, z in AR]; [a.annotate(n, (x, z), color='m') for n, x, z in LI]
a.invert_yaxis(); a.set_aspect('equal'); fg.tight_layout(); fg.savefig(D+'/jeu.png')
