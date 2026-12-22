import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""petit studio : instruments échantillonnés, percussions, basse 808, voix calées sur le rythme"""
import sys,re,base64,subprocess,os,glob,functools,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
import scipy.ndimage as nd
H=TRAVAIL+'/son/'; SR=44100
NN=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
@functools.lru_cache(None)
def _js(i): return dict(re.findall(r'"([A-G]b?\d)": ?"data:audio/mp3;base64,([^"]+)"',open(H+f'dl/gm/{i}.js').read()))
@functools.lru_cache(None)
def gm(i,m):
    k=NN[m%12]+str(m//12-1); f=H+f'notes/{i}_{m}.npy'
    if os.path.exists(f): return np.load(f)
    r=subprocess.run(['ffmpeg','-v','error','-i','-','-ac','2','-ar',str(SR),'-f','f32le','-'],input=base64.b64decode(_js(i)[k]),capture_output=True).stdout; a=np.frombuffer(r,np.float32).reshape(-1,2); e=np.abs(a).max(1); s=int(np.argmax(e>.02*e.max())); a=a[max(0,s-40):]; np.save(f,a); return a
@functools.lru_cache(None)
def wav(p):
    a,sr=sf.read(p,always_2d=True,dtype='float32'); a=a[:,:2] if a.shape[1]>1 else np.repeat(a,2,1)
    if sr!=SR: from math import gcd; g=gcd(sr,SR); a=resample_poly(a,SR//g,sr//g,axis=0)
    e=np.abs(a).max(1); s=int(np.argmax(e>.05*e.max())); a=a[max(0,s-30):]; return (a/np.abs(a).max()).astype(np.float32)
def perc(*pat):
    F=[f for p in pat for f in sorted(glob.glob(H+'dl/perc/'+p))]; assert F,pat; return [wav(f)[:SR*2] for f in F]
def pit(a,k): # change la hauteur d'une percussion
    n=int(len(a)/k); x=np.arange(n)*k; i=np.clip(x.astype(int),0,len(a)-2); f=(x-i)[:,None]; return a[i]*(1-f)+a[i+1]*f
rng=np.random.default_rng(4)
def filt(a,t,f,o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),a,axis=0)
def kick(f0=48,d=.42,cl=.35,pu=130):
    t=np.arange(int(d*SR))/SR; p=2*np.pi*(f0*t+pu/38*(1-np.exp(-t*38))); a=np.sin(p)*np.exp(-t*7.5)*np.minimum(1,(d-t)*30)+cl*rng.normal(0,1,len(t))*np.exp(-t*320); return np.repeat(np.tanh(a*1.5)[:,None],2,1).astype(np.float32)
def snare(f=185,d=.22,b=1.):
    t=np.arange(int(d*SR))/SR; n=filt(rng.normal(0,1,(len(t),2)),'hp',1500); a=n*np.exp(-t*20)[:,None]*.38*b+(np.sin(2*np.pi*f*t)*np.exp(-t*30)*.7)[:,None]; return np.tanh(a*1.4).astype(np.float32)
def hat(d=.045,o=0): t=np.arange(int((.28 if o else .09)*SR))/SR; return (filt(rng.normal(0,1,(len(t),2)),'hp',7500)*np.exp(-t/(.10 if o else d*.35))[:,None]*.32).astype(np.float32)
def b808(m,d,m2=None,sl=.09,dr=2.2):
    n=int((d+.05)*SR); t=np.arange(n)/SR; f=440*2**((m-69)/12)*np.ones(n)
    if m2 is not None: f2=440*2**((m2-69)/12); s=np.clip((t-(d-sl*1.8))/sl,0,1); f=f*(f2/f)**s
    p=2*np.pi*np.cumsum(f)/SR; e=np.minimum(1,t*300)*np.exp(-t*1.4)*np.clip((d+.05-t)*40,0,1); a=np.tanh((np.sin(p)+.12*np.sin(2*p))*dr)*e*.8; return np.repeat(a[:,None],2,1).astype(np.float32)
def logd(m,d=.5): # tambour « log drum »
    t=np.arange(int(d*SR))/SR; f=440*2**((m-69)/12); p=2*np.pi*(f*t+f*.10*(1-np.exp(-t*30))); a=np.tanh(np.sin(p+1.6*np.exp(-t*18)*np.sin(p*2))*2.0)*np.exp(-t*6.5)*np.minimum(1,(d-t)*40)*.7; return np.repeat(a[:,None],2,1).astype(np.float32)
class Piste:
    def __init__(s,bpm,mes,sw=0): s.bpm=bpm; s.d=60/bpm/4; s.n=int((mes*16*s.d+3.0)*SR); s.sw=sw; s.b={}; s.kk=[]
    def bus(s,k):
        if k not in s.b: s.b[k]=np.zeros((s.n,2),np.float32)
        return s.b[k]
    def t(s,pas): i=int(pas); return (pas+(s.sw if i%2 and pas==i else 0))*s.d
    def pose(s,k,a,pas,v=1.,pan=0,dt=0.):
        B=s.bus(k); i=int((s.t(pas)+dt)*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,s.n-i)]; B[i:i+len(a)]+=a*np.array([min(1,1-pan),min(1,1+pan)],np.float32)*v
    def note(s,k,i,m,pas,lg,v=1.,pan=0,dt=0.,rel=.08):
        a=gm(i,m); n=min(len(a),int(lg*s.d*SR+rel*SR)); a=a[:n].copy(); r=min(n,int(rel*SR)); a[-r:]*=np.linspace(1,0,r)[:,None]; s.pose(k,a,pas,v,pan,dt)
    def motif(s,k,S,pat,mes,v=1.,pan=0,hum=.004,vv=None):
        """pat : chaîne de 16 pas : x fort, o moyen, . rien"""
        L=S if isinstance(S,list) else [S]
        for j,c in enumerate(pat):
            if c in 'xo': s.pose(k,L[(mes*7+j)%len(L)],mes*16+j*16/len(pat),v*(1 if c=='x' else .55)*(1+rng.normal(0,.06)),pan,rng.normal(0,hum) if hum else 0)
    def mixe(s,g,duck=(),rv={},echo={},fin=2.5,lvl=.16):
        """g : volumes ; duck : bus creusés par la grosse caisse ; rv : départs vers la réverbération"""
        out=np.zeros((s.n,2),np.float32); env=np.ones(s.n,np.float32)
        for pas in s.kk:
            i=int(s.t(pas)*SR); m=int(.20*SR); e=1-.55*np.exp(-np.arange(m)/SR*13); env[i:i+m]=np.minimum(env[i:i+m],e[:max(0,s.n-i)])
        R=np.zeros((s.n,2),np.float32)
        for k,b in s.b.items():
            x=b*g.get(k,1.); x=x*env[:,None] if k in duck else x
            if k in echo: dl=int(echo[k][0]*s.d*SR); y=np.zeros_like(x); 
            if k in echo:
                for q in range(1,4): y[dl*q:]+=x[:-dl*q][:, ::(-1 if q%2 else 1)]*echo[k][1]**q
                x=x+filt(y,'hp',400).astype(np.float32)
            out+=x; 
            if k in rv: R+=x*rv[k]
        ir=np.random.default_rng(1).normal(0,1,(int(1.5*SR),2))*np.exp(-np.arange(int(1.5*SR))/SR*4.2)[:,None]; ir=filt(filt(ir,'lp',5200),'hp',300); ir/=np.sqrt((ir**2).sum(0)); out+=np.stack([fftconvolve(R[:,c],ir[:,c])[:s.n] for c in(0,1)],1).astype(np.float32)*.55
        out=filt(out,'hp',28); n=s.n-int((3.0-fin)*SR); out=out[:n]
        e=np.sqrt(nd.uniform_filter1d((out**2).mean(1),int(.35*SR))+1e-9); ref=np.percentile(e,80); out=out*lvl/ref; e=e*lvl/ref; gn=np.where(e>lvl*.8,(e/(lvl*.8))**-.35,1); out=out*nd.uniform_filter1d(gn,2000)[:,None]; out=np.tanh(out*1.25)/1.1; f=int(fin*SR); out[-f:]*=np.linspace(1,0,f)[:,None]**1.5; return out.astype(np.float32)
# ---------- voix ----------
import parselmouth as pm
from parselmouth.praat import call
def attaques(a,sr):
    s=pm.Sound(a.astype(np.float64),sr); it=s.to_intensity(minimum_pitch=100,time_step=.004); I=nd.gaussian_filter1d(it.values[0],2.2); X=it.xs(); D=np.gradient(I); mx=I.max(); on=[]
    for i in range(3,len(D)-3):
        if D[i]>=D[i-1] and D[i]>D[i+1] and D[i]>.35 and I[min(len(I)-1,i+8)]>mx-24:
            if not on or X[i]-on[-1]>.075: on.append(X[i])
    return on
def cale(a,sr,bpm,temps,grille=4,notes=None,gamme=None,fort=.85,serre=.94,oct=0,bas=65,haut=450):
    """a : voix 24 kHz ; étire la phrase sur `temps` temps, cale chaque syllabe sur la grille, accorde la hauteur"""
    e=np.abs(a); z=np.where(nd.maximum_filter1d(e,480)>.03*e.max())[0]; a=a[max(0,z[0]-200):z[-1]+400]; on=attaques(a,sr); T=len(a)/sr; bt=60/bpm; D=temps*bt*serre; g=bt/grille
    if len(on)<2: on=[0,T/2]
    k=D/(T-on[0]); src=on+[T]; tgt=[]; last=-1
    for o in on: q=max(last+1,int(round((o-on[0])*k/g))); tgt.append(q*g); last=q
    fin=max(tgt[-1]+g*1.2,min(D,(T-on[0])*k)); tgt.append(fin)
    if tgt[-2]>D: r=D/tgt[-1]; tgt=[x*r for x in tgt]
    s=pm.Sound(a.astype(np.float64),sr); m=call(s,'To Manipulation',.01,bas,haut); dt=call(m,'Extract duration tier'); eps=1e-4
    pts=[(0,1.)]
    for i in range(len(on)):
        f=np.clip((tgt[i+1]-tgt[i])/max(.03,src[i+1]-src[i]),.45,2.6); pts+=[(src[i]+eps,f),(src[i+1]-eps,f)]
    for x,f in pts: call(dt,'Add point',float(x),float(f))
    call([dt,m],'Replace duration tier')
    if notes is not None or gamme is not None:
        t=call(m,'Extract pitch tier'); n=call(t,'Get number of points'); X=np.array([call(t,'Get time from index',i+1) for i in range(n)]); F=np.array([call(t,'Get value at index',i+1) for i in range(n)]); M=69+12*np.log2(F/440); md=np.median(M); seg=np.searchsorted(np.array(on),X,side='right')-1; seg=np.maximum(seg,0); O=M.copy()
        for q in np.unique(seg):
            w=seg==q; c=np.median(M[w])
            if notes is not None: b=notes[min(q,len(notes)-1)]
            else: cand=np.array([p for p in range(30,90) if p%12 in gamme]); b=cand[np.argmin(np.abs(cand-(md+(c-md)*1.5)))]
            vib=.18*np.sin(2*np.pi*5.3*X[w])*np.clip((X[w]-X[w][0]-.18)*6,0,1); O[w]=(M[w]-c)*(1-fort)+b+vib
        O=nd.gaussian_filter1d(O,.9)+oct*12; call(t,'Remove points between',0,T+1)
        for x,p in zip(X,O): call(t,'Add point',float(x),float(440*2**((p-69)/12)))
        call([t,m],'Replace pitch tier')
    r=call(m,'Get resynthesis (overlap-add)').values[0].astype(np.float32); return r,on[0]
def voix(P_,k,pas,txt,qui,temps,v=1.,pan=0,**kw):
    from fabrique import parle
    global _V
    c=(txt,qui)
    if c not in _V: _V[c]=parle(qui,txt,brut=1)
    a,o=cale(_V[c],24000,P_.bpm,temps,**kw); a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.16; e=np.sqrt(nd.uniform_filter1d(a**2,1200)+1e-9); a=a*np.where(e>.12,(e/.12)**-.45,1); x=resample_poly(a,147,80); x=filt(x,'hp',110); x=x+.35*filt(x,'hp',3000); x=np.repeat(np.tanh(x*2.2)[:,None]*.5,2,1).astype(np.float32); P_.pose(k,x,pas,v,pan,-o); return x
_V={}
def ecrit(a,n): sf.write(H+f'mus/{n}.wav',a,SR); print(n,round(len(a)/SR,1),'s crête',round(float(np.abs(a).max()),2),'eff',round(float(np.sqrt((a**2).mean())),3),flush=True)
