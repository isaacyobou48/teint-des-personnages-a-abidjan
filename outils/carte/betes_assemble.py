"""Babi Libre — range dans le jeu les bêtes construites chacune dans leur dossier : python betes_assemble.py <sortie> <dossier>…"""
import json, os, shutil, sys
SO, D = sys.argv[1], sys.argv[2:]; J, B = {}, bytearray()
for d in [SO]+D:
    if not os.path.exists(d+'/betes.json'): continue
    for k, e in json.load(open(d+'/betes.json')).items(): J[k] = (e, open(d+'/betes.bin', 'rb').read(), d)
for k, (e, b, d) in J.items():
    for l in e['lod']:
        for q in 'pnuwi': o, t = l[q]; l[q] = [len(B), t]; B += b[o:o+t]+b'\0'*(-t % 4)
    if d != SO:
        for f in os.listdir(d):
            if f.endswith('.webp') and f.rsplit('_', 1)[0][:-1] == k: shutil.copy(d+'/'+f, SO+'/'+f)
open(SO+'/betes.bin', 'wb').write(B); json.dump({k: v[0] for k, v in J.items()}, open(SO+'/betes.json', 'w'), separators=(',', ':')); print(len(B)//1024, 'Ko', ' '.join(J))
