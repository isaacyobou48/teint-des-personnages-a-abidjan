import numpy as np
from numba import njit,prange
@njit(cache=True)
def _r(uv,T,A,H,W,out,m):
    k=A.shape[1]
    for t in range(len(T)):
        i,j,l=T[t]; x0,y0=uv[i]; x1,y1=uv[j]; x2,y2=uv[l]; det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(det)<1e-12: continue
        a=max(0,int(np.floor(min(x0,x1,x2)-.5))); b=min(W-1,int(np.ceil(max(x0,x1,x2)))); c=max(0,int(np.floor(min(y0,y1,y2)-.5))); d=min(H-1,int(np.ceil(max(y0,y1,y2))))
        for y in range(c,d+1):
            for x in range(a,b+1):
                px=x+.5-x0; py=y+.5-y0; u=(px*(y2-y0)-py*(x2-x0))/det; v=(py*(x1-x0)-px*(y1-y0))/det
                if u>=-1e-3 and v>=-1e-3 and u+v<=1.001:
                    w=1-u-v; m[y,x]=1
                    for q in range(k): out[y,x,q]=A[i,q]*w+A[j,q]*u+A[l,q]*v
def raster(uv,T,A,H,W=None):
    """attributs de sommets → image ; uv en pixels"""
    W=W or H; o=np.zeros((H,W,A.shape[1]),np.float32); m=np.zeros((H,W),np.uint8); _r(np.asarray(uv,np.float64),np.asarray(T,np.int64),np.asarray(A,np.float32),H,W,o,m); return o,m>0
@njit(cache=True)
def _h(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffffff)/16777215.
@njit(parallel=True,cache=True)
def bruit(P,f,s):
    """bruit de valeur 3D, −1..1"""
    H,W=P.shape[:2]; o=np.zeros((H,W),np.float32)
    for y in prange(H):
        for x in range(W):
            a=P[y,x,0]*f+100.3; b=P[y,x,1]*f+100.7; c=P[y,x,2]*f+100.1; i=int(np.floor(a)); j=int(np.floor(b)); k=int(np.floor(c)); u=a-i; v=b-j; w=c-k; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); r=0.
            for di in range(2):
                for dj in range(2):
                    for dk in range(2): r+=_h(i+di,j+dj,k+dk,s)*(u if di else 1-u)*(v if dj else 1-v)*(w if dk else 1-w)
            o[y,x]=r*2-1
    return o
def fbm(P,f,s,n=4): 
    r=0; a=1; t=0
    for i in range(n): r=r+a*bruit(P,f*2**i,s+i*7); t+=a; a*=.5
    return r/t*1.6
@njit(parallel=True,cache=True)
def cellules(P,f,s):
    """bruit cellulaire : distance aux deux germes les plus proches (F1, F2)"""
    H,W=P.shape[:2]; o=np.zeros((H,W,2),np.float32)
    for y in prange(H):
        for x in range(W):
            a=P[y,x,0]*f+100.; b=P[y,x,1]*f+100.; c=P[y,x,2]*f+100.; i=int(np.floor(a)); j=int(np.floor(b)); k=int(np.floor(c)); d1=9.; d2=9.
            for di in range(-1,2):
                for dj in range(-1,2):
                    for dk in range(-1,2):
                        I,J,K=i+di,j+dj,k+dk; q=(I+_h(I,J,K,s)-a)**2+(J+_h(I,J,K,s+1)-b)**2+(K+_h(I,J,K,s+2)-c)**2
                        if q<d1: d2=d1; d1=q
                        elif q<d2: d2=q
            o[y,x,0]=np.sqrt(d1); o[y,x,1]=np.sqrt(d2)
    return o
