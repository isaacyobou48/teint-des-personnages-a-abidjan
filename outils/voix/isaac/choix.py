"""note chaque essai et garde le meilleur ; choix.py A -> écrit refaire.txt (clés à recommencer) ; choix.py fin -> copie vers son/vx3"""
from textev import *; from voix75 import VX; import json,shutil,collections; from phon import ecart
D={}
def note(d):
    n=len(d['t']); h=VX[d['p']][1] or 118; p=ecart(d['t'],d['x'])
    if n>14: p+=max(0,.040-d['v'])*8+max(0,d['v']-.13)*4
    else: p+=max(0,d['d']-1.9)*.3+max(0,.28-d['d'])*2
    if d['f']: q=d['f']/h; p+=max(0,.72-q)*1.2+max(0,q-1.5)*.8
    if n>25: p+=max(0,.42-d['y'])*.5
    return p
for f in glob.glob(S+'son/vx2/*.json'):
    k,a,_=os.path.basename(f).split('.'); d=json.load(open(f)); D.setdefault(k,[]).append((note(d),int(a),d))
B={k:min(v,key=lambda q:q[0]) for k,v in D.items()}; bon=lambda k:B[k][0]<=(.10 if len(B[k][2]['t'])>40 else .14 if len(B[k][2]['t'])>18 else .26) and (len(D[k])>1 or len(B[k][2]['t'])>16)
if sys.argv[1]=='fin':
    os.makedirs(S+'son/vx3',exist_ok=True)
    for k,(p,a,d) in B.items(): shutil.copy(S+f'son/vx2/{k}.{a}.wav',S+f'son/vx3/{k}.wav')
M=[k for k in L if k not in B]; R=[k for k in B if not bon(k)]; open('refaire.txt','w').write(' '.join(R+M)); c=sorted(p for p,_,_ in B.values())
print('faites',len(B),'manquantes',len(M),'à refaire',len(R),'note médiane',round(c[len(c)//2],3),'9e décile',round(c[int(len(c)*.9)],3),'pire',round(c[-1],2)); print(collections.Counter(a for _,a,_ in B.values()))
for k in sorted(R,key=lambda k:-B[k][0])[:int(os.environ.get('N',12))]: p,a,d=B[k]; print(round(p,2),d['p'],'c',d['c'],'d',d['d'],'f',d['f'],'y',d['y'],'|',d['t'][:60],'→',d['x'][:60])
