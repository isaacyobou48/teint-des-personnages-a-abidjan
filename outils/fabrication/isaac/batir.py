import sys,time; H='/tmp/claude-0/s/519352208513/scratchpad/hum/'; sys.path.insert(0,H+'isa'); sys.path.insert(0,H+'pym')
from isaac import *; import peinture as pe; from peinture import TU,LA,HA,atlas
from fab import save_part,savetex; from outils_isa import brut,w28; import numpy as np
from vue import tris; from scipy.spatial import cKDTree as KD
def tri_uv(q): return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def construire(nom,X,style,ech=1.01,oeil=(0,1.684,.0985),lod=(1,.16,.07,.022),tex=True,sour=.0):
    R=[('face',0,9230),('cou',9230,11144),('bouche',11144,13226),('genc',14034,17006),('dents',17006,21496),('yG',21496,22296),('yD',23094,23894),('lac',24692,25018)]; f=jeu(X,oeil,0,ech)
    F=[];U=[];S=[]
    for n,a,b in R:
        T,t=Q[a:b],QT[a:b]; c=V0[T].mean(1); k=np.ones(len(T),bool)
        if n=='bouche': k=c[:,2]>4.5
        if n=='genc': k=c[:,2]>6.2
        if n=='dents': k=c[:,2]>7.2
        if n[0]=='y': k=c[:,2]>(V0[OG if n=='yG' else OD][:,2].mean()+.15)
        T,t=T[k],t[k]; F.append(tri_uv(T)); U.append(tri_uv(t)); S.append(np.full(len(T)*2,9 if n[0]=='y' else 0 if n in('face','cou') else 7))
    F,U,S=map(np.concatenate,(F,U,S)); ok=(F[:,0]!=F[:,2])&(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2]); F,U,S=F[ok],U[ok],S[ok]
    # cou : élargi, puis glissé dans l'encolure
    G2=f(X); x,y,z=G2.T; cou=ss(1.612,1.565,y)*(1-ss(.050,.085,z)); G2=G2.copy(); xs=(x-x[SYM])/2; zs=(z+z[SYM])/2; k=ss(1.60,1.55,y); x2=x+(xs-x)*k; z2=z+(zs-z)*k; x2*=1+.17*cou*style.get('cou',1.); z2=z2+(z2+.0)*.06*cou
    bas=ss(1.535,1.485,y); r=np.hypot(x2/.074,(z2+.004)/.066); q=np.where(r>1,1+(1/np.maximum(r,1e-6)-1)*bas,1); vis=np.arange(len(X))<11248; G2[vis,0]=(x2*q)[vis]; G2[vis,2]=(z2*q-.004*(q-1))[vis]
    ky=(G2[F][:,:,1].min(1)>1.462)|(S!=0); F,U,S=F[ky],U[ky],S[ky]
    P=G2; N=np.zeros_like(P); t=P[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); [np.add.at(N,F[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    mo=np.stack([f(m,False) for m in MORPHES],1); vis8=np.zeros(len(X),bool); vis8[OG]=vis8[OD]=True
    eG,eD=[P[o].mean(0) for o in(OG,OD)]; UV=atlas(VT[U])/[LA,HA]
    for o,c in((OG,eG),(OD,eD)):
        d=P[o]-c; R1=Ro.from_euler('y',.42).as_matrix(); R2=Ro.from_euler('x',-.36).as_matrix(); mo[o]=0; mo[o,0]=d@R1.T-d; mo[o,1]=d@R2.T-d
    E=S==9; pe_=P[F[E]]; ce=np.where(pe_[...,[0]]>0,eG,eD); UV[E]=np.stack([(pe_[...,0]-ce[...,0])/.0273*.5+.5,-(pe_[...,1]-ce[...,1])/.0273*.5+.5],-1)
    # poids : cou → os 4, tête → os 5, repris de l'ancienne tête au même endroit
    (oP,_,_,ow,oi,oS,_),_=brut('../../isa/avant_ict/h_isaac'); Wo=w28(ow,oi); d,i=KD(oP).query(P,k=6); w=1/(d+1e-3); W=(Wo[i]*w[...,None]).sum(1)/w.sum(1,keepdims=True); W[(P[:,1]>1.60)|~vis]=np.eye(28)[5]; dv=ss(1.60,1.57,P[:,1])[:,None]; W=W*dv+np.eye(28)[5]*(1-dv)
    ear=np.zeros(len(X)); a=np.abs(V0[:,0]); c=(a>7.15)&(V0[:,2]<3.2)&(V0[:,2]>-3.0)&(V0[:,1]<4.6)&(V0[:,1]>-1.6)&vis&(np.arange(len(X))<9409); ear[c]=1
    d0=np.abs(style.get('sour',0)); ix=F.reshape(-1); st=dict(style)
    if tex:
        t0=time.time(); r=pe.peindre(X,F[S!=9],UV[S!=9]*[LA,HA],st,ear); print('peinture',round(time.time()-t0)); savetex(nom,pe.srgb(r['C']),r['n'],r['b']); np.savez(H+'../ict/peint_'+nom,ao=r['ao'])
    ln=np.zeros(len(X)); SV=S.repeat(3); save_part(nom,P[ix],N[ix],UV.reshape(-1,2),W[ix],SV,ln[ix],mo[ix],lod); return dict(P=P,N=N,F=F,S=S,mo=mo,W=W,f=f,ear=ear)
if __name__=='__main__':
    p=np.load('../isaac_id.npy'); X=retouche(tete(p,res=False)); X=X+MORPHES[3]*.12
    r=construire('h_isaac',X,dict(cicatrice=1,grains=[((-4.6,.2,8.9),.075),((3.9,-.7,9.4),.06),((5.6,2.1,7.9),.07),((-2.2,7.7,9.9),.055)]),tex='-g' not in sys.argv); np.savez('../isaac_tete.npz',**{k:v for k,v in r.items() if k!='f'},X=X)
