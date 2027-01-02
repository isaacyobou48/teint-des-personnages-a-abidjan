from isaac import *
p=np.load('../isaac_id.npy'); X=retouche(tete(p,res=False)); f=jeu(X,(0,1.684,.0985),0,1.01); G2=f(X); np.save('../isaac_jeu.npy',G2)
print('tête jeu',G2[:9409].min(0).round(3),G2[:9409].max(0).round(3),'nez',G2[L68[30]].round(4),'menton',G2[L68[8]].round(4),'oeil r',(X[OG].max(0)-X[OG].min(0))/2)
for y in np.arange(1.44,1.62,.02):
    m=(abs(G2[:11248,1]-y)<.012); q=G2[:11248][m]; print(round(y,2),q.min(0).round(3) if len(q) else 0,q.max(0).round(3) if len(q) else 0)
import sys; H='/tmp/claude-0/s/519352208513/scratchpad/hum/'; sys.path.insert(0,H+'isa'); sys.path.insert(0,H+'pym')
from outils_isa import *
r,T=brut('h_isaac'); P=r[0]; print('ancienne',P.min(0),P.max(0))
for y in np.arange(1.44,1.62,.02):
    m=(abs(P[:,1]-y)<.008); q=P[m]; print(round(y,2),q.min(0).round(3) if len(q) else 0,q.max(0).round(3) if len(q) else 0)
brut.fini=True; r,T=brut('b_isaac'); P=r[0]; m=(P[:,1]>1.44)&(abs(P[:,0])<.12); q=P[m]; th=np.arctan2(q[:,0],q[:,2]+.02)
for a in np.linspace(-np.pi,np.pi,13)[:-1]: k=abs(th-a)<.2; z=q[k]; j=z[:,1].argsort()[-3:]; print(round(a,2),z[j].round(3).tolist() if k.any() else None)
