#!/usr/bin/env python3
"""Babi Libre — masque de peau des corps (canal bleu de b_*_n.webp : 255 = peau, 0 = tissu).
Autour des morceaux de peau, l’extension de la texture avait laissé des valeurs moyennes : bras, cou et décolleté
montraient des facettes, mi-peau mi-tissu. Là où le masque hésite, la couleur tranche : une peau est orangée et assez claire.
Usage : peau.py babi-libre/assets/gens   (sans effet la deuxième fois : il ne reste plus de valeur moyenne)"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter
for f in sorted(glob.glob(sys.argv[1]+'/b_*_n.webp')):
    n = Image.open(f).convert('RGB'); a = np.asarray(n).astype(np.int16).copy(); b = a[..., 2]
    c = np.asarray(Image.open(f.replace('_n.webp', '_c.webp')).convert('RGB').resize(n.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
    doute = (b > 45) & (b < 238); part = doute.mean()*100
    if part < 1.2: print(os.path.basename(f), 'déjà net'); continue
    r, g, bl = c[..., 0], c[..., 1], c[..., 2]; peau = (r > 105) & ((r-bl)/np.maximum(r, 1) > .20) & (r > g*1.10) & (g > bl*1.02)
    # un bord de deux pixels garde son fondu : on ne tranche que dans les plages
    m = np.where(doute, np.where(peau, 255, 0), b).astype(np.uint8); m = np.asarray(Image.fromarray(m).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.8)))
    a[..., 2] = m; q = Image.fromarray(a.astype(np.uint8)); t0 = os.path.getsize(f); q.save(f, quality=90, method=6); e = np.asarray(Image.open(f).convert('RGB')).astype(int)
    print(f'{os.path.basename(f)} : {part:.1f} % de doute → {((e[..., 2] > 45) & (e[..., 2] < 238)).mean()*100:.1f} %, {t0//1024} → {os.path.getsize(f)//1024} Ko')
