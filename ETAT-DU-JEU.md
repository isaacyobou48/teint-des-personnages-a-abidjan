# BABI LIBRE 2.5 : ce qui marche, ce qui reste à faire

## Ce qui marche dans le jeu

| Partie | Dans la version 2.5 |
|---|---|
| Histoire | 7 chapitres, 27 missions, 3 fins, plus 4 missions dans le pays et « Direction Plateau » |
| Abidjan grandeur nature | la vraie carte à l'échelle 1 : rues, maisons, lagune, relief et distances réelles d'après OpenStreetMap, sur les 13 communes et Grand-Bassam ; on y entre par le menu Jouer, la carte ou une mission « Abidjan » |
| Missions « Abidjan » | 350 missions dans de vraies rues, 25 par commune, de 25 sortes (course, livraison, filature, enquête, feu à éteindre, animal perdu, photo de monument…) ; chacune a été jouée jusqu'au bout par un robot de contrôle |
| Monuments | 14 construits à leur vraie place : Palais de la Culture, Cap Sud, cathédrale Saint-Paul, mosquée du Plateau, Tour F, Cité administrative, Hôtel Ivoire, stade d'Ébimpé, stade Félix-Houphouët-Boigny, La Pyramide, ponts Alassane-Ouattara et Henri-Konan-Bédié, port, aéroport |
| Animaux | 10 espèces refaites (zébu, vache, chien, berger, chat, chèvre, mouton, poule, coq, margouillat) : elles marchent, broutent, se couchent ; on peut les caresser, leur donner à manger, et adopter un chien ou un chat qui suit le joueur partout |
| Objets | chaises, casiers, fûts, bidons, bancs, tables, poubelles, ballons : ils ont un poids, on les pousse, on les renverse, on les porte, on les pose, on les lance, on s'assoit dessus, une voiture les fait voler |
| Décor | matières photographiées, vrai ciel, arbres et palmiers feuille par feuille, herbe en brins qui plie au vent et sous les pas, ombres collées aux pieds, pelouses et jardins au Plateau et à l'aéroport ; la nuit, les lampadaires proches éclairent vraiment le sol, les murs et les gens ; derrière les vitres, des pièces en perspective |
| Taxi | commande au téléphone, chauffeur visible qui roule jusqu'au joueur, appel, montée, consignes en route, arrêt pour un ami, prix, paiement fictif, pourboire, note, historique ; taxi, moto-taxi et wôrô-wôrô à héler, avec négociation ; voiture, van ou moto ; aussi à Yamoussoukro |
| Conversations | clavier et micro avec les habitants, mémoire, caractère, négociation, appels, rendez-vous ; sans connexion ou en ligne avec la clé du joueur |
| Voix | missions et rue : voix tirées de l'enregistrement du créateur du jeu ; conversations libres et missions « Abidjan » : voix synthétiques en français standard |
| Habitants | identité, humeur, relations, réputation par quartier, réactions aux chocs, chutes, entraide, marchés ; pagnes et tenues refaits |
| Météo | pluie, orage, harmattan, brouillard, jour et nuit |
| Caméra | première et troisième personne, à pied et en véhicule |
| Téléphone | commandes à l'écran : manche, caméra au doigt, boutons selon la situation (à pied, arme, volant, taxi, objets portés, appareil photo, tirs au but, concert, conversation, dialogues), carte qu'on agrandit à deux doigts ; taille des boutons réglable ; vibrations ; image et mémoire réduites pour téléphone |
| Android | application complète en un fichier (Android 8 ou plus récent), sans connexion ; la voix française du téléphone lit les conversations ; le bouton retour ouvre la pause ; si la mémoire manque, le jeu se rouvre avec des images plus légères |
| iPhone et Android par Wi-Fi | bouton « Jouer sur téléphone » dans le menu du Mac et du PC : l'ordinateur prête le jeu au téléphone, la partie du téléphone est rangée sur l'ordinateur |
| Machines | réglages Légère, Moyenne, Haute, Automatique ; « Légère » choisi d'office sur puce graphique Intel intégrée ; dans ce réglage la netteté s'adapte à la machine ; le jeu prend 1,3 Go au lieu de 3,5 à l'écran titre, 1,9 Go au lieu de 3,2 dans la vraie ville (mesuré sur Linux) ; si la carte graphique décroche, la partie est sauvegardée et le jeu se relance au même endroit |

## Ce qui n'existe pas encore

- Casser les objets, ouvrir chaque porte, chaque tiroir ou chaque robinet : seuls les objets listés plus haut se manipulent, et certains meubles de la maison d'Isaac.
- Changer chaque vêtement un par un ; seules des tenues complètes se choisissent.
- Besoins du corps (faim, fatigue), banque, achat et location de logements, travaux, factures, hôtels, restaurants avec service à table complet.
- Entrer dans les bâtiments d'Abidjan grandeur nature : les façades sont vraies, pas les intérieurs. Les boutiques visitables sont dans la ville de l'histoire.
- SCIAM, CAISTAB, Postel et la CCIA : à leur place et à leur hauteur, mais encore en immeubles ordinaires.
- Stade : billets, tribune, match simulé. Aéroport : enregistrement, embarquement, vol.
- Location de voiture, concessionnaire, vidange, pneus, usure.
- Cinéma, billard, bowling, basket, salle de sport, piscine, mariages, camping.
- Gbaka, bus, bateau-bus, train, hélicoptère : pas de trajet comme passager.
- Les autres villes du pays sur la vraie carte : elles restent stylisées.

## Limites connues

- La version téléphone n'a jamais tourné sur un vrai téléphone : elle a été jouée sur un téléphone simulé (écran, doigts, mémoire), et l'application Android a été lancée avec les vraies classes d'Android 14 mais sans son écran. La fluidité, la chaleur et la batterie restent à mesurer. Un téléphone récent avec 6 Go de mémoire ou plus est conseillé.
- Sur téléphone, on écrit aux habitants ou on choisit une réponse : le micro n'est pas disponible.
- Il n'y a pas d'application pour iPhone : Apple demande un compte développeur payant. L'iPhone passe par l'ordinateur et le Wi-Fi ; il faut iOS 18.4 ou plus récent pour avoir tous les sons. Sans l'ordinateur allumé, le jeu ne s'ouvre pas sur iPhone.
- Le jeu n'a jamais été essayé sur un vrai Mac ni sur un vrai PC Windows : les contrôles se font sur Linux, avec l'image calculée par le processeur. La fluidité sur un MacBook Pro 2017 reste à mesurer.
- L'image n'atteint pas le niveau d'un jeu à gros budget. Le moteur (three.js) a été gardé parce qu'Unreal Engine 5 ne tourne pas correctement sur un MacBook Pro 2017 Intel.
- De très près, certains personnages secondaires gardent un léger raccord au cou ou des cheveux trop lisses.
- Le micro comprend bien le français courant, mais se trompe parfois sur les noms de quartiers (Adjamé, Port-Bouët) et sur le nouchi.
- La conversation en ligne n'a été essayée qu'avec un serveur d'imitation, jamais avec une vraie clé.
- Les applications ne sont pas signées auprès d'Apple ni de Microsoft : un avertissement s'affiche au premier lancement.

## Ce qu'il faudrait pour aller plus loin

- Un essai sur le MacBook Pro 2017, avec une photo de l'écran si quelque chose cloche.
- D'autres enregistrements avec l'accord de chaque personne, pour des voix ivoiriennes différentes, femmes comprises.
- Des personnages 3D professionnels sous licence (visages scannés), si un budget existe.
- Un essai sur un vrai téléphone, avec sa marque et son modèle.
- Un compte développeur Apple (99 dollars par an) pour supprimer l'avertissement du Mac et faire une vraie application iPhone.
- L'accord écrit des artistes ou des maisons de disques pour mettre de vraies chansons dans le jeu.
