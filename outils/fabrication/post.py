import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import json,shutil
a=json.load(open('anim.json')); J=json.load(open('joints.json')); B=a['bones']
a['rest']={k:[round(float(x),5) for b in B for x in v['J'][b]] for k,v in J.items()}; json.dump(a,open('anim.json','w'),separators=(',',':'))
for f in('anim.json','anim.bin','people.json','people.bin'): shutil.copy(f,DEPOT+'/babi-libre/assets/'+f)
