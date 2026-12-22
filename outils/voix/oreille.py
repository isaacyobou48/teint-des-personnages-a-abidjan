import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import sherpa_onnx,numpy as np,re,unicodedata
D=TRAVAIL+'/son/dl/sherpa-onnx-whisper-small/small-'
def rec(n=2): return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='fr',task='transcribe',num_threads=n,tail_paddings=-1)
def ecoute(r,a,sr=24000): s=r.create_stream(); s.set_option('max_tokens_per_second','14'); s.accept_waveform(sr,a.astype(np.float32)); r.decode_stream(s); return s.result.text.strip()
def norm(t): t=unicodedata.normalize('NFD',t.lower().replace('’',"'").replace("'",' ')); t=''.join(c for c in t if not unicodedata.combining(c)); return re.sub(r'[^a-z0-9 ]',' ',t).split()
def cer(a,b):
    a=''.join(norm(a)); b=''.join(norm(b)); p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]/max(1,len(a))
def f0(a,sr=24000):
    out=[]; n=1200
    for i in range(0,len(a)-n*2,600):
        x=a[i:i+n*2]*np.hanning(n*2)
        if np.sqrt((x**2).mean())<.02: continue
        c=np.fft.irfft(np.abs(np.fft.rfft(x,8192))**2); k=np.arange(sr//400,sr//65); j=k[np.argmax(c[k])]
        if c[j]>.35*c[0]: out.append(sr/j)
    return (np.median(out),np.percentile(out,10),np.percentile(out,90)) if out else (0,0,0)
