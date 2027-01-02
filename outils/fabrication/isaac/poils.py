"""poils posés un à un : barbe, moustache, sourcils, cils, cheveux frisés — cartes de mèches frisées sur la tête ICT"""
import sys; H='/tmp/claude-0/s/519352208513/scratchpad/hum/'; sys.path.insert(0,H+'isa'); sys.path.insert(0,H+'pym')
import numpy as np, cv2; from forme import *; import peinture as pe; from fab import save_part; from PIL import Image
TX=2048; CW,CH=256,512
def dessine():
    """planche de mèches : 8×2 barbe, 8 cheveux, 3 moustache-sourcil, 3 poils épars, 1 (double) cils"""
    k=3; rg=np.random.default_rng(7); A=np.zeros((TX,TX),np.float32); L=np.zeros((TX,TX),np.float32)
    def cell(ix,iy,strands,w=1):
        a=np.zeros((CH*k,CW*w*k),np.float32); l=np.zeros_like(a)
        for pts,lar,lu in strands:
            p=np.round(pts*k*16).astype(np.int32); n=len(p)
            for j in range(n-1):
                t=j/(n-1); th=max(1,int(round(lar*k*(1-.55*t**2)))); g=lu*(.55+.75*t); m=np.zeros(1); cv2.line(l,tuple(int(v) for v in p[j]),tuple(int(v) for v in p[j+1]),float(g),th+1,cv2.LINE_AA,4); cv2.line(a,tuple(int(v) for v in p[j]),tuple(int(v) for v in p[j+1]),1.,th,cv2.LINE_AA,4)
        a=cv2.resize(a,(CW*w,CH),interpolation=cv2.INTER_AREA); l=cv2.resize(l,(CW*w,CH),interpolation=cv2.INTER_AREA); y,x=iy*CH,ix*CW; A[y:y+CH,x:x+CW*w]=np.maximum(A[y:y+CH,x:x+CW*w],a); L[y:y+CH,x:x+CW*w]=l
    def meche(n,r0,r1,t0,t1,lar,etal=.36,h0=.6,h1=.93,lean=.12):
        o=[]
        for _ in range(n):
            x0=CW*(.5+rg.uniform(-etal,etal)); hh=CH*rg.uniform(h0,h1); T=rg.uniform(t0,t1)*2*np.pi*rg.choice([-1,1]); r=rg.uniform(r0,r1); ph=rg.uniform(0,2*np.pi); t=np.linspace(0,1,64); le=rg.normal(0,lean)*CW; gr=.25+.75*t; q=rg.uniform(.55,.95)
            x=x0+le*t+r*(np.cos(T*t+ph)*gr-np.cos(ph)*.25); y=CH-3-hh*t-r*q*(np.sin(T*t+ph)*gr-np.sin(ph)*.25); lu=rg.choice([.55,.75,1.,1.35,2.1],p=[.25,.3,.25,.14,.06]); P=np.stack([np.clip(x,3,CW-3),np.clip(y,4,CH-1)],1); o.append((P,lar*rg.uniform(.8,1.2),lu))
        return o
    for i in range(8): cell(i,0,meche(rg.integers(17,23),18,46,1.8,4.6,2.9,.34,.5,.92,.20))
    for i in range(8): cell(i,1,meche(rg.integers(4,8),24,58,1.0,3.2,2.9,.34,.42,.90,.26))
    for i in range(8): cell(i,2,meche(rg.integers(20,26),17,30,2.6,5.5,3.2,.38,.55,.92,.10))
    for i in range(3): cell(i,3,meche(rg.integers(8,12),4,16,.25,.9,3.4,.34,.6,.95,.10))
    for i in range(3,6): cell(i,3,meche(rg.integers(4,6),16,40,.8,2.4,3.0,.32,.55,.93,.14))
    o=[]
    for j in range(30):
        x0=8+(CW*2-16)*(j+.5)/30+rg.normal(0,2.4); s=(x0/(2*CW)-.5)*2; ll=CH*rg.uniform(.36,.60); t=np.linspace(0,1,24); x=x0+s*70*t**1.3+rg.normal(0,14)*t; y=CH-2-ll*t; o.append((np.stack([x,y],1),4.2,.22))
    cell(6,3,o,2)
    lm=cv2.GaussianBlur(L,(0,0),6)/np.maximum(cv2.GaussianBlur((A>.02).astype(np.float32),(0,0),6),1e-3); g=np.where(A>.3,L/np.maximum(A,.3),lm); g=np.clip(g*.42,0,1); rgb=np.stack([g,g*.97,g*.94],-1); im=(np.dstack([rgb,np.clip(A,0,1)])*255+.5).astype(np.uint8); Image.fromarray(im,'RGBA').save(H+'out/tex/c_isaac_c.png'); return im
class Cartes:
    def __init__(s): s.P=[];s.N=[];s.UV=[];s.K=[]
    def pose(s,p,n,d,l,w,cell,rg,courbe=.25,seg=2,tour=None,wc=1,ncurve=None):
        """une carte : racine p, normale n, direction d, longueur l, largeur w (m)"""
        d=d/np.linalg.norm(d); t=np.cross(d,n); tn=np.linalg.norm(t); t=t/tn if tn>1e-3 else np.array([1.,0,0]); a=rg.uniform(-1.2,1.2) if tour is None else tour; b=np.cross(t,d); t=t*np.cos(a)+b*np.sin(a); f=np.cross(t,d); f*=np.sign(f@n) if abs(f@n)>.05 else 1; g=np.array([0,-1.,0]); V=[]
        for i in range(seg+1):
            u=i/seg; c=p+d*l*u+g*courbe*l*u*u*.5; V.append((c-t*w/2,c+t*w/2,u))
        x0,y0=cell; x1=x0+wc; fl=rg.random()<.5; ua,ub=((x0+.01)/8,(x1-.01)/8); ua,ub=(ub,ua) if fl else (ua,ub); nn=n*.8+f*.35+d*.25; nn/=np.linalg.norm(nn)
        for i in range(seg):
            a0,a1,u0=V[i]; b0,b1,u1=V[i+1]; v0,v1=[(y0+1-.004-u*.99)/4 for u in(u0,u1)]
            for q,uv in((a0,(ua,v0)),(a1,(ub,v0)),(b1,(ub,v1)),(a0,(ua,v0)),(b1,(ub,v1)),(b0,(ua,v1))): s.P.append(q); s.UV.append(uv); s.N.append(nn); s.K.append(p)
def pose_tout(nom='c_isaac',n_barbe=4600,n_chev=3300):
    z=np.load('../isaac_tete.npz'); P,N,F,SL,mo,W=z['P'],z['N'],z['F'],z['S'],z['mo'],z['W']; rg=np.random.default_rng(3); T=F[(SL==0)]; vis=(V0[T][:,:,1].max(1)<20); T=T[vis]; tri=P[T]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; ear=z['ear']
    def tire(n,dens):
        """points sur la peau, tirés selon une densité (cm⁻²…)"""
        c=V0[T].mean(1); w=ar*np.maximum(dens(c),0)*(1-ear[T].max(1)); k=rg.choice(len(T),n,p=w/w.sum()); a,b=rg.random((2,n)); m=a+b>1; a[m],b[m]=1-a[m],1-b[m]; B=np.stack([1-a-b,a,b],1); f=lambda A:(A[T[k]]*B[...,None]).sum(1); nn=f(N); return f(P),nn/np.linalg.norm(nn,axis=1,keepdims=True),f(V0)
    C=Cartes(); bas=np.array([0,-1.,0]); D=lambda c:pe.barbe(c)
    # barbe : poils frisés isolés sur les bords, de plus en plus serrés vers le menton
    p,n,v=tire(n_barbe,lambda c:np.clip(D(c)[0],0,1)**1.1*(1+1.1*pe.ss(-5.2,-7,c[:,1])+.5*pe.ss(-4,-1,c[:,1]))); d0=D(v)[0]
    for i in range(len(p)):
        x,y,zz=v[i]; me=float(pe.ss(-4.8,-7.2,y)*pe.ss(4.5,8.5,zz)); joue=float(pe.ss(-3.8,.0,y)); l=(.0092+.0118*me-.0040*joue)*(.60+.40*min(1,d0[i]*1.3))*rg.uniform(.7,1.3); d=n[i]*(.75-.25*joue)+bas*(.45+.40*me+.05*joue)+np.array([0,0,-.10*joue])+rg.normal(0,.20+.30*joue,3); d+=n[i]*max(0,.18-d@n[i]); ep=rg.random()>d0[i]*1.05-.12; C.pose(p[i]-n[i]*.0006,n[i],d,l,l*rg.uniform(.55,.85),(int(rg.integers(0,8)),1 if ep else 0),rg,.30)
    # moustache : du centre vers les coins, puis vers le bas
    p,n,v=tire(1300,lambda c:np.maximum(D(c)[1],0)); m0=D(v)[1]
    for i in range(len(p)):
        x,y,zz=v[i]; s=np.sign(x) if abs(x)>.15 else rg.choice([-1,1]); a=min(1,abs(x)/3.); d=np.array([s*(.75-.35*a),-.55-.45*a,0])+n[i]*.28+rg.normal(0,.22,3); l=rg.uniform(.0050,.0080)*(.8+.35*a); C.pose(p[i]-n[i]*.0004,n[i],d,l,l*.62,(int(rg.integers(0,8)),1) if m0[i]<.5 or rg.random()<.75 else (int(rg.integers(0,3)),3),rg,.25,tour=rg.uniform(-.6,.6))
    p,n,v=tire(46,lambda c:np.maximum(D(c)[2],0))
    for i in range(len(p)): C.pose(p[i]-n[i]*.0004,n[i],bas+n[i]*.45+rg.normal(0,.2,3),rg.uniform(.004,.0065),.003,(int(rg.integers(3,6)),3),rg,.2)
    # sourcils : presque à plat, vers la tempe
    p,n,v=tire(620,lambda c:pe.sourcils(c)**1.8)
    for i in range(len(p)):
        x=v[i][0]; s=np.sign(x); a=min(1,max(0,(abs(x)-1.3)/3)); d=np.array([s*(.35+.6*a),.85-1.05*a,0]); d-=n[i]*(d@n[i]); d/=np.linalg.norm(d)+1e-6; d+=n[i]*.10+rg.normal(0,.08,3); C.pose(p[i]-n[i]*.0003,n[i],d,rg.uniform(.0045,.0066),.0026,(int(rg.integers(0,3)),3),rg,.05,tour=rg.uniform(-.25,.25))
    # cheveux : frisés courts, denses
    p,n,v=tire(n_chev,lambda c:pe.cheveux(c)*(1+1.1*(c[:,1]<9)*(np.abs(c[:,0])>3)+1.6*(c[:,1]<9)*(c[:,1]>3.2)*(c[:,2]>-2)+.7*(c[:,2]>1)*(c[:,1]>9))); h0=pe.cheveux(v)
    for i in range(len(p)):
        y=v[i][1]; pat=float(pe.ss(4.6,2.6,y)*(v[i][2]>-1.5)); nuq=float(pe.ss(1,-5,y)); l=(.017+.003*float(pe.ss(4.5,6.5,abs(v[i][0]))*pe.ss(5,7,y))-.009*pat-.006*nuq)*(.5+.5*h0[i])*rg.uniform(.8,1.15); d=n[i]+rg.normal(0,.33,3)+bas*.10; C.pose(p[i]-n[i]*.001,n[i],d,l,l*rg.uniform(.55,.8),(int(rg.integers(0,8)),2),rg,.12)
    # cils : les lames du modèle, dessinées poil par poil
    qs,ts=Q[25304:26384],VT[QT[25304:26384]]; f=jeu(z['X'],(0,1.684,.0985),0,1.01); PL=f(z['X']); e=np.concatenate([qs[:,[0,1]],qs[:,[1,2]],qs[:,[2,3]]]); from scipy.sparse.csgraph import connected_components as cc; from scipy.sparse import coo_matrix as cm; _,lab=cc(cm((np.ones(len(e)),(e[:,0],e[:,1])),(len(V0),)*2)); cils=[]
    for L in np.unique(lab[qs[:,0]]):
        k=lab[qs[:,0]]==L; q,t=qs[k],ts[k]; lo,hi=t.reshape(-1,2).min(0),t.reshape(-1,2).max(0); r=(t-lo)/(hi-lo); ce=(V0[OG] if V0[q].mean((0,1))[0]>0 else V0[OD]).mean(0); dd=np.linalg.norm(V0[q]-ce,axis=-1); ax=0; rac=r[...,0] if np.corrcoef(r[...,0].ravel(),dd.ravel())[0,1]>0 else 1-r[...,0]; cils.append((q,r[...,1],rac,V0[q].mean((0,1))[1]))
    Pq,Nq,Uq,Iq=[],[],[],[]
    moy={s:np.mean([c[3] for c in cils if (V0[c[0]].mean((0,1))[0]>0)==s]) for s in(True,False)}; cils=[c for c in cils if c[3]>moy[V0[c[0]].mean((0,1))[0]>0]][::1]; print('lames de cils',len(cils))
    for q,al,ra,yy in cils:
        for tr in((0,1,2),(0,2,3)):
            i=q[:,tr].reshape(-1); Iq.append(i); Pq.append(PL[i]); Uq.append(np.stack([(6.02+al[:,tr].reshape(-1)*1.96)/8,(3+1-.004-np.clip(ra[:,tr].reshape(-1),0,1)*.98)/4],1)); Nq.append(np.tile([0,.3,.95],(len(i),1)))
    ncil=sum(map(len,Iq)); PP,NN,UU,KK=map(np.array,(C.P,C.N,C.UV,C.K)); from scipy.spatial import cKDTree as KD
    vis8=np.unique(T); d,i=KD(P[vis8]).query(KK,k=3); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); mk=(mo[vis8][i]*w[...,None,None]).sum(1); wk=(W[vis8][i]*w[...,None]).sum(1)
    PP=np.concatenate([PP]+Pq); NN=np.concatenate([NN]+Nq); UU=np.concatenate([UU]+Uq); iq=np.concatenate(Iq); mk=np.concatenate([mk,mo[iq]]); wk=np.concatenate([wk,np.tile(np.eye(28)[5],(ncil,1))])
    # cils d'abord, puis cartes dans le désordre : les versions lointaines n'en gardent qu'une partie
    nc=(len(PP)-ncil)//12; o=rg.permutation(nc); ix=np.concatenate([np.arange(nc*12,len(PP)),(o[:,None]*12+np.arange(12)).reshape(-1)]); save_part_brut(nom,PP[ix],NN[ix],UU[ix],wk[ix],np.full(len(ix),8),mk[ix]); print('cartes',nc,'cils',ncil//3)
def save_part_brut(name,P,N,UV,W,S,mo):
    """comme save_part, mais garde l'ordre des triangles"""
    import json,struct; o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w[w<.01]=0; w/=w.sum(1,keepdims=True); K=np.concatenate([np.round(P*1e5),np.round(N*500),np.round(UV*16384)],1).astype(np.int64); _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); T=inv.reshape(-1,3); n=len(ix)
    h=json.dumps(dict(n=n,t=len(T),lod=[1],mo=8)).encode(); h+=b' '*(-len(h)%4)
    with open(H+'mo2/raw/'+name+'.bin','wb') as f:
        f.write(struct.pack('<I',len(h))+h)
        for a,t in((P[ix],'<f4'),(N[ix],'<f4'),(UV[ix],'<f4'),(w[ix],'<f4'),(o[ix],'<u4'),(S[ix],'<u4'),(np.zeros(n),'<f4'),(mo[ix],'<f4'),(T,'<u4')): f.write(np.ascontiguousarray(a).astype(t).tobytes())
    print(name,'sommets',n,'triangles',len(T))
if __name__=='__main__':
    if '-g' not in sys.argv:
        im=dessine(); a=im[...,3:]/255.; Image.fromarray((im[...,:3]*a*1.2+200*(1-a)).clip(0,255).astype(np.uint8)).resize((1024,1024)).save('../v/poils.jpg')
    pose_tout()
