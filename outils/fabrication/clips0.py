from retarget import *
import sys
r=Rig('hero'); 
CL={}
def raw(name,n,a=1,b=None,**k): CL[name]=r.clip(n,a,b,**k)
def save(CL,out,loops):
    from math import sqrt
    def quat(R):
        m=R.reshape(-1,3,3); q=np.zeros((len(m),4)); t=m[:,0,0]+m[:,1,1]+m[:,2,2]
        K=np.empty((len(m),4,4)); 
        K[:,0]=np.stack([m[:,0,0]-m[:,1,1]-m[:,2,2],m[:,1,0]+m[:,0,1],m[:,2,0]+m[:,0,2],m[:,2,1]-m[:,1,2]],1)
        K[:,1]=np.stack([m[:,1,0]+m[:,0,1],m[:,1,1]-m[:,0,0]-m[:,2,2],m[:,2,1]+m[:,1,2],m[:,0,2]-m[:,2,0]],1)
        K[:,2]=np.stack([m[:,2,0]+m[:,0,2],m[:,2,1]+m[:,1,2],m[:,2,2]-m[:,0,0]-m[:,1,1],m[:,1,0]-m[:,0,1]],1)
        K[:,3]=np.stack([m[:,2,1]-m[:,1,2],m[:,0,2]-m[:,2,0],m[:,1,0]-m[:,0,1],t],1); K/=3
        w,v=np.linalg.eigh(K); return v[:,:,3].reshape(R.shape[:-2]+(4,))
    o=0;meta={};Q=[];HH=[]
    for n,c in CL.items():
        q=quat(c['R']); Q.append(q);HH.append(c['h']);meta[n]=dict(o=o,n=len(q),loop=int(n in loops),speed=round(c.get('speed',0),3),**c.get('ev',{}));o+=len(q)
    Q=np.concatenate(Q);HH=np.concatenate(HH); b=(np.clip(Q,-1,1)*32767).round().astype('<i2').tobytes(); b+=b'\0'*((4-len(b)%4)%4); hoff=len(b); b+=HH.astype('<f4').tobytes(); open(out+'.bin','wb').write(b)
    rest={k:[round(x,5) for bn in BONES for x in JN[s]['J'][bn]] for k,s in(('hero','hero'),('pm','pm'),('man','man'),('lady','lady'))}
    json.dump(dict(bones=BONES,par=PAR,clips=meta,frames=o,hoff=hoff,rest=rest),open(out+'.json','w')); print(out,o,'frames',len(b))
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,*x=a.split(':'); raw(a,n,int(x[0]) if x else 1,int(x[1]) if len(x)>1 else None)
    save(CL,'anim_t',[])
