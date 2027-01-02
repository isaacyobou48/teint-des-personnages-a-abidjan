import os; DEPOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRAVAIL=os.environ.get('BABI_TRAVAIL',DEPOT+'/travail')
import re
J=DEPOT+'/babi-libre/js/'
QUI={'La voix du père':'pere','Junior':'junior','Aïcha':'aicha','Moussa':'moussa','Général Buzz':'buzz'}
def cle(i,t):
    h=0x811c9dc5
    for b in (i+'|'+t).encode('utf-8'): h^=b; h=(h*0x01000193)&0xffffffff
    s=''
    while h: h,r=divmod(h,36); s='0123456789abcdefghijklmnopqrstuvwxyz'[r]+s
    return s or '0'
import json
PLUS=[('H',t) for t in ['Hum ! Garba-là est trop doux !','Le piment-là, c’est pas pour les enfants !','Voilà ! Maintenant je peux travailler.','Poulet braisé-là, c’est la vie !','On est bien ici dè !','Ça, c’est ce qu’on appelle manger.','Le travail est fait.']]+[('commercant','En avance ? À Abidjan ? Je vais appeler la presse !'),('commercant','Une minute de plus, et je baissais le rideau.')]+[('kevin',t) for t in ['Sortez tous ! Vers la gare ! Laissez les marchandises !','Un camion de gaz ! Éloignez-vous, vite ! Prenez les enfants !','Mamans, on court ! Je vous achète tout demain, mais là, on court !']]
def dialogues():
    """toutes les répliques des missions, activités et rencontres (py/extrait.cjs lit le code du jeu)"""
    D={}
    for i,t,_ in json.load(open(DEPOT+'/outils/voix/repliques.json')): D[(i,t)]=1
    for i,t in PLUS+[('H',t) for t in json.load(open(DEPOT+'/outils/voix/choix.json'))]:
        for j in(('kevin','aicha') if i=='H' else (i,)): D[(j,t)]=1
    return list(D)
def sans(t):
    """même phrase sans le nom du héros, pour un joueur qui s'est rebaptisé"""
    for a,b in [('@P ?!','Allô ?!'),('Bon. @P. ','Bon. '),(' @F. V',' V'),('Kouamé. @F.','Kouamé.'),('… @P, non.','… Non.'),('Le fils @N. Le même','Te voilà. Le même'),('le fils @N est','le fils est'),('que @P ? ','que… '),('@P ? Rentre','Allô ? Rentre'),('@P ? C’est','Allô ? C’est'),('@P ? Je','Allô ? Je'),('C’est toi @P ?','C’est toi ?'),('Tu dois être @P ?','C’est donc toi ?'),('Isaac','')]: t=t.replace(a,b)
    t=re.sub(r'^@P\. Des','Écoutez. Des',t); t=re.sub(r'^@F\. ','Bonsoir. ',t); t=re.sub(r'^@P, (\w)',lambda m:m[1].upper(),t); t=re.sub(r'\? @P !','?',t); t=re.sub(r'^@P ?([!?…]) ?(\w?)',lambda m:('Eh ! ' if m[1]!='…' else 'Eh… ')+m[2].upper(),t); t=re.sub(r'(?<=[.!?…] )@P,? ?(\w)',lambda m:m[1].upper(),t); t=re.sub(r'^@P\. ','Écoute. ',t); t=re.sub(r'([.?!]) @P…','\\1',t); t=re.sub(r'\? @P, (\w)',lambda m:'? '+m[1].upper(),t); t=re.sub(r',? @P(?=[.!?…, ])','',t); return re.sub(r'\s+',' ',t.replace('@P','').replace('@N','').replace('@F','')).strip()
def avec(t): return t.replace('@P','Isaac').replace('@N','Yobou').replace('@F','Isaac Yobou')
# rue : zone -> [(voix, texte)]
RUE={
# réactions des habitants, une phrase par voix
'r_doux':[('v_m1','Grand frère, faut faire doucement !'),('v_m2','Y’a pas de mal, vieux père.'),('v_m3','C’est rien, c’est rien. Passe.'),('v_m4','Eh, doucement, la rue est large, dèh !'),('v_m5','Je vous en prie. Faites attention quand même.'),('v_f1','Pardon, mon fils. Ça va ?'),('v_f2','Y’a pas drap, continue.'),('v_f3','Doucement, hein ! J’ai failli tomber.'),('v_f4','Oh ! Pardon, je ne t’avais pas vu.'),('v_f5','Ce n’est rien. Bonne journée.')],
'r_agace':[('v_m1','Ah, mais tu ne regardes pas devant toi ?'),('v_m2','Mais lui-là, il a quel problème même ?'),('v_m3','Tu pousses les gens comme ça, c’est comment ?'),('v_m4','Eh ! Je suis poteau électrique ou bien ?'),('v_m5','Excusez-moi, mais on dit pardon, chez nous.'),('v_f1','Hééé ! Tu veux me casser le dos ou quoi ?'),('v_f2','Tchip ! On t’a appris à marcher où ?'),('v_f3','Mes affaires ! Si ça tombe, tu payes !'),('v_f4','Non mais, tu te prends pour qui ?'),('v_f5','Vous pourriez au moins vous excuser.')],
'r_colere':[('v_m1','Encore toi ? Cette fois, on va se parler !'),('v_m2','Touche-moi encore, tu vas voir !'),('v_m3','Je t’ai laissé une fois, deux fois. Ça suffit !'),('v_m4','Toi, tu cherches palabre ! Viens ici !'),('v_m5','Monsieur, vous me bousculez encore, j’appelle la police.'),('v_f1','C’est toi encore ! Venez voir, c’est le même !'),('v_f2','Quitte devant moi avant que je me fâche !'),('v_f3','Tu fais exprès, hein ? Tu fais exprès !'),('v_f4','Arrête ça ! Tout le quartier te regarde !'),('v_f5','C’est la deuxième fois. Je n’oublie pas un visage.')],
'r_ami':[('v_m1','Vieux père, on dit quoi ?'),('v_m2','Mon vieux, c’est comment ?'),('v_m3','Ah, voilà mon bon petit ! Et la famille ?'),('v_m4','Le quartier est content de te voir, dèh !'),('v_m5','Content de vous revoir. Tout va bien ?'),('v_f1','Mon fils, tu as mangé aujourd’hui ?'),('v_f2','Eh, mon préféré est là ! C’est comment ?'),('v_f3','Toi, tu es quelqu’un de bien. Que Dieu te garde.'),('v_f4','Ah te voilà ! On parlait de toi justement.'),('v_f5','Bonjour ! Toujours aussi aimable, hein.')],
'r_mefiant':[('v_m1','Je te connais, toi. Passe ton chemin.'),('v_m2','Eh, les gars, c’est lui ! C’est lui qui frappe les gens !'),('v_m3','Moi, je n’ai rien à te dire.'),('v_m4','Tu reviens ici encore ? Tu as du courage, dèh.'),('v_m5','Ne vous approchez pas, s’il vous plaît.'),('v_f1','Rentrez les enfants, il est revenu.'),('v_f2','Ah non, pas toi !'),('v_f3','Seigneur, c’est encore lui… Marchez vite.'),('v_f4','Je me souviens de toi. Je n’ai pas oublié.'),('v_f5','Gardez vos distances.')],
'r_secours':[('v_m1','Hééé, appelez les secours !'),('v_m2','Faut pas le toucher ! Appelez l’ambulance !'),('v_m3','Poussez-vous, laissez l’air passer !'),('v_m4','Eh Dieu ! Il respire ou bien ?'),('v_m5','Je suis infirmier, laissez-moi passer !'),('v_f1','Au secours ! Venez l’aider !'),('v_f2','Yako, yako ! Reste avec nous !'),('v_f3','Qui a l’eau ? Donnez l’eau vite !'),('v_f4','Allô, les pompiers ? Venez vite, y’a un blessé !'),('v_f5','Restez calme, on s’occupe de vous.')],
'r_yako':[('v_m1','Yako, tu t’es fait mal ?'),('v_m2','Lève-toi, mon frère, donne la main.'),('v_m3','Ça va aller, petit. Respire.'),('v_m4','Eh, tu es tombé dur, dèh ! Ça va ?'),('v_m5','Rien de cassé ?'),('v_f1','Yako, mon enfant. Assieds-toi un peu.'),('v_f2','Hééé ! Ça a dû faire mal, ça !'),('v_f3','Tu saignes ? Montre-moi.'),('v_f4','Doucement, ne te lève pas trop vite.'),('v_f5','Vous allez bien ? Voulez-vous de l’eau ?')],
'r_mercia':[('v_m1','Merci, mon frère. Dieu va te le rendre.'),('v_m2','Toi, tu es un vrai gars. Merci !'),('v_m3','Je n’oublierai pas ça, petit.'),('v_m4','Merci, dèh ! Le quartier va le savoir !'),('v_m5','Merci infiniment. C’est rare, de nos jours.'),('v_f1','Merci, mon fils. Que Dieu t’élève.'),('v_f2','Merci hein ! Toi au moins, tu as bon cœur.'),('v_f3','Je te dois un plat d’attiéké, hein !'),('v_f4','Merci beaucoup. Je ne savais plus quoi faire.'),('v_f5','Merci. Je me souviendrai de votre visage.')],
'r_arme':[('v_m1','Eh, eh, doucement ! Range ça, mon frère !'),('v_m2','Il est armé ! Couchez-vous !'),('v_m3','Petit, pose ça. On peut parler.'),('v_m4','Prends tout, prends tout ! Faut pas tirer !'),('v_m5','Je ne veux pas de problème, d’accord ?'),('v_f1','Jésus ! Il a une arme ! Courez !'),('v_f2','Pitié, j’ai des enfants !'),('v_f3','Fermez les portes ! Fermez tout !'),('v_f4','Appelez la police, il est armé !'),('v_f5','S’il vous plaît… Baissez ça…')],
'r_regard':[('v_m1','Tu me regardes comme ça, on se connaît ?'),('v_m2','Y’a quoi ? J’ai quelque chose sur le visage ?'),('v_m3','Petit, tu cherches quelqu’un ?'),('v_m4','Si c’est photo, faut payer, dèh !'),('v_m5','Je peux vous aider ?'),('v_f1','Mon fils, tu as perdu ton chemin ?'),('v_f2','Arrête de me fixer, tu me fais peur.'),('v_f3','C’est mon pagne qui te plaît ou bien ?'),('v_f4','Tu veux me parler ? Faut parler alors !'),('v_f5','Monsieur, c’est très gênant.')],
'r_pluie':[('v_m1','La pluie vient ! On se cherche !'),('v_m2','Eh, ça va gâter les rues encore !'),('v_m3','Rentrez les marchandises ! Vite, vite !'),('v_m4','Y’a plus de taxi quand il pleut, dèh !'),('v_m5','J’ai oublié mon parapluie. Évidemment.'),('v_f1','Le linge ! Rentrez le linge !'),('v_f2','Mes cheveux ! Ah non, pas aujourd’hui !'),('v_f3','Couvrez le riz, la pluie arrive !'),('v_f4','Les enfants, à la maison ! Tout de suite !'),('v_f5','Abritons-nous là, ça va passer.')],
'r_matin':[('v_m1','Bonjour, voisin ! Bien réveillé ?'),('v_m2','Galette chaude, café chaud, et la journée commence !'),('v_m3','Qui se lève tôt mange le premier.'),('v_m4','Faut bouger, le gbaka n’attend personne !'),('v_m5','Je suis déjà en retard au bureau.'),('v_f1','Le balai d’abord, le reste après.'),('v_f2','Bouillie de mil ! Bouillie bien chaude !'),('v_f3','Dépêche-toi, l’école a déjà sonné !'),('v_f4','Bonjour ! La nuit a été bonne ?'),('v_f5','Bonne journée à tout le monde.')],
'r_soir':[('v_m1','On rentre doucement, la journée était longue.'),('v_m2','Ce soir, y’a match ! On se retrouve au maquis !'),('v_m3','La nuit, faut rester où y’a lumière.'),('v_m4','Ambiance ! La soirée vient de commencer !'),('v_m5','Enfin rentré. Quel embouteillage !'),('v_f1','Viens manger, le foutou est chaud !'),('v_f2','Alloco du soir, qui veut goûter ?'),('v_f3','Les enfants, au lit maintenant.'),('v_f4','Il fait bon ce soir. Asseyons-nous dehors.'),('v_f5','Bonsoir. Rentrez bien.')],
'r_temoin':[('v_m1','Eh ! Laisse-le ! Il t’a fait quoi ?'),('v_m2','Filmez ! Filmez son visage !'),('v_m3','Petit, la force ne règle rien. Arrête.'),('v_m4','Séparez-les ! Séparez-les !'),('v_m5','J’ai tout vu. J’appelle la police.'),('v_f1','Honte à toi ! Frapper les gens comme ça !'),('v_f2','Arrête ! Tu vas le tuer !'),('v_f3','Attrapez-le ! C’est lui !'),('v_f4','Allô, la police ? Venez vite !'),('v_f5','C’est une honte. Devant les enfants !')],
'r_chaud':[('v_m1','Ce soleil-là, il travaille plus que nous.'),('v_m2','Eau glacée, s’il te plaît ! Je fonds !'),('v_m3','La poussière du nord est arrivée.'),('v_m4','Fait chaud, dèh ! On se met à l’ombre.'),('v_m5','Quelle chaleur… Et le bureau sans climatiseur.'),('v_f1','Faut boire l’eau, hein, il fait chaud.'),('v_f2','Qui a pris mon éventail ?'),('v_f3','La poussière entre partout, même dans la sauce !'),('v_f4','On va chercher l’ombre là-bas.'),('v_f5','Il faudrait un peu de pluie.')],
'marche':[('v_f1','Attiéké chaud ! Attiéké poisson, venez acheter !'),('v_f2','Alloco, alloco tout chaud !'),('v_f3','Eau glacée ! Eau glacée, cinquante francs !'),('v_f1','Chéri, faut venir voir ! J’ai ta taille !'),('v_m2','Deux mille le tee-shirt ! Deux mille, deux mille !'),('v_m1','Regarder, c’est gratuit ! Faut approcher, mon frère !'),('v_f2','Orange douce ! Banane douce !'),('v_m3','Crédit téléphone ! Transfert, dépôt, retrait !'),('v_f4','Tonton, faut m’acheter, non ? Je n’ai pas encore vendu !'),('v_f1','Ma sœur, ça va ? Et les enfants ?'),('v_m1','Dernier prix ! C’est dernier prix, dèh !')],
'gare':[('v_m4','Adjamé, Adjamé, Adjamé ! Y’a place !'),('v_m3','Siporex ! Siporex ! Montez, montez !'),('v_m4','Treichville gare ! Deux places, deux places !'),('v_m2','Avancez derrière ! Avancez, on va partir !'),('v_m3','Chauffeur, y’a descend !')],
'plateau':[('v_m5','Allô ? Je suis en réunion, je te rappelle.'),('v_f5','Excusez-moi, la banque, c’est de quel côté ?'),('v_m1','Photocopie ! Timbres ! Photocopie, vingt-cinq francs !'),('v_f5','Le dossier est sur le bureau du directeur.'),('v_m5','Taxi ! Taxi ! Je suis pressé !'),('v_m3','Journal, patron ? Les nouvelles du jour !')],
'cocody':[('v_f5','Bonjour voisin ! Et la famille ?'),('v_m5','Rex ! Rex, viens ici !'),('v_f4','Le soleil tape fort aujourd’hui, hein.'),('v_m1','Bonjour, patron. Bien dormi ?')],
'yop':[('v_m2','But ! Buuut ! Il a marqué !'),('v_m1','Serveuse ! Deux bières bien glacées !'),('v_m4','C’est comment ici là ? Y’a pas ambiance ?'),('v_m3','Faut envoyer le garba, j’ai faim, dèh !'),('v_f2','Yop City, on est là !'),('v_f1','Petit ! Faut pas jouer sur la route !'),('v_m4','Vieux père, on dit quoi ?'),('v_f3','Y’a rien, mon petit. On est là.')],
'koumassi':[('v_m4','Koumassi grand marché ! Descendez ici, descendez !'),('v_m1','Le soudeur, ma porte est prête ou bien ?'),('v_f2','Tissu pagne ! Trois pièces, bon prix !'),('v_m3','La place Inch’Allah ? C’est tout droit, mon frère.')],
'attecoube':[('v_m2','Le bateau-bus part pour Treichville ! On embarque !'),('v_f1','Petit, descends de là ! Tu vas tomber dans l’eau !'),('v_m4','D’ici, on voit tout le Plateau. C’est cadeau, ça.'),('v_f3','Faut monter doucement, la côte est raide, dèh !')],
'abobo':[('v_m4','Abobo gare ! Abobo gare ! Y’a place !'),('v_m2','Adjamé, Banco, deux cents francs ! Montez vite !'),('v_f1','À Abobo ici, on se connaît tous !'),('v_m3','Gbaka plein ! On démarre !'),('v_f2','Aubergine, gombo, piment ! Tout est frais !')],
'bingerville':[('v_f5','Bienvenue à Bingerville. Ici, on respire.'),('v_m1','Le jardin botanique, c’est après les palmiers.'),('v_f4','Les enfants, on ne touche pas aux fleurs !'),('v_m5','Le palais des Gouverneurs a plus de cent ans, monsieur.')],
'anyama':[('v_m1','La cola d’Anyama ! La bonne cola, bien rouge !'),('v_m4','Anyama gare ! Abobo, Adjamé, on démarre !'),('v_f2','Venez voir la cola blanche ! Elle est toute fraîche !'),('v_m2','Le stade d’Ebimpé ? Suis la route, tu ne peux pas le rater !'),('v_f1','Bonne arrivée à Anyama !')],
'songon':[('v_f1','Attiéké de Songon ! Tout chaud, tout frais !'),('v_f3','Il faut bien remuer la semoule, ma fille !'),('v_m1','Le manioc est arrivé ! Venez décharger !'),('v_f2','Bonne arrivée à Songon ! Asseyez-vous !'),('v_m3','Attention aux régimes de palme, ça pique !')],
'plage':[('v_f2','Coco glacé ! Venez boire le bon coco !'),('v_m2','Poussez la pirogue ! Allez, poussez !'),('v_f1','N’allez pas trop loin, la mer est forte aujourd’hui !'),('v_m4','Le poisson braisé est prêt ! Viens t’asseoir !'),('v_f3','L’eau est bonne, dèh ! Viens !')],
'port':[('v_m1','Doucement ! Doucement ! Posez !'),('v_m2','Attention à la grue !'),('v_m4','Levez ! Levez encore !'),('v_m5','Le bateau part à quelle heure ?')],
'aero':[('v_f5','Les passagers à destination de Dakar sont invités à se présenter porte deux.'),('v_m1','Taxi, patron ? Taxi pour la ville ?'),('v_f4','Akwaba ! Bienvenue à Abidjan !')],
'eau':[('v_f1','Poisson frais ! Carpe de la lagune !'),('v_m2','Tire le filet ! Tire, tire !')],
'heurt':[('v_m1','Eh ! Faut regarder devant toi !'),('v_f1','Pardon, hein !'),('v_m3','Mon frère, doucement !'),('v_f2','Tu es pressé pour aller où comme ça ?'),('v_m4','C’est quoi ça même ?'),('v_f4','Aïe ! Mon pied !')],
'peur':[('v_f1','Au secours !'),('v_m2','Y’a drap ! Courez !'),('v_f2','Ils sont en train de se battre !'),('v_m4','Eh ! Eh ! Séparez-les !'),('v_f3','Appelez la police !'),('v_m1','Ça tire ! Couchez-vous !'),('v_f4','Mes enfants ! Rentrez, rentrez !'),('v_m3','Eh Dieu ! On court !')],
'route':[('v_m1','Eh, chauffeur ! Tu veux me tuer ou bien ?'),('v_f2','Va apprendre à conduire !'),('v_m4','C’est pas comme ça on conduit, dèh !'),('v_m3','Eh ! Le feu est rouge !')],
'vol':[('v_m2','Ma voiture ! Au voleur !'),('v_f1','Eh ! Descends de là ! Voleur !'),('v_m1','Mon wôrô-wôrô ! Il est parti avec mon wôrô-wôrô !')],
'police':[('v_m5','Police ! Arrête-toi !'),('v_m6','Halte ! Les mains en l’air !'),('v_m6','On te tient ! C’est fini pour toi !'),('v_m5','Toutes les unités, il est par ici !')],
'combat':[('v_m4','Tu vas voir !'),('v_m2','Viens ici, on va causer !'),('v_m6','Je vais te corriger !'),('v_m3','Tu as cherché, tu as trouvé !'),('v_m4','Aïe !'),('v_m2','Ah !'),('v_m1','C’est notre coin ici !'),('v_m3','Attrapez-moi ce gars-là !'),('v_m6','Tu vas rentrer pieds nus !'),('v_m1','Il est où, il est où ?')],
'danse':[('v_f2','Eh ! Regardez comment ça danse !'),('v_m4','Décalé ! Décalé ! Décalé !'),('v_f1','Aïe ! Mon frère a du style, dèh !'),('v_m2','Encore ! Encore !'),('v_f4','Attends, je filme ça !')],
'c_yaya':[('r_yaya','Alimentation Yaya, bonne arrivée ! On a tout, sauf la patience.'),('r_yaya','Riz, huile, lait, savon ! Demande seulement.'),('r_yaya','Tonton, ici le crédit est parti en voyage.')],
'c_wax':[('r_waxi','Approche ! Le wax, on le touche avant de l’acheter.'),('r_waxi','Ma chérie, ce motif-là, il parle avant toi.'),('r_waxi','Six yards ! Bon tissu, bonne couleur, bon prix !')],
'c_repere':[('r_barman','Bienvenue au Repère ! Assieds-toi, la braise est chaude.'),('r_barman','Bien glacé, bien braisé ! Tu prends quoi ?'),('r_barman','Au Repère, on vient pour cinq minutes, et on rentre demain.')],
'c_choco':[('r_garba','Garba Choco ! Attiéké, thon, piment, comme à la maison !'),('r_garba','Tu veux le piment qui parle ou le piment qui crie ?'),('r_garba','Envoie ton plat, on va te servir bien bien !')],
'c_awa':[('r_awa','Entre, assieds-toi. On va refaire tout ça.'),('r_awa','Tresses, nattes, coupe ! Une belle tête, ça ouvre les portes.'),('r_awa','Ah non ! Qui t’a coiffé comme ça ? Viens vite ici.')],
'c_cash':[('r_cash','Babi Cash, bonjour. Dépôt, retrait ou transfert ?'),('r_cash','Ton numéro, ton nom, et c’est parti en dix secondes.'),('r_cash','Le réseau est bon aujourd’hui. Il faut en profiter.')],
'c_armes':[('r_vieux','Petit… Ici, on parle doucement et on compte vite.'),('r_vieux','J’ai de la ferraille pour rentrer vivant à la maison. Rien d’autre.'),('r_vieux','Une arme, ça ne rend pas fort. Ça donne juste le temps de réfléchir.')],

'accueil':[('v_f1','Akwaba ! Entrez, entrez !'),('v_f4','Bonne arrivée ! Tu veux quoi ?'),('v_m1','Bonjour, patron ! Faut regarder tranquille.'),('v_f5','Bonjour, monsieur. Je peux vous aider ?')],
'merci':[('v_f1','Merci ! Faut revenir, hein !'),('v_m1','Merci, patron ! On est ensemble !'),('v_f4','Merci, que Dieu te garde !')],
'heros':[('kevin','On y va.'),('kevin','Laisse-moi passer !'),('kevin','Aïe…')]}

RADIO=[('r_n0','dj1','Radio Nouchi, cent un point cinq ! Le rap d’Abidjan, vingt-quatre heures sur vingt-quatre !'),('r_n1','dj1','C’est comment, la famille ? Si tu es coincé sur le pont De Gaulle, courage, dèh ! On est avec toi.'),('r_n2','dj1','Si ton voisin ne bouge pas la tête sur ce morceau, faut changer de voisin !'),('r_n3','dj1','Message de tantie Adjoua : son fils Koffi doit rentrer à la maison, le riz est prêt.'),
('r_d0','dj2','Décalé FM, quatre-vingt-dix-huit point deux ! Ici, on ne marche pas, on décale !'),('r_d1','dj2','Bonjour à tous les taximen, à tous les apprentis gbaka ! Montez le son, mais regardez la route, hein !'),('r_d2','dj2','La météo : trente-deux degrés, soleil sur Cocody, et ambiance à Yopougon toute la nuit !'),('r_d3','dj2','Le prochain morceau, si tu restes assis, c’est que tu es malade !'),
('r_z0','dj3','Zouglou Nostalgie, quatre-vingt-quatorze point zéro. Les vraies paroles, pour les vraies gens.'),('r_z1','dj3','On dédie ce morceau à ceux qui se lèvent à quatre heures du matin pour nourrir la famille. Yako, et courage.'),('r_z2','dj3','Et maintenant, la voix de Yopougon : Aïcha, avec Babi Libre.'),
('r_i06','dj2','Info trafic ! Un livreur a traversé tout Abidjan aux heures de pointe, et il est arrivé avant la fermeture. Si vous l’avez vu, dites-nous par où il est passé !'),
('r_i08','dj1','Flash info ! Grosse bagarre hier soir à Yopougon. Des hommes en rouge sont repartis à pied… et sans chaussures. Le quartier dit merci à l’inconnu.'),
('r_i10','dj3','Une nouvelle qui fait du bien : un quartier de trois cents logements, avec une école et un marché couvert, se prépare près de Bingerville. Et on garde les arbres !'),
('r_i13','dj1','Flash info ! Un entrepôt a brûlé à Koumassi. Pas de blessés, mais tout le monde pose la même question : qui a peur du bissap ?'),
('r_i18','dj2','Flash info ! La chanteuse Aïcha a été retrouvée saine et sauve cette nuit. Tout Babi respire. Aïcha, on t’attend au studio !'),
('r_i19','dj1','Flash info ! La police recherche un entrepreneur de Yopougon. Mais au marché, tout le monde dit pareil : ce monsieur-là ? Jamais vu.'),
('r_i21','dj3','Une entreprise vient d’ouvrir ses portes au Plateau, avec de vraies fiches de paie. Des mamans ont encadré la première. Félicitations !'),
('r_i23','dj2','Quelle nuit à Port-Bouët ! Un concert gratuit, la mer, la musique, et la moitié d’Abidjan pieds nus dans le sable !'),
('r_i26','dj2','Flash info ! Un camion de gaz éloigné du marché de Treichville à la dernière minute. Le chauffeur a sauté avant l’eau. Monsieur, on ne connaît pas ton nom, mais on te doit un garba !'),
('r_i27','dj1','Flash info ! Armand Dékassi, le roi des sociétés fantômes, est tombé ! Ce soir, tout Abidjan danse. Babi est libre !')]

BOUT=[('b_alim','commercant','Bonjour mon frère ! Tout est frais, tout est bon prix.'),('b_resto','tantie','Assieds-toi mon fils, ça arrive chaud chaud !'),('b_pharma','v_f5','Bonjour. Vous avez encore fait la bagarre, vous ?'),('b_tel','v_m3','Akwaba ! Connexion, transfert, réparation, on fait tout ici.'),('b_quinc','v_m1','Tout ce qui se visse, se cloue ou se répare. Demande seulement.'),('b_salon','v_f4','Bienvenue ! On refait la tête à neuf ?'),('b_couture','v_f2','On taille, on coud, on habille tout Babi !'),
('b_carre','caissier','Bienvenue chez Carrefour ! Les caisses sont juste ici.'),('b_auch','v_m1','Bienvenue chez Auchan ! Vous avez trouvé tout ce qu’il vous faut ?'),('b_cap','banquiere','Bienvenue à Cap Sud ! Mode, beauté, high-tech, maison et loisirs.'),('b_mama','aude','Akwaba ! Ici Aude Sika. Chez Mama Africa, chaque pagne raconte une histoire.'),
('braque0','v_m1','Prends tout, mais ne me touche pas !'),('braque1','v_m3','Pardon, j’ai des enfants !'),('braque2','v_m4','Doucement, la caisse est là !'),('braque3','v_f1','Prends tout, mais ne me touche pas !'),('braque4','v_f4','Pardon, j’ai des enfants !'),('braque5','v_f2','Doucement, la caisse est là !')]
DEST=['Treichville','le port','le Plateau','la banque','Cocody Center','Marcory','la gare d’Adjamé','la cathédrale','Yopougon','l’aéroport','Koumassi','Attécoubé','la gare d’Abobo','Bingerville','la plage de Port-Bouët','Anyama','le stade d’Ebimpé','Songon','Cap Sud','Carrefour','Auchan','la Boutique Mama Africa']
for i in DEST:
    t='« '+i[0].upper()+i[1:]+', s’il vous plaît ! »'; BOUT+=[(cle('client',t),'v_m5',t),(cle('cliente',t),'cliente',t)]

# conversations entre passants : quartier -> liste de scènes [(voix, texte)…]
CAUSE={
'Marché':[[('v_f5','Le kilo de tomates est à combien ?'),('v_f2','Huit cents, ma sœur. Pour toi, sept cents.'),('v_f5','Six cents, et je prends deux kilos.'),('v_f2','Ah ! Toi, tu sais marchander, dèh !')],[('v_m1','Tu as vu le prix du riz ?'),('v_f1','Mon frère, même le riz a pris l’ascenseur !')],[('v_f4','J’ai laissé mon panier quelque part.'),('v_f1','Il est sur ta tête, ma chérie.')]],
'Treichville':[[('v_m4','Vieux père, on dit quoi ?'),('v_m1','On est là, petit. Et la famille ?'),('v_m4','Tout le monde va bien, merci !')],[('v_f4','Tu vas au concert ce soir ?'),('v_m3','Si tu y vas, j’y vais !'),('v_f4','Alors c’est toi qui paies !')],[('v_m2','La coupe, c’est combien ?'),('v_m1','Mille francs. Avec les conseils, deux mille.')]],
'Adjamé':[[('v_m5','Ma valise est partie avec le car de Bouaké !'),('v_m3','Cours, mon frère ! Il est encore au feu !')],[('v_f5','Le car de treize heures part à quelle heure ?'),('v_m1','À treize heures, madame. Enfin… quand il est plein.')],[('v_f1','Tu voyages avec trois poulets ?'),('v_m4','Quatre. Le dernier a payé sa place.')]],
'Le Plateau':[[('v_f5','La réunion est décalée à quinze heures.'),('v_m5','Encore ? Alors moi, je vais manger.'),('v_f5','Prends-moi un garba. Mais discrètement.')],[('v_m5','L’ascenseur est en panne.'),('v_m1','Vingt étages ? Je rentre chez moi !')],[('v_m5','Le directeur est arrivé ?'),('v_f4','Non, mais il a dit qu’il était déjà là.')]],
'Cocody':[[('v_f5','Ton fils a eu son bac ?'),('v_f4','Avec mention !'),('v_f5','Félicitations ! On va fêter ça !')],[('v_m5','Le jardinier a encore coupé mes roses.'),('v_f5','Moi, il a coupé le courant.')]],
'Yopougon':[[('v_m2','Le maquis est plein, on s’assoit où ?'),('v_m4','On ne s’assoit pas, on danse !')],[('v_f2','Hier, tu as dansé jusqu’à quelle heure ?'),('v_m4','Jusqu’à ce que le gérant danse aussi !')],[('v_m3','Qui a gagné le match ?'),('v_m2','Nous !'),('v_m3','Tu as joué ?'),('v_m2','Non, mais j’ai crié plus fort que tout le monde !')]],
'Marcory':[[('v_m1','Ton garage répare les freins ?'),('v_m4','Oui, mais il faut venir doucement !')],[('v_f4','On se retrouve au glacier ?'),('v_m3','D’accord, mais cette fois, sois à l’heure !')]],
'Koumassi':[[('v_m5','La soudure est finie ?'),('v_m4','Demain, patron.'),('v_m5','Tu as dit demain, hier !'),('v_m4','Et j’ai raison : demain, c’est toujours demain.')],[('v_f2','Tu connais un bon couturier ?'),('v_m1','Celui de la place Inch’Allah. Il coud pendant que tu parles.')]],
'Attécoubé':[[('v_f4','La vue est belle d’ici, hein ?'),('v_m4','On n’a pas le loyer du Plateau, mais on a la vue !')],[('v_m2','Le bateau-bus est en retard.'),('v_m1','C’est la lagune qui est embouteillée.')]],
'Abobo':[[('v_m1','On est combien dans ce gbaka ?'),('v_m4','Dix-huit.'),('v_m1','Et les trois, dehors ?'),('v_m4','Eux, c’est la climatisation !')],[('v_f1','Tu as vu le nouveau marché ?'),('v_f2','Oui ! On dirait un aéroport !')],[('v_m3','Petit, tu es de quel côté ?'),('v_m2','Abobo gare, vieux père ! Né ici, grandi ici !')]],
'Bingerville':[[('v_m1','Ici, j’entends même les oiseaux.'),('v_f4','À Adjamé, je n’entends même pas mon mari !')],[('v_f5','Vous venez d’Abidjan ?'),('v_m5','Oui. Quatorze kilomètres, et c’est déjà les vacances.')]],
'Port-Bouët':[[('v_m1','La pêche a été bonne ?'),('v_m4','Deux carpes et une chaussure.'),('v_m1','La paire ?'),('v_m4','Non. Reviens demain.')],[('v_f2','Tu entends la mer ?'),('v_m3','Non, j’entends l’avion.')]],
'Plage':[[('v_f4','L’eau est froide ?'),('v_m3','Non, c’est toi qui as peur !')],[('v_m2','On rentre à quelle heure ?'),('v_f2','Quand le soleil sera fatigué.')]],
'Port':[[('v_m1','Il reste combien de conteneurs ?'),('v_m2','Deux cents.'),('v_m1','Bon… on fait une pause.')]],
'Aéroport':[[('v_f5','Cinq ans ! Tu n’as pas changé !'),('v_m5','Toi non plus. Tu m’as gardé de l’attiéké ?')]],
'Anyama':[[('v_m1','La cola est à combien aujourd’hui ?'),('v_m4','Le prix monte, mon frère. Même la cola prend l’autoroute !')],[('v_f4','Tu vas au match à Ebimpé ?'),('v_m3','Oui ! J’ai déjà perdu ma voix hier.')],[('v_f1','Ici, tout le monde se salue.'),('v_f2','C’est pour ça qu’on arrive toujours en retard !')]],
'Songon':[[('v_f5','Ton attiéké est le meilleur du village !'),('v_f3','C’est la main de ma mère, ça.')],[('v_m1','Les palmiers ont bien donné cette année.'),('v_m4','Oui, vieux père. Même le tracteur est fatigué !')],[('v_f4','Tu connais le Plateau ?'),('v_f1','Oui, mais là-bas, les arbres ont des bureaux !')]]}
# deux passants se croisent
SALUT=[[('v_m2','C’est comment, mon frère ?'),('v_m4','Y’a pas drap ! On est ensemble !')],[('v_f1','Ma chérie, ça va ?'),('v_f4','Ça va, hein ! On se voit dimanche !')],[('v_f2','Bonjour, tonton !'),('v_m1','Bonjour, ma fille. Et la santé ?')],[('v_m3','Tantie, bonne arrivée !'),('v_f3','Merci, mon petit.')]]
# client puis vendeur ou vendeuse
ACHAT=[[('v_f4','C’est combien, les mangues ?'),('v_f1','Cinq cents le tas, ma chérie.'),('v_f4','Donne-moi deux tas.')],[('v_m2','Tu as l’attiéké bien chaud ?'),('v_f2','Tout chaud ! Avec poisson ?'),('v_m2','Avec beaucoup de piment !')],[('v_f5','Ça, c’est cher.'),('v_m1','C’est la qualité qui est chère, ma sœur.')],[('v_m3','Une eau glacée, s’il te plaît.'),('v_m4','Cinquante francs, patron.')],[('v_m5','Fais-moi un bon prix.'),('v_f3','C’est déjà un bon prix, mon fils.')],[('v_f1','Tu as la taille au-dessus ?'),('v_m3','J’ai toutes les tailles, tantie !')]]
# le joueur aborde quelqu'un
HEROS={'kevin':['Bonjour. C’est comment ?','On dit quoi, ici ?','Bonne journée à vous.'],'aicha':['Bonjour. Ça va ici ?','On dit quoi, dans le quartier ?','Allez, bonne journée !']}
REPOND={
'Marché':[('v_f1','Si tu n’achètes pas, il faut au moins sourire !'),('v_m1','Regarde bien tes poches, ici ça va vite.')],
'Treichville':[('v_m1','Treichville, c’est une grande dame. Faut la respecter.'),('v_f4','Le samedi soir, ici, personne ne dort !')],
'Adjamé':[('v_m3','Si tu cherches un car, suis le bruit !'),('v_f1','À Adjamé, on trouve tout, même ce qu’on ne cherche pas.')],
'Le Plateau':[('v_m5','Pardon, je suis en retard. Comme hier.'),('v_f5','Les tours sont belles, mais ce sont les escaliers qui font maigrir.')],
'Cocody':[('v_f5','C’est calme, hein ? C’est pour ça qu’on paie.'),('v_m5','Bonjour. Vous cherchez une villa ?')],
'Yopougon':[('v_m4','Yop, c’est la joie ! Reste un peu, tu vas voir.'),('v_f2','Toi, je t’ai vu danser hier, non ?')],
'Marcory':[('v_m1','Ici, on travaille le jour et on mange bien la nuit.'),('v_f4','Les meilleures grillades, c’est à Marcory !')],
'Koumassi':[('v_m4','Si c’est cassé, on répare. Si ce n’est pas cassé, on améliore !'),('v_f2','Koumassi, c’est la débrouille, mon frère.')],
'Attécoubé':[('v_m1','Monte un peu, tu vas voir tout Abidjan.'),('v_f3','Ici, on a la lagune pour voisine.')],
'Abobo':[('v_m2','À Abobo, on est nombreux, mais on est soudés !'),('v_f1','Viens le jour du marché, tu vas comprendre !')],
'Bingerville':[('v_m5','Visitez le jardin botanique, il y fait toujours frais.'),('v_f5','Ici, on respire. Prenez votre temps.')],
'Port-Bouët':[('v_m3','Quand un avion passe, on arrête de parler.'),('v_f2','Écoute la mer. C’est mieux que la radio.')],
'Plage':[('v_m4','Assieds-toi, le poisson arrive !'),('v_f4','Ne va pas loin dans l’eau, les vagues sont fortes.')],
'Port':[('v_m2','Ne reste pas sous la grue, mon frère !')],
'Aéroport':[('v_m1','Bienvenue à la maison !'),('v_f5','Mon vol a trois heures de retard…')],
'Anyama':[('v_m1','Goûte la cola. C’est amer, mais ça réveille !'),('v_f1','Tu es arrivé à Anyama, tu es arrivé chez toi.')],
'Songon':[('v_f3','Assieds-toi, l’attiéké est bientôt prêt.'),('v_m4','Ici, on se lève avec les coqs, mon frère.')],
'connu':[('v_m3','Mais je te connais ! C’est toi, sur BabiBuzz !'),('v_f2','Eh ! La star de BabiBuzz ! Une photo, s’il te plaît !')],
'police':[('v_m4','Moi, je n’ai rien vu. Marche, marche !'),('v_f3','La police te cherche, mon petit. Moi, je n’ai rien dit.')]}
VIE=[]
def _vie():
    for z,q in CAUSE.items():
        for n,sc in enumerate(q):
            for m,(v,t) in enumerate(sc): VIE.append((f'c_{ordre(z)}{n}{m}',v,t))
    for n,sc in enumerate(SALUT):
        for m,(v,t) in enumerate(sc): VIE.append((f's_{n}{m}',v,t))
    for n,sc in enumerate(ACHAT):
        for m,(v,t) in enumerate(sc): VIE.append((f'a_{n}{m}',v,t))
    for i,q in HEROS.items():
        for n,t in enumerate(q): VIE.append((f'h_{i}{n}',i,t))
    for z,q in REPOND.items():
        for n,(v,t) in enumerate(q): VIE.append((f'p_{ordre(z)}{n}',v,t))
def ordre(z): return 'abcdefghijklmnopqrstuvwxyz'[([c for c in CAUSE if c not in('Anyama','Songon')]+['connu','police','Anyama','Songon']).index(z)]
_vie()
