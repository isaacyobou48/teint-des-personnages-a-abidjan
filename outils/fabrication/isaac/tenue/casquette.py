from outils_isa import *
RX,RZ,CZ,YT=.0890,.1085,.0175,1.8400; pi=np.pi
def yb(t):
    """bord de la casquette : penché, plus haut au milieu du front"""
    x,z=RX*np.sin(t),CZ+RZ*np.cos(t); return 1.6690+.40*(z+.091)+.012*np.clip(1-(x/.062)**2,0,1)*(np.cos(t)>0)
def C(t,v,o=0.):
    """calotte : t angle (0 = front), v hauteur 0..1, o décalage vers l'extérieur"""
    t,v=np.broadcast_arrays(np.asarray(t,float),np.asarray(v,float)); a=np.clip(v,-.02,1)*pi/2; sa=np.sign(a); a=np.abs(a); e=2.45+.35*np.cos(t); r=np.maximum(np.cos(a),0)**(2/e); h=sa*np.sin(a)**(2/e); pan=1+.010*np.abs(np.sin(3*t))**.7*np.sin(pi*np.clip(v*1.05,0,1)); y0=yb(t); zc=CZ*(1-h)+.010*h
    return np.stack([(RX+o)*r*np.sin(t)*pan,y0+(YT+o-y0)*h,zc+(RZ+o)*r*np.cos(t)*pan],-1)
VV=np.linspace(0,1,400); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C(np.zeros(400),VV),axis=0),axis=1))]); vde=lambda b: np.interp(b,arc,VV); print('hauteur du devant',arc[-1].round(3))
def Q(a,b,o=0.): v=vde(b); r=np.cos(v*pi/2)**(2/2.8); return C(a/(RX*r),v,o)
OM=.44; VA=.40
v0=lambda t: (lambda d: np.where(np.abs(d)<OM,VA*np.sqrt(np.clip(1-(d/OM)**2,0,1))**.9,0))((t-pi+pi)%(2*pi)-pi)
M=Maille(); W=tete_poids(); K=1024
# --- calotte
nt=145; t=np.linspace(-pi,pi,nt); t=np.sort(np.concatenate([t,-pi+OM*np.array([.90,.96,.99,1.0,1.01]),pi-OM*np.array([.90,.96,.99,1.0,1.01])])); nk=26; k=np.linspace(0,1,nk)[:,None]; tt=np.repeat(t[None],nk,0); vv=v0(t)[None]+(1-v0(t)[None])*k**.95; X=C(tt,vv); X[-1]=C(0.,1.)
UV=np.stack([tt/(2*pi)+.5,.62-.60*vv],-1); ext=lambda c: c-np.array([0,1.70,CZ]); M.nappe(X,UV,3,W,vers=ext)
# bord gansé, doublure
b0=C(t,v0(t)); bo=C(t,v0(t)+.012,.0016); b1=C(t,v0(t)-.004,.0012); b1[:,1]-=.0015; b2=C(t,v0(t),-.0035); b3=C(t,v0(t)+.14,-.006); lig=np.stack([bo,b1,b2,b3]); uvb=np.stack([np.repeat((t/(2*pi)+.5)[None],4,0),np.repeat(np.array([.925,.93,.94,.945])[:,None],len(t),1)],-1); M.nappe(lig[:2],uvb[:2],3,W,vers=ext); M.nappe(lig[1:],uvb[1:],3,W,vers=lambda c:-ext(c))
# --- visière
tm=1.17; ns,nr=61,16; s=np.linspace(-1,1,ns); th=s*tm; I=C(th,.0,.001); zs=I[0,2]; zf=CZ+RZ+.077; ph=s*pi/2; ox=.0885*np.sin(ph); oz=zs+(zf-zs)*np.cos(ph)**.66; oz=np.maximum(oz,I[:,2]+.0008)
def vis(dy,rr):
    r=rr[:,None]; x=I[:,0]+(ox-I[:,0])*r; z=I[:,2]+(oz-I[:,2])*r; y=yb(0.)-.001-5.6*np.abs(x)**2.03-.05*(z-.125)*(z>.125)-9*np.maximum(z-.125,0)**2*.12+dy-1.5*np.abs(x)**2*r; y=y*(1-(1-r)**6)+(I[:,1]+dy)*(1-r)**6; return np.stack([x,y,z],-1)
rr=np.linspace(0,1,nr); top=vis(.0022,rr); bot=vis(-.0012,rr); top[-1,:,1]-=.0009; bot[-1,:,1]+=.0006
ut=np.stack([np.repeat((s*.5+.5)[None],nr,0),np.repeat((.645+.165*rr)[:,None],ns,1)],-1); ub=np.stack([ut[...,0],np.repeat((.835+.07*rr)[:,None],ns,1)],-1); M.nappe(top,ut,3,W,vers=[0,1,0]); M.nappe(bot,ub,3,W,vers=[0,-1,0])
bd=vis(.0005,np.array([1.]))[0]; d=bd-np.array([0,0,.06]); d[:,1]=0; d/=np.linalg.norm(d,axis=1)[:,None]; mi=bd+d*.0013; M.nappe(np.stack([top[-1],mi,bot[-1]]),np.stack([np.repeat((s*.5+.5)[None],3,0),np.repeat(np.array([.812,.818,.825])[:,None],ns,1)],-1),3,W,vers=lambda c: c*[1,0,1]-[0,0,.04])
# --- languette de réglage à l'arrière
ts=np.linspace(pi-OM*1.45,pi+OM*1.45,25); hb=[-.004,.0,.055,.115,.12]; ob=[.0,.0032,.0038,.0032,.0]; lan=np.stack([C(ts,max(h,0.),o) for h,o in zip(hb,ob)]); lan[0,:,1]-=.001; M.nappe(lan,np.stack([np.repeat(np.linspace(0,1,25)[None],5,0),np.repeat(np.array([.905,.906,.9135,.920,.921])[:,None],25,1)],-1),3,W,vers=[0,0,-1])
# --- bouton du sommet
q=np.linspace(0,pi/2,6); f=np.linspace(0,2*pi,17); top_=C(0.,1.); bt=np.stack([np.stack([.0068*np.cos(a)*np.sin(f),np.full(17,.0038*np.sin(a)-.0004),.0068*np.cos(a)*np.cos(f)],-1)+top_ for a in q]); M.nappe(bt,np.full((6,17,2),[.5,.94]),3,W,vers=[0,1,0])
# --- broderie dorée en relief : L et B entrelacés
def trait(pts,hw,ht=.0023,base=0.,bout=.0008):
    P=np.array(pts,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(3,int(L[-1]/.0016)); l=np.linspace(0,L[-1],n); c=np.stack([np.interp(l,L,P[:,i]) for i in(0,1)],1); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Nn=np.stack([-T[:,1],T[:,0]],1)
    w=np.linspace(-1,1,9); H=ht*(1-np.abs(w)**3.2); G=[]
    for i in range(n): a=c[i]+np.outer(w*hw,Nn[i]); G.append([Q(x,y,base+h) for (x,y),h in zip(a,H)])
    G=np.array(G); a0=np.array([[Q(*(c[j]+w_*hw*Nn[j]-(0 if 0 else (T[j]*(-bout if j else bout)))),base-.0004) for w_ in w] for j in(0,-1)]); G=np.concatenate([a0[:1],G,a0[1:]]); l=np.concatenate([[l[0]-.0006],l,[l[-1]+.0006]]); trait.u=(trait.u+.137)%.5
    M.nappe(G,np.stack([np.repeat((trait.u+l/.20)[:,None],9,1),np.repeat((.962+.030*(w*.5+.5))[None],n+2,0)],-1),7,W,vers=[0,.2,1])
trait.u=0.; cs=lambda cx,cy,rx,ry,a,b,n=14: [(cx+rx*np.cos(x),cy+ry*np.sin(x)) for x in np.linspace(a,b,n)]
for pts,hw,ba in(([(-.0165,.0665),(-.0165,.0290)],.0036,0),([(-.0245,.0665),(-.0060,.0665)]+cs(-.0045,.0575,.0085,.0090,pi/2,-pi/2)+[(-.0150,.0485)],.0025,.0004),([(-.0110,.0478),(-.0030,.0478)]+cs(-.0020,.0384,.0105,.0094,pi/2,-pi/2)+[(-.0245,.0290)],.0027,.0007),
    ([(.0095,.0525),(.0095,.0135)],.0036,.0012),([(.0020,.0525),(.0172,.0525)],.0024,.0017),([(.0020,.0135),(.0290,.0135)],.0027,.0016),([(.0290,.0110),(.0290,.0240)],.0023,.0021)): trait(pts,hw,base=ba)
# --- textures
R=np.random.default_rng(4); n=2048; U,Vv=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n); h=np.zeros((n,n)); col=np.full((n,n),.955); gl=np.zeros((n,n))
v=(.62-Vv)/.60; ang=(U-.5)*2*pi; cal=(Vv<.625)
g=nd.gaussian_filter(R.normal(size=(n,n)),(1.2,.6),mode='wrap'); g/=g.std(); ser=np.sin((U*n+Vv*n)*2*pi/5.0); fl=nd.gaussian_filter(R.normal(size=(n,n)),26,mode='wrap'); fl/=fl.std(); col+=.010*fl+.010*g+.010*ser; h+=.22*ser+.18*g+1.6*fl*.25
rl=np.maximum(np.cos(np.clip(v,0,1)*pi/2)**(2/2.6),.04); px=n/(2*pi*.098*rl)     # pixels par mètre, en largeur
for sm in range(6):   # coutures des six pans, surpiqûres
    d=((ang-sm*pi/3+pi)%(2*pi)-pi)*.098*rl; h-=5.5*np.exp(-(d/.0011)**2)*cal; col-=.16*np.exp(-(d/.0009)**2)*cal
    for q_ in(-.0042,.0042): pt=np.exp(-((d-q_)/.00050)**2)*(np.sin(Vv*n*2*pi/9)>-.2); h+=2.0*pt*cal; col-=.055*pt*cal
for sm in range(6):   # œillets brodés
    d=((ang-(sm+.5)*pi/3+pi)%(2*pi)-pi)*.098*np.cos(.46*pi/2)**(2/2.6); e=np.hypot(d,(v-.46)*.150); h+=3.2*np.exp(-((e-.0036)/.0011)**2); col=np.where(e<.0021,.45,col); h-=4*np.exp(-(e/.0019)**4); col-=.05*np.exp(-((e-.0036)/.0012)**2)*(np.sin(np.arctan2(d,(v-.46)*.15)*22)>0)
z=(v>0)&(v<.05); h+=2.2*np.exp(-((v-.035)/.006)**2)*(np.sin(U*n*2*pi/9)>-.2)*cal; col-=.05*np.exp(-((v-.035)/.005)**2)*(np.sin(U*n*2*pi/9)>-.2)*cal
r=(Vv-.645)/.165; vi=(r>-.02)&(r<1.02)
for q_ in np.arange(.13,.99,.105): L=np.exp(-((r-q_)/.0085)**2); h-=1.3*L*vi; pt=np.exp(-((r-q_)/.0045)**2)*(np.sin(U*n*2*pi/10)>-.25); h+=2.4*pt*vi; col-=.06*pt*vi
for i in range(7): e=np.hypot((U-(.14+i*.12))*.115,(Vv-.9130)*.95); col=np.where(e<.0019,.35,col); h+=2.5*np.exp(-((e-.0022)/.0006)**2)
col=np.repeat(col[...,None],3,-1)*np.array([1,.995,.985])
# petite broderie « 225 » sur le côté droit de la casquette
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',150); I=Image.new('L',(n,n)); ImageDraw.Draw(I).text((int(n*(.5-.225)),int(n*(.62-.60*.185))),'225',font=F,fill=255,anchor='mm',stroke_width=5); 
wd=int(n*.10); cx,cy=int(n*(.5-.225)),int(n*(.62-.60*.185)); cr=I.crop((cx-wd,cy-110,cx+wd,cy+110)).resize((int(wd*2*.40),int(220*.62)),Image.LANCZOS); A=np.zeros((n,n)); a=np.asarray(cr)/255.; y0,x0=cy-a.shape[0]//2,cx-a.shape[1]//2; A[y0:y0+a.shape[0],x0:x0+a.shape[1]]=a
fil=np.sin((U*n*.9+Vv*n*.25)*2*pi/5); OR=np.array([.66,.44,.16]); col=col*(1-A[...,None])+(OR*(1+.22*fil)[...,None])*A[...,None]; h=h*(1-A)+A*(3.5+1.0*fil)+2*nd.gaussian_filter(A,3)
# fil d'or de la broderie
z=(Vv>.955); f2=np.sin(U*n*2*pi/7.0+.6*np.sin(Vv*n/9)); w=(Vv-.962)/.030*2-1; o=np.array([.73,.50,.19])[None,None]*(1+.26*f2+.10*g-.16*np.abs(np.clip(w,-1,1))**3)[...,None]; col=np.where(z[...,None],o,col); h=np.where(z,1.5*f2,h); gl=np.where(z,.62,gl); gl=np.maximum(gl,A*.55)
nm=normale(h,.42); rs=lambda x,m: np.asarray(Image.fromarray((x.clip(0,1)*255).astype(np.uint8)).resize((m,m),Image.LANCZOS))/255.
M.fin('k_casquette',col,rs(nm[...,0],n)[...,None] if 0 else nm,gl,(1,.45,.16))
Image.open(O+'tex/k_casquette_c.png').resize((1000,1000)).save(H+'v/isa/cas.png')
