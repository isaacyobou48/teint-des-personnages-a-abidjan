"""textes -> jetons de voix, par paquets. usage : jetons.py essai [clés|voix…]   (essai 0,1,2… : graine et réglages différents)"""
from lot import *; from textev import *; from voix75 import VX; import json,random
A=int(sys.argv[1]); fl=set(sys.argv[2:]); os.makedirs('jt',exist_ok=True)
if fl and os.path.exists(next(iter(fl))): fl=set(open(next(iter(fl))).read().split())
Q=[(k,v,dit(t)) for k,(v,t) in L.items() if (not fl or k in fl or v in fl) and not os.path.exists(f'jt/{k}.{A}.npy')]; Q.sort(key=lambda q:-len(q[2])); print(len(Q),'phrases',flush=True)
M=charge(); M.DEC_COND_LEN=int(6.1*24000); C={}
def cond(v):
    if v not in C:
        f=f'refs75/{v}.pt'
        if not os.path.exists(f): torch.save((lambda c:(c.t3.__dict__,c.gen))(condi(M,H+f'tv/refs75/{v}.wav',VX[v][3])),f)
        a,g=torch.load(f,weights_only=False); C[v]=X.Conditionals(T3Cond(**a),g)
    return C[v]
B=int(os.environ.get('LOT',24)); torch.manual_seed(100+A); t0=time.time(); n=0
i=0
while i<len(Q):
    P=Q[i:i+max(8,min(48,int(9000/(150+25*(1+len(Q[i][2])*.088)))))]; dc=[0,.1,-.05,.15,.05][A%5]
    S1,tr=jetons(M,[(t,cond(v),VX[v][3]*[1,.85,.7,1,.6][A%5]) for _,v,t in P],cfg=.4+dc,temp=[.75,.7,.65,.8,.6][A%5])
    for (k,v,t),s in zip(P,S1): np.save(f'jt/{k}.{A}.npy',np.array(s,dtype=np.int32)); n+=len(s)
    i+=len(P); print(i,'/',len(Q),round(time.time()-t0),'s',round(n/(time.time()-t0)),'jetons/s',flush=True)
print('FINI',flush=True)
