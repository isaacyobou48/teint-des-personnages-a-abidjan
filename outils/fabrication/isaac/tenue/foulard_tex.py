"""tissu du foulard : satin bleu nuit, feuillages baroques, fleurs et chaînes dorées ; dessin original"""
from outils_isa import *
from PIL import ImageChops
n=2048; K=1; R=np.random.default_rng(11); pi=np.pi
OMB,OR,CL,TR=(92,52,16),(200,138,48),(240,200,128),(56,30,12)
im=Image.new('RGB',(n,n),(13,18,48)); ht=Image.new('L',(n,n),0); D=ImageDraw.Draw(im); DH=ImageDraw.Draw(ht)
def poly(P,c,o=None,w=0):
    P=np.asarray(P)
    for dx in(-n,0,n):
        for dy in(-n,0,n):
            Q=P+[dx,dy]
            if Q[:,0].max()<-40 or Q[:,0].min()>n+40 or Q[:,1].max()<-40 or Q[:,1].min()>n+40: continue
            q=[tuple(a) for a in Q]; D.polygon(q,fill=c); DH.polygon(q,fill=150 if c!=OMB else 90)
            if o: D.line(q+[q[0]],fill=o,width=w)
def trace(P,c,w,h=200):
    P=np.asarray(P)
    for dx in(-n,0,n):
        for dy in(-n,0,n):
            Q=P+[dx,dy]
            if Q[:,0].max()<-40 or Q[:,0].min()>n+40 or Q[:,1].max()<-40 or Q[:,1].min()>n+40: continue
            D.line([tuple(a) for a in Q],fill=c,width=int(w),joint='curve'); DH.line([tuple(a) for a in Q],fill=h,width=int(w),joint='curve')
def rot(P,a,c,s=1.): P=np.asarray(P,float)*s; k,q=np.cos(a),np.sin(a); return P@np.array([[k,q],[-q,k]])+c
def ruban(P,w0,w1):
    """volute : épaisseur variable, ombre, corps, lumière"""
    P=np.asarray(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.stack([-t[:,1],t[:,0]],1); w=np.linspace(w0,w1,len(P))[:,None]*(.55+.45*np.sin(np.linspace(.25,pi*.9,len(P))))[:,None]
    f=lambda a,b: np.concatenate([P+o*w*a,(P+o*w*b)[::-1]]); poly(f(1.35,-1.35),TR); poly(f(1,-1),OMB); poly(f(.95,-.45),OR); poly(f(.62,.05),CL)
def feuille(c,a,L,l,lob=5,cour=.5):
    """feuille d'acanthe : lobes de part et d'autre d'une nervure courbe"""
    s=np.linspace(0,1,40); ax=np.stack([s*L,np.sin(s*1.6)*cour*L*.35],1); t=np.gradient(ax,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.stack([-t[:,1],t[:,0]],1); e=l*np.sin(pi*np.clip(s*.93+.05,0,1))**.7*(.62+.38*np.abs(np.sin(s*pi*lob)))
    A=ax+o*e[:,None]; B=ax-o*e[:,None]; f=lambda k: np.concatenate([ax+o*e[:,None]*k,(ax-o*e[:,None]*k)[::-1]])
    poly(rot(f(1.16),a,c),TR); poly(rot(f(1.),a,c),OMB); poly(rot(f(.86),a,c),OR); poly(rot(np.concatenate([ax+o*e[:,None]*.62,(ax+o*e[:,None]*.12)[::-1]]),a,c),CL); trace(rot(ax[2:-2],a,c),TR,max(2,L*.018),60)
    for k in range(1,lob*2): q=s[int(k/(lob*2)*39)]; i=int(q*39); trace(rot([ax[i],ax[i]+o[i]*e[i]*.8+t[i]*l*.18],a,c),OMB,2,60); trace(rot([ax[i],ax[i]-o[i]*e[i]*.8+t[i]*l*.18],a,c),TR,2,60)
def volute(c,a,r,tours=1.55,sens=1,w=13,feu=True):
    th=np.linspace(0,tours*2*pi,110); q=r*(1-th/th[-1]*.88); P=np.stack([np.cos(th)*q,np.sin(th)*q*sens],1); 
    if feu:
        for k in(4,20,38,56): d=P[k+1]-P[k]; b=np.arctan2(d[1],d[0]); feuille(rot(P[k:k+1],a,c)[0],a+b-.75*sens,r*.62*(1-k/130),r*.17,4,.6*sens)
    ruban(rot(P,a,c),w,w*.35); e=rot(P[-1:],a,c)[0]; t=np.linspace(0,2*pi,18); poly(np.stack([np.cos(t),np.sin(t)],1)*w*1.25+e,TR); poly(np.stack([np.cos(t),np.sin(t)],1)*w*.95+e,OR); poly(np.stack([np.cos(t),np.sin(t)],1)*w*.4+e-[2,2],CL)
def fleur(c,r,k=8,a0=0.,rangs=3):
    for g in range(rangs):
        q=r*(1-.30*g); m=max(5,k-2-g)
        for i in range(m):
            a=a0+g*.35+i/m*2*pi; s=np.linspace(-1,1,17); L=q*(1-.16*np.abs(s)**3-.035*np.cos(s*7)); P=np.concatenate([[[0,0]],np.stack([L*np.cos(s*pi/m*1.12),L*np.sin(s*pi/m*1.12)],1)]); poly(rot(P*1.05,a,c),TR); poly(rot(P,a,c),[(206,150,80),(224,176,110),(240,206,152)][g]); 
            for z in(-.55,-.2,.2,.55): trace(rot([[q*.25,q*.25*z*.4],[q*.86*np.cos(z*pi/m),q*.86*np.sin(z*pi/m)]],a,c),(176,120,52),2,110)
    t=np.linspace(0,2*pi,24); poly(np.stack([np.cos(t),np.sin(t)],1)*r*.20+c,TR); poly(np.stack([np.cos(t),np.sin(t)],1)*r*.165+c,OR)
    for i in range(12): e=np.array([np.cos(i*.524),np.sin(i*.524)])*r*.11+c; D.ellipse([*(e-r*.022),*(e+r*.022)],fill=CL)
def chaine(P,pas=46,l=17,ep=7):
    P=np.asarray(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); m=max(2,int(round(L[-1]/pas))); s=(np.arange(m)+.5)/m*L[-1]; C=np.stack([np.interp(s,L,P[:,i]) for i in(0,1)],1); Tn=np.stack([np.interp(s,L,np.gradient(P[:,i],L)) for i in(0,1)],1); t=np.linspace(0,2*pi,28)
    for i in range(m):
        a=np.arctan2(Tn[i,1],Tn[i,0]); 
        E=lambda f,e: rot(np.stack([np.cos(t)*pas*.60*f,np.sin(t)*l*(e if i%2 else e*.55)],1),a,C[i]); trace(E(1,1),TR,ep+7,120); trace(E(1,1),OMB,ep+2,170); trace(E(1,1),OR,ep-1,210); q=E(1,1)[14:24]; trace(q,CL,max(2,ep*.45),255)
def medaillon(c,r):
    t=np.linspace(0,2*pi,60); f=lambda k: np.stack([np.cos(t),np.sin(t)],1)*r*k+c
    poly(f(1.0),TR); poly(f(.96),OR); poly(f(.84),TR); poly(f(.80),(20,26,62)); 
    for i in range(20): e=np.array([np.cos(i*pi/10),np.sin(i*pi/10)])*r*.90+c; D.ellipse([*(e-r*.045),*(e+r*.045)],fill=CL,outline=TR)
    fleur(c,r*.70,8,.2,3)
# composition répétable (la carte se raccorde) : deux chaînes, une guirlande, un médaillon
g=nd.gaussian_filter(R.random((n,n)),30,mode='wrap')
for y0,am in((150,20),(1174,20)): x=np.linspace(-40,n+40,300); chaine(np.stack([x,y0+am*np.sin(x/n*4*pi)],1)); chaine(np.stack([x,y0+66+am*np.sin(x/n*4*pi)],1),30,8,4)
for cx,cy,r,a,sg in((300,560,190,.4,1),(760,430,150,2.6,-1),(1240,600,200,-.5,-1),(1740,470,170,2.9,1),(260,1560,190,2.5,-1),(800,1700,180,-.4,1),(1330,1500,180,.7,-1),(1800,1720,185,2.4,1)): volute(np.array([cx,cy]),a,r,1.6,sg,15)
for cx,cy,L,a in((520,720,210,.9),(1010,740,190,2.4),(1490,790,210,.5),(1960,740,200,2.2),(540,1420,190,-1.0),(1080,1400,180,-2.2),(1560,1900,200,-.6),(60,1900,190,-2.4),(560,1960,180,-.5),(1050,1960,190,-2.7),(980,330,150,.3),(60,350,160,1.0),(1500,330,160,2.0)): feuille(np.array([cx,cy]),a,L,L*.27,5,.5); feuille(np.array([cx,cy]),a+2.5,L*.7,L*.19,4,-.5)
for cx,cy,r,k in((560,560,128,9),(1010,560,96,8),(1500,560,132,9),(1960,560,92,8),(530,1650,110,8),(1580,1650,130,9),(1330,1800,84,7),(40,1700,100,8)): fleur(np.array([cx,cy]),r,k,R.random()*3)
medaillon(np.array([1060,1640]),150)
# remplit les vides : le motif couvre le tissu comme un carré de soie baroque
def vide():
    o=np.asarray(ht)>0; o3=np.pad(o,300,mode='wrap'); d=nd.distance_transform_edt(~o3)[300:-300,300:-300]; return d
for tour in range(3):
    for q in range(34):
        if q%6==0: d=vide()
        y,x=np.unravel_index(np.argmax(d+R.random(d.shape)*8),d.shape); e=d[y,x]; c=np.array([x,y],float)
        if e<34: break
        a=R.random()*6.28; k=R.random()
        if e>105 and k<.75: volute(c,a,e*.62,1.5,R.choice([-1,1]),max(6,e*.075)); feuille(c+np.array([np.cos(a+2.4),np.sin(a+2.4)])*e*.55,a+2.4,e*.62,e*.17,5,.6)
        elif e>70 and k<.35: fleur(c,e*.80,8,a)
        elif e>55 and k<.8:
            for z in(0,2.2,4.1): feuille(c,a+z,e*.98,e*.27,4,.7)
        else:
            volute(c,a,e*.70,1.3,R.choice([-1,1]),max(4,e*.09),False); feuille(c,a+pi,e*.95,e*.24,3,.5)
        yy,xx=np.ogrid[:n,:n]; dx=np.abs(xx-x); dy=np.abs(yy-y); dx=np.minimum(dx,n-dx); dy=np.minimum(dy,n-dy); d=np.minimum(d,np.maximum(np.hypot(dx,dy)-e*.98,0))
im=im.resize((n,n)); A=np.asarray(im)/255.; hh=np.asarray(ht.filter(ImageFilter.GaussianBlur(2.2)))/255.*9
gr=nd.gaussian_filter(R.normal(size=(n,n)),.7,mode='wrap'); A=A*(1+.035*gr[...,None])*(1+.10*(nd.gaussian_filter(R.normal(size=(n,n)),60,mode='wrap')*60)[...,None].clip(-1,1)); w=np.sin((np.arange(n)[None]+np.arange(n)[:,None])*2*pi/4.)*.18
im.resize((1000,1000),Image.LANCZOS).save(H+'v/isa/tissu.jpg',quality=90); np.save('/tmp/claude-0/s/519352208513/scratchpad/hum/isa/tissu.npy',np.dstack([A,hh+w]).astype(np.float32))
