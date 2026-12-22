import numpy as np, json
import bvh
from bvh import MAP, load
JN=json.load(open('joints.json')); BD=json.load(open('bones.json')); BONES=BD['bones'];PAR=BD['par'];BI={b:i for i,b in enumerate(BONES)}
CH={'pelvis':'spine_01','spine_01':'spine_02','spine_02':'spine_03','spine_03':'neck_01','neck_01':'head'}
for s in 'lr': CH.update({f'upperarm_{s}':f'lowerarm_{s}',f'lowerarm_{s}':f'hand_{s}',f'hand_{s}':f'fingA_{s}',f'fingA_{s}':f'fingB_{s}',f'thigh_{s}':f'calf_{s}',f'calf_{s}':f'foot_{s}',f'foot_{s}':f'ball_{s}'})
nz=lambda v:v/np.linalg.norm(v)
def fr(d,u):
    d=nz(d);u=nz(u-d*(u@d));return np.stack([d,u,np.cross(d,u)],1)
def aa(ax,a):
    ax=nz(np.asarray(ax,float));K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);a=np.asarray(a,float)
    return np.eye(3)+np.sin(a)[...,None,None]*K+(1-np.cos(a))[...,None,None]*(K@K)
class Rig:
    def __init__(s,name):
        s.J=np.array([JN[name]['J'][b] for b in BONES]); J=lambda b:s.J[BI[b]]; s.jt=J
        s.palm={};s.hinge={};s.elb={}
        for k in 'lr':
            d=J('fingB_'+k)-J('fingA_'+k)+(J('fingA_'+k)-J('hand_'+k)); th=J('thumb_'+k)-J('hand_'+k); n=nz(np.cross(d,th)); 
            if n@np.array([-1 if k=='l' else 1,-1,0])<0: n=-n
            s.palm[k]=n; s.hinge[k]=nz(np.cross(d,n)); s.elb[k]=nz(np.cross(J('lowerarm_'+k)-J('upperarm_'+k),J('hand_'+k)-J('lowerarm_'+k)))
    def corr(s,na,P):
        C=np.tile(np.eye(3),(len(BONES),1,1)); J=s.jt; p=lambda n:P[na.index(n)][0]
        for k,S,sg in(('l','Left',1),('r','Right',-1)):
            hz=np.array([0,-1.,0])*sg
            C[BI['upperarm_'+k]]=fr(p(S+'ForeArm')-p(S+'Arm'),hz)@fr(J('lowerarm_'+k)-J('upperarm_'+k),s.elb[k]).T
            C[BI['lowerarm_'+k]]=fr(p(S+'Hand')-p(S+'ForeArm'),hz)@fr(J('hand_'+k)-J('lowerarm_'+k),s.elb[k]).T
            C[BI['hand_'+k]]=fr(np.array([sg,0,0.]),np.array([0,-1.,0]))@fr(J('fingA_'+k)-J('hand_'+k),s.palm[k]).T
            for a,b,A,B in(('thigh','calf','UpLeg','Leg'),('calf','foot','Leg','Foot')): C[BI[f'{a}_{k}']]=fr(p(S+B)-p(S+A),np.array([0,0,1.]))@fr(J(f'{b}_{k}')-J(f'{a}_{k}'),np.array([0,0,1.])).T
        return C
    def clip(s,n,a=1,b=None,fist=0.0,face='start',ground=True,rootxz='keep',smooth=0):
        na,G,P=load(n); nf=G.shape[1]; b=b or nf; F=b-a; C=s.corr(na,P); R=np.zeros((F,len(BONES),3,3)); 
        for bn,sn in MAP.items():
            g=G[na.index(sn)]; R[:,BI[bn]]=g[a:b]@g[0].T@C[BI[bn]]
        h=P[0][a:b].copy(); hipT=P[0][0,1]-min(P[na.index('LeftToeBase')][0,1],P[na.index('RightToeBase')][0,1]); leg=np.linalg.norm(P[na.index('LeftLeg')][0]-P[na.index('LeftUpLeg')][0])+np.linalg.norm(P[na.index('LeftFoot')][0]-P[na.index('LeftLeg')][0])
        myleg=np.linalg.norm(s.jt('calf_l')-s.jt('thigh_l'))+np.linalg.norm(s.jt('foot_l')-s.jt('calf_l')); sc=myleg/leg; h*=sc
        f=R[:,BI['pelvis'],:,2]; 
        if face=='start': yaw=np.arctan2(f[:4,0].mean(),f[:4,2].mean())
        elif face=='travel': d=h[-1]-h[0]; yaw=np.arctan2(d[0],d[2])
        elif face=='avg': yaw=np.arctan2(f[:,0].mean(),f[:,2].mean())
        else: yaw=face
        Y=aa([0,1,0],-yaw); R=Y@R; h=(Y@h[...,None])[...,0]; h[:,[0,2]]-=h[0,[0,2]]
        s.fingers(R,fist); c=dict(R=R,h=h); s.reground(c,ground); return c
    def fingers(s,R,fist):
        fi=None if isinstance(fist,dict) else np.broadcast_to(np.asarray(fist,float),(len(R),))
        for k in 'lr':
            f_=fist[k] if isinstance(fist,dict) else fi; f_=np.broadcast_to(np.asarray(f_,float),(len(R),)); H=R[:,BI['hand_'+k]]; ax=s.hinge[k]
            R[:,BI['fingA_'+k]]=H@aa(ax,np.radians(16+66*f_)); R[:,BI['fingB_'+k]]=H@aa(ax,np.radians(40+145*f_))
            dt=nz(s.jt('fingA_'+k)-s.jt('hand_'+k)); R[:,BI['thumb_'+k]]=H@aa(dt,(1 if k=='l' else -1)*np.radians(5+30*f_))@aa(ax,np.radians(5+25*f_))
    def fk(s,c):
        R,h=c['R'],c['h']; P=np.zeros((len(R),len(BONES),3)); P[:,0]=h
        for i,p in enumerate(PAR):
            if p>=0: P[:,i]=P[:,p]+(R[:,p]@(s.J[i]-s.J[p]))
        return P
    def reground(s,c,mode=True):
        P=s.fk(c); m=np.minimum(P[:,BI['ball_l'],1]-s.jt('ball_l')[1],P[:,BI['ball_r'],1]-s.jt('ball_r')[1]); m=np.minimum(m,np.minimum(P[:,BI['foot_l'],1]-s.jt('foot_l')[1],P[:,BI['foot_r'],1]-s.jt('foot_r')[1]))
        if mode is True: o=np.percentile(m,8)
        elif mode=='start': o=m[:3].min()
        elif mode=='end': o=m[-5:].min()
        elif mode=='all': o=m
        else: return
        c['h'][:,1]-=o
def ortho(R):
    u,_,v=np.linalg.svd(R); d=np.linalg.det(u@v); u[...,:,2]*=d[...,None]; return u@v
def lerp(c1,c2,t):
    t=np.asarray(t,float); return dict(R=ortho(c1['R']*(1-t[:,None,None,None])+c2['R']*t[:,None,None,None]),h=c1['h']*(1-t[:,None])+c2['h']*t[:,None])
def sub(c,a,b): return dict(R=c['R'][a:b].copy(),h=c['h'][a:b].copy())
def resample(c,n,loop=False):
    m=len(c['R']); x=np.linspace(0,m if loop else m-1,n,endpoint=not loop); i=np.floor(x).astype(int); j=(i+1)%m if loop else np.minimum(i+1,m-1); i=i%m; return lerp(dict(R=c['R'][i],h=c['h'][i]),dict(R=c['R'][j],h=c['h'][j]),x-np.floor(x))
def loopify(c,k=6,drift=True):
    """crossfade the last k frames towards the start"""
    n=len(c['R'])-k; c['h']=c['h'].copy()
    if drift: # remove linear xz drift
        v=(c['h'][n]-c['h'][0])/n; v[1]=0; c['h']-=v*np.arange(len(c['R']))[:,None]
        c['speed']=float(np.linalg.norm(v)*30)
    head=sub(c,0,n); tail=sub(c,n,n+k); t=np.linspace(0,1,k+2)[1:-1]; bl=lerp(tail,sub(c,0,k),t); head['R'][:k]=bl['R'];head['h'][:k]=bl['h']; head['speed']=c.get('speed',0); return head
def bestloop(c,lo,hi,start=0):
    P=c['R']; best=None
    for a in range(start,max(start+1,len(P)-hi-8)):
        for n in range(lo,hi):
            if a+n+7>=len(P): break
            d=np.abs(P[a:a+6]-P[a+n:a+n+6]).sum()
            if best is None or d<best[0]: best=(d,a,n)
    return best
