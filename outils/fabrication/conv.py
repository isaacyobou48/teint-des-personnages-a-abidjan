import sys,glob,os
from PIL import Image
k=sys.argv[1]
for f in glob.glob(f'rb/{k}/*.tga'):
    n=os.path.basename(f)[:-4].replace(' ','_'); o=f't/{k}__{n.split("_",1)[1]}.png'
    if os.path.exists(o): continue
    im=Image.open(f); im=im.convert('RGBA' if im.mode in('RGBA','LA') and 'opacity' in n else 'RGB'); 
    if im.size[0]>2048: im=im.resize((2048,2048),Image.LANCZOS)
    im.save(o,compress_level=1)
print(k,[(os.path.basename(f)[:-4],Image.open(f).size,Image.open(f).mode) for f in glob.glob(f'rb/{k}/*.tga') if 'color' in f])
