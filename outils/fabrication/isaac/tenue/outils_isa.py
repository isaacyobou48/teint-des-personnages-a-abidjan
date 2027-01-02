import sys; sys.path.insert(0,'/tmp/claude-0/s/519352208513/scratchpad/hum/pym')
from fab import *
from scipy.spatial import cKDTree as KD
def brut(n):
    import os; nu=H+'isa/nu/'+n+'.bin'; b=open(nu if os.path.exists(nu) and not brut.fini else H+'mo2/raw/'+n+'.bin','rb').read(); l=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+l]); o=4+l; r=[]
    for k,t in((3,'<f4'),(3,'<f4'),(2,'<f4'),(4,'<f4'),(4,'<u4'),(1,'<u4'),(1,'<f4')): a=np.frombuffer(b,t,h['n']*k,o); o+=a.nbytes; r.append(a.reshape(h['n'],k))
    o+=h['mo']*h['n']*12 if h['mo'] else 0; T=np.frombuffer(b,'<u4',h['t']*3,o).reshape(-1,3); return r,T
brut.fini=False   # le corps nu (sans col rapporté) sert de mannequin aux accessoires
def w28(w,i):
    W=np.zeros((len(w),28)); [np.add.at(W,(np.arange(len(w)),i[:,c].astype(int)),w[:,c]) for c in range(4)]; return W
def nuage(ns,k=8,garde=None):
    """points, normales et poids répartis sur les surfaces"""
    P=[];N=[];W=[]
    for n in ns:
        (p,nn,_,w,i,s,_),T=brut(n); W0=w28(w,i); 
        if garde: T=T[garde(p[T].mean(1),s[T[:,0],0])]
        for a in range(k+1):
            for b in range(k+1-a): q=np.array([a,b,k-a-b])/k; P.append((p[T]*q[None,:,None]).sum(1)); N.append((nn[T]*q[None,:,None]).sum(1)); W.append((W0[T]*q[None,:,None]).sum(1))
    P,N,W=map(np.concatenate,(P,N,W)); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; return P,N,W
class Maille:
    """accumule des nappes (grilles) et des triangles, puis calcule des normales lissées par groupe"""
    def __init__(s): s.P=[];s.U=[];s.S=[];s.W=[];s.G=[]; s.g=0
    def nappe(s,X,UV,sl,W,ferme=False,ref=None,envers=False,groupe=None,vers=None):
        """X : (n,m,3)"""
        n,m=X.shape[:2]; g=s.g if groupe is None else groupe; s.g+=groupe is None; j2=m if ferme else m-1
        i,j=np.meshgrid(np.arange(n-1),np.arange(j2),indexing='ij'); i,j=i.ravel(),j.ravel(); J=(j+1)%m
        q=[(i,j),(i+1,j),(i+1,J),(i,j),(i+1,J),(i,J)]
        if vers is not None:   # sens des faces choisi d'après une direction attendue
            p=np.stack([X[a,b] for a,b in q],1); nf=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])+np.cross(p[:,4]-p[:,3],p[:,5]-p[:,3]); c=p.mean(1); d=vers(c) if callable(vers) else np.broadcast_to(np.array(vers,float),c.shape); envers=(nf*d).sum()<0
        if envers: q=[q[0],q[2],q[1],q[3],q[5],q[4]]
        p=np.stack([X[a,b] for a,b in q],1).reshape(-1,3); uj=(lambda a,b: UV[a,b]); u=np.stack([uj(a,b) for a,b in q],1).reshape(-1,2)
        if ferme and UV.shape[1]==m+1: jj=j+1; q2=[(i,j),(i+1,j),(i+1,jj),(i,j),(i+1,jj),(i,jj)]; q2=[q2[0],q2[2],q2[1],q2[3],q2[5],q2[4]] if envers else q2; u=np.stack([UV[a,b] for a,b in q2],1).reshape(-1,2)
        w=np.stack([W[a,b] for a,b in q],1).reshape(-1,28) if W.ndim==3 else np.repeat(W[None],len(p),0)
        s.P.append(p); s.U.append(u); s.S.append(np.full(len(p),sl)); s.W.append(w); s.G.append(np.full(len(p),g))
    def fin(s,name,im,nxy,b,lod=(1,.5,.2),ang=.4):
        P,U,S,W,G=map(np.concatenate,(s.P,s.U,s.S,s.W,s.G)); T=P.reshape(-1,3,3); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ok=np.linalg.norm(n,axis=1)>1e-12; k3=ok.repeat(3); P,U,S,W,G=P[k3],U[k3],S[k3],W[k3],G[k3]; n=n[ok]; fn=(n/np.linalg.norm(n,axis=1)[:,None]).repeat(3,0); nw=n.repeat(3,0)
        K=np.concatenate([np.round(P*2e5).astype(np.int64),G[:,None]],1); _,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.reshape(-1); A=np.zeros((inv.max()+1,3)); np.add.at(A,inv,nw); A/=np.linalg.norm(A,axis=1)[:,None]+1e-12; N=A[inv]; dur=(N*fn).sum(1)<ang; N[dur]=fn[dur]
        save_part(name,P,N,U,W,S,None,None,lod); savetex(name,im,nxy,b)
def tete_poids(): W=np.zeros(28); W[5]=1; return W
def normale(h,k=1.0):
    """carte de hauteur (en pixels) → normales codées comme le jeu les lit (vert inversé)"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; l=np.sqrt(gx*gx+gy*gy+1); return np.dstack([.5-.5*gx/l,.5+.5*gy/l])
