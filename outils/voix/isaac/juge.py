import sys,os; S=os.environ['BABI_TRAVAIL']+'/'; ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(ICI))
import oreille as O,sherpa_onnx as so,numpy as np,soundfile as sf,scipy.signal as sg
W=S+'vc/'; ex=so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=W+'spk.onnx',num_threads=2)); r=O.rec(2)
def a16(a,sr): return sg.resample_poly(a,16000,sr).astype(np.float32) if sr!=16000 else a.astype(np.float32)
def emb(a): s=ex.create_stream(); s.accept_waveform(16000,a); s.input_finished(); v=np.array(ex.compute(s)); return v/np.linalg.norm(v)
b,sr=sf.read(S+'hf/tv/ref48.wav'); em=emb(a16(b,sr))
def juge(a,sr,t): a=a16(a,sr); e=O.ecoute(r,a,16000); return O.cer(t,e),float(emb(a)@em),e
T=['Eh ! C’est quoi ton nom ? Assieds-toi, on va causer.','Moussa m’a dit : si tu veux travailler, il faut connaître du monde. Alors je suis allé rencontrer du monde.','Tu conduis toujours comme si la route t’appartenait ?','Ici, personne ne crie, personne ne frappe. On sourit, on signe, et quelqu’un, quelque part, perd sa maison.','C’est vous, sur la photo. Le bras sur son épaule.','Les palmiers restent debout, et l’école portera le nom de votre père.','C’est de la marchandise volée. Il cherche quelqu’un pour porter le chapeau.','Mon frère, c’est petit petit que l’oiseau fait son nid. Allons-y doucement.']
