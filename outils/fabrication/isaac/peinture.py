"""peinture d'une tête ICT : couleur, relief (pores, plis), brillance. Les dessins sont repérés sur le visage neutre V0 (cm)."""
from forme import *; from raster import raster,bruit,fbm,cellules; from scipy import ndimage as nd
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); g1=lambda x,c,s:np.exp(-((x-c)/s)**2)
M0=np.array([.67244316,.3515326,.2158605]); lum=lambda c:c@np.array([.2126,.7152,.0722]); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
LA,HA,N0=4096,3072,3072
TU={0:(0,0,3072,3072),1:(3072,0,1024,1024),2:(3072,2048,1024,512),3:(3072,1024,1024,1024),4:(3072,2560,256,256),5:(3328,2560,256,256)}   # tuile → rectangle (px)
def atlas(t):
    """UV à tuiles → pixels de l'atlas (v vers le bas)"""
    k=np.clip(np.floor(t[...,0].min(-1)+1e-6),0,5).astype(int); R=np.array([TU[i] for i in range(6)])[k]; o=np.empty(t.shape); o[...,0]=R[...,None,0]+(t[...,0]-k[...,None])*R[...,None,2]; o[...,1]=R[...,None,1]+(1-t[...,1])*R[...,None,3]; return o
def occlusion(X,F,n=160,d=2.6):
    """ombre de contact par sommet (creux : narines, coins des yeux, lèvres, oreilles)"""
    import trimesh; m=trimesh.Trimesh(X,F,process=False); from trimesh.ray.ray_pyembree import RayMeshIntersector as RM; r=RM(m,scale_to_box=False); N=np.array(m.vertex_normals); rg=np.random.default_rng(4); u=rg.random((n,2)); ph=u[:,0]*2*np.pi; c=np.sqrt(1-u[:,1]); s=np.sqrt(u[:,1]); L=np.stack([np.cos(ph)*s,np.sin(ph)*s,c],1)
    a=np.where(np.abs(N[:,[1]])<.9,[[0,1.,0]],[[1.,0,0]]); t=np.cross(a,N); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; b=np.cross(N,t); o=np.zeros(len(X))
    for l in L:
        D=t*l[0]+b*l[1]+N*l[2]; ok=np.linalg.norm(N,axis=1)>.5; q=X+N*.012; loc,ir,_=r.intersects_location(q[ok],D[ok],multiple_hits=False); h=np.linalg.norm(loc-q[ok][ir],axis=1); w=np.where(ok)[0][ir]; o[w]+=np.clip(1-h/d,0,1)
    return 1-o/n
pl=lambda x,pts: np.interp(x,*np.array(pts,float).T)
def barbe(P):
    """densité de barbe 0..1 et moustache, sur le visage neutre"""
    x,y,z=P[...,0],P[...,1],P[...,2]; a=np.abs(x); yb=pl(z,[(-2,3.6),(1.2,3.4),(2.4,3.1),(2.6,1.6),(3.8,.3),(4.6,-1.5),(5.9,-3.3),(7.5,-4.75),(9.2,-5.6),(10.3,-6.1),(11,-6.3)])
    d=yb-y; zr=pl(y,[(-9,3.2),(-6,1.6),(-4,.5),(-2,-.4),(0,-.2),(1,.0),(3,1.2)]); D=ss(-.15,1.35,d)*ss(zr-.5,zr+.7,z)*ss(-10.2,-8.6,y); D*=.45+.55*ss(.4,-1.6,y)
    h=pl(a,[(0,-1.42),(.35,-1.22),(1,-1.12),(1.64,-1.30),(2.5,-1.95),(3.3,-2.60),(3.75,-3.1),(4.0,-4)]); b=pl(a,[(0,-2.18),(.7,-2.12),(1.5,-2.42),(2.07,-2.86),(2.65,-3.5),(3.0,-4.4),(3.3,-5.2),(3.8,-6)]); M=ss(.14,-.22,y-h)*ss(-.16,.12,y-b)*ss(4.1,3.4,a)*ss(8.6,9.4,z); M*=.35+.65*ss(.06,.45,a); chute=ss(2.55,2.95,a)*ss(3.95,3.35,a)*ss(-2.6,-3.4,y)*ss(8.4,9.2,z)*.55; M=np.maximum(M*(1-.25*ss(2.8,3.6,a)),chute*(y<h))
    mo=ss(.62,.25,a)*ss(-4.75,-5.05,y)*ss(-6.3,-5.7,y)*ss(9.5,10.2,z)*.55
    return D,np.clip(M,0,1),mo
SD=[(-5.9,5.25),(-5.35,5.56),(-4.66,5.92),(-4.3,6.17),(-3.91,6.32),(-3.6,6.27),(-2.79,6.13),(-1.94,5.90),(-1.3,5.72)]; SG=[(1.3,5.62),(2.01,5.80),(3.0,6.02),(4.11,6.02),(4.8,5.72),(5.6,5.25)]
def sourcils(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; r=0
    for L,s in((SD,-1),(SG,1)):
        c=pl(x,L) if s>0 else pl(x,L); a=x*s; e=pl(a,[(1.2,.36),(2,.40),(3.2,.34),(4.4,.24),(5.6,.12)]); m=np.exp(-np.abs((y-c)/e)**2.6)*ss(1.05,1.55,a)*ss(5.9,5.0,a)
        if s<0: m*=(1-.96*g1(x+.16*(y-6.3),-3.66,.115))*(1-.62*ss(-4.0,-4.5,x))
        else: m*=1-.25*ss(4.3,5.0,x)
        r=np.maximum(r,m*(z>6))
    return r
def cheveux(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; a=np.abs(x); yh=pl(a,[(0,10.9),(3,10.8),(4.5,10.2),(5.4,9.2),(6.07,8.03),(6.93,7.11),(7.4,6.5)]); av=ss(-.35,.55,y-yh); pat=ss(3.55,2.55,z)*ss(2.6,3.4,y); H=np.maximum(av,pat)
    nuque=pl(np.minimum(a,7),[(0,-5.2),(3,-5.0),(5,-4.2),(6.2,-2.6),(7,-1)]); ar=ss(-.4,.7,y-nuque); return np.where(z>-1.2,H,np.where(z<-2.2,ar,H+(ar-H)*ss(-1.2,-2.2,z)))
def oreille(P,ear): return ear
def peindre(X,F,uvp,style,ear,verbose=1):
    """X : tête finie (cm) ; F : triangles (sommets) ; uvp : (n,3,2) pixels par triangle"""
    ao=occlusion(X,F); used=np.unique(F); T3=np.arange(len(F)*3).reshape(-1,3); ix=F.reshape(-1); uv=uvp.reshape(-1,2); A=np.concatenate([V0[ix],X[ix],ao[ix,None],ear[ix,None]],1); I,m=raster(uv,T3,A,HA,LA); P,Q3,O,Ea=I[...,:3],I[...,3:6],I[...,6],I[...,7]; x,y,z=[P[...,i] for i in range(3)]; a=np.abs(x)
    peau=m.copy(); peau[:,3072:]&=(np.arange(HA)<1024)[:,None]
    f1=fbm(P,.35,1,3); f2=fbm(P,1.1,20,3); f3=fbm(P,5.,40,3); f4=bruit(P,14.,60); C=np.ones(P.shape[:2]+(3,)); 
    t=lambda w,c: C.__imul__(1+(np.array(c)-1)*w[...,None])
    C*=(1+.050*f1+.050*f2+.050*f3+.022*f4)[...,None]; C[...,0]*=1+.022*fbm(P,.8,80,2); C[...,2]*=1+.05*fbm(P,.7,90,2)
    # teint : front et tempes plus bruns, joues et nez plus chauds, tour des yeux et de la bouche plus sombre
    t(ss(6.5,9,y)*(z>3),[.93,.90,.88]); t(np.exp(-(((a-4.6)/2.2)**2+((y-.6)/1.9)**2))*(z>5),[1.07,1.0,.95]); t(np.exp(-((x/1.7)**2+((y-.3)/1.5)**2))*(z>9.5),[1.03,.95,.90])
    t(np.exp(-(((a-3.1)/1.9)**2+((y-3.9)/1.15)**2))*(z>7),[.80,.74,.72]); t(np.exp(-(((a-2.9)/1.5)**2+((y-2.2)/.62)**2))*(z>7),[.86,.81,.79]); t(np.exp(-((x/2.9)**2+((y+3.2)/1.7)**2))*(z>8.5),[.90,.85,.83]); t(ss(6.2,7.6,a)*ss(-1,1,z),[.93,.90,.89]); t(ss(-7.8,-10,y),[.90,.87,.85]); t(Ea,[.92,.84,.80])
    oc=ss(.98,.35,O); t(oc,[.52,.36,.32]); t(ss(.45,.12,O),[.35,.22,.20])
    for s,n in style.get('grains',[]): d=np.linalg.norm(P-np.array(s),axis=-1); t(ss(n,n*.45,d),[.42,.34,.32])
    # lèvres : la forme suit le modèle, la couleur va du brun (haut, bords) au rose brun (bas)
    k=np.sqrt(np.clip(1-(x/2.62)**2,0,1)); hc=-3.36-.02*x*x; up=ss(-.10,.06,(-2.36-.12*g1(x,0,.22)-.055*a*a*1.6-.0*a)-y+(1-k)*.0)*ss(hc-.04,hc+.02,y); lo=ss(-.10,.08,y-(-4.55+.13*a**2*.95))*ss(hc+.04,hc-.02,y); up=up*ss(2.6,2.3,a)*(z>9.4); lo=lo*ss(2.5,2.15,a)*(z>9.4); cre=bruit(np.stack([x*1.,y*.12,z*.12],-1),7.5,7)*.6+bruit(np.stack([x*1.,y*.2,z*.2],-1),15.,8)*.4
    L=np.clip(up+lo,0,1); t(up,[.74,.70,.80]); t(lo,[.92,.88,1.04]); t(lo*np.exp(-((x/1.1)**2+((y+4.0)/.33)**2)),[1.12,1.10,1.12]); C*=(1+L*.10*cre)[...,None]; t(g1(y,hc,.07)*(a<2.5)*(z>9.4),[.45,.36,.36])
    # poils : ombre des racines et petits poils coupés
    D,M,mo=barbe(P); S=sourcils(P); H=cheveux(P)*(1-Ea); poil=np.clip(D+M+mo,0,1)
    c=cellules(P,1/.085,11); c2=cellules(P,1/.062,31); rnd=bruit(P,1/.085,11)*.5+.5; pt=lambda c,r:ss(r,r*.45,c[...,0]); grain=np.maximum(pt(c,.30),pt(c2,.26)); den=poil*style.get('barbe',1.)
    t(ss(.12,.75,D*style.get('barbe',1.))*.80,[.16,.14,.14]); t(np.clip(M*.55,0,1),[.26,.23,.23]); t(np.clip(grain*ss(.02,.30,D+M+mo*.6),0,1)*.75,[.16,.14,.14]); t(np.clip(S*.85,0,1),[.22,.19,.19]); t(ss(.15,.95,H)*.93,[.10,.09,.09]); t(np.clip(grain*ss(.02,.35,H),0,1)*.6,[.2,.18,.18])
    # relief (cm) : pores, fines lignes croisées, rides d'expression, lèvres
    zp=np.clip(np.exp(-((x/3.0)**2+((y-.6)/2.0)**2))*1.+np.exp(-(((a-3.4)/2.2)**2+((y-.4)/1.8)**2))*.8+ss(6.0,7.2,y)*(z>5)*.55+.22,0,1)*(1-L)*(1-Ea*.8); c3=cellules(P,1/.115,71); h=-(.0075*pt(c,.62)*zp+.0095*pt(c3,.50)*zp*ss(.35,.8,zp))
    l=cellules(P*[1,.75,1],1/.075,101); h+=-.0024*ss(.16,.0,l[...,1]-l[...,0])*(1-L); h+=.0030*f3*.6+.0011*f4; h+=-L*.0075*np.abs(cre)**.6
    for yy,am in((7.6,.010),(8.45,.009),(6.95,.006)): h-=am*g1(y+.25*np.cos(x*.55)+.10*f2,yy,.085)*ss(4.6,2.4,a)*(z>7)*style.get('rides',1.)
    sn=pl(y,[(-3.4,3.35),(-2.2,3.05),(-1.1,2.55),(-.2,2.05),(.3,1.75)]); h-=.020*g1(a-sn,0,.12)*ss(-3.6,-2.6,y)*ss(.35,-.4,y)*(z>8)*style.get('rides',1.)
    for r0,am in((1.05,.010),(1.42,.007)): d=np.hypot((a-3.05)/1.55,(y-3.1)/1.); h-=am*g1(d,r0+.12,.05)*ss(2.9,2.4,y)*(z>7)*ss(5.2,4,a)
    if style.get('cicatrice'): d=np.abs((x+.16*(y-6.3))+3.66); w=ss(.95,.5,np.abs(y-6.25)); h-=.012*g1(d,0,.07)*w; t(g1(d,0,.085)*w,[1.22,1.18,1.15])
    h[~m]=0; nxy=np.zeros(P.shape[:2]+(2,))
    for ax,k in((1,0),(0,1)):
        dP=np.gradient(Q3,axis=ax); px=np.linalg.norm(dP,axis=-1); ok=(px>1e-4)&(px<.08); nxy[...,k]=np.where(ok,-np.gradient(h,axis=ax)/np.maximum(px,2e-3),0)
    bd=nd.binary_erosion(m,iterations=2); nxy*=bd[...,None]; nn=nxy/np.sqrt(1+(nxy**2).sum(-1,keepdims=True)); 
    # brillance : front, nez, pommettes, menton, lèvres ; mate sous les poils
    B=.34+.34*ss(5.6,7.4,y)*(z>5)+.42*np.exp(-((x/1.35)**2+((y-.9)/2.6)**2))*(z>9)+.30*np.exp(-(((a-4.3)/1.9)**2+((y-1.3)/1.35)**2))*(z>5)+.10*np.exp(-((x/1.6)**2+((y+6.4)/.8)**2))+L*.30; B+=.10*f2+.05*f3; B*=1-.45*pt(c,.6)*zp; B=B*(1-.75*np.clip(H,0,1))*(1-.45*np.clip(den,0,1)); B*=ss(.25,.8,O)*.6+.4
    # dedans de la bouche, gencives, dents, caroncules
    C=C*M0; zone=lambda k:(slice(TU[k][1],TU[k][1]+TU[k][3]),slice(TU[k][0],TU[k][0]+TU[k][2]))
    z1=zone(1); dedans=(np.arange(HA)[:,None]>TU[1][1]+.0*1024)&(np.arange(LA)[None]>=3072)&(np.arange(HA)[:,None]<1024); bo=dedans&(z>0)&(a<3.6)&(y<0)&(y>-6.2)&(O<.9); C[bo]=np.array([.22,.055,.045])*(.35+.65*O[bo])[:,None]; B[bo]=.8; nn[bo]=0
    for k,cc,gl in((2,[.30,.085,.075],.6),(3,[.78,.71,.58],.9),(4,[.50,.20,.17],.9),(5,[.50,.20,.17],.9)):
        q=zone(k); C[q]=np.array(cc)*((.25+.75*O[q][...,None]) if k>3 else .8)*(1+.05*f3[q][...,None]); B[q]=gl; nn[q]=0
    q=zone(3); C[q]*=np.clip(1-.62*ss(9.4,7.0,z[q])[...,None],0,1); q=zone(2); C[q]*=np.clip(1-.60*ss(10.2,7.2,z[q])[...,None],0,1)
    C=np.clip(C,0,1); iv=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); C=C[tuple(iv)]; nn=nn[tuple(iv)]; B=B[tuple(iv)]
    return dict(C=C,n=nn*.5+.5,b=np.clip(B,0,1),P=P,m=m,ao=ao,D=D,M=M,S=S,H=H)
