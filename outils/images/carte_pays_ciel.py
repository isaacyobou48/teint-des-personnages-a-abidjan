"""La Côte d’Ivoire vue du ciel (large), dessinée par le code ; même repère que carte_pays.py. Contour : Natural Earth (domaine public).
usage : python3 carte_pays_ciel.py contour.json sortie.webp"""
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
N=1100; H=N; W=2*N; K=json.load(open(sys.argv[1])); X0,X1,Y0,Y1=-9.05,-2.05,3.75,11.1; E=N/(Y1-Y0); OX=(N-(X1-X0)*E*.99)/2+N/2
px=lambda lo,la:((lo-X0)*E*.99+OX,(Y1-la)*E)
VI={'korhogo':(-5.63,9.46),'bouake':(-5.03,7.69),'man':(-7.55,7.41),'yakro':(-5.28,6.82),'abengourou':(-3.50,6.73),'abidjan':(-4.02,5.35),'sanpedro':(-6.64,4.75)}
yy,xx=np.mgrid[0:H,0:W].astype(float); la=Y1-yy/E; lo=X0+(xx-OX)/(E*.99)
def bruit(s,g):
    r=np.random.default_rng(g).normal(0,1,(int(H/s)+4,int(W/s)+4)); return nd.zoom(r,s,order=3)[:H,:W]
def fr(s,o,g,p=.55): return sum(bruit(s/2**i,g+i)*p**i for i in range(o))/sum(p**i for i in range(o))
im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im)
for r in K: d.polygon([(a*2,b*2) for a,b in (px(*p) for p in r)],fill=255)
ma=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float)/255
g=lambda a,b,sa,sb: np.exp(-((lo-a)/sa)**2-((la-b)/sb)**2)
mont=1.2*g(-7.8,7.5,.8,.7)+.9*g(-9.3,8.4,1.6,1.4)+.4*g(-7.6,9.0,.8,1)+.05; h=mont*(np.abs(fr(46,6,3,.6))*1.6)+.10*fr(16,3,9)
gy,gx=np.gradient(nd.gaussian_filter(h,.8)*8); lum=np.clip(1+(gx*.5+gy*.6),.62,1.35)
# forêt dense au sud-ouest, mosaïque de cultures au centre, savane au nord
t=np.clip((la-6.7)/2.9+fr(120,5,51)*.17,0,1)[...,None]; P=[(0,(38,64,30)),(.35,(66,86,42)),(.62,(112,112,62)),(.85,(150,132,82)),(1,(166,146,96))]; c=np.zeros((H,W,3))
for (a,ca),(b,cb) in zip(P,P[1:]): m=np.clip((t-a)/(b-a),0,1); c=np.where(t>=a,np.array(ca)*(1-m)+np.array(cb)*m,c)
sombre=np.clip(g(-7.2,5.75,.55,.45)*1.5+g(-3.1,9.2,.6,.6)*.7,0,1)[...,None]; c=c*(1-.38*sombre)+np.array([24,50,24])*.38*sombre
par=(fr(9,3,61,.7)*.13+fr(34,4,71)*.13+fr(3,2,81)*.10)[...,None]; c=c*(1+par); clair=np.clip(fr(26,4,91)-.55,0,1)[...,None]; c=c+clair*np.array([46,34,20])
c*=lum[...,None]
# eau
def masque(f,k=3):
    e=Image.new('L',(W*k,H*k),0); f(ImageDraw.Draw(e),k); return np.asarray(e.resize((W,H),Image.LANCZOS)).astype(float)/255
def courbe(p,g,a=3): q=np.array([px(*v) for v in p]); s=np.linspace(0,len(q)-1,60*len(q)); x=nd.map_coordinates(q[:,0],[s],order=3,mode='nearest'); y=nd.map_coordinates(q[:,1],[s],order=3,mode='nearest'); j=nd.gaussian_filter1d(np.random.default_rng(g).normal(0,1,(2,len(s))),4,axis=1)*a*2; return x+j[0],y+j[1]
def fleuves(d,k):
    for i,(p,w) in enumerate([([(-5.47,7.03),(-5.3,6.4),(-4.85,5.9),(-5.02,5.14)],2),([(-5.55,7.62),(-6.1,8.5),(-6.4,9.4),(-6.1,10.0),(-6.3,11.2)],1.3),([(-7.02,6.25),(-6.5,5.6),(-6.09,4.95)],2),([(-7.06,6.75),(-7.0,7.8),(-7.4,8.6)],1.2),([(-3.73,5.2),(-3.7,6.2),(-4.1,7.2),(-4.5,8.4),(-4.2,9.6),(-4.4,11.2)],1.8),([(-7.53,4.36),(-7.6,5.3),(-8.3,6.3),(-8.5,7.5)],1.6),([(-2.7,9.5),(-2.5,8.3),(-2.1,7.8),(-1.2,7.9)],1.6)]):
        x,y=courbe(p,i+3); d.line([(a*k,b*k) for a,b in zip(x,y)],fill=255,width=int(w*k),joint='curve')
def lacs(d,k):
    rg=np.random.default_rng(4)
    for p,w,n in [([(-5.47,7.03),(-5.52,7.25),(-5.60,7.45),(-5.55,7.62)],8,90),([(-5.60,7.45),(-5.75,7.56),(-5.8,7.75)],4,50),([(-7.02,6.25),(-6.98,6.5),(-7.06,6.75),(-6.95,6.9)],6,80),([(-3.16,5.62),(-3.12,5.85)],4,30),([(-1.6,7.9),(-1.2,8.1)],7,40)]:
        x,y=courbe(p,5,2)
        for i in rg.integers(0,len(x),n*2): r=w*rg.uniform(.25,1); a,b=x[i]+rg.normal(0,w*.55),y[i]+rg.normal(0,w*.35); d.ellipse([(a-r)*k,(b-r*.7)*k,(a+r)*k,(b+r*.7)*k],fill=255)
def lagunes(d,k):
    for p,w in [([(-5.25,5.24),(-4.8,5.27),(-4.3,5.30),(-3.95,5.29),(-3.7,5.27),(-3.3,5.17),(-3.0,5.15)],4.5)]: x,y=courbe(p,8,1.6); d.line([(a*k,b*k) for a,b in zip(x,y)],fill=255,width=int(w*k),joint='curve')
fl,lk,lg=masque(fleuves),masque(lacs),masque(lagunes)
for m,co in ((fl*.75,(52,82,84)),(lk,(28,66,86)),(lg,(38,92,104))): c=c*(1-m[...,None])+np.array(co)*m[...,None]
# routes et villes
def routes(d,k):
    for L in [['abidjan','yakro','bouake','korhogo'],['yakro','man'],['abidjan','sanpedro','man'],['abidjan','abengourou','bouake']]:
        for a,b in zip(L,L[1:]):
            a,b=np.array(px(*VI[a])),np.array(px(*VI[b])); n=np.array([-(b-a)[1],(b-a)[0]]); s=1 if int(a[0]+b[1])%2 else -1; d.line([tuple((a+(b-a)*u+n*.035*s*np.sin(u*np.pi)+n*.010*np.sin(u*np.pi*4))*k) for u in np.linspace(0,1,60)],fill=255,width=int(1.5*k),joint='curve')
ro=masque(routes)[...,None]*.8; c=c*(1-ro)+np.array([206,188,150])*ro
for n,(a,b) in VI.items():
    X,Y=px(a,b); r={'abidjan':17,'bouake':9,'yakro':8}.get(n,6); m=np.exp(-(((xx-X)/r)**2+((yy-Y)/(r*.75))**2)*1.2)*np.clip(1+fr(5,2,int(X))*.55,0,1.4); m=np.clip(m,0,.8)[...,None]*(1-lg[...,None]); c=c*(1-m)+np.array([176,164,148])*m
# océan : trait de côte prolongé chez les voisins
co=[(-13.2,8.6),(-12.3,7.5),(-11.4,6.9),(-10.8,6.3),(-10,5.8),(-9.05,5.0),(-8.2,4.55),(-7.53,4.36),(-6.6,4.66),(-5.5,5.09),(-4.0,5.24),(-3.1,5.10),(-2.05,4.74),(-1.5,5.0),(-.6,5.25),(.4,5.7),(1.3,6.1),(2.4,6.35)]
q=np.array([px(*v) for v in co]); cy=np.interp(xx[0],q[:,0],q[:,1])+nd.gaussian_filter1d(np.random.default_rng(2).normal(0,1,W),5)*3; dd=yy-cy[None]; 
bas=np.asarray(nd.maximum_filter1d((ma>.5).astype(float)*yy,1,axis=0)).max(0); bas=np.where(bas>0,bas,cy); dans=(ma>.5).any(0); cy=np.where(dans&(np.abs(bas-cy)<30)&(xx[0]<px(-2.95,0)[0]),bas,cy); cy=nd.median_filter(cy,5); dd=yy-cy[None]; mer=np.clip(dd/1.4+.5,0,1)[...,None]
pr=np.clip(dd/34,0,1)[...,None]**.7; oc=np.array([44,118,128])*(1-pr)+np.array([16,54,84])*pr; oc=oc*(1+(fr(60,4,14)*.05+fr(7,2,15)*.02)[...,None])-np.clip(dd/420,0,1)[...,None]*np.array([6,18,26]); pl=np.exp(-((dd-1)/1.6)**2)[...,None]*.55; c=c*(1-mer)+oc*mer; c=c*(1-pl)+np.array([222,206,166])*pl
# le pays ressort, les voisins sont plus sombres ; frontière claire
m=ma[...,None]; terre=1-mer; c=c*np.where(terre>.5,.60+.40*m,1)*1.0; g_=c.mean(2,keepdims=True); c=np.where(terre>.5,c*(.45+.55*m)+g_*(.55-.55*m),c)
bo=np.clip(1.6-np.abs(nd.distance_transform_edt(ma>.5)-nd.distance_transform_edt(ma<=.5)),0,1)[...,None]*np.where(dd[...,None]>-7,0,.85); c=c*(1-bo)+np.array([255,236,180])*bo
# nuages légers sur la mer et les bords
c=255*np.clip((c-4)/236,0,1)**.95
out=Image.fromarray(np.clip(c,0,255).astype('uint8')).filter(ImageFilter.UnsharpMask(1,60,1)); out.save(sys.argv[2],quality=82,method=6); print(out.size)
