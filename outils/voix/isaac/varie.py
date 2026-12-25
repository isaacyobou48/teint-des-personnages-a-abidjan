import parselmouth as pm; from parselmouth.praat import call; import soundfile as sf,numpy as np
def ref(src,dst,form,f0,etendue=1.0,debit=1.0):
    a,sr=sf.read(src); s=pm.Sound(a,sr); r=call(s,'Change gender',65,420,form,f0,etendue,debit).values[0]; act=np.abs(r)>.02; r=r*.11/np.sqrt((r[act]**2).mean()); r=np.tanh(r/.95)*.95; sf.write(dst,r,int(round(sr)))
