import numpy as np,glob,os,re
D='/tmp/claude-0/s/519352208513/scratchpad/ict/kit/FaceXModel/'
def obj(f,faces=False):
    V=[];VT=[];F=[];M=[];G=[];g=''
    for l in open(f):
        if l[:2]=='v ': V.append([float(a) for a in l.split()[1:4]])
        elif faces and l[:3]=='vt ': VT.append([float(a) for a in l.split()[1:3]])
        elif faces and l[:2] in('g ','o ','us'): g=l.strip()
        elif faces and l[:2]=='f ': F.append([[int(x or 0)-1 for x in (a.split('/')+['0','0'])[:2]] for a in l.split()[1:]]); G.append(g)
    return (np.array(V,np.float32),np.array(VT,np.float32),F,G) if faces else np.array(V,np.float32)
if __name__=='__main__':
    V,VT,F,G=obj(D+'generic_neutral_mesh.obj',True); print(V.shape,VT.shape,len(F),{len(f) for f in F},V.min(0),V.max(0))
    u,c=np.unique(G,return_counts=True); print(list(zip(u,c)))
    ids=[obj(f)-V for f in sorted(glob.glob(D+'identity*.obj'))]; ex={os.path.basename(f)[:-4]:obj(f)-V for f in sorted(glob.glob(D+'*.obj')) if 'identity' not in f and 'generic' not in f}
    Q=np.array([[a for a,_ in (f if len(f)==4 else f+[f[2]])] for f in F],np.int32); QT=np.array([[b for _,b in (f if len(f)==4 else f+[f[2]])] for f in F],np.int32)
    np.savez('../ict.npz',V=V,VT=VT,Q=Q,QT=QT,G=np.array(G),I=np.stack(ids),E=np.stack(list(ex.values())),EN=np.array(list(ex))); print(len(ids),len(ex))
