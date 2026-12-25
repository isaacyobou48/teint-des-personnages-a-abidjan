"""retouches propres à Isaac : nez large et rond, lèvres pleines et fermées, joues et cou forts"""
from forme import *
from ajuste import L68,AR,AL
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); G=lambda x,c,s: np.exp(-((x-c)/s)**2)
def ferme(X):
    """rapproche les lèvres : la bouche est fermée au repos"""
    h=X[[L68[i] for i in(60,61,62,63,64)]]; b=X[[L68[i] for i in(60,67,66,65,64)]]; o=np.argsort(h[:,0]); xs=h[o,0]; g=np.maximum(0,(h-b)[o,1]-.02); m=((h+b)/2)[o]; g[[0,-1]]=0
    from scipy.interpolate import PchipInterpolator as PI
    x=X[:,0]; q=np.clip(x,xs[0],xs[-1]); ga=PI(xs,g)(q); my=PI(xs,m[:,1])(q); mz=PI(xs,m[:,2])(q)
    v0=V0; h0=v0[[L68[i] for i in(60,61,62,63,64)]]; b0=v0[[L68[i] for i in(60,67,66,65,64)]]; o0=np.argsort(h0[:,0]); y0=np.interp(v0[:,0],h0[o0,0],((h0+b0)/2)[o0,1]); haut=np.tanh((v0[:,1]-y0)/.03)
    w=np.exp(-np.abs((X[:,1]-my)/.75)**1.6)*ss(2.6,.2,mz-X[:,2])*np.exp(-np.maximum(np.abs(x)-xs[-1],0)/.3); w[17039:]*=0; Y=X.copy(); Y[:,1]-=haut*w*ga*.5; return Y
def retouche(X):
    X=X.copy(); t=X[L68[30]].copy(); al=(X[AR]+X[AL])/2; x,y,z=X.T; nez=ss(-3.2,-.6,z-t[2]+.0)*1.
    D=np.zeros_like(X); av=ss(al[2]-2.0,al[2]-.6,z)*(np.arange(len(X))<11248)
    a=np.exp(-np.abs((y-(al[1]+.05))/1.05)**2.6)*np.exp(-np.abs(x/2.9)**4)*av; D[:,0]+=x*.17*a                       # ailes larges
    b=G(y,t[1]+1.6,1.7)*np.exp(-np.abs(x/1.5)**4)*av; D[:,0]+=x*.20*b                                                 # arête plus large
    r=np.exp(-((x/1.15)**2+((y-t[1]+.10)/.95)**2+((z-t[2]+.3)/1.3)**2)); D[:,1]-=.26*r; D[:,2]-=.06*r; D[:,0]+=x*.24*r     # pointe ronde, moins retroussée
    cb=np.exp(-((x/.55)**2+((y-t[1]+.75)/.45)**2))*av; D[:,1]-=.12*cb
    X=X+D; X=ferme(X); x,y,z=X.T; hc=X[L68[62]]; xc=abs(X[L68[54],0]-X[L68[48],0])/2; av=ss(hc[2]-1.8,hc[2]-.7,z)*(np.arange(len(X))<11248)
    k=np.sqrt(np.clip(1-(x/(xc*1.02))**2,0,1)); D=np.zeros_like(X)
    lh=G(y,hc[1]+.48*k,.36)*k*av; lb=G(y,hc[1]-.62*k,.46)*k*av                                                          # lèvres pleines
    D[:,2]+=.17*lh+.22*lb; D[:,1]+=.12*lh-.14*lb; X=X+D
    # visage plein : joues, bas des joues, dessous du menton
    x,y,z=V0.T; a=np.abs(x); vis=np.arange(len(V0))<11248; j=np.exp(-(((a-5.6)/2.0)**2+((y+1.9)/3.0)**2+((z-6.0)/3.6)**2))*vis; m=np.exp(-(((a-5.6)/2.2)**2+((y+4.8)/2.2)**2+((z-4.5)/3.6)**2))*vis; s=np.sign(x); D=np.zeros_like(X); D[:,0]+=s*(.62*j+.80*m); D[:,2]+=.26*j+.10*m; D[:,1]-=.18*m
    u=np.exp(-((x/4.6)**2+((y+8.6)/1.6)**2+((z-6.2)/3.4)**2))*vis; D[:,1]-=.75*u; D[:,2]+=.15*u; X=X+D; return ferme(X)
if __name__=='__main__':
    from vue import *; p=np.load('../isaac_id.npy'); X0=tete(p,res=False); X=retouche(X0); T=np.concatenate([tris(Q[:11144]),tris(Q[21496:22296]),tris(Q[23094:23894])]); T=T[T[:,0]!=T[:,2]]; o=[]
    for Y in(X0,X,X+MORPHES[3]*.45):
        N=normales(Y,T); r=[]
        for a,b in((0,-.05),(.35,-.05),(1.571,0)):
            R=Ro.from_euler('yx',[a,b]).as_matrix(); Z=Y@R.T; im,_=rendu(np.stack([300+Z[:,0]*32,330-Z[:,1]*32],1),Z[:,2],N@R.T,T,600,640); r.append(im)
        o.append(np.concatenate(r,1))
    Image.fromarray(np.concatenate(o,0)).save('../v/e2.jpg',quality=88)
