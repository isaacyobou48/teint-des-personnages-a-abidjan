"""boucles d'ambiance par quartier et bruits isolés"""
from studio import *
import csv
rg=np.random.default_rng(11); L=20.; TAIL=.6
IDX={}
for l in open(H+'dl/esc_get.txt'): f,c,*_=l.rstrip('\n').split('\t'); IDX.setdefault(c,[]).append(f)
@functools.lru_cache(None)
def esc(f):
    a,sr=sf.read(H+'dl/escw/'+f,dtype='float32'); a=a if a.ndim==1 else a.mean(1); z=np.where(np.abs(a)>1e-4)[0]; a=a[:z[-1]+1] if len(z) else a; return a/max(1e-3,np.abs(a).max())
def st(a,pan=0.,larg=.0): # mono -> stéréo
    d=int(abs(pan)*28); l,r=a.copy(),a.copy()
    if pan>0: l=np.concatenate([np.zeros(d),l])[:len(a)]
    if pan<0: r=np.concatenate([np.zeros(d),r])[:len(a)]
    return np.stack([l*min(1,1-pan*.8),r*min(1,1+pan*.8)],1).astype(np.float32)
class Boucle:
    def __init__(s): s.n=int(L*SR); s.b=np.zeros((s.n,2),np.float32)
    def pose(s,a,t,v=1.,pan=0.):
        x=st(a,pan)*v if a.ndim==1 else a*v; i=int(t*SR)%s.n
        while len(x): k=min(len(x),s.n-i); s.b[i:i+k]+=x[:k]; x=x[k:]; i=0
    def sort(s,n,niv=.10,hp=60):
        b=np.concatenate([s.b,s.b,s.b]); b=filt(b,'hp',hp)[s.n:2*s.n+int(TAIL*SR)]; b=b*niv/np.sqrt((b**2).mean()); b=np.tanh(b/.8)*.8; sf.write(H+f'amb/{n}.wav',b,SR); print(n,round(float(np.abs(b).max()),2),flush=True)
def fond(a,s=5.): # rend une prise bouclable et longue par fondus
    o=np.zeros(int(L*SR),np.float32); k=int(.8*SR); return a
def loin(a,lp,v=1.): return filt(a,'lp',lp).astype(np.float32)*v
def voixs(noms):
    F=[f for f in sorted(glob.glob(H+'vx/*.wav')) if open(f[:-4]+'.txt').read().split('\t')[0] in noms]; return [resample_poly(sf.read(f,dtype='float32')[0],147,80).astype(np.float32) for f in F]
V_=[k for k in ('v_f1','v_f2','v_f3','v_f4','v_f5','v_m1','v_m2','v_m3','v_m4','v_m5','tantie','cliente','vendeur','taximan','commercant','moussa','capi')]
def foule(B,n,v,lp,VX):
    for i in range(n):
        a=VX[rg.integers(len(VX))]; a=pit(a[:,None],rg.uniform(.88,1.12))[:,0]; B.pose(loin(a,rg.uniform(lp*.6,lp*1.3)),rg.uniform(0,L),v*rg.uniform(.3,1),rg.uniform(-.9,.9))
def bruit(B,f1,f2,v,mod=.3,per=5.):
    n=B.n; a=rg.normal(0,1,(n*2,2)); a=filt(filt(a,'hp',f1),'lp',f2)[n//2:n//2+n+SR]; w=np.linspace(0,1,SR)[:,None]; a[:SR]=a[:SR]*np.sqrt(w)+a[n:n+SR]*np.sqrt(1-w); a=a[:n]; t=np.arange(n)/SR; k=max(1,round(L/per)); a*=(1+mod*np.sin(2*np.pi*k*t/L)+mod*.6*np.sin(2*np.pi*(k*2+1)*t/L+1))[:,None]; B.b+=(a/np.sqrt((a**2).mean())*v).astype(np.float32)
def passe(moto=0): # un véhicule qui passe
    d=rg.uniform(3.2,5.5); n=int(d*SR); t=np.arange(n)/SR; x=(t-d/2)*rg.uniform(9,15); r=np.sqrt(x**2+rg.uniform(4,9)**2); g=(5/r)**1.35; dop=1-.045*x/r; f=(rg.uniform(95,150) if moto else rg.uniform(42,70))*dop; p=2*np.pi*np.cumsum(f)/SR; e=np.tanh((np.sin(p)+.6*np.sin(2*p+.4)+.45*np.sin(3*p)+.3*np.sin(5*p))*1.6)*(.5 if moto else .28); nz=filt(filt(rg.normal(0,1,n),'hp',250),'lp',2600)*.35; a=(e*(1+.15*rg.normal(0,1,n))+nz)*g; a=filt(a,'lp',3800); w=int(.4*SR); a[:w]*=np.linspace(0,1,w); a[-w:]*=np.linspace(1,0,w); pn=np.clip(x/12,-1,1)*rg.choice([-1,1]); return np.stack([a*(1-.7*np.maximum(0,pn)),a*(1+.7*np.minimum(0,pn))],1).astype(np.float32)
def esp(B,c,ts,v,lp=9000,pan=None,long=None):
    for t in ts: a=esc(IDX[c][rg.integers(len(IDX[c]))]); a=a[:int(long*SR)] if long else a; k=min(len(a)//3,2000); a=a.copy(); a[-k:]*=np.linspace(1,0,k); B.pose(loin(a,lp),t,v,rg.uniform(-.8,.8) if pan is None else pan)
def tapis(B,c,v,lp=9000,k=None): # prises enchaînées en fondu : mer, grillons, oiseaux…
    F=[esc(f) for f in IDX[c]]; F=[f for f in F if len(f)>4.5*SR] or F; F=F[:k] if k else F; t=0; i=0
    while t<L: a=F[i%len(F)].copy(); w=int(1.*SR); a=a/np.sqrt((a**2).mean()+1e-9)*.1; a[:w]*=np.sin(np.linspace(0,np.pi/2,w)); a[-w:]*=np.cos(np.linspace(0,np.pi/2,w)); B.pose(loin(a,lp),t,v,rg.uniform(-.6,.6)); t+=max(1.5,len(a)/SR-1.); i+=1
def marche():
    VX=voixs(V_); B=Boucle(); foule(B,150,.30,2200,VX); foule(B,24,.55,4200,VX); bruit(B,80,420,.012); esp(B,'Clapping',[3.],.05,1500); esp(B,'Laughing',[6,14.5],.16,3000); esp(B,'Crying baby',[11.],.07,2500); esp(B,'Hen',[8.5],.10,5000); esp(B,'Can opening',[2,17],.12); esp(B,'Hand saw',[15.],.05,3000); B.sort('marche',.115)
def murmure(): VX=voixs(V_); B=Boucle(); foule(B,46,.34,1900,VX); bruit(B,80,500,.010); esp(B,'Footsteps',[2,9,14],.10,3500); B.sort('murmure',.09)
def circulation():
    B=Boucle(); bruit(B,40,260,.09,.25,7); bruit(B,300,1600,.018,.3,5); [B.pose(passe(rg.random()<.4),rg.uniform(0,L),rg.uniform(.35,.8)) for _ in range(11)]; esp(B,'Car horn',[4.2,11.7,16.],.13,2600,long=.9); B.sort('circulation',.11,35)
def oiseaux(): B=Boucle(); tapis(B,'Chirping birds',1.,9000); bruit(B,200,1200,.010,.5,6); esp(B,'Dog',[7.],.08,1600); esp(B,'Rooster',[15.],.05,2200); B.sort('oiseaux',.075,250)
def nuit(): B=Boucle(); tapis(B,'Crickets',1.,9000); tapis(B,'Frog',.45,3500); esp(B,'Dog',[5.,13.],.06,1200); B.sort('nuit',.07,250)
def lagune_(): B=Boucle(); tapis(B,'Sea waves',1.,6500); bruit(B,150,900,.010,.4,6); B.sort('eau',.10,70)
def port():
    B=Boucle(); t=np.arange(B.n)/SR; h=sum(np.sin(2*np.pi*round(f*L)/L*t+i)*a for i,(f,a) in enumerate([(49,.5),(98,.35),(147,.2),(196.5,.1)])); B.b+=(h*.05)[:,None].astype(np.float32); bruit(B,60,700,.05,.2,8)
    for q in rg.uniform(0,L,9): f=rg.uniform(380,1500); n=int(1.4*SR); u=np.arange(n)/SR; a=sum(np.sin(2*np.pi*f*k*u)*np.exp(-u*(5+k*2)) for k in(1,1.52,2.37,3.1))*.2; B.pose(loin(a.astype(np.float32),3500),q,rg.uniform(.15,.5),rg.uniform(-.8,.8))
    for q in(3.,12.5): 
        for j in range(5): u=np.arange(int(.22*SR))/SR; B.pose((np.sin(2*np.pi*1180*u)*.12*np.minimum(1,(.22-u)*40)*np.minimum(1,u*80)).astype(np.float32),q+j*.55,.35,.5)
    tapis(B,'Sea waves',.45,2500); esp(B,'Engine',[1.,9.],.10,900); VX=voixs(['v_m1','v_m2','v_m4']); foule(B,8,.25,1800,VX); B.sort('port',.095,35)
def aero(): B=Boucle(); tapis(B,'Airplane',1.2,3500); bruit(B,60,900,.05,.3,9); foule(B,16,.22,1800,voixs(['v_f5','v_m5','v_f4'])); B.sort('aero',.085,40)
def isoles():
    os.makedirs(H+'amb/un',exist_ok=True)
    def ec(n,a,cr=.8,mx=4.,lp=None):
        a=a[:int(mx*SR)].copy(); a=loin(a,lp) if lp else a; k=min(len(a)//4,int(.25*SR)); a[-k:]*=np.linspace(1,0,k); a[:200]*=np.linspace(0,1,200); a=a/np.abs(a).max()*cr; sf.write(H+f'amb/un/{n}.wav',a,SR)
    def meilleur(c,k): # les prises les plus nettes : fort écart entre pic et fond
        R=sorted(IDX[c],key=lambda f:-(np.percentile(np.abs(esc(f)),99)/(np.percentile(np.abs(esc(f)),20)+1e-3))); return R[:k]
    for c,n,k,mx in [('Dog','chien',3,2.5),('Rooster','coq',3,3.),('Sheep','mouton',3,2.5),('Hen','poule',2,3.),('Crying baby','bebe',2,3.5),('Laughing','rire',3,2.5),('Car horn','klaxon',4,1.2),('Engine','demarre',2,4.),('Helicopter','helico',2,5.),('Airplane','avion',2,5.),('Church bells','cloche',2,5.),('Thunderstorm','orage',2,5.),('Hand saw','scie',2,3.),('Can opening','canette',2,1.2),('Coughing','toux',2,1.5),('Clapping','bravo',2,4.),('Glass breaking','verre',2,1.6)]:
        for i,f in enumerate(meilleur(c,k)): a=esc(f); e=nd.maximum_filter1d(np.abs(a),400); s=int(np.argmax(e>.12)); ec(f'{n}{i}',a[max(0,s-300):],mx=mx)
    t=np.arange(int(4.2*SR))/SR; ec('corne',(np.tanh(sum(np.sin(2*np.pi*f*t+i) for i,f in enumerate((87,131,174.5)))*.9)*np.minimum(1,t*3)*np.minimum(1,(4.2-t)*2)).astype(np.float32),.7,4.2,900); [ec(f'passe{i}',passe(i%2).mean(1),.7,5.5) for i in range(4)]
if __name__=='__main__':
    os.makedirs(H+'amb',exist_ok=True)
    for q in sys.argv[1:]: globals()[q]()
