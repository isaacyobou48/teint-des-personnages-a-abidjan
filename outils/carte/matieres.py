#!/usr/bin/env python3
"""Matières de la ville : photos libres de droits (Poly Haven, CC0) réunies en deux planches, plus quelques motifs dessinés (vitre, persiennes, claustras).
Usage : matieres.py <dossier des photos> <dossier de sortie>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D, O = sys.argv[1:3]; N = 1024; K = N//512; rng = np.random.default_rng(3)
# nom, photo, teinte : 'c' couleur d’origine × facteur ; 't' à teinter (moyenne ramenée à un gris clair)
C = [('uni', None, 1), ('goudron', 'asphalt_04', .62), ('goudron2', 'asphalt_02', .95), ('laterite', 'red_dirt_mud_01', 1.25), ('piste', 'gravel_road', 1.12), ('dalles', 'concrete_pavement', 1.18), ('paves', 'interlocking_concrete_pavers', 1.25),
     ('crepi', 'plastered_wall', 't'), ('sale', 'worn_mossy_plasterwall', 't'), ('parpaing', 'concrete_block_wall', 'g'), ('rouille', 'rusty_corrugated_iron', 1.3), ('tole', 'worn_corrugated_iron', 1.0), ('bac', 'box_profile_metal_sheet', 't'), ('tuiles', 'clay_roof_tiles_03', 1.05),
     ('dalletoit', 'dirty_concrete', .95), ('rideau', 'painted_metal_shutter', 't'), ('carreaux', 'long_white_tiles', 't'), ('herbe', 'leafy_grass', .92), ('sec', 'grass_path_2', 1.0), ('sable', 'coast_sand_01', 1.22), ('bois', 'wood_shutter', .9), ('pierre', 'rough_block_wall', .9), ('vitre', '*', 1), ('persienne', '*', 1), ('claustra', '*', 1)]
def lit(n, c, m='RGB'): return np.asarray(Image.open(f'{D}/{n}_{c}_1k.jpg').convert(m).resize((N, N), Image.LANCZOS)).astype(np.float32)/255
def normale(h, k): gy, gx = np.gradient(np.pad(h, 1, mode='wrap')); gx, gy = gx[1:-1, 1:-1]*k, gy[1:-1, 1:-1]*k; l = np.sqrt(gx*gx+gy*gy+1); return np.stack([-gx/l, gy/l], -1)*.5+.5
A, R = [], []
for nom, ph, f in C:
    if ph is None: a = np.full((N, N, 3), .93, np.float32); a += rng.normal(0, .008, (N, N, 1)); n = np.full((N, N, 2), .5, np.float32); r = np.full((N, N), .5, np.float32)
    elif ph == '*':
        im = Image.new('L', (N*2, N*2), 0); d = ImageDraw.Draw(im); y = np.arange(N)[:, None]*np.ones((1, N)); x = y.T
        if nom == 'vitre':   # façade vitrée : 4 travées × 4 étages, meneaux, allèges sombres, reflets différents par carreau
            a = np.zeros((N, N, 3), np.float32); r = np.full((N, N), .10); h = np.zeros((N, N)); q = N//4
            for i in range(4):
                for j in range(4): t = rng.uniform(.75, 1.15); a[i*q:(i+1)*q, j*q:(j+1)*q] = np.array([.23, .33, .40])*t+np.linspace(.05, -.04, q)[:, None, None]
            al = (y % q) > q*.76; a[al] *= .62; r[al] = .25; m = ((x % q) < 7*K) | ((y % q) < 6*K) | (np.abs((y % q)-q*.76) < 3*K); a[m] = [.66, .68, .70]; r[m] = .45; h[m] = 1; n = normale(np.asarray(Image.fromarray((h*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2*K))).astype(np.float32)/255, 1.6)
        if nom == 'persienne':   # nacos : lames inclinées dans leur cadre, un vantail = une demi-planche
            p = 16*K; t = (y % p)/p; h = 1-t; a = (.62+.38*(1-t))[..., None]*np.ones(3)*.94; a[t > .86] *= .35; r = np.full((N, N), .42); m = ((x % (256*K)) < 14*K) | ((x % (256*K)) > 242*K) | (y < 12*K) | (y > N-12*K); a[m] = .97; h[m] = 1.1; n = normale(h, 3.)
        if nom == 'claustra':   # briques ajourées : quatre-feuilles
            q = N//4; u, v = (x % q)/q-.5, (y % q)/q-.5; tr = (np.abs(u)+np.abs(v) < .40) & (np.minimum(np.abs(u), np.abs(v)) > .045); h = 1-np.asarray(Image.fromarray((tr*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2*K))).astype(np.float32)/255; a = (.10+.84*h)[..., None]*np.ones(3); a = a.astype(np.float32); r = np.full((N, N), .85); n = normale(h, 5.)
        a = np.asarray(a, np.float32)
    else:
        a = lit(ph, 'diff'); nn = lit(ph, 'nor_gl'); n = nn[..., :2]; r = lit(ph, 'rough', 'L')
        if f in ('t', 'g'):   # neutre : la peinture vient du mur
            l = (a*[.3, .59, .11]).sum(-1, keepdims=True); k = .86 if f == 't' else .60; a = l/l.mean()*k; a = a if f == 'g' else np.clip(1-(1-a)*1.0, 0, 1); a = np.repeat(a, 3, -1); a = a*[1.02, 1., .965] if f == 'g' else a
        else: a = a*f
    A.append(np.clip(a, 0, 1)); q = np.zeros((N, N, 3), np.float32); q[..., :2] = n; q[..., 2] = r; R.append(q)
def planche(L, f):   # cinq matières par ligne
    n = -(-len(L)//5); im = np.zeros((n*N, 5*N, 3), np.uint8)
    for i, a in enumerate(L): im[i//5*N:(i//5+1)*N, i%5*N:(i%5+1)*N] = (a*255).astype(np.uint8)
    Image.fromarray(im).save(O+f, quality=86, subsampling=0); return im.shape
print({c[0]: i for i, c in enumerate(C)}, planche(A, '/mat_a.jpg'), planche(R, '/mat_n.jpg'))
