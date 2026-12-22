import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""affiches → img/s_*.webp, vignettes de chapitres"""
from PIL import Image,ImageEnhance; import glob,os
S=TRAVAIL+'/it/aff_'; D=DEPOT+'/babi-libre/img/'
for f in sorted(glob.glob(S+'*.png')):
    k=os.path.basename(f)[4:-4]; Image.open(f).convert('RGB').save(D+f's_{k}.webp',quality=80,method=6)
W,H=285,126; im=Image.new('RGB',(W,H*7))
for i,k in enumerate(('01','08','10','13','19','23','25')):
    a=Image.open(S+k+'.png').convert('RGB'); w,h=a.size; ch=int(w*.62*H/W); x=int(w*.36); y=int(h*.34)
    if k in('19','25'): x=int(w*.30)
    if k=='23': x=int(w*.30); y=int(h*.52)
    im.paste(a.crop((x,y,x+int(w*.62),min(h,y+ch))).resize((W,H),Image.LANCZOS),(0,i*H))
im.save(D+'chap.webp',quality=82); im.save(S[:-4]+'chap.png'); print(sum(os.path.getsize(f) for f in glob.glob(D+'*'))//1024,'Ko')
