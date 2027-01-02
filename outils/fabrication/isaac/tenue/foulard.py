"""foulard de satin noué devant : une boucle posée sur les épaules, le nœud et deux pans qui suivent la poitrine"""
from outils_isa import *
from scipy.interpolate import CubicSpline as CS
P0,N0,W0=nuage(['b_isaac','h_isaac'],9,lambda c,s:(c[:,1]>.85)&(np.abs(c[:,0])<.26)&(c[:,1]<1.60)); W0[:,4]+=W0[:,5]; W0[:,5]=0; T8=KD(P0); M=Maille(); pi=np.pi; R=np.random.default_rng(5)
def surf(X,k=24):
    """distance signée au corps et normale lissée"""
    s=X.shape; X=X.reshape(-1,3); d,i=T8.query(X,k=k); w=1/(d+.004)**2; n=(N0[i]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]; q=(P0[i]*w[...,None]).sum(1)/w.sum(1)[:,None]; return ((X-q)*n).sum(1).reshape(s[:-1]),n.reshape(s)
def poids(X,l=2.):
    s=X.shape; d,i=T8.query(X.reshape(-1,3),k=12); W=W0[i].mean(1).reshape(*s[:2],28); W=nd.gaussian_filter1d(nd.gaussian_filter1d(W,l,axis=0,mode='nearest'),l,axis=1,mode='nearest'); return W/W.sum(-1,keepdims=True)
def courbe(P,n):
    P=np.array(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); return CS(L,P)(np.linspace(0,L[-1],n)),L[-1]
K0=np.array([-.004,1.452,0]); K0[2]=P0[(np.abs(P0[:,0])<.02)&(np.abs(P0[:,1]-1.452)<.01)][:,2].max()+.019
# --- boucle : du nœud (à droite du personnage) au nœud, en passant derrière la nuque
dem=[(.018,1.462,.112),(.046,1.484,.090),(.078,1.508,.052),(.095,1.532,.004),(.070,1.556,-.050),(0,1.560,-.086)]
G=[(-a,b,c) for a,b,c in dem]+dem[-2::-1]; C,L=courbe(G,97); t=np.linspace(0,1,97)
for _ in range(3): d,n=surf(C); C=C+n*((.009-d)*1.)[:,None]; C=nd.gaussian_filter1d(C,2.2,axis=0,mode='nearest')
d,n=surf(C); n=nd.gaussian_filter1d(n,5,axis=0,mode='nearest'); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; n-=T*(n*T).sum(1)[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]; B=np.cross(n,T)   # B : du bord extérieur vers le cou
B*=np.sign(B[48,1]); print('vers le cou',B[48].round(2),B[20].round(2))
s=np.linspace(-1.12,1.12,45); c=np.abs(t-.5)*2; lar=np.interp(c,[0,.25,.5,.75,.9,1],[.031,.038,.043,.037,.025,.015]); ep=np.interp(c,[0,.4,.8,1],[.014,.019,.019,.015])
der=nd.gaussian_filter1d(R.normal(size=(3,97)),9,axis=1); der/=der.std(axis=1)[:,None]
def plis(s,t,a,k=3):
    """plis de satin : crêtes rondes, creux pincés, qui dérivent le long du tissu"""
    return sum(np.abs(np.sin((s*f+ph+dr[:,None]*q)*pi/2))**.75*g for f,ph,dr,q,g in((1.55,.3,der[0],.28,.55),(2.7,.9,der[1],.34,.32),(4.9,.1,der[2],.30,.16)))*a
S_,T_=np.meshgrid(s,t); prof=np.clip(1-np.abs(S_/1.02)**2.6,0,1)**.6; h=-.006+ (.006+ep[:,None])*prof*(.52+.62*plis(S_,t,1.))
X=C[:,None]+B[:,None]*(S_*lar[:,None])[...,None]+n[:,None]*0
for it in range(4):   # chaque point se pose sur le corps à la hauteur voulue ; le creux du cou est ponté par le milieu
    d,m=surf(X); m=m*.5+n[:,None]*.5; m/=np.linalg.norm(m,axis=-1,keepdims=True); e=h-d; tir=np.where(e>0,1.,ss(.62,1.02,np.abs(S_))); X=X+m*(e*tir)[...,None]*.8
    if it<3: X=nd.gaussian_filter1d(X,1.2,axis=0,mode='nearest')
# les bouts entrent dans le nœud
f=ss(.58,.93,c)[:,None,None]; Xm=X-X[[0,-1]].mean((0,1)); X=X*(1-f)+(K0+Xm*np.array([.30,.42,.40])+[0,.004,-.004])*f
U=np.stack([.02+T_*.95,.045+(S_+1.12)/2.24*.265],-1); M.nappe(X,U,1,poids(X),vers=lambda c_: c_-np.array([0,1.40,-.01])*[1,1,1])
# --- pans : tissu plissé qui part du nœud, s'évase et finit en pointe
def pan(x0,x1,L,lm,v0,v1,u0,u1,gr,s0,haut,sens):
    n1,n2=71,41; t=np.linspace(0,1,n1); s=np.linspace(-1,1,n2); S1,T1=np.meshgrid(s,t); r=np.random.default_rng(int(gr*10)); dr=nd.gaussian_filter1d(r.normal(size=(3,n1)),13,axis=1,mode='nearest'); dr/=dr.std(axis=1)[:,None]
    lon=L-.085*np.abs(S1-s0)**1.25; y=K0[1]-.004-T1*lon; q=(K0[1]-y)/L; la=np.interp(q,[0,.08,.25,.5,.8,1],[.012,.019,.030,lm*.90,lm,lm*.96]); ax=x0+(x1-x0)*(q+.10*np.sin(q*3.2))
    ph=S1*np.interp(q,[0,1],[1.0,1.0]); am=np.interp(q,[0,.1,.4,1],[.008,.012,.0105,.0065]); z=am*(np.sin((ph*1.35+.35*gr+dr[0][:,None]*.10)*pi)*.62+np.sin((ph*2.6+.8*gr+dr[1][:,None]*.16)*pi)*.30+np.sin((ph*4.3+dr[2][:,None]*.2)*pi)*.12)
    x=ax+la*(S1+.06*np.sin(ph*2.7*pi+gr)); 
    g=np.linspace(K0[1]+.01,K0[1]-L-.03,40); gx=np.linspace(-.16,.16,33); Z=np.array([[P0[(np.abs(P0[:,1]-a)<.012)&(np.abs(P0[:,0]-b)<.010)][:,2].max(initial=-1) for b in gx] for a in g]); Z=np.maximum.accumulate(Z,0)*.72+Z*.28; Z=nd.gaussian_filter(Z,(1.6,1.6),mode='nearest'); 
    zc=nd.map_coordinates(Z,[(g[0]-y)/(g[0]-g[-1])*39,(x-gx[0])/(gx[-1]-gx[0])*32],order=1,mode='nearest'); z=zc+.0055+am*.95+z+haut+.012*np.exp(-q/.06); X=np.stack([x,y,z],-1)
    U=np.stack([u0+(K0[1]-y)/.58*(1 if u1>u0 else -1),v0+(S1+1)/2*(v1-v0)],-1); M.nappe(X,U,1,poids(X,3),vers=[0,0,1]); return X
A=-1 if True else 1
pan(-.016,-.030,.425,.047,.565,.835,.03,1,1.,.12,.000,1)
pan(.018,.098,.350,.044,.325,.055,.97,0,2.3,.30,.001,-1)
# --- nœud : une bande qui enveloppe le tout, en biais
a=np.linspace(-1.75,1.75,39); b=np.linspace(-1.08,1.08,23); BB,AA=np.meshgrid(b,a); no=plis(BB*1.05,a,1.) if False else (np.abs(np.sin((BB*1.5+.25*np.sin(AA*1.3)+.2)*pi/2))**.8*.6+np.abs(np.sin((BB*2.9+.3*AA)*pi/2))**.8*.3)
r=1-.42*np.abs(BB)**2.4+.10*no; hh=.0225*(1-.16*np.cos(AA)**2*0-.22*np.abs(np.sin(AA))**3); X=np.stack([.0275*np.sin(AA)*r,BB*hh,.0215*np.cos(AA)*r],-1); g=np.radians(-24); X=np.stack([X[...,0]*np.cos(g)-X[...,1]*np.sin(g),X[...,0]*np.sin(g)+X[...,1]*np.cos(g),X[...,2]],-1)+K0+[0,.003,-.006]
W=np.zeros((39,23,28)); W[:]=W0[T8.query(K0)[1]]; M.nappe(X,np.stack([.42+AA/1.75*.075,.265+BB*.060],-1),1,W,vers=lambda c_: c_-K0+[0,0,.02])
t4=np.load('tissu.npy'); im,hh=t4[...,:3].astype(float),t4[...,3].astype(float); g_=ss(.10,.35,lum(im))[...,None]; im=im*(1-g_)+im*np.array([.95,.80,.58])*g_
# satin : le bleu brille, l'or imprimé un peu moins ; ourlets non dessinés car repliés
lu=lum(im); M.fin('x_foulard',im,normale(hh*.22+nd.gaussian_filter(R.normal(size=lu.shape),9)*3.,1.),np.where(lu<.12,.80,.62),(1,.5,.2),.1)
