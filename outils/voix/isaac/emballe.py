import glob,os,json,subprocess,soundfile as sf; from concurrent.futures import ThreadPoolExecutor as TP
S=os.environ['BABI_TRAVAIL']+'/son/vx3/'; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../babi-libre/assets/sons/moi/'); os.makedirs(D+'v',exist_ok=True); V={}
def f(p): k=os.path.basename(p)[:-4]; V[k]=round(sf.info(p).duration,1); subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-c:a','libmp3lame','-b:a','56k','-map_metadata','-1',D+f'v/{k}.mp3'],check=True)
with TP(4) as t: list(t.map(f,sorted(glob.glob(S+'*.wav'))))
json.dump({'v':dict(sorted(V.items()))},open(D+'liste.json','w'),separators=(',',':')); L=json.load(open(D+'../liste.json'))['v']; print(len(V),'voix · sans nouvelle voix :',[k for k in L if k not in V][:20],'·',round(sum(V.values())/60,1),'min'); print(subprocess.run(['du','-sh',D+'v'],capture_output=True,text=True).stdout)
