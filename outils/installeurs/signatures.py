import sys,os,struct,hashlib,plistlib,base64
app=sys.argv[1]; ok=bad=0; mach=0
def cd_check(path):
    d=open(path,'rb').read(); m=struct.unpack('<I',d[:4])[0]
    if m!=0xfeedfacf: return None
    n=struct.unpack('<I',d[16:20])[0]; o=32; sig=None
    for _ in range(n):
        c,s=struct.unpack('<II',d[o:o+8])
        if c==0x1d: sig=struct.unpack('<II',d[o+8:o+16])
        o+=s
    if not sig: return 'SANS SIGNATURE'
    b=d[sig[0]:sig[0]+sig[1]]; _,_,k=struct.unpack('>III',b[:12]); r=[]
    B={}
    for i in range(k):
        t,off=struct.unpack('>II',b[12+8*i:20+8*i]); L=struct.unpack('>I',b[off+4:off+8])[0]; B[t]=b[off:off+L]
    for t in [x for x in B if x==0 or 0x1000<=x<0x1006]:
        c=B[t]; (_,_,ver,fl,ho,io,ns,nc,lim,hs,ht,pl,ps)=struct.unpack('>IIIIIIIIIBBBB',c[:40]); H={1:hashlib.sha1,2:hashlib.sha256}[ht]; P=1<<ps
        if lim!=sig[0]: r.append('limite')
        for i in range(nc):
            if H(d[i*P:min((i+1)*P,lim)]).digest()[:hs]!=c[ho+i*hs:ho+(i+1)*hs]: r.append(f'page {i}'); break
        root=None
        q=os.path.dirname(path)
        if q.endswith('/Contents/MacOS'): info,res=q[:-6]+'/Info.plist',q[:-6]+'/_CodeSignature/CodeResources'
        else: info,res=q+'/Resources/Info.plist',q+'/_CodeSignature/CodeResources'
        for slot,f in ((1,info),(3,res)):
            if slot<=ns:
                h=c[ho-slot*hs:ho-(slot-1)*hs]
                if h!=bytes(hs) and H(open(f,'rb').read()).digest()[:hs]!=h: r.append(f'slot {slot}')
                if h==bytes(hs) and os.path.exists(res) and (q.endswith('/Contents/MacOS')): r.append(f'slot {slot} vide')
    return r
for r,ds,fs in os.walk(app):
    for f in fs:
        p=os.path.join(r,f)
        if os.path.islink(p): continue
        with open(p,'rb') as h: x=h.read(4)
        if x==b'\xcf\xfa\xed\xfe':
            mach+=1; v=cd_check(p)
            if v: print('MAUVAIS',os.path.relpath(p,app),v); bad+=1
        if f=='CodeResources':
            base=os.path.dirname(os.path.dirname(p)); q=plistlib.load(open(p,'rb'))['files2']
            for k,v in q.items():
                t=os.path.join(base,k); v=v if isinstance(v,dict) else {'hash2':None}
                if 'symlink' in v: good=os.path.islink(t) and os.readlink(t)==v['symlink']
                elif 'cdhash' in v: good=os.path.exists(t)
                else: good=os.path.exists(t) and hashlib.sha256(open(t,'rb').read()).digest()==v.get('hash2')
                ok+=good; 
                if not good: bad+=1; print('SCEAU',k)
print('binaires',mach,'| fichiers scellés vérifiés',ok,'| erreurs',bad)
