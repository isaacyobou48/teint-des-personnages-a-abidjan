import os,json; from PIL import Image
D=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T=os.environ.get('BABI_TRAVAIL',D+'/travail')+'/it/'; A=D+'/babi-libre/assets/'
"""plaques dans signs.webp, enseigne Blanchon dans magasins.webp (place libre en bas à droite)"""
im=Image.open(A+'signs.webp').convert('RGBA'); J=json.load(open(A+'signs.json'))
for k in ('pbl','aa0','aa1','pl0','pl1','pl2','pl3','plate'):
    x,y,w,h=[round(v*4096) for v in J[k][:4]]; q=Image.open(T+f'pq_{k}.png').convert('RGBA').resize((w,h),Image.LANCZOS); f=Image.new('RGBA',(w+4,h+4),(240,240,238,0)); im.paste(f,(x-2,y-2)); im.paste(q,(x,y))
im.save(A+'signs.webp',quality=92,method=4,exact=True)
if Image.open(A+"magasins.webp").height==2048: # enseigne
  im=Image.open(A+'magasins.webp').convert('RGBA'); J=json.load(open(A+'magasins.json')); q=Image.open(T+'blanchon.png').convert('RGBA'); w,h=676,115; q=q.resize((w,h),Image.LANCZOS); z=Image.new('RGBA',(w,h),(246,244,239,0)); z.alpha_composite(q)
  x,y=1300,1928; im.paste(z,(x,y)); J['blanchon']=[x/2048,y/2048,w/2048,h/2048,w/h]; im.save(A+'magasins.webp',quality=92,method=5,exact=True); json.dump(J,open(A+'magasins.json','w')); print(os.path.getsize(A+'signs.webp')//1024,os.path.getsize(A+'magasins.webp')//1024,'Ko')
"""vues de l'intérieur pour les vitrines : atlas agrandi à 2048 × 2560, bande du bas"""
im=Image.open(A+'magasins.webp').convert('RGBA'); J=json.load(open(A+'magasins.json'))
if im.height==2048:
    n=Image.new('RGBA',(2048,2560),(20,18,18,255)); n.paste(im,(0,0)); im=n
    for v in J.values(): v[1]*=.8; v[3]*=.8
for k,x,w in (('vblanc',4,1220),('vblancp',1232,565)):
    f=T+k+'.png'; h=500
    if os.path.exists(f):
        q=Image.open(f).convert('RGB'); r=w/h; W,H=q.size
        if W/H>r: d=int(H*r); q=q.crop(((W-d)//2,0,(W-d)//2+d,H))
        else: d=int(W/r); q=q.crop((0,(H-d)//2,W,(H-d)//2+d))
        im.paste(q.resize((w,h),Image.LANCZOS),(x,2054))
    J[k]=[x/2048,2054/2560,w/2048,h/2560,w/h]
im.save(A+'magasins.webp',quality=90,method=5,exact=True); json.dump(J,open(A+'magasins.json','w')); print(im.size,os.path.getsize(A+'magasins.webp')//1024,'Ko')
