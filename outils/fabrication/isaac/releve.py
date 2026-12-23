"""points de l'image du personnage → position sur le modèle neutre (V0)"""
from isaac import *; from vue import tris
p=np.load('../isaac_id.npy'); X=tete(p,res=False)+p[100]*E[EN.index('mouthSmile_L')]+p[101]*E[EN.index('mouthSmile_R')]; T=tris(Q[:9230]); T=T[T[:,0]!=T[:,2]]
def cherche(q,D,pts):
    R=Ro.from_rotvec(q[:3]).as_matrix(); Y=X@R.T; s=np.exp(q[3])/(1-Y[:,2]/D); A=np.stack([q[4]+Y[:,0]*s,q[5]-Y[:,1]*s],1); a,b,c=A[T[:,0]],A[T[:,1]],A[T[:,2]]; o=[]
    det=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    for x,y in pts:
        px,py=x-a[:,0],y-a[:,1]; u=(px*(c[:,1]-a[:,1])-py*(c[:,0]-a[:,0]))/det; v=(py*(b[:,0]-a[:,0])-px*(b[:,1]-a[:,1]))/det; k=np.where((u>=0)&(v>=0)&(u+v<=1)&(det<0))[0]
        if not len(k): o.append((np.nan,)*3); continue
        z=Y[T[k,0],2]; k=k[z.argmax()]; w=[1-u[k]-v[k],u[k],v[k]]; o.append(tuple((V0[T[k]]*np.array(w)[:,None]).sum(0).round(2)))
    return o
P1=p[102:108]
for n,l in dict(bord_haut=[(178,300),(180,330),(185,360),(190,400),(205,440),(235,470),(275,490),(310,508),(345,518),(380,517),(410,503),(435,480),(455,455)],bord_arriere=[(163,300),(160,340),(158,380),(160,420),(170,460)],moustache_haut=[(268,424),(280,412),(300,406),(325,400),(345,393),(362,396),(380,394),(398,402),(412,420),(425,440)],moustache_bas=[(275,447),(292,430),(310,420),(330,414),(350,412),(364,416),(385,416),(402,428),(415,450),(428,468)],
 sourcil_d=[(243,256),(262,245),(272,238),(282,234),(290,236),(310,240),(330,246),(342,252)],sourcil_g=[(405,266),(420,264),(440,263),(460,266),(472,276)],cicatrice=[(287,237)],levre_haut=[(293,427),(320,421),(346,416),(364,421),(382,420),(400,433),(406,441)],levre_bas=[(300,435),(318,455),(340,466),(365,471),(390,467),(404,452)],ligne=[(300,430),(330,436),(365,441),(395,442)],cheveux=[(185,235),(200,225),(215,212),(225,200)]).items(): print(n,cherche(P1,130.,l))
print({k:V0[L68[k]].round(2).tolist() for k in(0,2,8,17,19,21,27,30,33,31,36,39,48,51,57,62)},'oreille',V0[2199])
