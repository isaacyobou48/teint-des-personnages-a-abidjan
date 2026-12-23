import sys; sys.path.insert(0,'/tmp/claude-0/s/519352208513/scratchpad/hum/pym')
from corps import *
s16=Src('Male_Adult_16'); u=s16.c; print(s16.rgb.shape,'montre ?',((u[:,1]>.86)&(np.abs(u[:,0]-.5)<.16)).sum())
if 'voir' in sys.argv:
    im=Image.fromarray((s16.rgb*255).astype(np.uint8)).resize((1000,1000)); d=ImageDraw.Draw(im)
    for i in range(0,1000,100): d.line((i,0,i,1000),fill=(255,0,0)); d.line((0,i,1000,i),fill=(255,0,0)); d.text((i+2,2),str(i/1000),fill=(255,0,0)); d.text((2,i+2),str(i/1000),fill=(255,0,0))
    im.save(H+'v/isa/s16.jpg'); sys.exit()

def miroir(I,x0,y0,x1,y1,nor=0,fl=10):
    """remplace une zone par son symétrique (gauche ↔ droite), bords fondus"""
    n=I.shape[0]; M=I[:,::-1].copy()
    if nor: M[...,0]=1-M[...,0]
    yy,xx=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); e=.006; a=ss(x0-e,x0+e,xx)*(1-ss(x1-e,x1+e,xx))*ss(y0-e,y0+e,yy)*(1-ss(y1-e,y1+e,yy)); return I*(1-a[...,None])+M*a[...,None]
def haut16(s,c):
    c=dos(s,boite(c,.48,.415,.52,.450),.40,.525,.66,.76); return c
s16.rgb=miroir(s16.rgb,.752,.800,.985,.862); s16.nm=miroir(s16.nm,.752,.800,.985,.862,1); s17=Src('Male_Adult_17')
s16.sk|=(s16.c[:,1]>.79)&(s16.c[:,1]<.87)&(s16.c[:,0]>.75)&np.isin(s16.dom,['lowerarm','hand']); s16.S[(s16.c[:,1]>.79)&(s16.c[:,1]<.87)&(s16.c[:,0]>.75)]=1
montre=lambda s: (s.c[:,1]>.86)&(np.abs(s.c[:,0]-.5)<.16)&(s.S!=4)
torse=lambda s: (s.S!=4)&(s.S!=2)&~montre(s)
def jambe(s,c):
    """le jean délavé devient une toile unie : on garde les plis et les coutures, pas la décoloration ni les broderies"""
    n=c.shape[0]; l=lum(c); yy,xx=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); z=((xx<.305)|(xx>.695))&(yy<.455); w=nd.gaussian_filter(z.astype(float),24); lo=nd.gaussian_filter(np.where(z,l,0),24)/np.maximum(w,1e-3); fin=l-nd.gaussian_filter(l,3); moy=nd.gaussian_filter(l,3)-lo
    b=np.zeros((n,n)); 
    for x0 in(.055,.875): b=np.maximum(b,ss(x0-.01,x0,xx)*(1-ss(x0+.075,x0+.085,xx))*ss(.055,.062,yy)*(1-ss(.108,.114,yy)))
    q=np.clip(.55+moy*.9*(1-b)+fin*.35*(1-b),.12,1); return np.where(z[...,None],q[...,None],c)
def rgbf(s,c): return jambe(s,haut16(s,c)) if s is s16 else c
def gon(s,P):
    if s is s16: y=P[:,1]; return .004*(1-ss(.90,1.0,y))*(np.abs(P[:,0])<.22)*(s.S!=2).repeat(3)
    return np.zeros(len(P))
if __name__=='__main__':
    corps('isaac',gorge=1,srcs=[(s16,lambda s:(s.S!=4)&~montre(s)),(s17,pieds)],n=2048,rgbfix=rgbf,gonfle=gon)
    corps('tee',gorge=1,srcs=[(s16,lambda s:s.S!=4),(s17,pieds)],rgbfix=lambda s,c: dos(s,boite(c,.48,.415,.52,.450),.40,.525,.66,.76) if s is s16 else c,none=lambda s: montre(s) if s is s16 else np.zeros(len(s.T),bool))
