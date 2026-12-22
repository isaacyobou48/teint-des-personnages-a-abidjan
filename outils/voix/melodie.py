"""mélodie : paliers par syllabe, peu de déclinaison, finale marquée ; et réglage de la taille de voix"""
import numpy as np,parselmouth as pm
from parselmouth.praat import call
from scipy.signal import resample_poly,butter,sosfilt
import scipy.ndimage as nd
from fractions import Fraction
SR=24000
def taille(a,k):
    """k<1 : voix plus grave et plus large (hauteur et timbre ensemble) ; la durée est compensée en amont"""
    f=Fraction(k).limit_denominator(60); return resample_poly(a,f.denominator,f.numerator)
def melodie(a,pal=.5,ecart=1.15,fin=None,bas=60,haut=420,demi=0):
    s=pm.Sound(a.astype(np.float64),SR); m=call(s,'To Manipulation',.01,bas,haut); t=call(m,'Extract pitch tier'); n=call(t,'Get number of points')
    if n<6: return a
    T=np.array([call(t,'Get time from index',i+1) for i in range(n)]); F=np.log2([call(t,'Get value at index',i+1) for i in range(n)])
    md=np.median(F); F=np.clip(F,md-.9,md+.9); F=nd.median_filter(F,3)
    it=s.to_intensity(minimum_pitch=80,time_step=.005); I=it.values[0]; X=it.xs(); I=nd.gaussian_filter1d(I,3); 
    mn=[i for i in range(2,len(I)-2) if I[i]<=I[i-1] and I[i]<I[i+1] and I[max(0,i-18):i+18].max()-I[i]>2.2]; B=np.concatenate([[0],X[mn],[len(a)/SR]]); lab=np.searchsorted(B,T)
    G=[]; g=0
    for i in range(n): g+=int(i>0 and T[i]-T[i-1]>.22); G.append(g)
    G=np.array(G); O=F.copy()
    for q in range(g+1):
        z=np.where(G==q)[0]
        if len(z)<4: continue
        tt=T[z]; c=np.polyfit(tt,F[z],1) if tt[-1]-tt[0]>.35 else [0,F[z].mean()]; pente=np.clip(c[0],-.6,.2)*(tt-tt.mean()); f=F[z]-.65*pente; mz=f.mean(); f=mz+(f-mz)*ecart
        for l in np.unique(lab[z]):
            k=lab[z]==l; f[k]=f[k]*(1-pal)+np.median(f[k])*pal
        O[z]=nd.gaussian_filter1d(f,1.0)
    if fin is not None:
        z=T>T[-1]-.20; w=np.clip((T[z]-(T[-1]-.20))/.20,0,1); O[z]+=fin/12*w
    O+=demi/12; call(t,'Remove points between',0,len(a)/SR+1)
    for x,f in zip(T,O): call(t,'Add point',float(x),float(2**f))
    call([t,m],'Replace pitch tier'); r=call(m,'Get resynthesis (overlap-add)').values[0]; return r.astype(np.float32)
def finition(a,crete=.89,rms=.115):
    a=a-a.mean(); a=sosfilt(butter(2,70,'hp',fs=SR,output='sos'),a); e=np.abs(a); th=.012; ix=np.where(nd.maximum_filter1d(e,480)>th)[0]
    if len(ix): a=a[max(0,ix[0]-480):ix[-1]+1400]
    env=np.sqrt(nd.uniform_filter1d(a**2,1200)+1e-9); act=env>.02; a=a*rms/np.sqrt((a[act]**2).mean() if act.any() else 1); env=np.sqrt(nd.uniform_filter1d(a**2,2400)+1e-9); g=np.where(env>.10,(env/.10)**-.35,1); a=a*g; a=np.tanh(a/crete*1.05)*crete; f=min(len(a)//2,240); a[:f]*=np.linspace(0,1,f); a[-f*3:]*=np.linspace(1,0,len(a[-f*3:])); return a.astype(np.float32)
