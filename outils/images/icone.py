import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as N
i=Image.open(DEPOT+'/babi-libre/img/titre.webp').convert('RGB').crop((0,0,800,500)); i=i.resize((1600,1000),Image.LANCZOS); a=np.asarray(i).astype(float)
lum=a.max(2); dark=lum<62
dark[860:,:]=False
or_=(a[...,0]>205)&(a[...,2]<95); or_[:,:560]=False; or_[:230]=False; or_[700:]=False
lab0,k=N.label(or_); z=np.bincount(lab0.ravel()); z[0]=0; or_=np.isin(lab0,np.where(z>1500)[0]); dark|=N.binary_dilation(or_,iterations=7)
lab,n=N.label(N.binary_dilation(dark,iterations=1)); c=np.bincount(lab[200:820,330:1200].ravel()); c[0]=0; m=lab==c.argmax()
m=N.binary_closing(m,iterations=9)&~(np.indices(m.shape)[1]<430)|m; m=N.binary_fill_holes(m); m=N.binary_opening(m,iterations=2); lab,n=N.label(m); s=N.sum(m,lab,range(1,n+1)); m=lab==(1+int(np.argmax(s)))
ys,xs=np.where(m); print(xs.min(),xs.max(),ys.min(),ys.max(),m.mean())
A=Image.fromarray((N.gaussian_filter(m.astype(float),1.1)*255).astype('uint8')); L=i.convert('RGBA'); L.putalpha(A); L=L.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); L.save(TRAVAIL+'/logo.png')
n=1024; Y=np.linspace(0,1,n)[:,None]; P=[(0,(74,44,140)),(.38,(190,78,150)),(.62,(255,138,70)),(.76,(255,190,92)),(1,(120,50,70))]
g=np.stack([np.interp(Y[:,0],[p[0] for p in P],[p[1][k] for p in P]) for k in range(3)],1)[:,None,:].repeat(n,1)
yy,xx=np.mgrid[0:n,0:n]; r=np.hypot(xx-n*.5,yy-n*.74)/n; g=g+np.exp(-(r/.30)**2)[...,None]*np.array([70,60,40]); B=Image.fromarray(g.clip(0,255).astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(B)
R=np.random.RandomState(4); x=0
while x<n:
    w=R.randint(34,78); h=R.randint(60,210)*(1.35 if 380<x<700 else 1); d.rectangle([x,n*.86-h,x+w,n],fill=(38,16,58)); 
    for wy in range(int(n*.86-h)+14,int(n*.86),22):
        for wx in range(x+8,x+w-10,16):
            if R.rand()<.33: d.rectangle([wx,wy,wx+6,wy+9],fill=(255,196,96))
    x+=w+R.randint(0,10)
d.rectangle([0,int(n*.86),n,n],fill=(24,10,42))

for k in range(9): X=R.randint(0,n-260); d.rectangle([X,int(n*.875)+k*14,X+R.randint(120,520),int(n*.875)+k*14+4],fill=(110,46,86))
def pose(im,W,cy):
    l=L.resize((W,int(W*L.height/L.width)),Image.LANCZOS); x=(n-W)//2; y=int(cy*n-l.height/2); sh=Image.new('RGBA',(n,n)); sh.paste((10,4,20,210),(x,y+12),l.getchannel('A')); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(l,(x,y)); return im
B=pose(B,960,.44)
def rond(im,marge,ray):
    k=n-2*marge; t=im.resize((k,k),Image.LANCZOS); M=Image.new('L',(k*2,k*2)); ImageDraw.Draw(M).rounded_rectangle([0,0,2*k-1,2*k-1],ray*2,fill=255); t.putalpha(M.resize((k,k),Image.LANCZOS)); o=Image.new('RGBA',(n,n)); o.alpha_composite(t,(marge,marge)); return o
D=DEPOT+'/babi-libre-app/icones/'
w=rond(B,8,150); w.save(D+'icone.png'); w.save(D+'icone.ico',sizes=[(s,s) for s in (16,24,32,48,64,128,256)])
q=rond(B,100,185); q.save(D+'icone.icns'); v=Image.new('RGB',(1400,620),(120,130,140)); v.paste(w.resize((600,600)),(10,10),w.resize((600,600))); v.paste(q.resize((500,500)),(640,60),q.resize((500,500)))
for k,s in enumerate((128,64,32)): v.paste(w.resize((s,s),Image.LANCZOS),(1200,60+k*160),w.resize((s,s),Image.LANCZOS))
v.save(TRAVAIL+'/ic.png')
