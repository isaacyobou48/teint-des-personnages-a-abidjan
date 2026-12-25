"""géométrie d'une tête à partir du modèle ICT : identité + retouches, placée dans le repère du jeu (mètres)"""
import numpy as np
from scipy.spatial import cKDTree as KD
from scipy.spatial.transform import Rotation as Ro
R0='/tmp/claude-0/s/519352208513/scratchpad/ict/'
d=np.load(R0+'ict.npz'); V0=d['V'].astype(float); I=d['I'].astype(float); E=d['E'].astype(float); EN=list(d['EN']); Q=d['Q']; QT=d['QT']; VT=d['VT']
def ex(**k): return sum(E[EN.index(a)]*w for a,w in k.items())
def lr(n,w): return {n+'_L':w,n+'_R':w}
MORPHES=[ex(**lr('eyeBlink',1)),
 ex(jawOpen=.62,**lr('mouthLowerDown',.30),**lr('mouthUpperUp',.18)),
 ex(jawOpen=.30,mouthFunnel=.75,mouthPucker=.35),
 ex(**lr('mouthSmile',.85),**lr('cheekSquint',.45),**lr('mouthDimple',.25),**lr('eyeSquint',.18)),
 ex(**lr('browInnerUp',.8),**lr('browOuterUp',.55)),
 ex(**lr('browDown',1.),**lr('noseSneer',.55),**lr('eyeSquint',.5),**lr('mouthPress',.45)),
 ex(**lr('browInnerUp',.85),**lr('mouthFrown',.95),mouthShrugLower=.45,**lr('eyeSquint',.15)),
 ex(jawOpen=.12,**lr('eyeWide',1.),**lr('browInnerUp',.9),**lr('browOuterUp',.9),**lr('mouthStretch',.45))]
SYM=KD(V0*[-1,1,1]).query(V0)[1]   # sommet miroir
OG,OD=np.arange(21451,22221),np.arange(23021,23791)   # sclérotiques (x>0, x<0)
def residus(p):
    """déplacements 3D qui annulent les écarts aux repères de l'image, étalés en douceur et symétrisés"""
    import ajuste as A
    X=V0+np.tensordot(p[:100],I,1)+p[100]*E[EN.index('mouthSmile_L')]+p[101]*E[EN.index('mouthSmile_R')]; H={}; 
    for q,P,D in((p[102:108],A.P1,130.),(p[108:114],A.P2,400.),(p[114:120],A.P3,400.)):
        R=Ro.from_rotvec(q[:3]).as_matrix()
        for i,x,y,w in P:
            if w<.6: continue
            Y=R@X[i]; s=np.exp(q[3])/(1-Y[2]/D); e=np.array([x-(q[4]+Y[0]*s),(q[5]-Y[1]*s)-y])/s; w2=w*w*(1. if P is A.P1 else .35)
            for j,sg in((i,1),(SYM[i],-1)):
                M,b=H.setdefault(int(j),[np.eye(3)*.5,np.zeros(3)]); 
                for r,v in((R[0],e[0]),(R[1],e[1])): r=r*np.array([sg,1,1]); M+=w2*np.outer(r,r); b+=w2*r*v
    k=np.array(list(H)); D=np.array([np.linalg.solve(*H[i]) for i in k]); S=1.15; G=np.exp(-((X[k][:,None]-X[k][None])**2).sum(-1)/(2*S*S)); C=np.linalg.solve(G+np.eye(len(k))*.35,D)
    g=np.exp(-((X[:,None]-X[k][None])**2).sum(-1)/(2*S*S)); return g@C
def tete(p,retouche=None,res=True):
    X=V0+np.tensordot(p[:100],I,1)
    if res: X=X+residus(p)
    if retouche is not None: X=retouche(X)
    return X
def jeu(X,oeil=(0,1.684,.0985),pitch=0.,ech=1.):
    """cm → m, yeux à la place de ceux du squelette"""
    R=Ro.from_euler('x',pitch).as_matrix(); c=(X[OG].mean(0)+X[OD].mean(0))/2; f=lambda A,p=True: ((A-(c if p else 0))@R.T*.01*ech+(np.array(oeil) if p else 0)); return f
