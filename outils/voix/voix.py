import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""Voix ivoiriennes : phonèmes espeak -> règles d'accent -> Kokoro (styles mélangés)"""
import subprocess,json,re,os,numpy as np,onnxruntime as ort,functools,unicodedata
H=TRAVAIL+'/son/'; VOC=json.load(open(H+'dl/ko/kokoro_onnx/config.json'))['vocab']; VO=np.load(H+'dl/voices.bin'); _s=None
def ses(n=2):
    global _s
    if _s is None: o=ort.SessionOptions(); o.intra_op_num_threads=n; _s=ort.InferenceSession(H+'dl/k.onnx',o,providers=['CPUExecutionProvider'])
    return _s
V='aeiouyøœɛɔɑəɐ'; T='\u0303'
ELI={'l':'l','d':'d','m':'m','n':'n','s':'s','t':'t','j':'ʒ','c':'s','qu':'k'}
LEX=[(r'\b[Aa]ssieds-toi\b','asjetwa'),(r'\b[Aa]ssieds\b','asje'),(r'\bdos\b','do'),(r'\bfootball\b','futbol'),(r'\bparking\b','paːkiŋ'),(r'\brythme\b','ɾitm'),(r'\bpuzzle\b','pœzl'),(r'\bpick-up\b','pikœp'),(r'\btee-shirts?\b','tiʃœːt'),(r'\bcoud\b','ku'),(r'\bmatchs?\b','matʃ'),(r'\bCash\b','kaʃ'),(r'\bcash\b','kaʃ'),(r'\bwax\b','waks'),(r'\bWax\b','waks'),(r'\bYaya\b','jaja'),(r'\bCity\b','siti'),(r'\bInch.Allah\b','inʃala'),(r'\bshowroom\b','ʃoɾum'),(r'\bsmoking\b','smokiŋ'),(r'\bWhatsApp\b','watsap'),(r'\bAude Sika\b','od sika'),(r'\bAude\b','od'),(r'\bEli Taki\b','eli taki'),(r'\bEli\b','eli'),(r'\bAuchan\b','oʃɑ̃'),(r'\bCap Sud\b','kap syd'),(r'\bhigh-tech\b','aj tɛk'),(r'\bAnyama\b','anjama'),(r'\bSongon\b','sɔ̃ɡɔ̃'),(r'\bEbimpé\b','ebɛ̃pe'),(r'\bCenter\b','sɛntɛː'),(r'\bBabi\b','babi'),(r'\bAbidjan\b','abidʒɑ̃'),(r'\bYopougon\b','jopuɡɔ̃'),(r'\bYop\b','jɔp'),(r'\bTreichville\b','tɾɛʃvil'),(r'\bCocody\b','kokodi'),(r'\bAdjamé\b','adʒame'),(r'\bKoumassi\b','kumasi'),(r'\bMarcory\b','maɾkoɾi'),(r'\bAttécoubé\b','atekube'),(r'\bAbobo\b','abobo'),(r'\bBingerville\b','bɛ̃ʒeɾvil'),(r'\bBouët\b','bue'),(r'\bBanco\b','bɑ̃ko'),(r'\bBouaké\b','bwake'),(r'\bInch’Allah\b','inʃala'),(r'\bAttiéké\b','atjeke'),(r'\battiéké\b','atjeke'),(r'\bgbaka(s?)\b','ɡbaka'),(r'\bGbaka(s?)\b','ɡbaka'),(r'\bAkwaba\b','akwaba'),(r'\bakwaba\b','akwaba'),(r'\bYobou\b','jobu'),(r'\bkôrô\b','koɾo'),(r'\bdjossi\b','dʒosi'),(r'\bgaous?\b','ɡau'),(r'\bfoye\b','foj'),(r'\bwari\b','waɾi'),(r'\bZède\b','zɛd'),(r'\bCèneteure\b','sɛntœːɾ'),(r'\bscouteure\b','skutœːɾ'),(r'\bdile\b','dil'),(r'\bSiporex\b','sipoɾɛks'),(r'\bN’Zué\b','nzwe'),(r'\bgarba\b','ɡaɾba'),(r'\balloco\b','aloko'),(r'\bAlloco\b','aloko'),(r'\bnouchi\b','nuʃi'),(r'\bNouchi\b','nuʃi'),(r'\bwôrô-wôrô\b','woɾowoɾo'),(r'\bfoutou\b','futu'),(r'\bkpakpato\b','kpakpato'),(r'\bBabiBuzz\b','babi bœz'),(r'\bBuzzeurs\b','bœzœːɾ'),(r'\bBuzz\b','bœz'),(r'\bgo\b','ɡo'),(r'\bZadi\b','zadi'),(r'\bAïcha\b','aiʃa'),(r'\bDago\b','daɡo'),(r'\bMoussa\b','musa'),(r'\bBig Sam\b','biɡ sam'),(r'\bGarba\b','ɡaɾba'),(r'\bbiama\b','bjama'),(r'\bzouglou\b','zuɡlu'),(r'\bdèh\b','dɛ'),(r'\bkèh\b','kɛ'),(r'\bô\b','oː'),(r'\bwalaï\b','walaj'),(r'\bWalaï\b','walaj'),(r'\bchoco\b','ʃoko'),(r'\byako\b','jako'),(r'\bYako\b','jako'),(r'\bFCFA\b','fɾɑ̃')]
@functools.lru_cache(9999)
def esp(t): return re.sub(r'\([a-z-]+\)','',subprocess.run(['espeak-ng','-v','fr-fr','--ipa','-q','--',t],capture_output=True,text=True).stdout.strip().replace('\n',' '))
def nombres(t): return re.sub(r'(\d)[ \u00a0\u202f](\d{3})',r'\1\2',t)
def syll(w):
    """découpe grossière en syllabes : indices de noyaux"""
    return [m.start() for m in re.finditer('['+V+']'+T+'?ː?',w)]
def accent(w,pop):
    w=w.replace('ˈ','').replace('ˌ','').replace('-','').replace('g','ɡ').replace('ʀ','ʁ'); w=unicodedata.normalize('NFD',w).replace('c\u0327','ç')
    w=w.replace('ə','ø' if pop<.5 else 'e'); o=''
    for i,c in enumerate(w):
        if c=='ʁ':
            p=w[i-1] if i else ' '; n=w[i+1] if i+1<len(w) else ' '
            if n in V or n in 'jwɥ': o+='ɾ'                      # r roulé, un seul battement
            elif p in V or p==T: o+=('ː' if pop>.35 or n!=' ' else 'ɾ') if p!='ː' else ''   # r de fin de syllabe : s'efface, la voyelle s'allonge
            else: o+='ɾ'
        else: o+=c
    if pop>.6: o=re.sub('ɥ','w',o)
    o=re.sub('ɛ(?=$|[^'+T+'ː]['+V+'])',lambda m:'e' if pop>.5 else 'ɛ',o); return o
def phon(t,pop=.4):
    t=nombres(t).replace('’','’').replace('«','').replace('»','').replace('…','...'); R=[]
    for part in re.split(r'([,.;:!?]+)',t):
        if not part.strip(): continue
        if re.fullmatch(r'[,.;:!?]+',part): R.append('…' if '..' in part else '!' if '!' in part else '?' if '?' in part else ',' if part[0] in ',;:' else '.'); continue
        mk={}
        def rep(m,ph): k='zq%sx'%chr(97+len(mk)); mk[k]=ph; return ' §'+ph.replace(' ','_')+'§ '
        s=part
        for a,b in LEX: s=re.sub(r'((?:\b[ldmnstjcLDMNSTJC]|\b[Qq]u)’)?'+a,lambda m,b=b: rep(m,ELI.get((m[1] or '')[:-1].lower(),'')+b),s)
        ws=[]
        for q in s.split('§') if '§' in s else [s]:
            pass
        out=''; bits=re.split(r'(§[^§]+§)',s)
        for b in bits:
            if b.startswith('§'): out+=' '+unicodedata.normalize('NFD',b[1:-1].replace('_',' '))+' '
            elif b.strip(): out+=' '+' '.join(accent(w,pop) for w in esp(b.strip()).split())+' '
        W=out.split()
        # rythme syllabique : accent léger sur la dernière syllabe de chaque mot plein, fort en fin de groupe
        for i,w in enumerate(W):
            ns=syll(w)
            if not ns: continue
            if i==len(W)-1: k=ns[-1]; W[i]=w[:k]+'ˈ'+w[k:]
            elif len(ns)>1: k=ns[-1]; W[i]=w[:k]+'ˌ'+w[k:]
        R.append(' '.join(W))
    o=''
    for r in R: o+=r if r in '…!?,.' else (' ' if o else '')+r
    return o.strip()
def style(mix,n):
    """mix : {'t':{voix:poids}, 'p':{voix:poids}} — timbre (0-128) et prosodie (128-256)"""
    f=lambda d: sum(VO[k][n]*w for k,w in d.items())/sum(d.values()); a=f(mix['t']).copy(); a[:,128:]=f(mix['p'])[:,128:]; return a.astype(np.float32)
def dire(t,mix,pop=.4,vit=1.0,ph=None):
    p=ph or phon(t,pop); ids=[VOC[c] for c in p if c in VOC]; perdu=[c for c in p if c not in VOC]
    if perdu: print('hors vocabulaire',set(perdu),t[:40])
    x=np.array([[0,*ids,0]],np.int64); s=ses(); nm=[i.name for i in s.get_inputs()]; d={nm[0]:x,'style':style(mix,min(len(ids),509)),'speed':np.array([vit],np.float32)}
    return s.run(None,d)[0].reshape(-1)
