#!/usr/bin/env python3
"""L’image satellite est prise en saison sèche et mélange toits et sols : pelouses, jardins et berges y paraissent beiges.
On rend un peu de vert là où il pousse vraiment (aéroport, Plateau, villas, écoles, parcs, berges), sans couture entre les carreaux.
Usage : verdure.py <babi-libre/assets/abidjan>   — une seule fois après « abidjan.py … image »"""
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom
O = sys.argv[1]; im = Image.open(O+'/ciel.jpg')
if b'verdure' in im.info.get('comment', b''): sys.exit('déjà fait')
A = np.asarray(im.convert('RGB')).astype(np.float32); j = json.load(open(O+'/ville.json')); T = j['tableaux']; b = open(O+'/ville.bin', 'rb').read(); NX, NZ = j['meta']['nx'], j['meta']['nz']
tab = lambda k: np.frombuffer(b, dtype=T[k][0], count=T[k][2], offset=T[k][1]).reshape(NZ, NX)
ha, co = tab('ha'), tab('co'); eau = np.asarray(Image.open(O+'/eau.png').convert('L')) > 127; k = A.shape[1]//NX
V = np.zeros(16, np.float32); V[[0, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15]] = .25, .12, .55, .35, .80, .20, .70, 1, .1, .5, 1
B = V[ha]; B[(co == 14) | (ha == 2)] *= .4; B = np.kron(B, np.ones((k, k), np.float32)); R = np.random.default_rng(7); n = lambda s: (lambda x: x/x.std())(gaussian_filter(R.standard_normal(B.shape).astype(np.float32), s))
d = distance_transform_edt(~eau)*16; ville = np.kron(np.isin(co, [5, 7, 8, 9, 10, 11]).astype(np.float32), np.ones((k, k), np.float32)); B = np.maximum(B, ville*np.clip(1.25-d/90, 0, 1)); B = np.clip(gaussian_filter(B, 3.2)*(1+.22*n(1.2)+.25*n(5)), 0, 1.2)*~eau
r, g = A[:, :, 0], A[:, :, 1]; manque = np.clip((r-g)/np.maximum(r, 1)/.14, 0, 1); lum = A.mean(-1, keepdims=True)   # ce qui est déjà vert ne change pas
F = np.clip(B*manque*.82, 0, .88)[:, :, None]; A = A*(1-F)+np.array([80, 91, 56], np.float32)*(.62+.38*lum/110)*F
G = lambda m: (np.clip(A[:, :, 1], 0, 255)/np.maximum(A[:, :, 0], 1))[m]
for h in (5, 6, 8, 11, 12, 15): print(h, np.percentile(G((np.kron(ha, np.ones((k, k), int)) == h) & ~eau), [10, 50, 90]).round(2))
Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(O+'/ciel.jpg', quality=88, comment=b'verdure')
