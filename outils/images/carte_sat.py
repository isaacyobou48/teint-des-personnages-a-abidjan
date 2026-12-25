"""Assemble les carreaux de carte_sat.js en une carte vue du ciel. usage : carte_sat.py dossier sortie.webp x0 z0 x1 z1 eaux.json"""
import sys, glob, os, numpy as np; from PIL import Image, ImageFilter; from scipy import ndimage as nd
D,O=sys.argv[1:3]; x0,z0,x1,z1=map(float,sys.argv[3:7]); T,S=160,1.5; W,H=round((x1-x0)*S),round((z1-z0)*S); rg=np.random.default_rng(5)
def bruit(s,a): return nd.zoom(rg.normal(0,1,(int(H/s)+3,int(W/s)+3)),s,order=3)[:H,:W]*a
L=[f for f in glob.glob(D+'/*.png')]; n=round(T*S); T0=[(f,)+tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in L]
A={f:np.asarray(Image.open(f).convert('RGB').resize((n,n),Image.LANCZOS)).astype(float) for f in L}
# coins assombris : moyenne radiale de tous les carreaux
m=np.mean([a.mean(2) for a in A.values()],0); yy,xx=np.mgrid[:n,:n]; r=np.hypot(xx-n/2,yy-n/2)/(n/2); k=np.polyfit(r.ravel()**2,m.ravel(),1); vig=np.polyval(k,r**2)/k[1]; vig=np.clip(vig,.5,1.2)[...,None]
out=np.zeros((H,W,3)); fait=np.zeros((H,W),bool)
for f,x,z in T0:
    a=A[f]/vig; X,Y=round(x*S),round(z*S); w,h=min(n,W-X),min(n,H-Y); out[Y:Y+h,X:X+w]=a[:h,:w]; fait[Y:Y+h,X:X+w]=True
import json; J=json.load(open(sys.argv[7])); terre_=np.zeros((H,W),bool)
def px(v,o,m): return int(np.clip(round((v-o)*S),0,m))
for a,b_,c,d in J['lands']+(J['zones'] if J.get('pads',1) else []): terre_[px(b_,z0,H):px(d,z0,H),px(a,x0,W):px(c,x0,W)]=True
if J.get('nord'): 
    for a,b_,c,d in J['nord']: terre_[px(b_,z0,H):px(d,z0,H),px(a,x0,W):px(c,x0,W)]=True
# côtes naturelles hors des parties photographiées : bords ondulés
sd=nd.distance_transform_edt(terre_)-nd.distance_transform_edt(~terre_); loin=np.clip(nd.distance_transform_edt(~fait)/60,0,1); terre_=(nd.gaussian_filter(sd,16)*loin+sd*(1-loin)+(bruit(130,30)+bruit(45,11)+bruit(14,3))*loin)>0
# campagne : même vert que les abords photographiés, avec des bosquets
auto=J.get('sol')=='auto'
if auto: # villes de l'intérieur : herbe calmée, puis même teinte autour des photos
    herbe=np.clip((out[...,1]-out[...,2]-24)/40,0,1)*fait*(out[...,0]<out[...,1]*1.12) if not J.get('sec') else np.clip((out[...,1]-out[...,2]-58)/22,0,1)*fait; y_=out.mean(2,keepdims=True); cible=np.stack([y_[...,0]*.86,y_[...,0]*.93,y_[...,0]*.50],2) if not J.get('sec') else np.stack([y_[...,0]*1.02,y_[...,0]*.90,y_[...,0]*.55],2); out=out*(1-.72*herbe[...,None])+cible*.72*herbe[...,None]
    bd=fait&(nd.distance_transform_edt(np.pad(fait,1,mode='edge'))[1:-1,1:-1]<40); sol=np.median(out[bd],0); print('sol',sol.round())
base=sol*.94 if auto else np.array(J.get('sol',[47,66,31]),float); T_=base*(1+(bruit(150,.13)+bruit(40,.07)+bruit(5,.05))[...,None]); d=bruit(150,1)+bruit(60,.5); sem=(rg.random((H,W))<np.clip((.0035+.010*(d>.2)+.016*(d>1))*(.22 if auto else 1),0,1)); 
def disque(r): y,x=np.mgrid[-r:r+1,-r:r+1]; return (x*x+y*y)<=r*r
om=nd.shift(nd.binary_dilation(sem,disque(4)).astype(float),(3,4),order=0)>.5; T_[om]*=.62
for r,k,o in ((4,.72,0),(2,1.12,-1)): q=nd.shift(nd.binary_dilation(sem,disque(r)).astype(float),(o,o),order=0)>.5; T_[q]=base*k*np.array([.95,1.06,.9])
fo=np.clip(nd.distance_transform_edt(np.pad(fait,1,mode='edge'))[1:-1,1:-1]/26,0,1); sombre=(out.max(2)<80)&(out[...,1]>=out[...,0]) if not auto else (np.abs(out-sol).max(2)<40); fo=np.where(sombre|~fait,fo,1.0)[...,None]; out=np.where(fait[...,None],out*fo+T_*(1-fo),T_)
# l'eau : tout ce qui n'est ni terre ni ouvrage, recoloré en lagune profonde
bleu=(out[...,2]>out[...,0]+18)&(out[...,2]>out[...,1]-4)&(np.abs(out-nd.uniform_filter(out,(9,9,1))).max(2)<14); lac=np.zeros((H,W),bool)
if auto: lb,nb=nd.label(nd.binary_opening(bleu,iterations=3)); ta=np.bincount(lb.ravel()); ta[0]=0; lac=(ta>2500)[lb]
eau=np.where(fait,bleu&~nd.binary_erosion(terre_,iterations=9)|lac,~terre_); eau=nd.binary_closing(eau,iterations=2)|eau
prof=np.clip(nd.distance_transform_edt(np.pad(eau,1,mode='edge'))[1:-1,1:-1]/110,0,1)[...,None]; mer=np.array([38,112,116])*(1-prof)+np.array([13,62,78])*prof; mer=mer*(1+(bruit(80,.05)+bruit(7,.018))[...,None]); al=nd.gaussian_filter(eau.astype(float),.9)[...,None]; out=out*(1-al)+mer*al
# végétation moins fluo, ville plus claire
g=out.mean(2,keepdims=True); vert=np.clip((out[...,1:2]-np.maximum(out[...,0:1],out[...,2:3])-4)/30,0,1); out=out*(1-vert*.0); out=g+(out-g)*(1-.42*vert); out*=(1-.10*vert)
prof=nd.distance_transform_edt(eau>.5); prof=np.clip(prof/70,0,1)[...,None]; mer=np.array([30,104,112])*(1-prof)+np.array([12,66,80])*prof; mer=mer+(bruit(60,5)+bruit(9,2.4))[...,None]
bleu=(out[...,2]>out[...,0]+6)&(eau>.02); al=np.where(bleu|(~fait&(eau>.5)),1.0,0.0); al=nd.gaussian_filter(al,.8)[...,None]; out=out*(1-al)+mer*al
out=np.clip(out,0,255); out=255*np.clip((out-6)/240,0,1)**.86; im=Image.fromarray(out.astype('uint8')).filter(ImageFilter.UnsharpMask(1.2,70,2)); im.save(O,quality=80,method=6); print(im.size,os.path.getsize(O)//1024,'Ko')
