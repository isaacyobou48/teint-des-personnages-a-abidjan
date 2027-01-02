import sys,os,time; H=os.environ['BABI_TRAVAIL']+'/hf/'; sys.path.insert(0,H+'cbsrc/src')
import torch,numpy as np,soundfile as sf,warnings; warnings.filterwarnings('ignore'); torch.set_num_threads(int(os.environ.get('FILS','3')))
import chatterbox.mtl_tts as X; print(X.__file__)
