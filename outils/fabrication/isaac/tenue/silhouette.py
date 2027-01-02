"""carrure : épaules tombantes, manches amples jusqu'au-dessus du coude, buste droit, pantalon large (après corps_isa.py, avant col.py)"""
from outils_isa import *; import struct,json,sys
for n in('b_isaac',):
    f=H+'mo2/raw/'+n+'.bin'; b=open(f,'rb').read(); l=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+l]); (p,nn,uv,w,i,s,x),T=(lambda r:r)(brut.__wrapped__(n) if hasattr(brut,'__wrapped__') else (setattr(brut,'fini',True) or brut(n))); brut.fini=False
    P=p.astype(float).copy(); s=s[:,0]; x0,y0,z0=P.T; sg=np.sign(x0); ax=np.abs(x0); W=w28(w,i); nb=np.asarray(__import__('PIL.Image',fromlist=['x']).open(H+'out/tex/b_isaac_n.png').convert('RGB'))[...,2]/255.; nk=nb.shape[0]; peau=nb[np.clip((uv[:,1]*nk).astype(int),0,nk-1),np.clip((uv[:,0]*nk).astype(int),0,nk-1)]>.5; pk=np.zeros(len(p),bool); pc=nb[np.clip((uv[T].mean(1)[:,1]*nk).astype(int),0,nk-1),np.clip((uv[T].mean(1)[:,0]*nk).astype(int),0,nk-1)]>.5; pk[T[pc].ravel()]=True; tis=np.zeros(len(p),bool); tis[T[~pc].ravel()]=True; haut=(s==1)&tis; print('tissu',haut.sum(),'peau',(pk&~tis).sum()); bras=W[:,7:13].sum(1)+W[:,14:20].sum(1); tronc=1-bras
    A=np.array([.21037,1.42811,-.02539]); B=np.array([.39774,1.21231,-.0234]); d=(B-A)/np.linalg.norm(B-A); Q=np.stack([ax,y0,z0],1)
    # trapèzes relevés, deltoïdes moins ronds
    b=np.exp(-((ax-.105)/.048)**2)*ss(1.40,1.47,y0)*ss(.075,.03,np.abs(z0+.018)); Q[:,1]+=.013*b
    t=(Q-A)@d; ra=Q-A-np.outer(t,d); r=np.linalg.norm(ra,axis=1); m=ss(.165,.215,ax)*ss(1.20,1.30,y0)*ss(.13,.03,t)*(y0>1.15); up=np.maximum(ra@np.array([.755,.656,0]),0); Q-=np.outer(np.array(m*np.maximum(up-.040,0)*.42),[.755,.656,0])
    # manche : plus longue et plus ample
    t=(Q-A)@d; mc=haut&(ax>.17)&(t>-.02)&(t<.24)&(r<.12); th=np.percentile(t[mc&(bras>.6)],99.5) if (mc&(bras>.6)).any() else .15; print('manche jusqu’à',round(th,3)); al=ss(.03,th,t)*mc; Q+=np.outer(al*.030,d); ra=Q-A-np.outer((Q-A)@d,d); Q+=ra*(.16*al)[:,None]
    # buste droit, ventre plein ; bas du tee-shirt un peu plus long
    v=tronc*np.exp(-((y0-1.06)/.13)**2)*np.where(haut,1.,ss(.90,1.0,y0)*.55); Q[:,0]*=1+.075*v; Q[:,2]+=.016*v*ss(-.02,.09,z0); hem=haut&(tronc>.5); yb=P[hem,1].min(); print('bas',round(yb,3)); Q[:,1]-=.012*ss(1.10,.97,y0)*haut*ss(.4,.9,tronc)
    # pantalon : jambe droite et large
    j=(s==2)*ss(.62,.40,y0); cx=np.interp(y0,[.02,.10,.50,.90],[.172,.172,.1216,.0884]); cz=np.interp(y0,[.10,.50,.90],[-.005,.018,.0]); Q[:,0]=cx+(Q[:,0]-cx)*(1+.10*j); Q[:,2]=cz+(Q[:,2]-cz)*(1+.09*j)
    Q[:,0]*=np.where(sg==0,0,sg); P=Q
    # normales neuves aux endroits remodelés
    K=np.round(p*2e4).astype(np.int64); _,iv=np.unique(K,axis=0,return_inverse=True); iv=iv.reshape(-1)
    def nor(V): t3=V[T]; fn=np.cross(t3[:,1]-t3[:,0],t3[:,2]-t3[:,0]); N=np.zeros((iv.max()+1,3)); [np.add.at(N,iv[T[:,c]],fn) for c in range(3)]; return (N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12))[iv]
    a,c=nor(p.astype(float)),nor(P); N2=nn+(c-a); N2/=np.linalg.norm(N2,axis=1,keepdims=True)+1e-9; q=T.reshape(-1)
    from pym_save import garde; garde(n,P[q],N2[q],uv[q],W[q],s[q],h.get('lod',(1,.45,.13)))
