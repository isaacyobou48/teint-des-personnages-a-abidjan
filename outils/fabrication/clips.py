from clips0 import *
C={};L=set()
def loop(name,n,a,b,lo,hi,start=0,k=6,**kw):
    c=r.clip(n,a,b,**kw); d=bestloop(c,lo,hi,start); c=loopify(sub(c,d[1],min(d[1]+d[2]+k,len(c['R']))),k); C[name]=c;L.add(name);print(name,'loop',d,round(c['speed'],2))
def ping(c,n): 
    m=dict(R=np.concatenate([c['R'],c['R'][-2:0:-1]]),h=np.concatenate([c['h'],c['h'][-2:0:-1]])); return resample(m,n,True)
def flat(c): c['h'][:,[0,2]]-=np.linspace(0,1,len(c['h']))[:,None]*(c['h'][-1]-c['h'][0])[[0,2]]; return c
idx=lambda *b:[BI[x] for x in b]
def spin(c,bones,ax,ang,pre=True):
    """additive global rotation on bones (and their subtree follows since rotations are global -> list explicitly)"""
    R=aa(ax,ang)
    for b in bones: c['R'][:,BI[b]]=R@c['R'][:,BI[b]]
UP=[b for b in BONES if not any(x in b for x in('pelvis','thigh','calf','foot','ball'))]
ARM={k:[f'{x}_{k}' for x in('upperarm','lowerarm','hand','fingA','fingB','thumb')] for k in 'lr'}
def bend(c,ax,ang,wts=(('spine_01',.25),('spine_02',.5),('spine_03',.8),('rest',1.0))):
    for b in UP:
        w=dict(wts).get(b,1.0); c['R'][:,BI[b]]=aa(ax,np.asarray(ang)*w)@c['R'][:,BI[b]]
def ik(c,kind,k,tgt,pole):
    a,b,e=(('upperarm_'+k,'lowerarm_'+k,'hand_'+k) if kind=='arm' else ('thigh_'+k,'calf_'+k,'foot_'+k)); l1=np.linalg.norm(r.jt(b)-r.jt(a));l2=np.linalg.norm(r.jt(e)-r.jt(b)); P=r.fk(c)
    F=len(P);tgt=np.broadcast_to(tgt,(F,3));
    for i in range(F):
        A=P[i,BI[a]];d=tgt[i]-A;D=min(np.linalg.norm(d),(l1+l2)*.995);n=nz(d);ca=np.clip((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1);p=np.array(pole,float);u=nz(p-n*(p@n));E=A+n*ca*l1+u*np.sqrt(1-ca*ca)*l1;T=A+n*D
        for x,y,f,t in((a,b,A,E),(b,e,E,T)):
            v=nz(c['R'][i,BI[x]]@(r.jt(y)-r.jt(x)));w=nz(t-f);ax=np.cross(v,w);s=np.linalg.norm(ax);Q=np.eye(3) if s<1e-6 else aa(ax,np.arctan2(s,v@w));
            sub_=[x]; c['R'][i,BI[x]]=Q@c['R'][i,BI[x]]
        # hand follows forearm
def handdir(c,k,d,palm):
    Rr=fr(np.array(d,float),np.array(palm,float))@fr(r.jt('fingA_'+k)-r.jt('hand_'+k),r.palm[k]).T; c['R'][:,BI['hand_'+k]]=Rr
# --- base
loop('idle','139_02',1,130,50,110)
loop('idle2','137_24',10,75,30,50)
loop('walk','02_01',8,87,26,42,face='travel')
loop('walk2','08_01',4,71,28,42,face='travel')
loop('walkF','104_02',60,160,30,50,face='travel')
loop('jog','16_35',2,42,18,28,face='travel',fist=.45,k=5)
loop('run','09_01',2,38,16,26,face='travel',fist=.5,k=5)
g=r.clip('143_23',1,11,fist=1); C['guard']=ping(g,34);L.add('guard')
def atk(name,n,a,b,peak,fist=1,**k): c=flat(r.clip(n,a,b,fist=fist,**k)); c['ev']=dict(hit=peak-a); C[name]=c
atk('jab','143_23',8,27,16); atk('hook','143_23',45,66,56); atk('cross','143_23',69,90,79); atk('body','02_05',290,318,302); atk('big','02_05',163,193,173); atk('kick','113_13',235,264,247,fist=.6)
C['kick']['h'][:,1]+=0
# --- hit reactions
def react(name,ax,amp,n=20,yaw=0,arms=.5,back=.16):
    c=resample(C['guard'],n); t=np.linspace(0,1,n); e=np.where(t<.22,np.sin(t/.22*np.pi/2),np.cos((t-.22)/.78*np.pi/2)**1.5); bend(c,ax,-e*amp)
    for b in('neck_01','head'): c['R'][:,BI[b]]=aa(ax,-e*amp*.8)@aa([0,1,0],e*yaw)@c['R'][:,BI[b]]
    bend(c,[0,1,0],e*yaw*.6)
    for k,s in(('l',1),('r',-1)):
        for b in ARM[k]: c['R'][:,BI[b]]=aa([0,0,1],s*e*arms)@c['R'][:,BI[b]]
    c['h'][:,2]-=e*back; c['h'][:,1]-=e*.05
    # keep feet planted
    P0=r.fk(C['guard'])[0]
    for k,sg in(('l',1),('r',-1)): ik(c,'leg',k,P0[BI['foot_'+k]]+np.stack([0*e,0*e,-e*(.10 if k=='r' else 0)],1),[sg*.25,0,1])
    C[name]=c
react('hitL',[1,0,0],.55,yaw=.75);react('hitR',[1,0,0],.55,yaw=-.75);react('hitB',[1,0,0],-.72,arms=-.35,back=.22,n=22);react('hitH',[1,0,0],.95,yaw=.3,arms=.9,back=.3,n=26)
# --- knock-down & get up
f=r.clip('90_18',26,72,ground='start'); f['h'][:,1]=np.maximum(f['h'][:,1],.10); q0=resample(C['hitH'],8); C['fall']=dict(R=np.concatenate([lerp(q0,sub(f,0,8),np.linspace(0,1,8))['R'],f['R'][8:]]),h=np.concatenate([lerp(q0,sub(f,0,8),np.linspace(0,1,8))['h'],f['h'][8:]]))
P=r.fk(C['fall']); print('fall end pelvis',P[-1,0],'head',P[-1,BI['head']],'min',P[-1,:,1].min()); lie=.115-P[-1,BI['spine_02'],1]; m=np.clip((np.arange(len(P))-10)/14,0,1); C['fall']['h'][:,1]+=lie*m
gu=r.clip('140_08',1,190,ground='end',face=0.0); P=r.fk(gu); d=P[0,BI['head']]-P[0,0]; y=np.arctan2(d[0],d[2]); Y=aa([0,1,0],np.pi-y); gu['R']=Y@gu['R']; gu['h']=(Y@gu['h'][...,None])[...,0]
gu=resample(gu,62); e0=C['fall']['h'][-1]; gu['h'][:,[0,2]]+=e0[[0,2]]-gu['h'][0,[0,2]]; gu['h'][:,1]+=(e0[1]-gu['h'][0,1])*np.clip(1-np.arange(62)/14,0,1)
P=r.fk(gu); print('getup end facing',np.degrees(np.arctan2(gu['R'][-1,0,0,2],gu['R'][-1,0,2,2])),P[-1,0]); C['getup']=gu
# gradually rotate so it finishes facing +z
yy=np.arctan2(gu['R'][-1,0,0,2],gu['R'][-1,0,2,2]); t=np.clip((np.arange(62)-20)/36,0,1); t=t*t*(3-2*t); piv=gu['h'][-1]*[1,0,1]
Rz=aa([0,1,0],-yy*t); gu['R']=Rz[:,None]@gu['R']; gu['h']=(Rz@(gu['h']-piv)[...,None])[...,0]+piv
# --- crowd
def pose(name,base,n,loop_=True): c=resample(C[base],n,True); C[name]=c; 
c=r.clip('143_25',92,124,fist=.1); C['cheer']=ping(c,26);L.add('cheer')
pose('pump','idle',22);L.add('pump');c=C['pump'];t=np.arange(22)/22*2*np.pi; c['h'][:,1]+=np.abs(np.sin(t))*.05
P=r.fk(c); ik(c,'arm','r',np.stack([-.30+0*t,1.95+.16*np.sin(t),.18+0*t],1),[-1,0,.3]); ik(c,'arm','l',np.stack([.42+0*t,1.72+.12*np.sin(t+.5),.20+0*t],1),[1,0,.3]); handdir(c,'r',[0,1,.1],[0,0,1]);handdir(c,'l',[.1,1,.1],[0,0,1]); r.fingers(c['R'],{'r':1.,'l':.2})
pose('clap','idle',12);L.add('clap');c=C['clap'];t=np.arange(12)/12*2*np.pi; o=.11+.10*np.cos(t)
for k,s in(('l',1),('r',-1)): ik(c,'arm',k,np.stack([s*o,1.36+0*t,.42+0*t],1),[s*.8,-1,0]); handdir(c,k,[s*-.25,.55,.8],[-s,0,0])
r.fingers(c['R'],.02)
pose('phone','idle',60);L.add('phone');c=C['phone']; ik(c,'arm','l',[.10,1.30,.36],[.7,-1,0]); handdir(c,'l',[-.35,.62,.60],[-.35,.55,-.75]); ik(c,'arm','r',[-.12,1.24,.34],[-.7,-1,0]); handdir(c,'r',[.55,.45,.6],[.55,-.1,-.75]); r.fingers(c['R'],{'l':.35,'r':.4})
for b,a in(('neck_01',.22),('head',.42)): c['R'][:,BI[b]]=aa([1,0,0],a)@c['R'][:,BI[b]]
loop('wave','143_25',14,92,30,60)
# --- seated
def seat(name,lean,h,thigh,arms):
    c=resample(C['idle'],40,True)
    base=np.eye(3)
    for b in BONES: c['R'][:,BI[b]]=c['R'][:,BI[b]]*.0+base
    sway=np.sin(np.arange(40)/40*2*np.pi)
    c['h']=np.stack([0*sway,h+0*sway,0*sway],1)
    c['R'][:,BI['pelvis']]=aa([1,0,0],lean*.35+0*sway)
    for b,w in(('spine_01',.6),('spine_02',.85),('spine_03',1.0)): c['R'][:,BI[b]]=aa([1,0,0],lean*w+.012*sway)
    c['R'][:,BI['neck_01']]=aa([1,0,0],lean*.5+0*sway); c['R'][:,BI['head']]=aa([1,0,0],lean*.12+0*sway)
    for k,s in(('l',1),('r',-1)): c['R'][:,BI['clavicle_'+k]]=aa([1,0,0],lean+0*sway)
    P=r.fk(c)
    for k,s in(('l',1),('r',-1)):
        hp=P[0,BI['thigh_'+k]]; ik(c,'leg',k,hp+np.array([s*thigh[0],thigh[1],thigh[2]]),[s*.35,.4,1]); c['R'][:,BI['foot_'+k]]=np.eye(3);c['R'][:,BI['ball_'+k]]=np.eye(3)
        ik(c,'arm',k,np.array([s*arms[0],arms[1],arms[2]]),[s*1,-.6,-.2]); 
    C[name]=c;L.add(name)
seat('ride',.24,.80,(.10,-.62,.16),(.34,1.04,.52)); 
for k,s in(('l',1),('r',-1)): handdir(C['ride'],k,[s*-.12,-.15,1],[0,-1,-.1])
r.fingers(C['ride']['R'],.8)
seat('sit',-.05,.50,(.10,-.42,.46),(.17,.62,.40)); 
for k,s in(('l',1),('r',-1)): handdir(C['sit'],k,[0,-.3,1],[0,-1,0])
r.fingers(C['sit']['R'],.1)
seat('drive',-.10,.50,(.10,-.36,.56),(.20,.95,.50)); 
for k,s in(('l',1),('r',-1)): handdir(C['drive'],k,[s*-.5,.3,1],[0,-.6,-.4])
r.fingers(C['drive']['R'],.8)
# --- jump
c=r.clip('118_01',ground='start'); y=c['h'][:,1]; pk=int(np.argmax(y)); print('jump',len(y),pk,y[0],y[pk]); a=max(0,pk-9); j=flat(sub(c,a,min(len(y),pk+16))); base=j['h'][0,1]; C['jump']=j; j['ev']=dict(peak=pk-a)
P=r.fk(j); gy=np.minimum(P[:,BI['ball_l'],1],P[:,BI['ball_r'],1])-r.jt('ball_l')[1]; j['h'][:,1]-=np.maximum(gy,0)
c=r.clip('76_04',44,62,fist=1); C['block']=ping(c,30);L.add('block')
for n,c in C.items():
    c['h']=c['h'].astype(float)
    if n in('guard','block','idle','idle2','cheer','wave'): c['h'][:,[0,2]]-=c['h'][:,[0,2]].mean(0)
save(C,'anim',L)
M=json.load(open('anim.json')); print({k:(v['n'],v['speed'],v.get('hit')) for k,v in M['clips'].items()})
