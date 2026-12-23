"""écart entre le texte voulu et le texte entendu, compté sur les sons et non sur l’orthographe (« quatre » / « cadres »)"""
import subprocess,re,functools
R=[('ɑ̃','A'),('ɔ̃','O'),('ɛ̃','I'),('œ̃','I'),('ɛ','e'),('ɔ','o'),('ɑ','a'),('œ','ø'),('ə',''),('ɲ','nj'),('ʁ','r'),('ɡ','g'),('ŋ','n')]
def nett(p):
    p=re.sub(r'\([a-z]+\)','',p)
    for a,b in R: p=p.replace(a,b)
    return re.sub(r'[^A-Za-zøʃʒɥ]','',p)
@functools.lru_cache(None)
def phon(t): return nett(subprocess.run(['espeak-ng','-q','-v','fr-fr','--ipa'],input=t.lower().replace('\n',' '),capture_output=True,text=True).stdout)
P=[set(x) for x in ('pb','td','kg','fv','sz','ʃʒ','eI','aA','oO','øe','øo','yi','yɥ','uo','wu','mn','jʒ','ij','øy')]
def cout(a,b): return 0 if a==b else .4 if {a,b} in P else 1
def lev(a,b):
    d=[j*.8 for j in range(len(b)+1)]
    for i,x in enumerate(a,1):
        p,d[0]=d[0],i*.8
        for j,y in enumerate(b,1): p,d[j]=d[j],min(d[j]+.8,d[j-1]+.8,p+cout(x,y))
    return d[-1]
def repli(x):
    """la reconnaissance tourne parfois en rond sur les phrases courtes : on garde un seul tour"""
    m=re.findall(r"[\w’'-]+",x.lower()); n=len(m)
    for i in range(n):
        for p in range(1,(n-i)//2+1):
            if n-i<3 and i: continue
            if all(m[q]==m[i+(q-i)%p] for q in range(i,n-1)) and m[i+(n-1-i)%p].startswith(m[-1]): return ' '.join(m[:i+p])
    return x
def ecart(t,x):
    a,b=phon(t),phon(x); c=lev(a,b)/max(1,len(a)); u,v=repli(t),repli(x)
    if u!=t or v!=x: a,b=phon(u),phon(v); c=min(c,.04+lev(a,b)/max(1,len(a)))
    return c
