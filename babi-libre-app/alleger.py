#!/usr/bin/env python3
"""Babi Libre — allège la copie du jeu qui part dans les installeurs (jamais le dépôt) : alleger.py dossier_du_jeu
Les fichiers gardent leur nom : le jeu et Chromium reconnaissent le format d’après le contenu.
- grandes textures : AVIF pleine couleur (4:4:4), au moins 37,5 dB de fidélité, moitié moins lourd que le JPEG ;
- sons : Opus au lieu de mp3 ; voix parlées 24 kbit/s, bruits 36, ambiances 72, musique 96.
But : chaque installeur doit rester sous 400 Mio (419 430 400 octets), limite d’envoi d’un fichier au joueur."""
import sys, os, io, subprocess
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
J = sys.argv[1]; A = J+'/assets/'; av = ap = 0
from PIL import Image
import numpy as np
def texture(f):
    p = A+f; im = Image.open(p).convert('RGB'); n0 = os.path.getsize(p); a = np.asarray(im).astype(np.int16)
    for q in (70, 73, 76, 79, 82, 84, 86, 88):
        b = io.BytesIO(); im.save(b, 'AVIF', quality=q, subsampling='4:4:4', speed=5, range='full'); d = np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB')).astype(np.int16)
        db = 10*np.log10(255**2/max(1e-9, (np.square((a-d).astype(np.float32))).mean()))
        if db >= 37.5: break
    if len(b.getvalue()) < n0: open(p, 'wb').write(b.getvalue())
    print(f'{f} : {n0/1e6:.1f} → {os.path.getsize(p)/1e6:.1f} Mo, qualité {q}, {db:.1f} dB', flush=True); return n0, os.path.getsize(p)
with ProcessPoolExecutor(4) as x: R = list(x.map(texture, ('abidjan/mat_a.jpg', 'abidjan/mat_n.jpg', 'world_a.jpg', 'world_n.jpg')))
av = sum(r[0] for r in R); ap = sum(r[1] for r in R)
def voix(a):
    p, k = a;     n0 = os.path.getsize(p); t = p+'.ogg'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-map_metadata', '-1', '-c:a', 'libopus', '-b:a', f'{k}k', '-vbr', 'on', '-frame_duration', '60', t], check=True, stdin=subprocess.DEVNULL)
    if os.path.getsize(t) < n0: os.replace(t, p)
    else: os.remove(t)
    return n0, os.path.getsize(p)
L = [(d+'/'+f, k) for d, k in ((A+'sons/v', 24), (A+'sons/moi/v', 24), (A+'sons/moi', 40), (A+'sons/u', 36), (A+'sons/a', 72), (A+'sons/m', 96)) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.mp3')]
with ThreadPoolExecutor(4) as x: R = list(x.map(voix, L))
print(f'{len(R)} sons : {sum(r[0] for r in R)/1e6:.1f} → {sum(r[1] for r in R)/1e6:.1f} Mo'); av += sum(r[0] for r in R); ap += sum(r[1] for r in R); print(f'gagné : {(av-ap)/1e6:.1f} Mo')
