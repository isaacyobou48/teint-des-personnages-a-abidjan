import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""refait les répliques mal comprises : plusieurs essais, on garde le plus clair"""
import sys,os,glob; from fabrique import *; from oreille import *
i,n=int(sys.argv[1]),int(sys.argv[2]); O=H+'vx/'; seuil=float(sys.argv[3]) if len(sys.argv)>3 else .36; L=[]; SEUL=set(sys.argv[4].split(',')) if len(sys.argv)>4 else None
for f in sorted(glob.glob(O+'*.asr')):
    c,*_=open(f).read().split('\t')
    if float(c)>=seuil and (not SEUL or os.path.basename(f)[:-4] in SEUL): L.append((f[:-4],float(c)))
r=rec(1); ses(1); B=dict(P)
for j,(f,c0) in enumerate(L):
    if j%n!=i or os.path.exists(f+'.var'): continue
    v,t=open(f+'.txt').read().split('\t'); (a,b),pop,vit,tl,pal,ec=B[v]; best=(c0,None,None)
    for q,(kp,kv,kpal) in enumerate([(.9,.90,.8),(.55,.94,.7),(.6,.84,.6),(.25,.92,.5)]):
        P[v]=((a,b),pop*kp,vit*kv,tl,pal*kpal,ec)
        try: x=parle(v,t)
        except Exception as e: print('ERR',e); continue
        h=ecoute(r,np.concatenate([x,np.zeros(SR//2)])); c=cer(t,h)
        if c<best[0]-.02: best=(c,x,h)
        if best[0]<.15: break
    P[v]=B[v]; open(f+'.var','w').write(f'{c0} {best[0]}')
    if best[1] is not None: x=best[1]; sf.write(f+'.wav',x,SR); open(f+'.asr','w').write(f"{best[0]:.2f}\t{v}\t{len(x)/SR:.1f}\t{f0(x)[0]:.0f}\t{t}\t{best[2]}\n")
