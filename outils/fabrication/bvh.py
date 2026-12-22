import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import numpy as np, re, os
B=TRAVAIL+'/dl/bvh/'
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); z=np.zeros_like(a);o=np.ones_like(a)
    M={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax]
    return np.moveaxis(np.array(M),(0,1),(-2,-1))
_c={}
def load(n):
    if n in _c: return _c[n]
    L=open(B+n+'.bvh').read().split('\n'); names=[];par=[];off=[];ch=[];st=[];i=0;end=False
    while True:
        t=L[i].split();i+=1
        if not t: continue
        if t[0] in('ROOT','JOINT'): names.append(t[1]);par.append(st[-1] if st else -1);cur=len(names)-1
        elif t[0]=='End': cur=None
        elif t[0]=='{': st.append(cur)
        elif t[0]=='}': st.pop()
        elif t[0]=='OFFSET' and cur is not None: off.append([float(x) for x in t[1:4]])
        elif t[0]=='CHANNELS': ch.append(t[2:])
        elif t[0]=='MOTION': break
    nf=int(L[i].split()[1]);ft=float(L[i+1].split()[2]); D=np.array([[float(x) for x in l.split()] for l in L[i+2:i+2+nf] if l.strip()])
    # frame 0 is T-pose; resample to 30fps
    step=max(1,int(round((1/30)/ft))); D=np.concatenate([D[:1],D[1::step]])
    G=np.zeros((len(names),len(D),3,3));P=np.zeros((len(names),len(D),3));c=0
    for j in range(len(names)):
        R=np.tile(np.eye(3),(len(D),1,1)); T=np.tile(np.array(off[j]),(len(D),1))
        for k in ch[j]:
            x=D[:,c];c+=1
            if k.endswith('position'): T[:,'XYZ'.index(k[0])]=x+0*T[:,0] if par[j]<0 else x
            else: R=R@rot(k[0],np.radians(x))
        if par[j]<0: G[j]=R;P[j]=T
        else: G[j]=G[par[j]]@R; P[j]=P[par[j]]+(G[par[j]]@T[...,None])[...,0]
    _c[n]=(names,G,P); return _c[n]
MAP={'pelvis':'Hips','spine_01':'LowerBack','spine_02':'Spine','spine_03':'Spine1','neck_01':'Neck1','head':'Head'}
for s,S in(('l','Left'),('r','Right')): MAP.update({f'clavicle_{s}':S+'Shoulder',f'upperarm_{s}':S+'Arm',f'lowerarm_{s}':S+'ForeArm',f'hand_{s}':S+'Hand',f'thigh_{s}':S+'UpLeg',f'calf_{s}':S+'Leg',f'foot_{s}':S+'Foot',f'ball_{s}':S+'ToeBase'})
