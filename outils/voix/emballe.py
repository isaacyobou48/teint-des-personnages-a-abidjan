import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""convertit tout en mp3 dans le jeu et écrit liste.json"""
import sys,os,glob,json,subprocess; from textes import *; import soundfile as sf
from concurrent.futures import ThreadPoolExecutor as TP
H=TRAVAIL+'/son/'; D=DEPOT+'/babi-libre/assets/sons/'
for q in 'vaum': os.makedirs(D+q,exist_ok=True)
def ff(a,b,ch,br,flt=None):
    if os.path.exists(b) and os.path.getmtime(b)>os.path.getmtime(a): return
    subprocess.run(['ffmpeg','-v','error','-y','-i',a]+(['-af',flt] if flt else [])+['-ac',str(ch),'-c:a','libmp3lame','-b:a',f'{br}k','-map_metadata','-1',b],check=True)
J=[]; V={}; tr={}
for f in sorted(glob.glob(H+'vx/*.wav')): k=os.path.basename(f)[:-4]; V[k]=round(sf.info(f).duration,1); J.append((f,D+f'v/{k}.mp3',1,48))
for f in glob.glob(H+'amb/*.wav'): J.append((f,D+'a/'+os.path.basename(f)[:-3]+'mp3',2,96))
for f in glob.glob(H+'amb/un/*.wav'): J.append((f,D+'u/'+os.path.basename(f)[:-3]+'mp3',1,64))
M={}
for n in('babi_la_nuit','koro','decale_cocody','biama_show','babi_est_doux','babi_libre','lagune','combat','rond_point','grand_marche','paillote','nuit_yop'): f=H+f'mus/{n}.wav'; M[n]=round(sf.info(f).duration,1); J.append((f,D+f'm/{n}.mp3',2,128 if n!='combat' else 112))
with TP(4) as p: list(p.map(lambda a:ff(*a),J))
R={}
for z,q in RUE.items(): R[z]=[[f'{z}{n}',v,t] for n,(v,t) in enumerate(q)]
R['braque']=[[k,v,t] for k,v,t in BOUT if k.startswith('braque')]
for k,v,t in BOUT:
    if k.startswith('b_'): R[k]=[[k,v,t]]
R={z:[e for e in q if e[0] in V] for z,q in R.items()}
sx=lambda v:'f' if v.startswith('v_f') or v=='aicha' else 'm'
C={z:[[[f'c_{ordre(z)}{n}{m}',sx(v),t] for m,(v,t) in enumerate(sc)] for n,sc in enumerate(q)] for z,q in CAUSE.items()}; SA=[[[f's_{n}{m}',sx(v),t] for m,(v,t) in enumerate(sc)] for n,sc in enumerate(SALUT)]; AC=[[[f'a_{n}{m}',sx(v),t] for m,(v,t) in enumerate(sc)] for n,sc in enumerate(ACHAT)]
HE={i:[[f'h_{i}{n}',sx(i),t] for n,t in enumerate(q)] for i,q in HEROS.items()}; RE={z:[[f'p_{ordre(z)}{n}',sx(v),t] for n,(v,t) in enumerate(q)] for z,q in REPOND.items()}
json.dump({'v':V,'r':R,'m':M,'c':C,'s':SA,'a':AC,'h':HE,'p':RE},open(D+'liste.json','w'),ensure_ascii=False,separators=(',',':'))
att={c for i,t in dialogues() for c in([cle(i,t)]+([cle(i,t)+'_n'] if '@' in t else []))}; print('voix',len(V),'manquantes',len(att-set(V)),'orphelines',len([k for k in glob.glob(D+'v/*.mp3') if os.path.basename(k)[:-4] not in V]))
for k in glob.glob(D+'v/*.mp3'):
    if os.path.basename(k)[:-4] not in V: os.remove(k)
print(subprocess.run(['du','-sh',D,D+'v',D+'m',D+'a',D+'u'],capture_output=True,text=True).stdout)
