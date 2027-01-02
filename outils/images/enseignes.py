"""Enseignes de marques inventées dans l’atlas assets/signs.webp : python3 enseignes.py <dossier des polices> [noms] (Poppins.ttf, Lobster.ttf, licences OFL)"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'babi-libre', 'assets'); P = sys.argv[1]
S = json.load(open(R+'/signs.json')); im = Image.open(R+'/signs.webp'); MO = im.mode; im = im.convert('RGBA'); W, H = im.size; rng = np.random.default_rng(7)
def pol(n, t, w=700):
    f = ImageFont.truetype(f'{P}/{n}.ttf', t)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def ecrit(d, box, txt, c, n='Poppins', w=700, al='c', hm=1.0):
    x0, y0, x1, y1 = box; t = int((y1-y0)*1.25*hm)
    while t > 6:
        f = pol(n, t, w); b = d.textbbox((0, 0), txt, font=f)
        if b[2]-b[0] <= x1-x0 and b[3]-b[1] <= (y1-y0)*hm: break
        t -= 1
    x = (x0+x1)/2-(b[2]+b[0])/2 if al == 'c' else x0-b[0]
    d.text((x, (y0+y1)/2-(b[1]+b[3])/2), txt, font=f, fill=c)
def sale(a, k=.10):
    """coulures et usure légères, comme sur les autres enseignes"""
    h, w = a.shape[:2]; n = rng.normal(size=(h//6+2, w//46+2)); n = np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(float)/255
    a[..., :3] = np.clip(a[..., :3]*(1-k*np.clip((n-.55)*3.2, 0, 1)[..., None]), 0, 255); return a
def pose(nom, dess, k=.10):
    a = S[nom]; b = [round(a[0]*W), round(a[1]*H), round((a[0]+a[2])*W), round((a[1]+a[3])*H)]; w, h = b[2]-b[0], b[3]-b[1]; c = Image.new('RGBA', (w*2, h*2)); d = ImageDraw.Draw(c); dess(d, w*2, h*2)
    c = c.resize((w, h), Image.LANCZOS); im.paste(Image.fromarray(sale(np.asarray(c).astype(float).copy(), k).astype('uint8')), b[:2])
bl, no = '#ffffff', '#16181c'
def telco(d, w, h):
    d.rectangle((0, 0, w, h), fill='#0b5aa8'); d.rectangle((0, h*.78, w, h), fill='#f5f6f4'); ecrit(d, (w*.04, h*.04, w*.3, h*.14), 'Transport', '#cfe2f5', w=600, al='l'); ecrit(d, (w*.04, h*.18, w*.56, h*.48), 'lagune', bl, w=800, al='l'); ecrit(d, (w*.04, h*.54, w*.4, h*.70), 'Mobile', '#ffc24a', w=700, al='l'); ecrit(d, (w*.64, h*.16, w*.96, h*.62), '4G', bl, w=800); ecrit(d, (w*.04, h*.82, w*.55, h*.96), 'Gare de Bassam', '#123a6b', al='l'); ecrit(d, (w*.64, h*.82, w*.96, h*.96), 'Lagune 4G', '#d9731a')
def telco2(d, w, h):
    d.rectangle((0, 0, w, h), fill='#0b5aa8'); ecrit(d, (w*.08, h*.14, w*.92, h*.60), 'lagune', bl, w=800); ecrit(d, (w*.2, h*.68, w*.8, h*.84), 'Unités · 4G', '#ffc24a', w=600)
def soleil(d, w, h):
    d.rectangle((0, 0, w, h), fill='#e2741a'); ecrit(d, (w*.1, h*.14, w*.9, h*.48), 'Boutique', bl); ecrit(d, (w*.1, h*.50, w*.9, h*.88), 'Soleil', bl, w=800)
def kpata(d, w, h):
    d.rectangle((0, 0, w, h), fill='#f3bf12'); d.rounded_rectangle((w*.27, h*.14, w*.73, h*.60), h*.10, fill='#12324f'); ecrit(d, (w*.31, h*.20, w*.69, h*.54), 'KPATA', '#f3bf12', w=800); ecrit(d, (w*.1, h*.67, w*.9, h*.86), 'Argent mobile ici', '#12324f')
def vite(d, w, h):
    d.rectangle((0, 0, w, h), fill='#23a6cf'); ecrit(d, (w*.1, h*.14, w*.9, h*.62), 'vité vité', bl, w=800); ecrit(d, (w*.1, h*.68, w*.9, h*.86), 'Dépôt · Retrait', '#0d3e57', w=600)
def smoney(d, w, h):
    d.rectangle((0, 0, w, h), fill='#e2741a'); d.rectangle((w*.025, h*.025, w*.975, h*.975), fill='#101113'); ecrit(d, (w*.08, h*.26, w*.92, h*.48), 'Soleil', '#f08432', w=700); ecrit(d, (w*.08, h*.52, w*.92, h*.74), 'Argent', bl, w=700)
def bissap(d, w, h):
    d.rectangle((0, 0, w, h), fill='#9c1236'); ecrit(d, (w*.07, h*.12, w*.93, h*.88), 'Bissap Frais', bl, 'Lobster')
def energie(d, w, h):
    d.rectangle((0, 0, w, h), fill='#f2f3f4'); ecrit(d, (w*.03, h*.14, w*.97, h*.84), 'Akwaba Énergies', '#c0392b', w=700)
def totem(d, w, h):
    d.rectangle((0, 0, w, h), fill='#22282d'); d.rectangle((w*.04, h*.02, w*.96, h*.40), fill='#f2f3f4'); d.ellipse((w*.36, h*.07, w*.64, h*.21), fill='#e8a020'); d.pieslice((w*.36, h*.07, w*.64, h*.21), 90, 270, fill='#1f8a5b'); ecrit(d, (w*.09, h*.26, w*.91, h*.34), 'Akwaba Énergies', '#1d3b57')
    for i, t in enumerate(('Super', 'Gasoil', 'Pétrole')): ecrit(d, (w*.10, h*(.46+i*.12), w*.62, h*(.54+i*.12)), t, bl, al='l')
def course(d, w, h):
    d.rectangle((0, 0, w, h), fill='#0c8f5a'); ecrit(d, (w*.05, h*.14, w*.95, h*.86), 'BABI COURSE', bl, w=800)
def pastille(d, w, h):
    d.ellipse((w*.02, h*.03, w*.98, h*.97), fill='#12324f'); d.ellipse((w*.075, h*.11, w*.925, h*.89), fill='#f3bf12'); ecrit(d, (w*.17, h*.30, w*.83, h*.70), 'KPATA', '#12324f', w=800)
def porte(d, w, h):
    d.rectangle((0, 0, w, h), fill='#0c8f5a'); d.rectangle((0, h*.80, w, h), fill='#f3bf12'); ecrit(d, (w*.05, h*.10, w*.95, h*.52), 'BABI COURSE', bl, w=800); ecrit(d, (w*.10, h*.55, w*.90, h*.75), 'Commandez, on arrive', '#d7f5e6', w=600)
SEUL = sys.argv[2:]; pose0 = pose
def pose(n, f, k=.10):
    if not SEUL or n in SEUL: pose0(n, f, k)
for n, f in dict(vdot=pastille, moov=telco, moov2=telco2, orange=soleil, mtn=kpata, wave=vite, omoney=smoney, coca=bissap, total=energie, totem=totem).items(): pose(n, f)
pose('yangot', course, .02); pose('yango', porte, .02)
im.convert(MO).save(R+'/signs.webp', quality=92, method=6, exact=True)
