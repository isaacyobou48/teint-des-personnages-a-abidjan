"""cris des animaux, entièrement synthétisés (source vocale + résonances) : aucun enregistrement extérieur
usage : python3 cris.py dossier_de_sortie"""
import sys, os, subprocess, tempfile
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
from scipy.io import wavfile
SR = 32000; rg = np.random.default_rng(5); D = sys.argv[1]; os.makedirs(D, exist_ok=True)
T = lambda d: np.arange(int(d*SR))/SR
def cour(d, P):  # courbe lissée passant par (temps, valeur)
    t = T(d); x, y = zip(*P); c = np.interp(t, np.array(x)*d, y); k = int(.018*SR); return np.convolve(np.pad(c, (k, k), 'edge'), np.hanning(2*k+1)/np.hanning(2*k+1).sum(), 'valid')[:len(t)]
def lent(n, f): m = rg.standard_normal(int(n/SR*f)+4); return np.interp(np.arange(n)*f/SR, np.arange(len(m)), m)
def voix(f0, jit=.01, rug=0., duty=.5):  # onde glottale riche, avec tremblement et rugosité
    n = len(f0); f = f0*(1+jit*lent(n, 60)+jit*.6*lent(n, 9)); ph = np.cumsum(f)/SR; s = 2*(ph % 1)-1; s = s-np.where((ph % 1) < duty, .5, -.5)
    if rug: s = s*(1+rug*np.sign(np.sin(np.pi*ph))*.8+rug*.4*lent(n, 120))
    return s
def souffle(n): return rg.standard_normal(n)
def res(x, F):  # résonances parallèles (fréquence, largeur, gain)
    y = np.zeros(len(x))
    for f, b, g in F:
        r = np.exp(-np.pi*b/SR); w = 2*np.pi*f/SR; y += g*lfilter([1-r*r], [1, -2*r*np.cos(w), r*r], x)*2
    return y
def filt(x, k, f): return sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def env(d, a, r, P=None): t = T(d); e = np.minimum(1, t/a)*np.minimum(1, np.maximum(0, d-t)/r); return e*(cour(d, P) if P else 1)
def salle(x, v=.16):  # un peu d'air autour
    y = np.concatenate([x, np.zeros(int(.35*SR))]); o = y.copy()
    for q, g in ((.031, .5), (.047, .42), (.073, .34), (.109, .24), (.167, .15)): k = int(q*SR); o[k:] += v*g*filt(y, 'low', 2600)[:-k]
    return o
def suite(L):  # [(départ, son, volume)]
    n = max(int(t*SR)+len(x) for t, x, _ in L); o = np.zeros(n)
    for t, x, v in L: i = int(t*SR); o[i:i+len(x)] += x*v
    return o
def pose(n, x, cr=.8):
    x = salle(x); x = filt(x, 'high', 45); x = x/np.abs(x).max()*cr; w = tempfile.mktemp('.wav'); wavfile.write(w, SR, (x*32000).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-ac', '1', '-b:a', '56k', f'{D}/{n}.mp3'], check=True); os.remove(w); print(n, round(len(x)/SR, 2))

for i in range(2):
    v = 1+.09*i
    d = 1.5+.3*i; s = voix(cour(d, [(0, 105*v), (.25, 138*v), (.7, 128*v), (1, 92*v)]), .012, .25); pose(f'meuh{i}', res(s, [(240, 60, 1), (520, 110, .8), (900, 160, .35), (2300, 300, .08)])*env(d, .16, .4))
    L = [];
    for j in range(5+i): dd = rg.uniform(.13, .24); s = voix(cour(dd, [(0, 72), (.4, 96), (1, 64)]), .06, .9)*.8+souffle(int(dd*SR))*.35; L.append((j*.27+rg.uniform(0, .06), res(s, [(320, 120, 1), (760, 200, .7), (1500, 300, .4), (2700, 500, .2)])*env(dd, .02, .07), rg.uniform(.6, 1)))
    pose(f'cochon{i}', suite(L))
    L = [];
    for j in range(4): dd = .34; s = voix(cour(dd, [(0, 470*v), (.5, 640*v), (1, 560*v)]), .03, .3)*.6+souffle(int(dd*SR))*.6; L.append((j*.78, res(s, [(900, 200, 1), (1700, 260, .8), (3100, 400, .4)])*env(dd, .05, .1), .75+.06*j)); dd = .36; s = voix(cour(dd, [(0, 205*v), (.4, 260*v), (1, 170*v)]), .03, .7); L.append((j*.78+.37, res(s, [(480, 120, 1), (980, 160, .9), (2200, 300, .4)])*env(dd, .03, .12), 1))
    pose(f'ane{i}', suite(L))
    d = 1.5; f = cour(d, [(0, 620*v), (.1, 1150*v), (.35, 1000*v), (.7, 720*v), (1, 420*v)])*(1+.10*np.sin(2*np.pi*11*T(d))); s = voix(f, .02, .3); pose(f'cheval{i}', suite([(0, res(s, [(1100, 260, 1), (2000, 320, .7), (3400, 500, .35)])*env(d, .05, .5)*(.7+.3*np.sin(2*np.pi*11*T(d))), 1), (1.35, filt(souffle(int(.5*SR)), 'low', 1400)*env(.5, .04, .3)*(1+.8*np.sin(2*np.pi*24*T(.5))), .10)]), .7)
    L = [];
    for j in range(3+i): dd = .19; s = voix(cour(dd, [(0, 300*v), (.3, 270*v), (1, 210*v)]), .04, .5, .3); L.append((j*.29, res(s, [(1150, 150, 1), (1900, 200, .9), (2900, 300, .5)])*env(dd, .012, .06), 1-.08*j))
    pose(f'canard{i}', suite(L))
    L = [];
    for j in range(6): dd = .10 if j % 2 == 0 else .17; s = voix(cour(dd, [(0, 1300*v), (.5, 1750*v if j % 2 else 1500*v), (1, 1350*v)]), .03, .4); L.append((j*.21, res(s, [(1700, 250, 1), (2900, 400, .8), (4300, 500, .4)])*env(dd, .01, .04), 1))
    pose(f'pintade{i}', suite(L), .6)
    # lion : long rugissement puis grognements
    L = []; d = 1.7; s = voix(cour(d, [(0, 88*v), (.22, 178*v), (.6, 150*v), (1, 72*v)]), .035, 1.)+souffle(int(d*SR))*.20; L.append((0, res(s, [(260, 90, 1), (560, 140, 1), (1050, 220, .55), (2100, 400, .18)])*env(d, .22, .55), 1))
    for j in range(3): dd = .42; s = voix(cour(dd, [(0, 76), (.3, 112*v), (1, 62)]), .04, 1.)+souffle(int(dd*SR))*.2; L.append((1.75+j*.62, res(s, [(240, 90, 1), (520, 140, .9), (980, 220, .4)])*env(dd, .05, .2), .62-.13*j))
    pose(f'lion{i}', np.tanh(suite(L)*1.6))
    L = [];
    for j in range(6): dd = .20; s = souffle(int(dd*SR))*.9+voix(cour(dd, [(0, 70), (1, 58)]), .05, 1.)*.8; L.append((j*.31, res(s, [(420, 160, 1), (900, 240, .8), (1900, 500, .4)])*env(dd, .03, .08)*(1+.6*np.sign(np.sin(2*np.pi*33*T(dd)))), .8 if j % 2 else 1))
    pose(f'leopard{i}', suite(L), .7)
    d = 1.5+.2*i; f = cour(d, [(0, 330*v), (.15, 520*v), (.5, 610*v), (.8, 540*v), (1, 340*v)]); s = np.tanh(voix(f, .018, .55, .3)*2.4); pose(f'elephant{i}', res(s, [(620, 120, 1), (1250, 160, 1), (2100, 260, .9), (3300, 420, .5)])*env(d, .07, .35))
    L = [];
    for j in range(5): dd = .34 if j == 0 else .20; s = voix(cour(dd, [(0, 62), (.3, 84*v), (1, 55)]), .05, .8)+souffle(int(dd*SR))*.12; L.append((0 if j == 0 else .30+j*.27, res(s, [(160, 60, 1), (340, 90, .9), (700, 160, .35)])*env(dd, .04, .1), 1-.08*j))
    pose(f'hippo{i}', np.tanh(suite(L)*1.5))
    d = .8; pose(f'buffle{i}', suite([(0, filt(souffle(int(.34*SR)), 'band', [250, 2600])*env(.34, .02, .2), .8), (.36, res(voix(cour(d, [(0, 70*v), (.4, 92*v), (1, 60)]), .04, .7), [(220, 80, 1), (480, 120, .7), (900, 200, .3)])*env(d, .08, .3), 1)]))
    L = []; t = 0
    for j in range(9): dd = .16+.02*j; f = 330+75*j; s = voix(cour(dd, [(0, f*.8*v), (.5, f*1.25*v), (1, f*.8*v)]), .03, .35)+souffle(int(dd*SR))*.12; L.append((t, res(s, [(560, 140, 1), (1150, 220, .8), (2500, 400, .3)])*env(dd, .04, .06), .4+.07*j)); t += dd+.09
    pose(f'chimpanze{i}', suite(L))
    L = [(j*.24, res(voix(cour(.12, [(0, 900*v), (.3, 1250*v), (1, 600*v)]), .03, .5), [(1200, 240, 1), (2400, 400, .6)])*env(.12, .008, .05), 1-.1*j) for j in range(4)]; pose(f'singe{i}', suite(L), .6)
    sif = lambda dd, P, h=.15: (np.sin(2*np.pi*np.cumsum(cour(dd, P))/SR)+h*np.sin(4*np.pi*np.cumsum(cour(dd, P))/SR))*env(dd, .02, .05)
    pose(f'perroquet{i}', suite([(0, sif(.32, [(0, 1500*v), (.5, 2600*v), (1, 1900*v)]), 1), (.42, sif(.18, [(0, 2700*v), (1, 1700*v)]), .9), (.68, res(voix(cour(.26, [(0, 900), (.4, 1200*v), (1, 700)]), .06, .9), [(1700, 300, 1), (3200, 500, .7)])*env(.26, .02, .1)*2, .7)]), .5)
    pose(f'calao{i}', suite([(j*.17+.02*j*j*.2, res(voix(cour(.12, [(0, 1050*v), (.4, (1500-60*j)*v), (1, 1000*v)]), .02, .3), [(1500, 260, 1), (2900, 420, .5)])*env(.12, .01, .05), .6+.05*min(j, 6)) for j in range(9)]), .55)
    pose(f'aigle{i}', suite([(0, sif(.62, [(0, 1900*v), (.25, 2700*v), (.7, 2500*v), (1, 1500*v)], .35), 1)]+[(.72+j*.25, sif(.17, [(0, 2350*v), (.3, 2200*v), (1, 1500*v)], .35), .85-.13*j) for j in range(4)]), .55)
    pose(f'tisserin{i}', suite([(j*.075+rg.uniform(0, .02), sif(rg.uniform(.03, .07), [(0, rg.uniform(3200, 5600)), (1, rg.uniform(2600, 5200))], .1), rg.uniform(.4, 1)) for j in range(20)]), .32)
    d = 1.1; pose(f'serpent{i}', filt(souffle(int(d*SR)), 'band', [3200, 9000])*env(d, .18, .4, [(0, .6), (.4, 1), (.6, .7), (1, .9)]), .4)
    d = 1.3; s = voix(cour(d, [(0, 44), (.3, 58*v), (1, 38)]), .06, 1.)+souffle(int(d*SR))*.35; pose(f'croc{i}', np.tanh(res(s, [(130, 60, 1), (290, 90, .9), (640, 200, .5), (1500, 500, .2)])*env(d, .1, .5)*1.6))
    d = .62+.1*i; pose(f'chat{i}', res(voix(cour(d, [(0, 520*v), (.3, 760*v), (.7, 690*v), (1, 430*v)]), .012, .08), [(900, 200, 1), (1800, 260, .7), (3300, 420, .4)])*env(d, .07, .2), .5)
    d = .3; pose(f'antilope{i}', res(voix(cour(d, [(0, 240), (.2, 330*v), (1, 160)]), .05, .9)+souffle(int(d*SR))*.4, [(500, 140, 1), (1100, 240, .8), (2300, 400, .4)])*env(d, .012, .16), .7)
