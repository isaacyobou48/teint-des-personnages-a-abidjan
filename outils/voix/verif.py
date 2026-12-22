import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import sys,glob,os; from oreille import *; import soundfile as sf
i,n=int(sys.argv[1]),int(sys.argv[2]); r=rec(1); O=TRAVAIL+'/son/vx/'
for j,f in enumerate(sorted(glob.glob(O+'*.wav'))):
    if j%n!=i or os.path.exists(f[:-4]+'.asr') and os.path.getmtime(f[:-4]+'.asr')>os.path.getmtime(f): continue
    a,sr=sf.read(f); v,t=open(f[:-4]+'.txt').read().split('\t'); h=ecoute(r,np.concatenate([a,np.zeros(sr//2)])); F=f0(a); open(f[:-4]+'.asr','w').write(f"{cer(t,h):.2f}\t{v}\t{len(a)/sr:.1f}\t{F[0]:.0f}\t{t}\t{h}\n")
