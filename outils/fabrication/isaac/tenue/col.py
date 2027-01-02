"""col rond du tee-shirt, en vraie épaisseur, ajouté au corps d'Isaac (à lancer après corps_isa.py)"""
from outils_isa import *
import fab
import shutil; n='b_isaac'; shutil.copy(H+'mo2/raw/'+n+'.bin',H+'isa/nu/'+n+'.bin'); b=open(H+'mo2/raw/'+n+'.bin','rb').read(); l=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+l]); print({k:v for k,v in h.items() if not isinstance(v,list) or len(v)<12})
(p,nn,uv,w,i,s,x),T=brut(n); W0=w28(w,i); T=T[s[T[:,0],0]==1]; K=np.round(p*2e4).astype(np.int64); _,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.reshape(-1); q=inv[T]; E=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]); e,c=np.unique(np.sort(E,1),axis=0,return_counts=True); e=e[c==1]; first=np.zeros(inv.max()+1,int); first[inv]=np.arange(len(inv)); m=p[first[e]].mean(1); ok=(m[:,1]>1.38)&(np.abs(m[:,0])<.12)&(np.hypot(m[:,0],m[:,2])<.14); pt=p[first[e[ok]]].reshape(-1,3); C0=np.array([0,0,.005]); t=np.arctan2(pt[:,0],pt[:,2]-C0[2]); o=np.argsort(t); t,pt=t[o],pt[o]; print(len(pt),pt[:,1].min(),pt[:,1].max())
th=np.linspace(-np.pi,np.pi,121); L=np.stack([np.interp(th,t,pt[:,k],period=2*np.pi) for k in range(3)],1); 
def lisse(f,k=3):
    """série de Fourier courte : l'encolure est une belle courbe"""
    A=np.stack([np.ones_like(th)]+[g(j*th) for j in range(1,k+1) for g in(np.cos,np.sin)],1); c=np.linalg.lstsq(A[:-1],f[:-1],rcond=None)[0]; 
    for _ in range(4): r=np.abs(A@c-f); w=1/(1+(r/.004)**2); c=np.linalg.lstsq(A[:-1]*w[:-1,None],f[:-1]*w[:-1],rcond=None)[0]
    return A@c
L=np.stack([lisse(L[:,k]) for k in range(3)],1)
Pn,Nn,Wn=nuage(['h_isaac'],8,lambda c,s:(s==0)&(c[:,1]<1.60)); C0=np.array([0,0,-.004]); r8=np.hypot(Pn[:,0],Pn[:,2]-C0[2]); f8=np.arctan2(Pn[:,0],Pn[:,2]-C0[2])
yc=1.5215-.0265*np.cos(th)-.002*np.cos(2*th)   # devant plus bas que la nuque
def cou(a,y):
    d=np.abs((f8-a+np.pi)%(2*np.pi)-np.pi); k=(d<.16)&(np.abs(Pn[:,1]-y)<.009); return r8[k].max() if k.any() else np.nan
rn=np.array([cou(a,y) for a,y in zip(th,yc)]); rn=np.interp(th,th[rn==rn],rn[rn==rn]); rn=lisse(rn,4)+.0042; print('rayon du col',rn.round(3)[::15]); u=np.stack([np.sin(th),0*th,np.cos(th)],1)
Pb,Nb,_=nuage([n],10,lambda c,s:(s==1)&(c[:,1]>1.36)&(np.abs(c[:,0])<.2)); Tb=KD(Pb); pr=lambda r,y: u*r[:,None]+C0+np.array([0,1,0])*y[:,None]
bas=pr(rn+.0215,yc-.0125); 
for _ in range(3): d,i=Tb.query(bas,k=14); m=Nb[i].mean(1); m/=np.linalg.norm(m,axis=1)[:,None]; bas=bas-m*((bas-Pb[i].mean(1))*m).sum(1)[:,None]
bas=np.stack([lisse(bas[:,k]+m[:,k]*.0016,5) for k in range(3)],1); X=[pr(rn-.0030,yc-.010),pr(rn-.0012,yc-.0030),pr(rn+.0004,yc-.0004),pr(rn+.0020,yc-.0006),pr(rn+.0034,yc-.0030)]; a=X[-1]
for v in(.25,.5,.75,1): c=a*(1-v)+bas*v; c=c+(u*.55+np.array([0,.55,0]))*(.0032*np.sin(v*np.pi)**1.)*1.; X.append(c)
# lèvre extérieure : une couture qui rentre dans le tissu
X.append(bas-m*.0032); X=np.stack(X); nr=len(X); M=Maille(); c0=uv[(s[:,0]==1)&(np.abs(p[:,0])<.03)&(np.abs(p[:,1]-1.33)<.02)&(p[:,2]>0)].mean(0); U=np.stack(np.meshgrid(th/np.pi*.030+c0[0],np.linspace(0,.022,nr)+c0[1]),-1); d,j=KD(p[s[:,0]==1]).query(X.reshape(-1,3),k=6); w1=W0[s[:,0]==1][j].mean(1).reshape(nr,121,28); w1=nd.gaussian_filter1d(w1,4,axis=1,mode='wrap'); M.nappe(X,U,1,w1,vers=lambda c:(c-C0)*[1,0,1]+[0,.03,0])
PP,UU,SS,WW=[np.concatenate(a) for a in(M.P,M.U,M.S,M.W)]; tr=PP.reshape(-1,3,3); fn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]).repeat(3,0); K=np.round(PP*2e5).astype(np.int64); _,iv=np.unique(K,axis=0,return_inverse=True); iv=iv.reshape(-1); A=np.zeros((iv.max()+1,3)); np.add.at(A,iv,fn); A/=np.linalg.norm(A,axis=1)[:,None]+1e-12
(p,nn,uv,w,i,s,x),T=brut(n); q=T.reshape(-1); save_part(n,np.concatenate([p[q],PP]),np.concatenate([nn[q],A[iv]]),np.concatenate([uv[q],UU]),np.concatenate([w28(w,i)[q],WW]),np.concatenate([s[q,0],SS]).astype(int),None,None,h.get('lod',(1,.45,.13)))
