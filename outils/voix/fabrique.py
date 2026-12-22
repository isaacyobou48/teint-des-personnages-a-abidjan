import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
"""python fabrique.py i n [filtre] : fabrique la part i sur n des voix"""
import sys,os,json,re; from voix import *; from melodie import *; from textes import *; import soundfile as sf
S='ff_siwis'
# (timbre, prosodie), accent populaire 0-1, vitesse, taille de voix, paliers, écart mélodique
P={
'kevin':(({'am_michael':.6,'im_nicola':.4},{S:.25,'im_nicola':.5,'am_michael':.25}),.35,.96,.97,.45,1.15),
'aicha':(({S:.35,'af_bella':.35,'af_heart':.3},{S:.8,'af_heart':.2}),.3,.98,1.0,.4,1.2),
'moussa':(({'am_fenrir':.6,'pm_alex':.4},{S:.3,'im_nicola':.7}),.75,.98,.99,.6,1.3),
'junior':(({'am_puck':.6,'em_alex':.4},{S:.3,'im_nicola':.4,'pm_alex':.3}),.5,1.0,1.04,.5,1.2),
'dago':(({'am_adam':.5,'hm_psi':.5},{S:.35,'im_nicola':.65}),.8,.84,.88,.65,1.1),
'koffi':(({'am_onyx':.8,'im_nicola':.2},{S:.3,'im_nicola':.45,'am_onyx':.25}),.35,.90,.91,.45,1.05),
'zadi':(({S:.3,'af_kore':.4,'bf_emma':.3},{S:.75,'pf_dora':.25}),.2,.90,.95,.35,1.1),
'buzz':(({'am_puck':.5,'am_liam':.5},{S:.45,'im_nicola':.55}),.6,1.04,1.03,.55,1.45),
'capi':(({'hm_omega':.5,'am_eric':.5},{S:.35,'pm_alex':.65}),.8,.92,.92,.65,1.2),
'yacou':(({'am_liam':.6,'pm_santa':.2,'am_puck':.2},{S:.45,'im_nicola':.55}),.6,1.0,1.07,.55,1.3),
'bigsam':(({'am_onyx':.6,'em_santa':.4},{S:.3,'im_nicola':.7}),.7,.86,.86,.6,1.05),
'ministre':(({'bm_george':.6,'am_onyx':.4},{S:.4,'im_nicola':.4,'bm_george':.2}),.25,.88,.92,.35,1.0),
'pere':(({'am_eric':.5,'hm_psi':.3,'am_michael':.2},{S:.35,'im_nicola':.65}),.5,.82,.90,.5,1.0),
'tantie':(({S:.3,'hf_beta':.4,'af_alloy':.3},{S:.6,'hf_beta':.4}),.85,.92,.90,.65,1.35),
'cliente':(({S:.4,'af_nova':.6},{S:.8,'af_nova':.2}),.7,1.02,1.0,.6,1.35),
'taximan':(({'hm_omega':.6,'pm_alex':.4},{S:.35,'im_nicola':.65}),.9,.94,.95,.7,1.3),
'vendeur':(({'am_echo':.5,'pm_santa':.5},{S:.35,'pm_alex':.65}),.85,.98,.98,.65,1.3),
'commercant':(({'am_adam':.4,'em_alex':.6},{S:.4,'em_alex':.6}),.75,.94,.93,.6,1.2),
'sergent':(({'am_onyx':.5,'am_eric':.5},{S:.3,'am_eric':.2,'im_nicola':.5}),.5,.98,.94,.4,1.1),
'caissier':(({'am_echo':.6,'im_nicola':.4},{S:.5,'im_nicola':.5}),.4,1.0,1.03,.45,1.2),
'banquiere':(({S:.4,'af_sarah':.6},{S:.9,'af_sarah':.1}),.15,.94,1.0,.3,1.1),
'aude':(({S:.25,'af_sarah':.4,'bf_emma':.35},{S:.8,'af_sarah':.2}),.45,.98,1.02,.5,1.3),
'eli':(({'am_liam':.45,'am_adam':.25,'pm_alex':.3},{S:.4,'im_nicola':.3,'pm_alex':.3}),.8,1.02,1.01,.6,1.4),
'v_f1':(({'hf_alpha':.4,S:.3,'af_kore':.3},{S:.6,'hf_alpha':.4}),.95,.96,.94,.7,1.45),
'v_f2':(({'af_alloy':.6,S:.4},{S:.8,'pf_dora':.2}),.9,1.0,1.0,.65,1.4),
'v_f3':(({'af_jessica':.6,S:.4},{S:.8,'af_jessica':.2}),.9,1.0,1.07,.65,1.45),
'v_f4':(({'af_river':.5,'hf_beta':.5},{S:.7,'hf_beta':.3}),.8,.96,.96,.6,1.3),
'v_f5':(({'af_aoede':.6,S:.4},{S:1}),.2,.94,1.0,.35,1.1),
'v_m1':(({'hm_psi':.6,'am_fenrir':.4},{S:.4,'im_nicola':.6}),.95,.96,.95,.7,1.4),
'v_m2':(({'am_echo':.4,'pm_santa':.6},{S:.45,'im_nicola':.55}),.9,1.0,.98,.65,1.45),
'v_m3':(({'am_liam':.6,'em_alex':.4},{S:.5,'im_nicola':.5}),.9,1.04,1.05,.65,1.45),
'v_m4':(({'pm_alex':.7,'am_puck':.3},{S:.4,'pm_alex':.6}),.95,1.04,1.0,.7,1.4),
'v_m5':(({'am_michael':.5,'bm_daniel':.5},{S:.5,'im_nicola':.5}),.3,.96,.95,.4,1.1),
'v_m6':(({'am_onyx':.7,'em_santa':.3},{S:.4,'im_nicola':.6}),.5,1.0,.90,.45,1.2)}
P.update({'dj1':(({'am_adam':.5,'pm_alex':.5},{S:.45,'im_nicola':.55}),.7,1.0,.92,.5,1.4),'dj2':(({S:.3,'af_heart':.4,'af_kore':.3},{S:.85,'af_heart':.15}),.45,1.0,.98,.45,1.35),'dj3':(({'bm_george':.4,'hm_psi':.6},{S:.4,'im_nicola':.6}),.6,.88,.90,.55,1.1)})
# version 2.0 : jeu plus vivant (mélodie plus large, débit un peu plus rapide)
for k,(tp,pop,vit,tl,pal,ec) in list(P.items()):
    if not k.startswith('v_'): P[k]=(tp,min(1,pop+.1),vit*(1.05 if vit>.9 else 1.03),tl,pal,ec*1.2)
P.update({
'serge':(({'am_onyx':.5,'em_santa':.3,'am_eric':.2},{S:.35,'im_nicola':.65}),.7,.96,.90,.6,1.35),
'armand':(({'bm_lewis':.5,'bm_george':.3,'am_onyx':.2},{S:.6,'im_nicola':.4}),.1,.86,.93,.3,1.1),
'desire':(({'bm_daniel':.4,'hm_psi':.6},{S:.45,'im_nicola':.55}),.4,.96,.96,.45,1.3),
'kouame':(({'am_eric':.5,'bm_fable':.5},{S:.55,'im_nicola':.45}),.25,.95,.95,.4,1.15),
'demarcheur':(({'pm_santa':.5,'am_puck':.5},{S:.4,'pm_alex':.6}),.9,1.10,1.05,.65,1.6),
'nanan':(({'hf_beta':.5,'bf_emma':.5},{S:.6,'hf_beta':.4}),.7,.84,.86,.6,1.2),
'homme':(({'am_onyx':.4,'am_fenrir':.6},{S:.3,'im_nicola':.7}),.85,1.0,.92,.6,1.35),
'epicier':(({'hm_omega':.4,'em_alex':.6},{S:.45,'em_alex':.55}),.85,1.0,.97,.65,1.45),
'coiffeuse':(({'af_kore':.5,'af_sky':.2,'hf_alpha':.3},{S:.7,'hf_alpha':.3}),.85,1.06,1.03,.65,1.6),
'gerant':(({'pm_alex':.5,'am_eric':.5},{S:.4,'im_nicola':.6}),.8,1.04,.98,.6,1.45),
'petit':(({'am_puck':.4,'af_nova':.6},{S:.7,'af_nova':.3}),.8,1.08,1.16,.65,1.6),
'architecte':(({'af_sarah':.4,'bf_isabella':.6},{S:.9,'bf_isabella':.1}),.1,1.0,1.0,.35,1.2),
'agentc':(({'bm_daniel':.5,'am_echo':.5},{S:.55,'im_nicola':.45}),.5,.93,.98,.5,1.25),
'fatou':(({'af_heart':.4,'af_aoede':.6},{S:.9,'af_aoede':.1}),.35,1.0,1.02,.45,1.25),
'kader':(({'am_fenrir':.4,'pm_alex':.6},{S:.4,'im_nicola':.6}),.9,1.08,.99,.65,1.55),
'prisca':(({'af_river':.4,'af_jessica':.6},{S:.75,'af_jessica':.25}),.75,1.06,1.05,.6,1.5),
'rokia':(({'bf_emma':.6,'hf_beta':.4},{S:.75,'hf_beta':.25}),.45,.94,.91,.45,1.25),
'police':(({'am_onyx':.7,'em_santa':.3},{S:.4,'im_nicola':.6}),.5,1.04,.92,.45,1.35),
'client':(({'am_michael':.5,'bm_daniel':.5},{S:.5,'im_nicola':.5}),.3,1.0,.97,.4,1.3),
'gardien':(({'hm_psi':.5,'am_adam':.5},{S:.4,'im_nicola':.6}),.8,.92,.90,.6,1.2),
'r_adjara':(({'af_bella':.4,'hf_alpha':.6},{S:.65,'hf_alpha':.35}),.85,1.10,1.04,.65,1.65),
'r_bamba':(({'hm_omega':.5,'am_adam':.5},{S:.35,'im_nicola':.65}),.9,.94,.91,.65,1.4),
'r_lili':(({'af_sky':.4,'af_nova':.6},{S:.8,'af_nova':.2}),.7,1.10,1.10,.6,1.7),
'r_steph':(({'af_bella':.6,'af_kore':.4},{S:.85,'af_bella':.15}),.65,1.08,1.05,.55,1.6),
'r_apprenti':(({'am_puck':.5,'pm_santa':.5},{S:.4,'pm_alex':.6}),.95,1.12,1.08,.7,1.7),
'r_ange':(({'am_liam':.5,'am_echo':.5},{S:.45,'im_nicola':.55}),.9,1.12,1.03,.65,1.7),
'r_fabrice':(({'am_fenrir':.5,'em_alex':.5},{S:.4,'im_nicola':.6}),.9,1.10,.96,.65,1.65),
'r_mado':(({'af_aoede':.5,'hf_beta':.5},{S:.75,'hf_beta':.25}),.75,1.02,1.0,.6,1.5),
'r_vend':(({'hf_alpha':.5,'af_alloy':.5},{S:.6,'hf_alpha':.4}),.95,1.04,.94,.7,1.6),
'r_retour':(({'am_michael':.6,'am_liam':.4},{S:.5,'im_nicola':.5}),.3,1.05,1.0,.4,1.45),
'r_chauffeur':(({'pm_alex':.4,'hm_omega':.6},{S:.35,'im_nicola':.65}),.95,1.04,.94,.7,1.55),
'r_rosalie':(({'hf_beta':.6,'af_alloy':.4},{S:.55,'hf_beta':.45}),.9,.95,.88,.7,1.45),
'r_petit':(({'af_nova':.5,'af_sky':.5},{S:.75,'af_nova':.25}),.8,1.10,1.20,.65,1.65),
'r_hugues':(({'am_echo':.4,'am_michael':.6},{S:.5,'im_nicola':.5}),.55,1.08,1.05,.5,1.6),
'r_nadege':(({'af_heart':.6,'af_bella':.4},{S:.85,'af_heart':.15}),.35,1.0,1.04,.4,1.35),
'r_papy':(({'hm_psi':.6,'am_adam':.4},{S:.4,'im_nicola':.6}),.85,.86,.87,.65,1.25),
'r_yaya':(({'am_adam':.3,'hm_omega':.7},{S:.4,'im_nicola':.6}),.95,1.03,.95,.7,1.55),
'r_waxi':(({'af_kore':.4,'hf_beta':.6},{S:.65,'hf_beta':.35}),.9,1.0,.92,.7,1.55),
'r_barman':(({'am_eric':.4,'pm_alex':.6},{S:.4,'im_nicola':.6}),.85,1.05,.97,.6,1.5),
'r_garba':(({'pm_santa':.6,'am_fenrir':.4},{S:.4,'pm_alex':.6}),.95,1.08,1.0,.7,1.6),
'r_awa':(({'af_jessica':.5,'af_bella':.5},{S:.8,'af_jessica':.2}),.8,1.04,1.01,.6,1.55),
'r_cash':(({'af_sarah':.5,'af_river':.5},{S:.9,'af_river':.1}),.5,1.05,1.03,.45,1.35),
'r_vieux':(({'am_adam':.4,'hm_psi':.4,'am_onyx':.2},{S:.35,'im_nicola':.65}),.85,.86,.85,.65,1.15)})
def nettoie(t):
    t=t.replace('♪','').replace('«','').replace('»','').strip(); t=re.sub(r'\b[A-ZÀÉÈÊÇÔ’]{3,}\b',lambda m:m[0].lower(),t)
    for a,b in [('C’EST TOI !','C’est toi !'),('LA FILLE DU BRAQUAGE','La fille du braquage'),('LES GARS','Les gars'),('Mme Z','Madame Zède'),('Madame Z.','Madame Zède.'),('A. Zadi','A Zadi'),('Z… Papa','Zède… Papa'),('Pfff…','Ouf…'),('Hé hé…','Hé, hé…'),('Buuut !','But !'),('scooter','scouteure'),('deal','dile')]: t=t.replace(a,b)
    return t
def parle(k,t,fin=None,brut=0):
    (a,b),pop,vit,tl,pal,ec=P[k]; x=dire(nettoie(t),{'t':a,'p':b},pop,vit/tl)
    if tl!=1: x=taille(x,tl)
    x=melodie(x,pal,ec,fin); return x if brut else finition(x)
def liste():
    L=[]
    for i,t in dialogues():
        c=cle(i,t); L.append((c,i,avec(t)))
        if '@' in t: L.append((c+'_n',i,sans(t)))
    for z,q in RUE.items():
        for n,(v,t) in enumerate(q): L.append((f'{z}{n}',v,t))
    L+=RADIO+BOUT+VIE; return L
if __name__=='__main__':
    i,n=int(sys.argv[1]),int(sys.argv[2]); O=H+'vx/'; os.makedirs(O,exist_ok=True); ses(1); fl=sys.argv[3] if len(sys.argv)>3 else None
    for j,(c,v,t) in enumerate(liste()):
        if j%n!=i or (fl and v not in fl.split(',') and c not in fl.split(',')) or (not fl and os.path.exists(O+c+'.wav')): continue
        try: a=parle(v,t); sf.write(O+c+'.wav',a,SR); open(O+c+'.txt','w').write(v+'\t'+t)
        except Exception as e: print('ERR',c,v,t[:50],repr(e)[:200],flush=True)
