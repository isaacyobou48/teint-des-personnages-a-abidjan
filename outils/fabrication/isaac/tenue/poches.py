from outils_isa import *
Pn,Nn,Wn=nuage(['b_isaac'],8,lambda c,s: s==2); M=Maille(); pi=np.pi; R=np.random.default_rng(3); T8=KD(Pn)
for sx in(1,-1):
    Z=Pn[(Pn[:,0]*sx>.01)&(Pn[:,1]>.50)&(Pn[:,1]<.90)]; ys=np.linspace(.54,.86,17); cen=np.array([[(Z[np.abs(Z[:,1]-y)<.012][:,c].max()+Z[np.abs(Z[:,1]-y)<.012][:,c].min())/2 for c in(0,2)] for y in ys]); cx=np.polyfit(ys,cen[:,0],1); cz=np.polyfit(ys,cen[:,1],1)
    ax=lambda y: (np.polyval(cx,y),np.polyval(cz,y)); a0=np.polyval(cx,Z[:,1]); b0=np.polyval(cz,Z[:,1]); f=np.arctan2(Z[:,2]-b0,(Z[:,0]-a0)*sx); r=np.hypot(Z[:,0]-a0,Z[:,2]-b0)
    ff=np.linspace(-1.5,1.9,46); yy=np.linspace(.52,.87,40); G=np.zeros((40,46))
    for i,y in enumerate(yy):
        q=np.abs(Z[:,1]-y)<.011; 
        for j,g in enumerate(ff): k=q&(np.abs(f-g)<.09); G[i,j]=r[k].max() if k.any() else np.nan
    G=np.where(np.isnan(G),np.nanmedian(G),G); G=nd.gaussian_filter(G,1.1); print('rayon',G.min().round(3),G.max().round(3))
    F0,DF=.26,1.02; Y0,Y1=.812,.602
    def S(a,b,h):
        fi=F0+a*DF; y=Y0+(Y1-Y0)*b; g=nd.map_coordinates(G,[np.interp(y,yy,np.arange(40)),np.interp(fi,ff,np.arange(46))],order=1); X,Zz=ax(y); return np.stack([X+sx*np.cos(fi)*(g+h),y,Zz+np.sin(fi)*(g+h)],-1)
    def nap(a,b,h,u0,v0,u1,v1):
        A,B=np.meshgrid(a,b); X=S(A,B,h(A,B)); d,ix=T8.query(X.reshape(-1,3)); w=Wn[ix]; w=nd.gaussian_filter1d(w.reshape(*A.shape,28),1.,axis=0); UV=np.stack([u0+(A-a[0])/(a[-1]-a[0])*(u1-u0),v0+(B-b[0])/(b[-1]-b[0])*(v1-v0)],-1); M.nappe(X,UV,2,w,envers=sx>0)
    bo=lambda t,e=.10: np.sqrt(np.clip(1-(1-np.clip(t/e,0,1))**2,0,1)); no=nd.gaussian_filter(R.normal(size=(60,60)),4); no/=no.std()
    def corps_(A,B): q=no[np.clip((B*50).astype(int)+4,0,59),np.clip((A*25+28).astype(int),0,59)]; return -.002+(.0125+.0060*B+.0015*q*np.sin(pi*np.clip(B,0,1)))*bo((1-np.abs(A)),.09)*bo(np.minimum(B+.02,1-B),.10)-.0035*np.exp(-((np.abs(A)-.10)/.035)**2)*(B>.1)*(B<.97)
    nap(np.linspace(-1,1,33),np.linspace(0,1,27),corps_,.02,.02,.60,.62)
    def rabat(A,B): return corps_(np.clip(A,-.93,.93),np.clip(B,.08,1))*.96+.0052-(.0085)*(1-bo((1.045-np.abs(A)),.05))-.0075*(1-bo(.385-.02*np.abs(A)**4-B,.030))-.013*(1-bo(B+.035,.05))
    nap(np.concatenate([[-1.045,-1.035,-1.02],np.linspace(-1,1,25),[1.02,1.035,1.045]]),np.concatenate([[-.035,-.02],np.linspace(0,.36,11),[.372,.380,.385]]),rabat,.02,.66,.60,.95)
    for a in(-.70,.70):   # pressions en métal
        c=S(np.array([a]),np.array([.285]),rabat(np.array([a]),np.array([.285]))+.0004)[0]; fi=F0+a*DF; n=np.array([sx*np.cos(fi),0,np.sin(fi)]); t=np.cross([0,1,0],n); q=np.linspace(0,pi/2,4); g=np.linspace(0,2*pi,13); w=Wn[T8.query(c)[1]]
        X=np.stack([c+np.outer(np.cos(g)*np.cos(k)*.0058,t)+np.outer(np.sin(g)*np.cos(k)*.0058,[0,1,0])+n*.0022*np.sin(k) for k in q]); M.nappe(X,np.full((4,13,2),[.82,.5]),7,w,envers=True)
n=1024; U,V=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n); g=nd.gaussian_filter(R.normal(size=(n,n)),.8,mode='wrap'); g/=g.std(); fl=nd.gaussian_filter(R.normal(size=(n,n)),14); fl/=fl.std(); fl2=nd.gaussian_filter(R.normal(size=(n,n)),(5,16)); fl2/=fl2.std(); ser=np.sin((U-V)*n*2*pi/5.5); h=.25*ser+.2*g+2.6*fl+.7*fl2; col=.55+.02*g+.02*ser+.018*fl
def piq(u0,v0,u1,v1):
    global h,col
    d=np.minimum.reduce([U-u0,u1-U,V-v0,v1-V]); 
    for e in(.012,.022): L=np.exp(-((d-e)/.0016)**2)*(d>0); L=L*(np.sin((U+V)*n*2*pi/11)>-.35); h+=1.8*L; col+=.10*L
    h-=3*np.exp(-((d-.017)/.004)**2)*(d>0)
piq(.02,.02,.60,.62); piq(.02,.66,.60,.95)
im=np.repeat(col[...,None],3,-1); z=U>.70; im[z]=np.array([.30,.29,.28]); gl=np.where(z,.75,.06); h=np.where(z,0,h)
M.fin('x_poches',im,normale(h,.30),gl,(1,.45,.15))
