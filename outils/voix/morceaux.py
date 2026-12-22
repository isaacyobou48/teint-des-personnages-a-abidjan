from studio import *
import fabrique as FB
# voix des chanteurs (inventées, aucune imitation d'artiste)
S='ff_siwis'
FB.P.update({'mc1':(({'am_fenrir':.5,'am_onyx':.3,'pm_alex':.2},{S:.35,'im_nicola':.65}),.7,1.05,.94,.4,1.2),'mc2':(({'am_liam':.5,'am_puck':.5},{S:.45,'im_nicola':.55}),.6,1.05,1.03,.4,1.2),'chant1':(({'am_michael':.5,'am_puck':.3,'im_nicola':.2},{S:.5,'im_nicola':.5}),.6,.95,1.0,.3,1.1),'chant2':(({'hm_omega':.5,'pm_alex':.5},{S:.5,'im_nicola':.5}),.8,.95,.96,.3,1.1),'chant3':(({'am_echo':.6,'em_alex':.4},{S:.5,'im_nicola':.5}),.7,.95,1.05,.3,1.1),'choeurf':(({S:.4,'af_nova':.6},{S:.9,'af_nova':.1}),.6,.95,1.02,.3,1.1),
'dj1':(({'am_adam':.5,'pm_alex':.5},{S:.45,'im_nicola':.55}),.7,1.0,.92,.5,1.4),'dj2':(({S:.3,'af_heart':.4,'af_kore':.3},{S:.85,'af_heart':.15}),.45,1.0,.98,.45,1.35)})
CH=perc('HiHat_HitC_v3*'); HO=perc('HiHat_HitO*'); SHK=perc('Mid_ShakerDouble_*'); SHF=perc('Mid_ShakerHighFaster*'); CGH=perc('Quinto_HitN_v3*'); CGF=perc('Quinto_HitFM1*'); CGL=perc('Conga_HitN_v3*'); TUM=perc('Tumba_HitN_v3*'); CLP=perc('Clap_rr*'); SCL=perc('SoloClap*'); BGH=perc('BongoH_Hit1*'); BGL=perc('BongoL_Hit1*'); AGH=perc('Agogo_High_v3*'); AGL=perc('Agogo_Low*'); COW=perc('Cowbell1_Normal*'); CWM=perc('Cowbell1_Muted*'); DRB=perc('Darbuka_1_hit*'); DRS=perc('Darbuka_3_hit*'); CAJ=perc('Cajon_hit1_f*'); WOD=perc('wood_click_f*'); CLV=perc('Claves1*'); GUI=perc('Guiro_Hit*'); TBS=perc('Tamb1_Shake*'); SN2=perc('Snare2_HitSN_v7*')
def drill(): # rap ivoire, version drill : « Babi la nuit »
    p=Piste(142,60); K=kick(46,.38,.4); SN=snare(200,.24); H_=hat(); HOo=hat(o=1); ch=[[57,60,64],[53,57,60],[55,59,62],[52,56,59]]; bs=[33,29,31,28]
    for m in range(60):
        c=ch[(m//2)%4]; b=bs[(m//2)%4]; deb=m<4; pont=36<=m<38
        # guitare sombre en arpège
        for j,n in enumerate([0,2,1,2,0,2,1,3]): x=(c+[c[0]+12])[n]+12; p.note('gt','acoustic_guitar_nylon',x,m*16+j*2,3.2,.62 if j%4==0 else .42,-.25 if j%2 else .2)
        if m%2==0: [p.note('pad','pad_2_warm',x,m*16,32,.16) for x in c]; p.note('kal','kalimba',c[2]+24,m*16+6,4,.35,.4); p.note('kal','kalimba',c[1]+24,m*16+22,4,.3,-.4)
        if deb or pont: continue
        kp='x.....x...x.....' if m%2==0 else 'x..x......x..x..'; p.motif('kick',K,kp,m,1.,hum=0); p.kk+=[m*16+j for j,q in enumerate(kp) if q=='x']
        p.pose('sn',SN,m*16+8,.95); m%2 and p.pose('sn',SN,m*16+14,.45); m%4==3 and [p.pose('cl',CLP[j%6],m*16+13+j,.3) for j in range(3)]
        hp='x.xx.xx.x.xx.xx.'; p.motif('hh',H_,hp,m,.55,.12,hum=.002)
        if m%2: [p.pose('hh',H_,m*16+12+j*.6667,.30+.05*j,-.2) for j in range(6)]
        if m%4==2: p.pose('hh',HOo,m*16+6,.35,.2)
        p.motif('cg',CGH,'...x.....x....x.',m,.20,-.45); p.motif('cg',CGL,'......x.....x...',m,.22,.45)
        for a,l,n,g in ([(0,5.5,b,None),(6,3.6,b,b+7),(10,5.5,b+12 if m%4==1 else b,b)] if m%2==0 else [(0,3,b,None),(3,6.5,b,b+3 if m%4==3 else None),(10,2.8,b+7,None),(13,3,b+5,b)]): p.pose('808',b808(n,l*p.d,g),m*16+a,.95)
    R=['Babi la nuit, Babi la nuit !','Les néons brillent, personne ne fuit !','Petit du ghetto, grand dans l’esprit !','Babi la nuit, Babi la nuit !']
    C1=['Je viens de Yop, j’ai grandi dans le bruit','Maman m’a dit : mon fils, reste poli','Wari dans la poche, le cœur au pays','Demande dans le quartier, demande aux amis','Gbaka dans le virage, le chauffeur fait son film','La lagune sous la lune, on traverse la ville','Ils parlent, ils parlent, moi je reste tranquille','Comme un vieux caïman, doucement je m’enfile']
    C2=['Treichville, Adjamé, Cocody, Koumassi','Partout où je passe, on me dit : assieds-toi ici','J’ai mangé garba à midi, attiéké la nuit','Le succès, ça se partage, c’est comme un plat de riz','On m’a fermé la porte, je suis passé par le toit','Aujourd’hui le même vigile me dit : bonjour, le roi','Je n’ai pas oublié d’où je viens, ni pourquoi','Babi, c’est ma couronne, je la porte tout droit']
    gam={9,0,2,4,7}
    def refrain(m0):
        for i,l in enumerate(R): voix(p,'vx',m0*16+i*32,l,'mc1',6.6,1.,gamme=gam,fort=.9); voix(p,'ch',m0*16+i*32,l,'chant1',6.6,.42,.45 if i%2 else -.45,gamme=gam,fort=.95,oct=0)
    for i,l in enumerate(['Han !','Babi, on est là !']): voix(p,'ad',(1+i*2)*16+8,l,'mc2',2 if i else 1,.6,.3)
    refrain(4)
    for i,l in enumerate(C1): voix(p,'vx',(12+i*2)*16,l,'mc1',7.4,1.05,grille=2,gamme=gam,fort=.35)
    refrain(28)
    voix(p,'vx',36*16+2,'Faut pas dormir, Abidjan ne dort pas.','mc2',5,.9)
    for i,l in enumerate(C2): voix(p,'vx',(38+i*2)*16,l,'mc2',7.4,1.05,grille=2,gamme=gam,fort=.35)
    refrain(52)
    for i,(m,l) in enumerate([(13,'Yop !'),(17,'Han !'),(21,'Eh !'),(27,'Doucement !'),(41,'Eh !'),(43,'Garba !'),(49,'Le roi !'),(51,'Han !')]): voix(p,'ad',m*16+13,l,'mc1' if m>30 else 'mc2',1,.42,.5 if i%2 else -.5)
    ecrit(p.mixe({'kick':.95,'808':.80,'sn':.62,'cl':.5,'hh':.42,'gt':.50,'kal':.5,'pad':.8,'cg':.7,'vx':1.55,'ch':.62,'ad':.9},duck=('808','pad'),rv={'gt':.25,'vx':.10,'ch':.3,'ad':.5,'sn':.12,'kal':.4},echo={'ad':(3,.35)}),'babi_la_nuit')
    for k in('vx','ch','ad'): p.b.pop(k,None)
    a=p.mixe({'kick':1.,'808':.85,'sn':.7,'cl':.6,'hh':.5,'gt':.45,'kal':.35,'pad':.7,'cg':1.2},duck=('808','pad'),rv={'gt':.2,'sn':.15}); i=int(p.t(4*16)*SR); n=int(16*16*p.d*SR); x=a[i:i+n+int(.6*SR)].copy(); ecrit(x,'combat')
def koro(): # rap ivoire mélodique, afro : « Kôrô »
    p=Piste(104,32,.05); K=kick(50,.36,.3); SN=snare(210,.18,.8); ch=[[60,64,67,71],[57,60,64,67],[62,65,69,72],[55,59,62,65]]; bs=[36,33,38,31]; gam={0,2,4,7,9}
    for m in range(32):
        c=ch[m%4]; b=bs[m%4]; deb=m<2; pont=20<=m<22
        for j,n in [(0,0),(3,2),(6,1),(8,3),(11,2),(14,1)]: p.note('gt','electric_guitar_clean',c[n]+12,m*16+j,2.6,.50+rng.random()*.1,.35)
        for j,n in [(2,1),(5,3),(10,2),(13,0)]: p.note('g2','electric_guitar_muted',c[n]+12,m*16+j,1.6,.45,-.45)
        [p.note('ep','electric_piano_1',x,m*16,15,.22) for x in c]
        if deb: p.motif('shk',SHK,'x.o.x.o.x.o.x.o.',m,.3,.2); continue
        kp='x..x..x...x..x..' if not pont else '................'; p.motif('kick',K,kp,m,1.,hum=0); p.kk+=[m*16+j for j,q in enumerate(kp) if q=='x']
        p.motif('rim',CLV,'...x..x.....x...',m,.34,.1); p.pose('sn',SN,m*16+12,.55); p.motif('shk',SHK,'xoxoxoxoxoxoxoxo',m,.30,.25); p.motif('cg',CGH,'..x..x....x..xx.',m,.34,-.4); p.motif('cg',TUM,'x......x...x....',m,.36,.4); m%4==3 and p.motif('cg',BGH,'........xoxoxxxx',m,.30,-.2)
        for a,l,n in [(0,2.8,b),(3,2.8,b),(6,3.6,b+7),(10,2.6,b),(13,2.8,b+12)]: p.note('bs','electric_bass_finger',n,m*16+a,l,.95)
        if m%8 in(6,7): [p.note('br','brass_section',x+12,m*16+a,l,.35) for a,l in((0,2),(3,2),(6,5)) for x in c[:3]]
    R=[('Kôrô, kôrô, on est ensemble',[67,67,69,67,64,62,64,64]),('Même quand le sol, même quand le sol tremble',[67,67,69,67,64,62,64,62,60,60,60]),('Kôrô, kôrô, on est ensemble',[72,72,74,72,69,67,69,69]),('Babi la belle nous rassemble',[67,69,67,64,62,64,62,60])]
    C1=['J’ai connu les jours sans, j’ai connu les jours où','On partageait un pain à quatre, on riait comme des fous','Maintenant ça va un peu, mais je n’oublie pas le trou','Celui qui m’a tendu la main, il est assis chez nous','La go me demande : mon type, tu penses à quoi ?','Je pense à la maman, je lui construis un toit','Le succès, c’est petit petit, faut monter droit','Et si je tombe demain, kôrô, relève-moi']
    def refrain(m0,k=1.):
        for i,(l,n) in enumerate(R):
            N=[x-12 for x in n]; voix(p,'vx',(m0+i*2)*16,l,'chant1',7,1.*k,notes=N,fort=.92); voix(p,'ch',(m0+i*2)*16,l,'choeurf',7,.38*k,.4,notes=n,fort=.95); voix(p,'ch',(m0+i*2)*16,l,'chant3',7,.38*k,-.4,notes=[x-12+(4 if x%12 in(0,5,7) else 3) for x in n],fort=.95)
    refrain(2)
    for i,l in enumerate(C1): voix(p,'vx',(10+i+(2 if i>7 else 0))*16,l,'mc2',4,1.05,gamme=gam,fort=.6)
    voix(p,'vx',18*16+2,'Kôrô ! On ne lâche pas, hein !','mc1',4,.9); voix(p,'vx',20*16+2,'Tout le monde chante avec nous !','mc1',5,.9)
    refrain(22,1.05)
    ecrit(p.mixe({'kick':.85,'bs':.85,'sn':.5,'rim':.7,'shk':.5,'cg':.8,'gt':.62,'g2':.5,'ep':.7,'br':.6,'vx':1.6,'ch':.6},duck=('bs','ep'),rv={'gt':.2,'vx':.14,'ch':.35,'br':.25,'cg':.12},echo={'g2':(3,.3)}),'koro')
def decale(): # coupé-décalé avec atalaku : « Décale Cocody »
    p=Piste(136,48); K=kick(52,.30,.45); SN=snare(230,.15,1.1); ch=[[57,60,64],[53,57,60],[60,64,67],[55,59,62]]; bs=[33,29,36,31]
    for m in range(48):
        c=ch[m%4]; b=bs[m%4]; deb=m<4; pont=24<=m<28; plein=not deb and not pont
        if not deb: p.motif('kick',K,'x...x...x...x...',m,1.,hum=0); p.kk+=[m*16+j for j in(0,4,8,12)]
        p.motif('dr',DRB,'..x..x..x..x..x.' if m%2==0 else '..x..x..x.x.xxxx',m,.42,-.3); p.motif('dr',DRS,'x..xx.x.x..xx.xx',m,.34,.3); p.motif('shk',SHF,'xoxoxoxoxoxoxoxo',m,.32,.15)
        if plein: p.motif('sn',SN,'...x..x....x..x.' if m%4!=3 else '...x..x.x.xxxxxx',m,.55,hum=.002); p.motif('cow',COW,'x..x..x...x.x...',m,.20,.35); p.motif('cl',CLP,'....x.......x...',m,.5)
        for j,n in enumerate([0,2,1,2,0,1,2,1]): 
            if not pont: p.note('gt','electric_guitar_clean',c[n]+12+(12 if j%4==3 else 0),m*16+j*2+(1 if j%2 else 0),1.8,.5,.3)
        if not deb: [p.note('bs','synth_bass_1',n,m*16+a,l,.85) for a,l,n in [(0,2,b),(3,2,b),(6,2,b+7),(8,2,b),(11,2,b+12),(14,1.6,b+7)]]
        if plein and (m//4)%2: 
            for a,l,n in [(0,1.5,2),(2,1.5,2),(3,2.5,1),(6,1.5,2),(8,1.5,0),(10,3,1)]: p.note('ld','lead_2_sawtooth',c[n]+24,m*16+a,l,.22,-.1); p.note('br','brass_section',c[n]+12,m*16+a,l,.35,.1)
    A=[(1,'Eh, eh, eh !',2),(2,'Abidjan, vous êtes là ?',4),(4,'On décale, on décale !',3),(5,'On décale, on décale !',3),(6,'À gauche ! À gauche !',3),(7,'À droite ! À droite !',3),(8,'On baisse, on baisse, on baisse !',4),(10,'Et on monte, on monte, on monte !',4),(12,'Cocody, faites du bruit !',4),(14,'Yopougon, faites du bruit !',4),(16,'Treichville, faites du bruit !',4),(18,'Faut pas dormir, faut danser !',4),(20,'Le DJ, monte le son !',3),(22,'Un petit pas devant, un petit pas derrière !',5),(24,'Doucement… doucement…',4),(25,'Personne ne bouge…',4),(27,'Tu es prêt ? Tu es prêt ?',3),(28,'On décale, on décale !',3),(29,'Décalez, décalez !',3),(30,'Marcory est dans la place !',4),(32,'Le vieux père aussi, il danse !',4),(34,'Tantie, dépose le pagne, viens danser !',5),(36,'À gauche ! À gauche !',3),(37,'À droite ! À droite !',3),(38,'On baisse, on baisse, on baisse !',4),(40,'Et on monte, on monte, on monte !',4),(42,'Merci, Babi ! Merci !',3),(44,'On est ensemble, dèh !',3)]
    for i,(m,l,t) in enumerate(A): voix(p,'vx',m*16,l,'dj1' if i%5!=3 else 'mc2',t,1.,grille=2 if t<4 else 4)
    for m in range(4,24): m%2 and voix(p,'ch',m*16+12,'Eh !','chant2',.8,.5,.4) is not None and voix(p,'ch',m*16+12,'Eh !','chant3',.8,.5,-.4)
    for m in range(28,46): m%2 and voix(p,'ch',m*16+12,'Eh !','chant2',.8,.5,.4) is not None and voix(p,'ch',m*16+12,'Eh !','choeurf',.8,.5,-.4)
    ecrit(p.mixe({'kick':.95,'bs':.75,'sn':.5,'cl':.45,'dr':.85,'shk':.45,'cow':.6,'gt':.55,'ld':.5,'br':.6,'vx':1.35,'ch':.9},duck=('bs','gt'),rv={'vx':.16,'ch':.3,'sn':.12,'br':.2,'dr':.1},echo={'vx':(3,.22)}),'decale_cocody')
def biama(): # ambiance biama : « Biama Show »
    p=Piste(126,44); K=kick(50,.32,.4); SN=snare(215,.16,1.); ch=[[62,65,69],[62,65,69],[58,62,65],[60,64,67]]; bs=[38,38,34,36]
    for m in range(44):
        c=ch[m%4]; b=bs[m%4]; deb=m<4; pont=22<=m<24
        p.motif('tam',TUM,'x..x..x.x..x..x.',m,.50,-.2); p.motif('tam',CGL,'..x.x..x..x.xx.x',m,.42,.25); p.motif('tam',CGH,'x.xx.x.xx.xx.xxx' if m%4==3 else '....x..x....x.xx',m,.38,.4); p.motif('shk',SHK,'x.o.x.o.x.o.x.o.',m,.4,-.1); p.motif('ag',AGH,'x...x.x...x...x.',m,.16,.5); p.motif('ag',AGL,'..x.....x...x...',m,.16,.4)
        if deb: p.motif('cl',SCL,'x...x...x...x...',m,.5); continue
        if not pont: p.motif('kick',K,'x...x...x...x.x.' if m%4==3 else 'x...x...x...x...',m,1.,hum=0); p.kk+=[m*16+j for j in(0,4,8,12)]; p.motif('sn',SN,'....x..x....x..x',m,.5,hum=.002); p.motif('cl',CLP,'....x.......x...',m,.5)
        L=[(0,0),(3,0),(6,7),(7,5),(10,0),(12,3),(14,5)] if m%2==0 else [(0,0),(2,0),(3,7),(6,10),(8,7),(11,5),(13,3),(14,0)]
        for a,n in L: p.pose('log',logd(b+n,.42),m*16+a,.8 if a%4==0 else .62)
        if (m//4)%2: [p.note('mr','marimba',c[n]+12,m*16+a,2,.6,-.3) for a,n in [(0,2),(2,1),(3,2),(6,0),(8,2),(10,1),(11,2),(14,1)]]
        if m%8 in(6,7): [p.note('br','brass_section',x+12,m*16+a,l,.42) for a,l in((0,1.5),(3,1.5),(6,4)) for x in c]
    A=[(0,'Biama !',2,1),(2,'Biama !',2,1),(4,'Qui est fatigué ?',2,2),(6,'Qui est fatigué ?',2,2),(8,'Petit pas, petit pas, petit pas…',4,0),(9,'Grand pas !',2,0),(10,'Petit pas, petit pas, petit pas…',4,0),(11,'Grand pas !',2,0),(12,'Tourne, tourne, tourne, tourne…',4,0),(13,'Arrête !',2,0),(14,'Levez les mains, levez les mains !',4,0),(16,'Tapez dans les mains !',3,0),(18,'La barbe est là, la joie est là !',4,0),(20,'Le tonton est là, la tantie est là !',4,0),(22,'Tout le monde s’assoit…',4,0),(23,'Debout !',2,0),(24,'Biama !',2,1),(26,'Biama !',2,1),(28,'Qui est fatigué ?',2,2),(30,'Petit pas, petit pas, petit pas…',4,0),(31,'Grand pas !',2,0),(32,'Tourne, tourne, tourne, tourne…',4,0),(33,'Arrête !',2,0),(34,'Même le voisin danse, même le chien danse !',4,0),(36,'Babi, c’est la joie !',3,0),(38,'Biama !',2,1),(40,'Biama !',2,1)]
    for m,l,t,r in A:
        voix(p,'vx',m*16,l,'mc1',t,1.05,grille=2 if t<3 else 4)
        if r: [voix(p,'ch',m*16+(8 if r==1 else 10),'Show !' if r==1 else 'Personne !',q,1.6,.55,pn) for q,pn in(('chant2',.4),('chant3',-.4),('choeurf',0.))]
    ecrit(p.mixe({'kick':.9,'log':.85,'tam':.85,'sn':.45,'cl':.5,'shk':.5,'ag':.6,'mr':.6,'br':.55,'vx':1.65,'ch':1.},duck=('log',),rv={'vx':.14,'ch':.35,'tam':.14,'mr':.25,'br':.2}),'biama_show')
def zouglou(): # zouglou : « Babi est doux »
    p=Piste(100,40,.10); ch=[[60,64,67],[65,69,72],[67,71,74],[60,64,67]]; bs=[36,41,43,36]
    for m in range(40):
        c=ch[m%4]; b=bs[m%4]; deb=m<4
        for j,n in [(0,0),(2,1),(3,2),(5,1),(7,2),(8,0),(10,2),(11,1),(13,2),(15,1)]: p.note('gt','acoustic_guitar_nylon',c[n],m*16+j,2.6,.7,-.3)
        for j,n in [(0,2),(3,1),(6,2),(8,0),(11,2),(14,1)]: p.note('g2','electric_guitar_clean',c[n]+12,m*16+j,2.2,.42,.35)
        p.motif('tam',TUM,'x.....x.x...x...',m,.60,-.15); p.motif('tam',CGL,'..x.x..x..x..x.x',m,.42,.2); p.motif('tam',CGF,'....x.......x..x',m,.42,.35); p.motif('ag',COW,'x..x..x...x.x...',m,.18,.45); p.motif('shk',SHK,'x.oox.oox.oox.oo',m,.42,.1)
        if deb: continue
        p.motif('kick',kick(55,.28,.25,90),'x.......x.......',m,.8); p.motif('cl',SCL,'....x.......x...',m,.45,.1); p.motif('cl',CLP,'....x.......x...',m,.35,-.1)
        [p.note('bs','electric_bass_finger',n,m*16+a,l,.9) for a,l,n in [(0,3,b),(4,2,b+7),(6,2,b+4),(8,3,b),(12,2,b+7),(14,2,b+9)]]
        if m%8==7: [p.note('ac','accordion',x+12,m*16+a,l,.3) for a,l in((0,3),(4,3),(8,7)) for x in c[1:]]
    CP=[('La vie est dure, mais on va rire',[64,64,65,67,67,65,64,62,60]),('Le loyer attend, il peut dormir',[65,65,67,69,69,67,65,64,65]),('Mon voisin a tout, moi je n’ai rien',[67,67,69,71,71,69,67,65,67]),('Mais quand il mange, il me tend la main',[67,65,64,64,62,64,62,60,60]),
        ('Le gbaka est plein, on se serre un peu',[64,64,65,67,67,65,64,62,60]),('Le chauffeur dit : y’a place pour deux',[65,65,67,69,69,67,65,64,65]),('On n’a pas l’argent, mais on a le temps',[67,67,69,71,71,69,67,65,67]),('Et le temps, mon frère, ça fait des grands',[67,65,64,64,62,64,62,60,60])]
    RF=[('Babi est doux, Babi est sucré',[67,67,69,72,72,71,69,67,67]),('Faut pas pleurer, faut pas pleurer',[69,69,67,69,69,69,67,65]),('Babi est doux, Babi est sucré',[71,71,72,74,74,72,71,69,71]),('Demain le soleil va se lever',[72,71,69,67,65,64,62,62,60])]
    for i,(l,n) in enumerate(CP):
        m=4+i*2 if i<4 else 20+(i-4)*2; voix(p,'vx',m*16,l,'chant2',7,1.,notes=[x-12 for x in n],fort=.85); i%2 and voix(p,'ch',m*16+28,'Eh, eh !','chant3',1.6,.5,.4)
    for m0 in(12,28):
        for i,(l,n) in enumerate(RF):
            for q,pn,tr,v in(('chant2',0,-12,.8),('chant3',.45,-12+0,.5),('chant1',-.45,-8,.42),('choeurf',.2,0,.5)): voix(p,'ch' if q!='chant2' else 'vx',(m0+i*2)*16,l,q,7,v,pn,notes=[x+(tr if tr!=-8 else -12+(4 if x%12 in(0,5,7) else 3)) for x in n],fort=.92)
    voix(p,'vx',1*16,'Ça, c’est pour tous ceux qui se débrouillent !','dj1',6,.8); voix(p,'vx',36*16,'On est ensemble, dèh !','chant2',4,.8)
    ecrit(p.mixe({'kick':.6,'bs':.85,'tam':1.,'cl':.6,'shk':.5,'ag':.5,'gt':.75,'g2':.5,'ac':.6,'vx':1.25,'ch':.85},rv={'gt':.15,'vx':.16,'ch':.35,'tam':.14,'ac':.3,'cl':.2}),'babi_est_doux')
def libre(): # la chanson d'Aïcha : « Babi Libre »
    p=Piste(96,40,.04); K=kick(50,.36,.25); ch=[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,67]]; bs=[33,29,36,31]
    for m in range(40):
        c=ch[m%4]; b=bs[m%4]; deb=m<4; pont=24<=m<28
        for j,n in [(0,0),(2,2),(4,1),(6,3),(8,2),(10,1),(12,3),(14,2)]: p.note('gt','acoustic_guitar_nylon',c[n]+12,m*16+j,3.2,.6,-.2)
        [p.note('pad','pad_2_warm',x,m*16,16.5,.2) for x in c]; m%2==0 and p.note('kal','kalimba',c[3]+12,m*16+3,3,.5,.4); m%2 and [p.note('kal','kalimba',c[n]+24,m*16+a,2,.4,.4) for a,n in((6,0),(8,1),(11,2))]
        if deb: continue
        if not pont: p.motif('kick',K,'x..x..x.x..x..x.' if m>=12 else 'x.......x.......',m,.9); p.kk+=[m*16,m*16+8]
        p.motif('rim',CLV,'....x..x....x...',m,.28,.1); p.motif('shk',SHK,'x.oox.oox.oox.oo',m,.34,.2); p.motif('cg',CGH,'..x..x....x..x..',m,.3,-.35); p.motif('cg',TUM,'x.....x...x.....',m,.32,.35); m%4==3 and p.motif('cg',BGH,'........x.x.xxxx',m,.24,-.2)
        [p.note('bs','electric_bass_finger',n,m*16+a,l,.85) for a,l,n in [(0,3,b),(3,2.5,b),(6,2,b+7),(8,3,b),(11,3,b+12),(14,1.8,b+7)]]
        if m>=28: [p.note('st','choir_aahs',x+12,m*16,16,.2,.2) for x in c[:3]]
    RF=[('Abidjan, ma ville, ma liberté',[69,71,72,72,71,69,67,69,69]),('Sur la lagune, le soleil s’est levé',[65,67,69,69,67,65,67,69,65,64]),('Abidjan, ma ville, ma liberté',[72,74,76,76,74,72,71,72,72]),('Même dans la nuit, je t’ai retrouvée',[71,72,74,74,72,71,69,67,69])]
    CP=[('Tu m’as vue petite courir au marché',[64,64,65,67,67,65,64,62,64,64]),('Les pieds dans la terre, la tête levée',[65,65,64,65,67,65,64,62,60,60]),('Tu m’as vue tomber, tu m’as vue chanter',[67,67,69,71,71,69,67,69,67,64]),('Et chaque matin, tu m’as fait marcher',[62,64,65,67,65,64,62,62,64,64]),('Ils voulaient nous vendre le ciel et le port',[64,64,65,67,67,65,64,62,64,64,64]),('Mais Babi se lève et Babi est fort',[65,65,64,65,67,65,64,62,60,60])]
    for i,(l,n) in enumerate(CP[:4]): voix(p,'vx',(4+i*2)*16,l,'aicha',7,1.,notes=n,fort=.88)
    def ref(m0,k):
        for i,(l,n) in enumerate(RF): voix(p,'vx',(m0+i*2)*16,l,'aicha',7.2,1.08,notes=n,fort=.92); k and [voix(p,'ch',(m0+i*2)*16,l,q,7.2,.4,pn,notes=[x+t for x in n],fort=.95) for q,pn,t in(('choeurf',.4,0),('chant1',-.4,-12))]
    ref(12,0)
    for i,(l,n) in enumerate(CP[4:]): voix(p,'vx',(20+i*2)*16,l,'aicha',7,1.,notes=n,fort=.88)
    voix(p,'vx',25*16,'Babi… c’est la liberté.','aicha',7,.95)
    ref(28,1)
    a=p.mixe({'kick':.75,'bs':.8,'rim':.6,'shk':.45,'cg':.75,'gt':.7,'kal':.55,'pad':.75,'st':.7,'vx':1.3,'ch':.8},duck=('bs','pad'),rv={'gt':.2,'vx':.24,'ch':.4,'kal':.4,'st':.4,'cg':.12},echo={'vx':(6,.16)}); ecrit(a,'babi_libre')
    # le même refrain, voix seule, pour la scène du studio
    v=voix(p,'solo',0,'Abidjan, ma ville… ma liberté','aicha',7,1.,notes=RF[0][1],fort=.9); q=Piste(96,2); q.pose('v',v,0); sf.write(H+'mus/solo.wav',q.mixe({'v':1},rv={'v':.35}),SR)
def lagune(): # instrumental de nuit : « Lagune »
    p=Piste(98,24,.06); ch=[[57,60,64,67],[62,65,69,72],[55,59,62,65],[60,64,67,71]]; bs=[33,38,31,36]; mel=[[76,None,74,72,None,69,72,None],[74,None,72,69,None,65,69,None],[71,None,74,71,None,67,71,None],[72,None,71,67,None,64,67,None]]
    for m in range(24):
        c=ch[m%4]; b=bs[m%4]; [p.note('ep','electric_piano_1',x,m*16+a,l,.34) for a,l in((0,6),(6,9)) for x in c]
        for j,n in [(3,2),(7,1),(11,3),(14,2)]: p.note('g2','electric_guitar_muted',c[n]+12,m*16+j,1.5,.45,-.4)
        p.motif('shk',SHK,'x.oox.oox.oox.oo',m,.36,.2); p.motif('cg',CGH,'..x..x....x..x..',m,.34,-.35); p.motif('cg',TUM,'x.....x...x.....',m,.34,.35); p.motif('rim',CLV,'...x..x....x..x.',m,.2,.1); m>=2 and (p.motif('kick',kick(48,.36,.2),'x..x..x.x..x..x.',m,.8),p.kk.extend([m*16,m*16+8]))
        m>=2 and [p.note('bs','electric_bass_finger',n,m*16+a,l,.85) for a,l,n in [(0,3,b),(3,2.5,b),(7,2,b+7),(8,3,b),(11,3,b+12)]]
        if 4<=m: [p.note('tr','trumpet' if (m//8)%2 else 'acoustic_guitar_nylon',n+(0 if (m//8)%2 else 0),m*16+j*2,2.4,.5) for j,n in enumerate(mel[m%4]) if n and not(m%8 in(6,7) and j<4)]
    ecrit(p.mixe({'kick':.7,'bs':.8,'ep':.7,'g2':.5,'shk':.45,'cg':.7,'rim':.5,'tr':.7},duck=('bs',),rv={'tr':.45,'ep':.2,'g2':.25,'cg':.12},echo={'tr':(3,.25)}),'lagune')
def rond(): # coupé-décalé de rue, basse très présente : « Rond-point »
    p=Piste(120,44); K=kick(48,.36,.4); SN=snare(225,.15,1.1); ch=[[57,60,64],[57,60,64],[53,57,60],[52,56,59]]; bs=[33,33,29,28]
    for m in range(44):
        c=ch[m%4]; b=bs[m%4]; deb=m<4; pont=20<=m<24; plein=not deb and not pont
        p.motif('shk',SHF,'xoxoxoxoxoxoxoxo',m,.40,.15); p.motif('dr',DRB,'x..x..x...x.x...' if m%2==0 else 'x..x..x...x.xxxx',m,.42,-.3)
        if not deb: p.motif('kick',K,'x..x..x.x..x..x.' if m%4==3 else 'x...x..xx...x...',m,1.,hum=0); p.kk+=[m*16+j for j in(0,4,8,12)]
        if plein: p.motif('sn',SN,'...x..x....x..x.' if m%4!=3 else '...x..x.xx.xxxxx',m,.55,hum=.002); p.motif('cl',CLP,'....x.......x...',m,.45); p.motif('cow',COW,'x..x..x...x.x...',m,.17,.4)
        if not deb: [p.note('bs','synth_bass_1',n,m*16+a,l,.95) for a,l,n in ([(0,2.6,b),(3,2.6,b),(6,1.8,b+12),(8,2.6,b),(11,2.6,b+7),(14,1.8,b+10 if b!=28 else b+8)] if m%2==0 else [(0,2.6,b),(3,2.6,b),(6,1.8,b+7),(8,2,b+12),(10,1.5,b+10 if b!=28 else b+8),(12,3.5,b+7)])]
        for j,n in [(0,0),(1.5,2),(3,1),(6,2),(8,0),(9.5,2),(11,1),(14,2)]: pont or p.note('gt','electric_guitar_clean',c[n]+12,m*16+j,1.6,.5,.32)
        for j,n in [(2,1),(5,2),(10,1),(13,2)]: p.note('g2','electric_guitar_muted',c[n]+24,m*16+j,1.2,.38,-.4)
        if (m//8)%2==1 or pont:
            for a,l,n in ([(0,1.4,2),(3,1.4,2),(6,1.8,1),(8,1.4,2),(11,3.5,0)] if m%2==0 else [(0,1.4,0),(3,1.4,1),(6,1.8,2),(8,6,1)]): p.note('br','brass_section',c[n]+12,m*16+a,l,.42,.1); p.note('br','trumpet',c[n]+24,m*16+a,l,.30,-.1)
    A=[(1,'Adjamé, on est dehors !',4),(4,'Eh, eh, eh !',2),(8,'Marche, marche, marche !',3),(10,'Arrête-toi là !',3),(12,'On fait rond, rond, rond-point !',4),(14,'On fait rond, rond, rond-point !',4),(20,'Doucement… regarde le rythme…',5),(22,'La main devant, la main derrière !',4),(24,'On fait rond, rond, rond-point !',4),(26,'On fait rond, rond, rond-point !',4),(32,'Vendeuse, client, chauffeur, tout le monde !',5),(36,'On fait rond, rond, rond-point !',4),(38,'On fait rond, rond, rond-point !',4)]
    for i,(m,l,t) in enumerate(A): voix(p,'vx',m*16,l,'dj1' if i%4!=2 else 'mc2',t,1.,grille=2 if t<4 else 4)
    for m in range(12,44): (m<20 or m>=24) and m%4==3 and [voix(p,'ch',m*16+8,'Eh !',q,.8,.5,pn) for q,pn in(('chant2',.4),('choeurf',-.4))]
    ecrit(p.mixe({'kick':.66,'bs':.46,'sn':.62,'cl':.55,'dr':.95,'shk':.65,'cow':.7,'gt':.85,'g2':.7,'br':.72,'vx':1.25,'ch':.9},duck=('bs','gt'),rv={'vx':.16,'ch':.3,'br':.22,'dr':.1,'gt':.1},echo={'vx':(3,.2)}),'rond_point')
def marche(): # highlife : « Grand marché »
    p=Piste(112,40,.08); K=kick(55,.30,.25,100); ch=[[60,64,67],[65,69,72],[60,64,67],[67,71,74]]; bs=[36,41,36,43]; M1=[(0,2,76),(2,2,79),(4,3,81),(8,2,79),(10,2,76),(12,3,74)]; M2=[(0,2,77),(2,2,81),(4,3,84),(8,2,81),(10,2,79),(12,3,77)]; M3=[(0,2,79),(2,2,76),(4,2,74),(6,2,76),(8,5,72)]; M4=[(0,2,74),(2,2,71),(4,2,74),(6,2,77),(8,4,74),(13,2,71)]
    for m in range(40):
        c=ch[m%4]; b=bs[m%4]; deb=m<2; s1=(m//8)%5
        for j,n,o in [(0,0,12),(2,2,12),(3,1,12),(5,2,12),(6,0,24),(8,2,12),(10,1,12),(11,2,12),(13,0,24),(14,2,12)]: p.note('gt','electric_guitar_clean',c[n]+o,m*16+j,2.2,.50,.38)
        for j,n in [(0,2),(3,1),(4,0),(7,1),(8,2),(11,1),(12,0),(15,1)]: p.note('g2','acoustic_guitar_nylon',c[n],m*16+j,2.2,.6,-.38)
        p.motif('shk',SHK,'x.oox.oox.oox.oo',m,.42,.1); p.motif('ag',AGH,'x..x...x..x.x...',m,.20,.5); p.motif('ag',AGL,'......x.......x.',m,.18,.5); p.motif('cg',TUM,'x.....x...x.....',m,.50,-.15); p.motif('cg',CGL,'..x.x..x..x..x.x',m,.38,.2)
        if deb: continue
        p.motif('kick',K,'x...x...x...x...',m,.8,hum=0); p.kk+=[m*16+j for j in(0,4,8,12)]; p.motif('hh',HO,'..x...x...x...x.',m,.16,.2); p.motif('rim',CLV,'x..x..x...x.x...',m,.22,-.2); m%8==7 and p.motif('cg',BGH,'........xxxxxxxx',m,.3)
        [p.note('bs','electric_bass_finger',n,m*16+a,l,.95) for a,l,n in [(0,2.4,b),(3,2.4,b+4),(6,2.2,b+7),(8,2.4,b+12),(11,2.2,b+7),(14,2,b+4)]]
        if m>=4 and s1 in(0,2,4):
            for a,l,n in (M1,M2,M3,M4)[m%4]: p.note('br','trumpet',n,m*16+a,l,.42,.12); p.note('br','brass_section',n-12+(0 if m%2 else 0),m*16+a,l,.32,-.12)
        elif m>=4 and s1==3: [p.note('ac','accordion',n-0,m*16+a,l,.34,.1) for a,l,n in (M3,M4,M1,M2)[m%4]]
        elif m>=4: [p.note('mr','marimba',n,m*16+a,l,.62,-.1) for a,l,n in (M2,M1,M4,M3)[(m+1)%4]]
    A=[(2,'Tomate, piment, gombo frais !',4,'choeurf',0),(6,'Venez, venez, venez !',3,'choeurf',1),(14,'Le marché est ouvert !',4,'chant2',0),(22,'Venez, venez, venez !',3,'choeurf',1),(30,'Adjamé, merci !',3,'chant2',0),(34,'Venez, venez, venez !',3,'choeurf',1)]
    for m,l,t,q,r in A: voix(p,'vx',m*16+(8 if r else 0),l,q,t,.8,.1,gamme={0,2,4,7,9},fort=.85); r and voix(p,'vx',m*16+8,l,'chant3',t,.45,-.3,gamme={0,2,4,7,9},fort=.85)
    ecrit(p.mixe({'kick':.42,'bs':.48,'cg':.80,'shk':.5,'ag':.55,'hh':.5,'rim':.5,'gt':.7,'g2':.6,'br':.62,'ac':.6,'mr':.7,'vx':.95},duck=('bs',),rv={'gt':.15,'br':.28,'ac':.3,'mr':.25,'cg':.12,'vx':.25}),'grand_marche')
def paille(): # zouglou de maquis, tambours et bouteilles : « Sous la paillote »
    p=Piste(104,36,.10); ch=[[62,65,69],[58,62,65],[60,64,67],[62,65,69]]; bs=[38,34,36,38]; gam={2,4,5,7,9,0}
    for m in range(36):
        c=ch[m%4]; b=bs[m%4]; deb=m<4; tb=16<=m<20
        p.motif('tam',TUM,'x..x..x...x.x...',m,.62,-.2); p.motif('tam',CGL,'..x...x.x...x..x',m,.45,.2); p.motif('tam',CGH,'x.xx.xx.x.xx.xx.' if tb or m%4==3 else '....x..x....x.x.',m,.40,.35); p.motif('bt',COW,'x.xx.x.xx.x.x.x.',m,.19,.5); p.motif('cj',CAJ,'x.....x.x.......',m,.55); p.motif('cl',SCL,'....x.......x..x',m,.5,.1); p.motif('cl',CLP,'....x.......x...',m,.35,-.1); p.motif('shk',SHK,'x.oox.oox.oox.oo',m,.36,-.1)
        if m<2 or tb: continue
        for j,n in [(0,0),(3,2),(4,1),(6,2),(8,0),(11,2),(12,1),(14,2)]: p.note('gt','acoustic_guitar_nylon',c[n]+(12 if j in(6,14) else 0),m*16+j,2.6,.72,-.3)
        if not deb: [p.note('bs','electric_bass_finger',n,m*16+a,l,.92) for a,l,n in [(0,3,b),(3,2.6,b+7),(6,2,b+7),(8,3,b),(11,2.6,b+7),(14,2,b+5)]]
        if m%8 in(6,7): [p.note('fl','flute',n,m*16+a,l,.5,.25) for a,l,n in ([(0,2,81),(2,2,79),(4,3,77),(8,2,76),(10,2,77),(12,4,79)] if m%2==0 else [(0,3,77),(4,2,76),(6,2,74),(8,7,74)])]
    CP=[('Le patron du maquis, il n’est pas pressé',[62,62,64,65,65,64,62,64,65,62,62]),('Il a mis le poisson, il a dit : patientez',[65,65,65,67,69,67,65,64,65,67,64]),('Ma chaise est cassée, je suis bien assis',[62,62,64,65,65,64,62,64,65,62]),('Quand l’ami est là, tout devient joli',[69,69,67,65,64,65,64,62,62,62])]
    RP=[('Eh, on est assis !',[69,69,67,65,65]),('Oh, on est assis !',[65,65,67,64,64]),('Eh, on est assis !',[69,69,67,65,65]),('Sous la paillote !',[67,65,64,62,62])]
    for m0 in(4,20):
        for i,(l,n) in enumerate(CP): voix(p,'vx',(m0+i*2)*16,l,'chant2',6.4,1.,notes=[x-12 for x in n],fort=.86)
    for m0 in(12,28):
        for i in range(4):
            voix(p,'vx',(m0+i)*16,('Qui est là ?','Qui est fatigué ?','Qui est là ?','On est où même ?')[i],'chant2',1.7,.95,notes=[x-12 for x in(65,67,69,69,67)],fort=.8)
            [voix(p,'ch',(m0+i)*16+8,RP[i][0],q,1.9,v,pn,notes=[x+o for x in RP[i][1]],fort=.9) for q,v,pn,o in(('chant3',.6,.4,-12),('chant1',.5,-.4,-12),('choeurf',.55,0,0))]
    [voix(p,'ch',m*16+12,'Eh !',q,.8,.5,pn) for m in(16,17,18,19) for q,pn in(('chant3',.4),('chant2',-.4))]
    voix(p,'vx',18*16,'Tapez la table !','dj1',3,.85); voix(p,'vx',32*16,'Garçon, la même chose !','dj1',3.5,.8)
    ecrit(p.mixe({'tam':1.,'cj':.8,'bt':.6,'cl':.6,'shk':.45,'bs':.9,'gt':.8,'fl':.6,'vx':1.2,'ch':.95},rv={'gt':.15,'vx':.18,'ch':.35,'tam':.14,'fl':.35,'cl':.2}),'paillote')
def yop(): # afro de nuit, log drum : « Nuit de Yop »
    p=Piste(118,40,.05); K=kick(47,.38,.3); ch=[[57,60,64,67],[53,57,60,64],[62,65,69,72],[52,56,59,62]]; bs=[33,29,38,28]; gam={9,0,2,4,7}
    for m in range(40):
        c=ch[(m//2)%4]; b=bs[(m//2)%4]; deb=m<4; pont=20<=m<24
        p.motif('shk',SHF,'xoxoxoxoxoxoxoxo',m,.34,.2); m%2==0 and [p.note('pad','pad_2_warm',x,m*16,32,.20) for x in c]
        for j,n in [(2,1),(5,2),(8,3),(11,2),(14,1)]: p.note('ep','electric_piano_1',c[n]+12,m*16+j,2,.40,-.25)
        if m%4 in(2,3): [p.note('kal','kalimba',n,m*16+a,2.5,.5,.35) for a,n in ([(0,81),(3,79),(6,76),(10,74),(13,76)] if m%4==2 else [(0,79),(3,76),(6,74),(10,72),(12,69)])]
        if deb: continue
        if not pont: p.motif('kick',K,'x...x...x...x...',m,.95,hum=0); p.kk+=[m*16+j for j in(0,4,8,12)]; p.motif('hh',HO,'..x...x...x...x.',m,.18,-.1); p.motif('rim',CLV,'...x..x....x..x.',m,.26,.1); p.motif('cl',CLP,'....x.......x...',m,.4)
        p.motif('cg',CGH,'..x..x..x.x..x..',m,.34,-.4); p.motif('cg',TUM,'x.....x...x...x.',m,.34,.4)
        L=[(0,0),(3,0),(6,12),(7,10),(10,7),(13,0),(14,3)] if m%2==0 else [(2,0),(3,0),(6,7),(8,0),(11,12),(12,10),(14,7)]
        for a,n in L: p.pose('log',logd(b+n if b+n>=28 else b+n+12,.55),m*16+a,.85 if a in(0,3,8) else .65)
        if m>=12 and (m//4)%2==0: [p.note('ld','voice_oohs',n,m*16+a,l,.35,.1) for a,l,n in ([(0,5,76),(6,3,74),(10,5,72)] if m%2==0 else [(0,5,74),(6,3,72),(10,5,69)])]
    A=[(1,'Yop… la nuit est à nous.',5,'mc2',0),(4,'Yopougon ne dort pas',6,'chant1',1),(6,'La rue chante tout bas',6,'chant1',1),(12,'Yopougon ne dort pas',6,'chant1',1),(14,'Viens danser avec moi',6,'chant1',1),(20,'Tu entends la basse ?',4,'mc2',0),(22,'Elle vient de la rue Princesse.',5,'mc2',0),(24,'Yopougon ne dort pas',6,'chant1',1),(26,'La rue chante tout bas',6,'chant1',1),(32,'Yopougon ne dort pas',6,'chant1',1),(34,'Viens danser avec moi',6,'chant1',1)]
    N=[[69,69,72,74,72,69],[67,67,69,72,69,67],[69,69,72,74,72,69],[67,69,72,69,67,69]]; k=0
    for m,l,t,q,r in A:
        if r: n=N[k%4]; k+=1; voix(p,'vx',m*16,l,q,t,.95,notes=[x-12 for x in n],fort=.9); voix(p,'ch',m*16,l,'choeurf',t,.36,.4,notes=n,fort=.93)
        else: voix(p,'vx',m*16,l,q,t,.8)
    ecrit(p.mixe({'kick':.9,'log':.95,'shk':.45,'hh':.5,'rim':.6,'cl':.45,'cg':.75,'ep':.65,'pad':.7,'kal':.55,'ld':.5,'vx':1.15,'ch':.7},duck=('log','pad','ep'),rv={'kal':.4,'ep':.25,'vx':.2,'ch':.4,'ld':.35,'cg':.14,'rim':.2},echo={'kal':(3,.3),'vx':(6,.15)}),'nuit_yop')
if __name__=='__main__':
    for q in sys.argv[1:]: globals()[q]()
