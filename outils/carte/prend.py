# extrait d’Overture (OpenStreetMap et autres) pour un rectangle. prend.py type x0 y0 x1 y1 sortie colonnes
import sys, io, requests, pyarrow.parquet as pq, pyarrow as pa, time
from concurrent.futures import ThreadPoolExecutor as TP
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
ty,x0,y0,x1,y1,out,cols=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6],sys.argv[7].split(',')
import threading; loc=threading.local()
def get(u,a,b):
    s=getattr(loc,'s',None) or requests.Session(); loc.s=s
    for t in range(5):
        try:
            r=s.get(u,headers={'Range':f'bytes={a}-{b}'},timeout=60); r.raise_for_status(); return r.content
        except Exception as e:
            if t==4: raise
            time.sleep(1+t)
class F(io.RawIOBase):
    def __init__(s,u,n): s.u,s.n,s.p,s.c=u,n,0,None
    def readable(s): return True
    def seekable(s): return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def tell(s): return s.p
    def read(s,k=-1):
        if k<0: k=s.n-s.p
        k=min(k,s.n-s.p)
        if k<=0: return b''
        if s.c and s.c[0]<=s.p and s.p+k<=s.c[0]+len(s.c[1]): d=s.c[1][s.p-s.c[0]:s.p-s.c[0]+k]
        else:
            m=max(k,1<<16); a=s.p if s.p+m<=s.n else max(0,s.n-m); c=get(s.u,a,min(s.n,a+m)-1); s.c=(a,c); d=c[s.p-a:s.p-a+k]
        s.p+=len(d); return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
def pied(l):
    k,n=l.split(); n=int(n); u=B+k; t=get(u,n-(1<<20),n-1); m=int.from_bytes(t[-8:-4],'little')
    if m+8>len(t): t=get(u,n-m-8,n-1)
    md=pq.read_metadata(pa.BufferReader(t)); names=[md.schema.column(i).path for i in range(md.num_columns)]; I=[names.index('bbox.'+q) for q in ('xmin','xmax','ymin','ymax')]; ok=[]
    for g in range(md.num_row_groups):
        st=[md.row_group(g).column(i).statistics for i in I]
        if st[0].min<=x1 and st[1].max>=x0 and st[2].min<=y1 and st[3].max>=y0: ok.append(g)
    return u,n,md,ok
t0=time.time()
with TP(24) as p: R=[r for r in p.map(pied,open(ty+'.lst').read().split('\n')) if r[3]]
print('groupes',sum(len(r[3]) for r in R),'fichiers',len(R),round(time.time()-t0),'s',flush=True)
def lit(a):
    u,n,md,g=a; f=pq.ParquetFile(F(u,n),metadata=md); t=f.read_row_group(g,columns=cols+['bbox'],use_threads=False); b=t.column('bbox').combine_chunks()
    import pyarrow.compute as pc; q=lambda k: pc.struct_field(b,k)
    return t.filter(pc.and_(pc.and_(pc.less_equal(q('xmin'),x1),pc.greater_equal(q('xmax'),x0)),pc.and_(pc.less_equal(q('ymin'),y1),pc.greater_equal(q('ymax'),y0))))
with TP(2) as p: T=pa.concat_tables(list(p.map(lit,[(u,n,md,g) for u,n,md,G in R for g in G])))
pq.write_table(T,out); print(out,T.num_rows,round(time.time()-t0),'s')
