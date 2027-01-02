from outils_isa import *
(p,nn,uv,w,i,s,x),T=brut('h_isaac'); Pn,Nn,_=nuage(['h_isaac'],6,lambda c,s: s==0); W=tete_poids(); M=Maille(); pi=np.pi
CY=1.6815; HW,HH,CX=.0246,.0186,.0378; nez=Pn[(np.abs(Pn[:,0])<.004)&(np.abs(Pn[:,1]-1.689)<.004)][:,2].max(); ZF=nez+.0022; print('nez',nez)
bomb=lambda x: -1.35*x*x
xt=lambda z0,y0: Pn[(np.abs(Pn[:,1]-y0)<.007)&(np.abs(Pn[:,2]-z0)<.008)&(np.abs(Pn[:,0])<.0835)][:,0].max()
def contour(sx,e,n=56):
    a=np.linspace(0,2*pi,n,endpoint=False); k=(np.abs(np.cos(a))**4.2+np.abs(np.sin(a))**4.2)**(-1/4.2); x=np.cos(a)*k*(HW+e); y=np.sin(a)*k*(HH+e); x=x*(1+.045*y/HH*1)+0; y=y+.0012*(x*sx/HW)*(y>0); return np.stack([sx*0+CX*sx+x*1.0,CY+y],1)
def rect(n4=3,ax=1.,ay=1.,r=.42):
    """section : rectangle aux coins ronds, 4*n4 points"""
    q=[]
    for cx,cy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for a in np.linspace(a0,a0+pi/2,n4): q.append((cx*(1-r)+r*np.cos(a),cy*(1-r)+r*np.sin(a)))
    return np.array(q)*[ax,ay]
def barre(C,A,B,sec,v0,sl=7,bouts=True):
    """section le long d'un chemin C, axes A et B (déjà à l'échelle)"""
    X=np.stack([c+np.outer(sec[:,0],a)+np.outer(sec[:,1],b) for c,a,b in zip(C,A,B)]); 
    if bouts: X=np.concatenate([np.repeat(X[:1].mean(1)[:,None],len(sec),1),X,np.repeat(X[-1:].mean(1)[:,None],len(sec),1)])
    n,m=X.shape[:2]; UVx=np.stack([np.repeat(np.linspace(.05,.95,n)[:,None],m+1,1),np.full((n,m+1),v0)],-1); M.nappe(X,UVx,sl,W,ferme=True,envers=True); return X
def lisse(P,n):
    from scipy.interpolate import CubicSpline as CS
    P=np.array(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); return CS(L,P)(np.linspace(0,L[-1],n)),np.linspace(0,1,n)
# 1. âme en métal des branches et rivets (dessinés d'abord, vus à travers la monture)
br={}
for sx in(1,-1):
    x0=CX+HW+.0085; xe=max(xt(.045,CY+.006),.0785)+.0028; xo=max(xt(.012,CY+.004),.080)+.0022; pts=[(sx*(x0-.001),CY+.0105,ZF+bomb(x0)-.0045),(sx*(x0+.0035),CY+.0102,ZF+bomb(x0)-.016),(sx*xe,CY+.0085,.055),(sx*xo,CY+.0065,.018),(sx*(xo+.0012),CY-.004,.000),(sx*(xo+.0002),CY-.020,-.010)]; C,l=lisse(pts,26); br[sx]=(C,l); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.cross(t,[0,1,0]); o/=np.linalg.norm(o,axis=1)[:,None]; u=np.cross(o,t); k=slice(4,25); barre(C[k],o[k]*.0005,u[k]*.0010,rect(2,r=.9),.37)
    for dy in(.0030,-.0030):
        c=np.array([sx*(x0-.0035),CY+.0105+dy,ZF+bomb(x0)+.0017]); q=np.linspace(0,pi/2,4); f=np.linspace(0,2*pi,11); M.nappe(np.stack([np.stack([.0010*np.cos(a)*np.cos(f),.0010*np.cos(a)*np.sin(f),np.full(11,.0006*np.sin(a))],-1)+c for a in q]),np.full((4,11,2),[.5,.37]),7,W,envers=True)
# 2. verres
for sx in(1,-1):
    K=contour(sx,.0004); R=[np.concatenate([K*f+(1-f)*np.array([CX*sx,CY]),(ZF+bomb((K*f+(1-f)*np.array([CX*sx,CY]))[:,0])-.0004)[:,None]],1) for f in(1,.75,.45,.15,0)]; X=np.stack(R); U=np.stack([.5+(X[...,0]-CX*sx)/.06,.125+(CY-X[...,1])/.05*.2],-1); U=np.concatenate([U,U[:,:1]],1); M.nappe(X,U,7,W,ferme=True,envers=True); X2=X.copy(); X2[...,2]-=.0014; M.nappe(X2,U,7,W,ferme=True)
# 3. monture en cristal : cercles, pont, tenons et branches
sec=rect(3,1,1,.5)
for sx in(1,-1):
    K=contour(sx,.0018); t=np.roll(K,-1,0)-np.roll(K,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; no=np.stack([t[:,1],-t[:,0]],1); hau=ss(-.6,.8,(K[:,1]-CY)/HH); e=.0017+.0008*hau; X=np.stack([np.concatenate([K+no*(q[0]*e)[:,None],(ZF+bomb(K[:,0])+q[1]*.0024-.0008)[:,None]],1) for q in sec],1); n,m=X.shape[:2]; X=np.concatenate([X,X[:1]]); M.nappe(X,np.stack([np.repeat(np.linspace(0,1,n+1)[:,None],m+1,1),np.full((n+1,m+1),.75)],-1),7,W,ferme=True)
x=np.linspace(-(CX-HW-.0012),CX-HW-.0012,13); C=np.stack([x,CY+.0072+.0030*(1-(x/x[-1])**2),ZF+.0006+0*x],1); hb=.0030+.0018*(np.abs(x)/x[-1])**2; barre(C,np.stack([0*x,hb,0*x],1),np.stack([0*x,0*x,0*x+.0021],1),rect(3,r=.5),.75)
for sx in(1,-1):   # tenon puis branche
    x0=CX+HW+.0085; pts=[(sx*(CX+HW+.0015),CY+.0105,ZF+bomb(CX+HW)-.0003),(sx*(x0-.003),CY+.0105,ZF+bomb(x0)-.0002),(sx*(x0+.0008),CY+.0105,ZF+bomb(x0)-.0030)]; C,l=lisse(pts,8); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.cross(t,[0,1,0]); u=np.cross(o,t); barre(C,o*.0021,u*.0052,rect(3,r=.4),.75)
    C,l=br[sx]; t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.cross(t,[0,1,0]); o/=np.linalg.norm(o,axis=1)[:,None]; u=np.cross(o,t); hh=np.interp(l,[0,.12,.45,.72,.9,1],[.0052,.0048,.0032,.0028,.0036,.0030]); barre(C,o*.0016,u*hh[:,None],rect(3,r=.45),.75)
im=np.ones((64,64,3)); im[:16]=srgb(np.array([.0030,.0050,.0235])); im[16:32]=.72; im[32:]=np.array([.97,.96,.95]); g=np.linspace(0,1,16)[:,None,None]; im[:16]*=(.75+.6*g)
M.fin('x_cristal',im,None,None,(1,.55,.2)) if 0 else None
def savetex2(): pass
import fab
import outils_isa as OI
P=M; OI.savetex=lambda name,rgb,nxy,b: fab.savetex(name,rgb,nxy,b)
M.fin('x_cristal',im,np.full((64,64,2),.5),np.zeros((64,64)),(1,.55,.2))
