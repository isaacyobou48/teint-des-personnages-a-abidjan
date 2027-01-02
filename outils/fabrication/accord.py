#!/usr/bin/env python3
"""Babi Libre — accorde la peau des têtes, des cous et des corps : chaque texture a sa propre moyenne, d’où un collier visible au cou.
Écrit dans people.json, pour chaque partie : « moy » (facteur du visage ou de la peau du corps) et, pour les têtes, « cou » (facteur du bas du cou)
et « ycou » [bas, haut] entre lesquels on passe de l’un à l’autre. Facteurs en couleurs linéaires.
Usage : accord.py babi-libre/assets"""
import sys, json, base64
import numpy as np
from PIL import Image
A = sys.argv[1]+'/'; J = json.load(open(A+'people.json')); b = base64.b64decode(json.load(open(A+'people.data.json'))['b64']); lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def lis(l):
    P = np.frombuffer(b, '<i2', l['v']*4, l['p']).reshape(-1, 4); N = np.frombuffer(b, 'i1', l['v']*4, l['n']).reshape(-1, 4); U = np.frombuffer(b, '<u2', l['v']*2, l['uv']).reshape(-1, 2)/65535; I = np.frombuffer(b, '<u2', l['i'], l['ix']).reshape(-1, 3)
    return P[:, :3]/32767*2.5, P[:, 3], N[:, 3]/127*.03, U, I
rs = np.random.RandomState(7)
def tir(p, U, I, n=60000):
    t = p[I]; ar = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1); k = rs.choice(len(I), n, p=ar/ar.sum()); w = rs.dirichlet((1, 1, 1), n); return k, (p[I[k]]*w[..., None]).sum(1), (U[I[k]]*w[..., None]).sum(1)
def tex(im, u): h, w = im.shape[:2]; return im[np.clip((u[:, 1]*h).astype(int), 0, h-1), np.clip((u[:, 0]*w).astype(int), 0, w-1)]
R = {}
for n, d in J['parts'].items():
    if n[0] not in 'hb': continue
    p, slot, lo, U, I = lis(d['lods'][0]); c = lin(np.asarray(Image.open(A+f'gens/{n}_c.webp').convert('RGB'))/255.)
    if n[0] == 'h':
        I = I[(slot[I] < 1).all(1)]; k, q, u = tir(p, U, I); co = tex(c, u); L = co@[.3, .6, .1]; ras = (np.abs(lo[I[k]]) < .0006).all(1); y0 = p[np.unique(I)][:, 1].min()
        peau = (co[:, 0]-co[:, 2] > .35*co[:, 0]) & (co[:, 0] > co[:, 1]*1.25) & (L > .05) & (L < .45); bas = (q[:, 1] < y0+.035) & ras; cou = bas & peau; cou &= cou.sum() > .4*bas.sum(); vis = (q[:, 1] > 1.545) & (q[:, 1] < 1.66) & (q[:, 2] > .02) & ras; m = np.median(L[vis]); vis &= (L > m*.55) & (L < m*1.8); R[n] = (co[vis].mean(0), co[cou].mean(0) if cou.sum() > 50 else None, y0, int(cou.sum()))
    else:
        s = np.asarray(Image.open(A+f'gens/{n}_n.webp').convert('RGB'))[..., 2]; k, q, u = tir(p, U, I); co = tex(c, u); sk = tex(s, u) > 220; ha = sk & (q[:, 1] > 1.30) & (np.abs(q[:, 0]) < .2); z = ha if ha.sum() > 150 else sk; R[n] = (co[z].mean(0) if z.sum() > 50 else None, None, int(ha.sum()), int(sk.sum()))
ref = np.mean([r[0] for n, r in R.items() if n[0] == 'h' and not J['parts'][n].get('vrai')], 0); print('référence', ref.round(3))
for n, r in R.items():
    print(n, 'moy', None if r[0] is None else r[0].round(3), 'cou', None if r[1] is None else r[1].round(3), r[2:]); d = J['parts'][n]
    if d.get('vrai'): continue # la tête sculptée d’Isaac a déjà son teint
    for k in ('moy', 'cou', 'ycou'): d.pop(k, None)
    if r[0] is not None: d['moy'] = [round(float(v), 3) for v in np.clip(ref/r[0], .5, 2)]
    if n[0] == 'h' and r[1] is not None: d['cou'] = [round(float(v), 3) for v in np.clip(ref/r[1], .4, 2.5)]; d['ycou'] = [round(float(r[2])+.03, 3), round(float(r[2])+.10, 3)]
if '-n' not in sys.argv: json.dump(J, open(A+'people.json', 'w'), separators=(',', ':'), ensure_ascii=False)
