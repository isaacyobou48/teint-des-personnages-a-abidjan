import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import sys; from oreille import *; import soundfile as sf; from scipy.signal import resample_poly
r=rec(2)
for n,T in(('babi_la_nuit',(7,20.5)),('koro',(4.7,)),('decale_cocody',(27.5,)),('biama_show',(16,)),('babi_est_doux',(10,29)),('babi_libre',(10,31))):
    for t in T:
        a,sr=sf.read(TRAVAIL+f'/son/mus/{n}.wav',start=int(t*44100),frames=int(11*44100)); print(n,t,'|',ecoute(r,resample_poly(a.mean(1),160,441),16000),flush=True)
