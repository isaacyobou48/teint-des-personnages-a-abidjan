import glob,os
L=[]
for f in glob.glob('vx/*.asr'):
    q=open(f).read().rstrip('\n').split('\t'); L.append((float(q[0]),q[1],os.path.basename(f)[:-4],q[2],q[4],q[5] if len(q)>5 else ''))
L.sort(reverse=True); print(len(L),'moy %.3f'%(sum(l[0] for l in L)/len(L)),'≥.36:',sum(l[0]>=.36 for l in L),'≥.25:',sum(l[0]>=.25 for l in L))
for l in L[:45]: print(l[0],l[1],l[2],l[3],'|',l[4][:90],'→',l[5][:90])
