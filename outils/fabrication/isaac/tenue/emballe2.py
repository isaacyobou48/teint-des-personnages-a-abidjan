"""assemble : os de repos + parties + textures webp → jeu"""
import json,base64,os,sys,glob
sys.path.insert(0,'/tmp/claude-0/s/519352208513/scratchpad/hum/pym')
from rb import *
from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else H+'jeu/'; os.makedirs(D+'gens',exist_ok=True)
rest={}
for s,k in(('m','Business_Male_05'),('f','Business_Female_01')): rest[s]=[round(float(v),5) for v in repose(load(k)).Jr.reshape(-1)]
P=json.load(open(H+'mo2/parts.json')); tx=[]
for f in sorted(glob.glob(H+'out/tex/*.png')):
    n=os.path.basename(f)[:-4]; o=D+'gens/'+n+'.webp'; tx.append(n)
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f): Image.open(f).save(o,quality=88 if n.endswith('_c') else 86,method=4,exact=n[0]=='c')
for n in P: P[n]['t']=[n+'_c' in tx,n+'_n' in tx]
for n in('b_isaac',):
    if n in P: P[n]['print']=1
for n in P:
    if n in('h_isaac','c_isaac'): P[n]['vrai']=1
    if n=='c_isaac': P[n]['cils']=1080
for n in('b_robe','b_voile','k_foulard'):
    if n in P: P[n]['wax']=1
json.dump(dict(rest=rest,parts=P),open(D+'people.json','w'),separators=(',',':')); b=open(H+'mo2/people.bin','rb').read(); json.dump(dict(b64=base64.b64encode(b).decode()),open(D+'people.data.json','w')); print('people',len(b)//1024,'Ko ; textures',sum(os.path.getsize(D+'gens/'+n+'.webp') for n in tx)//1024,'Ko',len(tx))
