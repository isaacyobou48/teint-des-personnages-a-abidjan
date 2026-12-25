"""jetons -> son : rend, coupe la fin inutile, vérifie à l’oreille (reconnaissance vocale), note. usage : sons.py i n essai"""
import os; os.environ.setdefault('FILS','1'); os.environ['ONEDNN_PRIMITIVE_CACHE_CAPACITY']='60'; import ctypes; rend_memoire=lambda: ctypes.CDLL('libc.so.6').malloc_trim(0)
from modele import *; from textev import *; from voix75 import VX; import juge as J,scipy.ndimage as nd,json; from melodie import finition; O=J.O; torch.set_num_threads(int(os.environ['FILS']))
from chatterbox.models.s3gen import S3Gen; import perth
from silences import fini
from phon import ecart,phon,repli
i,n,A=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); PAS=int(os.environ.get('PASCFM',5)); SR=24000; OUT=S+'son/vx2/'; import sherpa_onnx; J.r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=O.D+'encoder.int8.onnx',decoder=O.D+'decoder.int8.onnx',tokens=O.D+'tokens.txt',language='fr',task='transcribe',num_threads=1,tail_paddings=100)
G=S3Gen(); G.load_state_dict(torch.load(H+'chat/s3gen.pt',map_location='cpu',weights_only=True),strict=False); G.eval(); type(G).device=property(lambda s:torch.device('cpu')); G.tokenizer=None; G.speaker_encoder=None; import gc; gc.collect(); rend_memoire(); W=perth.PerthImplicitWatermarker(); C={}
def cond(v):
    if v not in C: C[v]=torch.load(f'refs75/{v}.pt',weights_only=False)[1]
    return C[v]
@torch.inference_mode()
def rend(s,v):
    q=X.drop_invalid_tokens(torch.tensor(s,dtype=torch.long))
    with torch.autocast('cpu',dtype=torch.bfloat16): m=G.flow_inference(q,ref_dict=cond(v),n_cfm_timesteps=PAS,finalize=True)
    w,_=G.hift_inference(m.float(),None); w[:,:len(G.trim_fade)]*=G.trim_fade; return w.squeeze(0).numpy()
from num2words import num2words
def mots(x): x=re.sub(r'(\d)[ .,](\d{3})\b',r'\1\2',x); return re.sub(r'\d+',lambda m:num2words(int(m[0]),lang='fr'),x)
def ec(a): return mots(O.ecoute(J.r,J.a16(np.concatenate([np.zeros(2400,np.float32),a,np.zeros(4800,np.float32)]),SR),16000))
def coupe(a,t):
    """la voix continue parfois après la phrase : on garde le plus court début qui dit tout le texte"""
    h=240; e=np.sqrt(nd.uniform_filter1d(a.astype(np.float64)**2,480)+1e-12)[::h]; r=np.percentile(e,95); act=e>max(r*.035,.0035); i0=max(0,np.argmax(act)-3); act[:i0]=False
    ends=[]; j=0; N=len(act)
    while j<N:
        if act[j]:
            k=j
            while k<N and act[k:k+16].any(): k+=1
            ends.append(k); j=k
        else: j+=1
    if not ends: return a,1.,''
    att=(.066*len(t)+.1)*100+i0; mn=.034*len(t)*100+i0; cand=[k for k in ends if k>=mn] or [ends[-1]]; best=None; vus={}; vus_x={}
    def voit(k):
        nonlocal best
        if k in vus: return vus[k]
        b=a[i0*h:min(len(a),(k+4)*h)]; x=ec(b); x=x if repli(t)!=t else repli(x); c=ecart(t,x); vus[k]=c; vus_x[k]=x
        if best is None or c<best[1]-.02 or (c<=best[1]+.02 and len(b)<len(best[0])): best=(b,c,x)
        return c
    j=min(range(len(cand)),key=lambda j:abs(cand[j]-att)); n0=max(1,len(phon(t)))
    for _ in range(4):
        c=voit(cand[j]); r=len(phon(vus_x[cand[j]]))/n0; d=0
        if c<=.08: d=-1 if j and cand[j]>att*1.25 else 0   # une fin plus courte dit-elle déjà tout ?
        elif r<.88: d=1
        elif r>1.1: d=-1
        if not d or not 0<=j+d<len(cand) or cand[j+d] in vus: break
        j+=d
    return best
EV={}
def evo(v):
    if v not in EV: y,sr=sf.read(f'refs75/{v}.wav'); EV[v]=J.emb(J.a16(y,sr))
    return EV[v]
os.makedirs('pris',exist_ok=True)
for q,f in enumerate(sorted(f for f in os.listdir('jt') if f.endswith(f'.{A}.npy'))):
    k=f.split('.')[0]
    if os.path.exists(OUT+f'{k}.{A}.json'): continue
    try: os.close(os.open(f'pris/{k}.{A}',os.O_CREAT|os.O_EXCL))   # chaque phrase n’est prise que par un seul ouvrier
    except FileExistsError: continue
    v,t0=L[k]; t=dit(t0); s=np.load('jt/'+f).tolist(); s=next((s[:m-5] for m in range(12,len(s)+1) if fini(s[:m],len(t))),s)
    try:
        a=rend(s,v) if len(s)>8 else np.zeros(2400,np.float32); b,c,x=coupe(a,t); d=len(b)/SR; b=finition(b.astype(np.float32)); w_=J.emb(J.a16(b,SR)) if d>.4 else None; z=float(w_@J.em) if d>.4 else 0; y=float(w_@evo(v)) if d>.4 else 0; sf.write(OUT+f'{k}.{A}.wav',W.apply_watermark(b,sample_rate=SR),SR); json.dump({'c':round(c,3),'d':round(d,2),'v':round(d/max(1,len(t)),3),'z':round(z,2),'y':round(y,2),'f':round(float(O.f0(b,SR)[0])),'x':x,'t':t,'p':v},open(OUT+f'{k}.{A}.json','w'),ensure_ascii=False)
        rend_memoire()
        if int(open('/proc/self/statm').read().split()[1])*4096>3.75e9: sys.exit(7)   # mémoire trop grosse : l’ouvrier se relance
    except Exception as ex: print('ERR',k,v,t[:40],repr(ex)[:200],flush=True)
print('FINI',i,flush=True)
