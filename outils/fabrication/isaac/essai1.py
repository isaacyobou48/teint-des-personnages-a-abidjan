from forme import *; from vue import *
p=np.load('../isaac_id.npy'); X=tete(p); X0=tete(p,res=False); T=np.concatenate([tris(Q[:11144]),tris(Q[21496:22296]),tris(Q[23094:23894])]); T=T[T[:,0]!=T[:,2]]
print('écart pupilles',np.linalg.norm(X[OG].mean(0)-X[OD].mean(0)),'largeur',np.ptp(X[:9409,0]),'hauteur',X[:11248,1].min(),X[:11248,1].max(), 'yeux',X[OG].mean(0),'rayon',(X[OG].max(0)-X[OG].min(0))/2)
o=[]
for nom,Y in(('sans',X0),('neutre',X),('sourire',X+MORPHES[3]*.5),('sourire',X0+MORPHES[3]*.5),('a',X+MORPHES[1]*.6)):
    N=normales(Y,T); r=[]
    for a in(0,.7):
        R=Ro.from_euler('y',a).as_matrix(); Z=Y@R.T; im,_=rendu(np.stack([200+Z[:,0]*17,230-Z[:,1]*17],1),Z[:,2],N@R.T,T,400,480); r.append(im)
    o.append(np.concatenate(r,0))
Image.fromarray(np.concatenate(o,1)).save('../v/e1.jpg',quality=88)
