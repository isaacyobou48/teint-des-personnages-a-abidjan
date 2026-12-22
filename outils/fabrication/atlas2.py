import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
# compose l'atlas du décor à partir de textures photographiées CC0 (Poly Haven)
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
D=TRAVAIL+'/tex_src/dl/'; O=TRAVAIL+'/pipe/'; N=1024
A=np.asarray(Image.open(O+'world_a.png').convert('RGB'),float)/255; W=np.asarray(Image.open(O+'world_n.png').convert('RGB'),float)/255
def old(l): y,x=l//4*N,l%4*N; return A[y:y+N,x:x+N].copy()
nn=W.shape[0]//4
def oldn(l): y,x=l//4*nn,l%4*nn; t=W[y:y+nn,x:x+nn]; return np.asarray(Image.fromarray((t*255).astype('uint8')).resize((N,N),3),float)/255
def ph(n,k='diff'): return np.asarray(Image.open(D+f'{n}_{k}_2k.jpg').convert('RGB').resize((N,N),1),float)/255
bl=lambda a,s: np.stack([nd.gaussian_filter(a[...,i],s,mode='wrap') for i in range(3)],-1)
L=lambda a: a@np.array([.3,.59,.11])
def plat(a,k=.7,s=150): m=a.mean((0,1)); return a*(m/np.maximum(bl(a,s),1e-3))**k    # efface les grandes taches (répétitions)
def ton(a,ref,c=1,sat=1): m=a.mean((0,1)); g=(a/np.maximum(m,1e-3))**c; l=L(g)[...,None]; g=l+(g-l)*sat; g/=g.mean((0,1)); return np.clip(g*ref,0,1)
def nor(n,k=1): t=ph(n,'nor_gl')*2-1; t[...,:2]*=k; return t
def rou(n): r=ph(n,'rough')[...,0]; return np.clip(.5*r/r.mean(),.2,.8)
sg=1 if '--gl' in sys.argv else -1
R={}
def put(l,c,n=None,r=None): R[l]=(c,n,r)
m=lambda l: old(l).mean((0,1))
# 1 bitume : grain réel + traces de pneus
a=ton(plat(ph('asphalt_04'),.55),np.array([.235,.228,.222]),1.25,.5); t=L(ph('aerial_asphalt_01')); t=t/nd.gaussian_filter(t,90,mode='wrap'); put(1,np.clip(a*(1+(t-1)*.75)[...,None],0,1),nor('asphalt_04',1.3),rou('asphalt_04'))
# 2 bitume défoncé
put(2,ton(plat(ph('road_damaged'),.4),np.array([.215,.190,.165]),1.15,.75),nor('road_damaged',1.2),rou('road_damaged'))
# 3 terre latéritique
d1,d2=plat(ph('dirt_floor'),.8),plat(ph('red_dirt_mud_01'),.8); w=np.clip((L(old(9))-.72)*4,0,1); w=nd.gaussian_filter(w,6,mode='wrap')[...,None]; ref=m(3)*np.array([1.0,.95,.88]); put(3,ton(d1,ref,1.1,.9)*(1-w)+ton(d2,ref*.92,.95,.8)*w,nor('dirt_floor')*(1-w)+nor('red_dirt_mud_01')*w,rou('dirt_floor'))
# 4 trottoir en dalles
put(4,ton(plat(ph('concrete_pavement_02'),.3),m(4)*1.02,1.3,.8),nor('concrete_pavement_02',1.4),rou('concrete_pavement_02'))
put(5,ton(ph('red_brick_03'),m(5)*1.05,1,.95),nor('red_brick_03'),rou('red_brick_03'))
# 6 crépi peint défraîchi
p1,p2=ph('red_plaster_weathered'),ph('blue_plaster_weathered'); g1=ton(plat(p1,.5),1.,1.25,.5); g2=ton(plat(p2,.5),1.,.75,.45); a=g1**.75*g2**.55; a/=a.mean((0,1)); o=L(old(6)); ec=np.clip((.42-nd.gaussian_filter(o,1.2,mode='wrap'))*6,0,1)[...,None]; a=np.clip(a*m(6)*1.03,0,1); a=a*(1-ec*.6)+ec*.6*np.array([.47,.43,.38])*g1; put(6,np.clip(a,0,1),nor('red_plaster_weathered',1.1),rou('red_plaster_weathered'))
# 7 agglos : appareillage d'origine + vrai béton
o=old(7); lo=L(o); j=nd.gaussian_filter(lo,2,mode='wrap'); j=j/j.mean(); c=ton(plat(ph('plastered_wall_03'),.4),m(7),1.4,.7)*ton(ph('asphalt_04'),1.,1.6,0)*(j[...,None]**.75); put(7,np.clip(c/c.mean((0,1))*m(7),0,1),None,rou('asphalt_04'))
# 8 tôle ondulée rouillée ; 13 toiture
o=old(8); ru=np.clip((o[...,0]-o[...,2]-.10)*5,0,1); ru=nd.gaussian_filter(ru,2.5,mode='wrap')[...,None]; ti=ton(ph('worn_corrugated_iron'),m(8)*np.array([.97,1.0,1.02])*1.05,1.1,.12); rr=ton(ph('rusty_corrugated_iron'),np.array([.40,.215,.125]),.8,.8)*(.55+.45*ton(ph('worn_corrugated_iron'),1.,1,0)); put(8,np.clip(ti*(1-ru*.85)+rr*ru*.85,0,1),nor('worn_corrugated_iron',1.1),np.clip(rou('worn_corrugated_iron')*(1-ru[...,0]*.0)+ru[...,0]*.2,0,1))
o=old(13); ru=np.clip((o[...,0]-o[...,2]-.10)*4,0,1); ru=nd.gaussian_filter(ru,3,mode='wrap')[...,None]; ti=ton(ph('corrugated_iron_02'),m(13)*np.array([.98,1.02,1.03])*1.05,1.5,.6)*ton(plat(ph('plastered_wall_03'),.3),1.,1.3,.6); put(13,np.clip(ti*(1-ru*.8)+ru*.8*np.array([.46,.27,.17])*ton(ph('corrugated_iron_02'),1.,1.2,0),0,1),nor('corrugated_iron_02',1.2),rou('corrugated_iron_02'))
# 10 herbe
g=ton(plat(ph('grass_ground'),.4),1.,1.25,1.05)*ton(plat(ph('leafy_grass'),.8),1.,1.1,.6); put(10,np.clip(g/g.mean((0,1))*np.array([.262,.290,.125]),0,1),nor('leafy_grass',1.1),rou('leafy_grass'))
put(11,ton(ph('old_planks_02'),m(11)*np.array([.95,.97,1.02]),1.15,.9),nor('old_planks_02',1.2),rou('old_planks_02'))
for l in (14,15):
    o=old(l); lo=L(o); c=np.clip((lo-.45)*5,0,1)[...,None]; b=ton(plat(ph('plastered_wall_03'),.3),1.,1.3,.8); put(l,np.clip(o*(1-c)+o*b*c,0,1),None,np.where(c[...,0]>.5,.5,.22))
CA=A.copy(); CN=np.zeros((4*N,4*N,3))
for l in range(16):
    c,n,r=R.get(l,(old(l),None,None)); y,x=l//4*N,l%4*N; CA[y:y+N,x:x+N]=c
    if n is None: t=oldn(l)
    else: t=n.copy(); t[...,1]*=sg; t=t*.5+.5
    CN[y:y+N,x:x+N,:2]=t[...,:2]; CN[y:y+N,x:x+N,2]=.5 if r is None else r
S=lambda a,f,q: Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f,quality=q,subsampling=0 if 'world_n' in f else 2)
out=DEPOT+'/babi-libre/assets/'; S(CA,out+'world_a.jpg',90); S(CN,out+'world_n.jpg',88)
# sens de l'axe vertical dans l'ancien atlas : arête haute des briques
o=L(old(5)); n=oldn(5)[...,1]; e=np.roll(o,-3,0)-np.roll(o,3,0); print('vert sur arêtes hautes',n[e>.12].mean(),'basses',n[e<-.12].mean())
b=L(ph('red_brick_03')); n=ph('red_brick_03','nor_gl')[...,1]; b=nd.gaussian_filter(b,2); e=np.roll(b,-4,0)-np.roll(b,4,0); print('photo GL',n[e>.1].mean(),n[e<-.1].mean())
Image.fromarray((CA*255).astype('uint8')).resize((1600,1600),1).save(TRAVAIL+'/it/atlas.jpg',quality=88)
