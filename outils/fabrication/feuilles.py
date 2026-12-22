import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
# feuillages photographiés (CC0) : bouquets de feuilles et palme, ajoutés en bas de l'atlas des panneaux
import json, math, numpy as np
from PIL import Image, ImageFilter
D=TRAVAIL+'/tex_src/dl/'; P=TRAVAIL+'/pipe/'; R=np.random.default_rng(7)
def decoupe(f,seuil=28):
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int); from scipy import ndimage as nd
    m=nd.binary_opening(a.max(2)>seuil,iterations=2); L,n=nd.label(m); o=[]
    for i,s in enumerate(nd.find_objects(L)):
        z=L[s]==i+1
        if z.sum()<9000: continue
        q=np.dstack([a[s],nd.gaussian_filter(nd.binary_erosion(z,iterations=2).astype(float),1)*255]).astype('uint8'); o.append(Image.fromarray(q,'RGBA'))
    return o
F=decoupe(D+'island_tree_01_leaves_diff_2k.jpg'); J=decoupe(D+'jacaranda_tree_leaves_diff_2k.jpg'); print(len(F),[f.size for f in F],[j.size for j in J])
def teinte(im,k,g=(1,1,1)): a=np.asarray(im).astype(float); a[...,:3]*=np.array(g)*k; return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGBA')
def colle(C,im,x,y): C.alpha_composite(im,(int(x-im.width/2),int(y-im.height/2))) if 0<=int(x-im.width/2)<=C.width-im.width and 0<=int(y-im.height/2)<=C.height-im.height else None
def bouquet(n,N=1024,esp=0):
    C=Image.new('RGBA',(N,N))
    for i in range(n):
        t=i/n; r=N*.40*math.sqrt(R.random())*(1-.12*t); a=R.random()*6.283; x,y=N/2+math.cos(a)*r,N/2+math.sin(a)*r*.94
        f=F[R.integers(len(F))]; L=N*R.uniform(.13,.19); s=L/f.height; f=f.resize((max(3,int(f.width*s*R.uniform(.7,1.05))),int(L)),1); g=R.uniform(.62,.80)*(.42+.68*t)*R.uniform(.85,1.15); f=teinte(f,g*1.18,(R.uniform(.70,.95),1.0,R.uniform(.62,.9)))
        colle(C,f.rotate(-math.degrees(a)-90+R.uniform(-55,55),expand=True,resample=2),x,y)
    return C
def jaca(n,N=1024):
    C=Image.new('RGBA',(N,N))
    for i in range(n):
        t=i/n; a=R.random()*6.283; f=J[R.integers(len(J))]; L=N*R.uniform(.44,.58); s=L/max(f.size); f=f.resize((int(f.width*s),int(f.height*s)),1); r=N*.20*math.sqrt(R.random()); f=teinte(f,(.45+.65*t)*.92,(.80,1.0,.72)); colle(C,f.rotate(R.uniform(0,360),expand=True,resample=2),N/2+math.cos(a)*r,N/2+math.sin(a)*r)
    return C
def palme(W=1536,H=512):
    k=2; C=Image.new('RGBA',(W*k,H*k)); base=[np.asarray(f) for f in F]
    def foliole(L,w,g,col):
        b=base[R.integers(len(base))]; h,ww=b.shape[:2]; st=b[int(h*.25):int(h*.7),int(ww*.32):int(ww*.68)]; st=np.asarray(Image.fromarray(st).resize((int(w),int(L)),1)).astype(float); y=np.linspace(0,1,st.shape[0])[:,None]; x=np.abs(np.linspace(-1,1,st.shape[1]))[None]; lar=np.clip(np.minimum(y*9+.25,(1-y)**.62*1.12),0,1); st[...,3]=np.clip((lar-x)*w*.5,0,1)*255; pli=1-.28*(np.linspace(-1,1,st.shape[1])[None]>0)-.25*(x<.12); bout=np.clip((y-.86)*7,0,1)*R.uniform(0,1); st[...,:3]=st[...,:3]*(g*pli)[...,None]*col; st[...,:3]=st[...,:3]*(1-bout[...,None])+np.array([150,120,62])*bout[...,None]*g; return Image.fromarray(np.clip(st,0,255).astype('uint8'),'RGBA')
    n=74
    for i in range(n*2):
        j=i//2; t=(j+.5)/n; side=1 if i%2 else -1; x=(.035+.93*t)*W*k; L=H*k*.5*(.45+.62*math.sin(math.pi*min(1,t*.86+.14))**.8)*R.uniform(.92,1.06)*(1-.18*t); an=math.radians(64-34*t+R.uniform(-4,4)); f=foliole(L,H*k*.030*R.uniform(.85,1.15),R.uniform(.68,.98)*(.88 if side>0 else 1.0),np.array([.80,.98,.62])); q=f.rotate(math.degrees(an)*(1 if side>0 else -1)+(0 if side>0 else 180),expand=True,resample=2)
        dx,dy=math.sin(an)*L/2,math.cos(an)*L/2*side; colle(C,q,min(x+dx,W*k-q.width/2-1),H*k/2+dy*.96)
    rib=np.zeros((H*k,W*k,4)); xs=np.arange(W*k); e=np.clip(9-6.5*xs/(W*k),2,9); yy=np.abs(np.arange(H*k)-H*k/2)[:,None]; m=(yy<e[None])&(xs[None]>4)&(xs[None]<W*k*.975); rib[m]=[128,138,74,255]; C.alpha_composite(Image.fromarray(rib.astype('uint8'),'RGBA')); return C.resize((W,H),1)
def deborde(im):   # couleur étalée sous la transparence, pour des bords propres
    a=np.asarray(im).astype(float); c,al=a[...,:3].copy(),a[...,3:]/255; w=(al>.5).astype(float); c*=w; tot=c.copy(); ww=w.copy()
    from scipy import ndimage as nd
    for s in (2,6,20): 
        b=np.stack([nd.gaussian_filter(c[...,i],s) for i in range(3)],-1); q=nd.gaussian_filter(w[...,0],s)[...,None]; z=(ww<.5)&(q>.004); tot=np.where(z,b/np.maximum(q,1e-4),tot); ww=np.where(z,1,ww)
    v=ww>.5; tot=np.where(v,tot,np.array([70,84,38])); return Image.fromarray(np.dstack([np.clip(tot,0,255),a[...,3]]).astype('uint8'),'RGBA')
B=[bouquet(120),bouquet(95),jaca(17)]; pl=palme(); base=Image.open(P+'signs0.webp').convert('RGBA'); d=json.load(open(P+'signs0.json')); W0,H0=base.size; H1=4096; C=Image.new('RGBA',(W0,H1)); C.paste(base,(0,0)); q=H0/H1
for k,r in d.items(): r[1]*=q; r[3]*=q
x=4
def pose(im,nom,w,h):
    global x; C.paste(deborde(im).resize((w,h),1),(x,H0+8)); d[nom]=[x/W0,(H0+8)/H1,w/W0,h/H1,w/h]; x+=w+10
pose(B[0],'bush',640,640); pose(B[1],'bush2',640,640); pose(B[2],'bush3',640,640); pose(pl,'palm',1536,512)
C.save(DEPOT+'/babi-libre/assets/signs.webp',quality=90,method=4,exact=True); json.dump(d,open(DEPOT+'/babi-libre/assets/signs.json','w'))
v=Image.new('RGB',(W0,690),(150,175,205)); c=C.crop((0,H0,W0,H1)); v.paste(c,(0,0),c); v.resize((2048,345),1).save(TRAVAIL+'/it/feuilles.jpg',quality=90)
