"""Carte en relief de la Côte d’Ivoire, dessinée par le code. Contour : Natural Earth (domaine public, paquet npm world-atlas).
usage : python3 carte_pays.py contour.json sortie.webp   (contour.json : anneaux [[lon, lat], …])"""
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
N=1100; SS=2; M=N*SS; K=json.load(open(sys.argv[1])); X0,X1,Y0,Y1=-9.05,-2.05,3.75,11.1; E=M/(Y1-Y0); OX=(M-(X1-X0)*E*.99)/2
px=lambda lo,la:((lo-X0)*E*.99+OX,(Y1-la)*E)
VI={'korhogo':(-5.63,9.46),'bouake':(-5.03,7.69),'man':(-7.55,7.41),'yakro':(-5.28,6.82),'abengourou':(-3.50,6.73),'abidjan':(-4.02,5.35),'sanpedro':(-6.64,4.75)}
im=Image.new('L',(M,M),0); d=ImageDraw.Draw(im)
for r in K: d.polygon([px(*p) for p in r],fill=255)
ma=np.asarray(im).astype(float)/255; yy,xx=np.mgrid[0:M,0:M]/M
rng=np.random.default_rng(7)
def bruit(f,s): 
    r=np.random.default_rng(s).random((f+3,f+3)); return nd.zoom(r,M/(f)*1.0,order=3)[:M,:M]
def fr(f,o,s): return sum(bruit(f*2**i,s+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
la=Y1-yy*M/E; lo=X0+(xx*M-OX)/(E*.99)
g=lambda a,b,sa,sb: np.exp(-((lo-a)/sa)**2-((la-b)/sb)**2)
h=.30*fr(6,6,3)+1.25*g(-7.7,7.55,.75,.75)*fr(16,5,11)**1.3+.55*g(-7.6,8.9,.9,1.1)*fr(14,5,21)+.30*g(-5.6,9.5,1.3,.8)*fr(18,4,31)+.32*g(-4.3,7.9,.9,.8)*fr(16,4,41)
bord=nd.distance_transform_edt(ma>.5)/E; h=h*(.35+.65*np.clip(bord/.5,0,1)); h=nd.gaussian_filter(h,SS*.8)
gy,gx=np.gradient(h*M*.055); nz=1/np.sqrt(gx**2+gy**2+1); lum=np.clip((gx*.55+gy*.62+.72)*nz,.36,1.55)
# couleurs : forêt au sud, savane dorée au nord
t=np.clip((la-6.9)/2.6+(fr(10,4,51)-.5)*.9,0,1)[...,None]; foret=np.array([.20,.46,.17]); verte=np.array([.44,.62,.24]); sav=np.array([.82,.70,.34])
c=np.where(t<.5,foret+(verte-foret)*t*2,verte+(sav-verte)*(t*2-1)); c=c*(.80+.40*fr(60,4,61))[...,None]
roc=np.clip((h-.55)/.35,0,1)[...,None]; c=c*(1-roc*.45)+np.array([.60,.52,.40])*roc*.45
c=c*lum[...,None]*1.08
# lacs de Kossou, de Buyo et d’Ayamé, fleuves
eau=Image.new('L',(M,M),0); e=ImageDraw.Draw(eau)
def lac(p,w):
    for a,b in zip(p,p[1:]): e.line([px(*a),px(*b)],fill=255,width=int(w*SS)); 
    for a in p: q=px(*a); r=w*SS*.62; e.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=255)
lac([(-5.47,7.03),(-5.52,7.25),(-5.60,7.45),(-5.55,7.62)],10); lac([(-5.60,7.45),(-5.72,7.55)],6); lac([(-7.02,6.25),(-6.98,6.5),(-7.06,6.75)],8); lac([(-3.16,5.62),(-3.12,5.85)],5)
def fleuve(p,w=1.6):
    q=np.array([px(*a) for a in p]); s=np.linspace(0,len(q)-1,140); x=nd.map_coordinates(q[:,0],[s],order=3,mode='nearest'); y=nd.map_coordinates(q[:,1],[s],order=3,mode='nearest'); j=np.cumsum(np.random.default_rng(5).normal(0,1.3,(2,140)),1); j-=np.linspace(j[:,0],j[:,-1],140).T; e.line([tuple(v) for v in np.stack([x+j[0]*SS,y+j[1]*SS],1)],fill=255,width=int(w*SS),joint='curve')
fleuve([(-5.47,7.03),(-5.3,6.4),(-4.85,5.9),(-5.02,5.14)]); fleuve([(-5.55,7.62),(-6.1,8.5),(-6.4,9.4),(-6.1,10.0)]); fleuve([(-7.02,6.25),(-6.5,5.6),(-6.09,4.95)]); fleuve([(-7.06,6.75),(-7.0,7.8),(-7.4,8.6)]); fleuve([(-3.73,5.2),(-3.7,6.2),(-4.1,7.2),(-4.5,8.4),(-4.2,9.6)]); fleuve([(-4.9,5.25),(-4.4,5.27),(-3.8,5.24),(-3.3,5.18)],3)
ea=nd.gaussian_filter(np.asarray(eau).astype(float)/255,SS*.6)[...,None]*ma[...,None]; c=c*(1-ea)+np.array([.20,.50,.66])*ea
# routes
ro=Image.new('L',(M,M),0); q=ImageDraw.Draw(ro); P=lambda n:px(*VI[n])
for L in [['abidjan','yakro','bouake','korhogo'],['yakro','man'],['abidjan','sanpedro','man'],['abidjan','abengourou','bouake']]:
    pts=[]
    for a,b in zip(L,L[1:]):
        a,b=np.array(P(a)),np.array(P(b)); n=np.array([-(b-a)[1],(b-a)[0]]); s=1 if (a[0]+b[1])%2>1 else -1
        for u in np.linspace(0,1,26): pts.append(tuple(a+(b-a)*u+n*.035*s*np.sin(u*np.pi)+n*.012*np.sin(u*np.pi*3)))
    q.line(pts,fill=255,width=int(3.4*SS),joint='curve')
r1=np.asarray(ro).astype(float)/255; rb=nd.grey_dilation(r1,size=(5,5))[...,None]*ma[...,None]; r1=r1[...,None]*ma[...,None]; c=c*(1-rb*.62)+np.array([.20,.12,.06])*rb*.62; c=c*(1-r1)+np.array([1,.90,.62])*r1
# mer, pays voisins, tranche du relief
mer=np.zeros((M,M,3))+np.array([.055,.20,.33]); mer=mer*(1.12-.5*np.hypot(xx-.5,yy-.55))[...,None]; vois=np.array([.135,.150,.165])*(.9+.35*fr(24,4,71))[...,None]
cote=np.interp(xx[0]*M,[px(-9.05,0)[0],px(-8.2,0)[0],px(-7.53,0)[0],px(-6.6,0)[0],px(-5.5,0)[0],px(-4.0,0)[0],px(-3.1,0)[0],px(-2.05,0)[0]],[px(0,4.95)[1],px(0,4.55)[1],px(0,4.36)[1],px(0,4.66)[1],px(0,5.09)[1],px(0,5.24)[1],px(0,5.12)[1],px(0,4.78)[1]]); terre=np.clip((cote[None]-yy*M)/(3*SS)+.5,0,1)[...,None]; dist=np.clip((yy*M-cote[None])/(60*SS),0,1)[...,None]
mer=mer*dist**.5+np.array([.14,.46,.55])*(1-dist**.5); fond=mer*(1-terre)+vois*terre
ep=26*SS; dess=np.zeros((M,M)); tr=np.zeros((M,M))
for i in range(0,ep,2): s=np.roll(ma,i,0); tr=np.where((s>.5)&(dess<.5),i/ep+.001,tr); dess=np.maximum(dess,s)
om=nd.gaussian_filter(np.roll(np.roll(dess,20*SS,0),12*SS,1),16*SS)[...,None]; fond=fond*(1-.62*om)
flanc=(np.array([.50,.31,.18])*(1-.55*tr[...,None]))*(.85+.3*bruit(160,81))[...,None]; ds=nd.gaussian_filter(dess,SS*.5)[...,None]; o=fond*(1-ds)+flanc*ds
m2=nd.gaussian_filter(ma,SS*.5)[...,None]; li=np.clip(1-bord*E/(3.2*SS),0,1)[...,None]*m2; o=o*(1-m2)+np.clip(c,0,1)*m2; o=o*(1-li*.75)+np.array([1,.95,.80])*li*.75
o=np.clip(o,0,1)**.92; out=Image.fromarray((o*255).astype('uint8')).resize((N,N),Image.LANCZOS); out.save(sys.argv[2],quality=84,method=6)
print({k:[round(px(*v)[0]/M*100,2),round(px(*v)[1]/M*100,2)] for k,v in VI.items()})
