# teint-des-personnages-a-abidjan

**BABI LIBRE — Abidjan, c’est notre terrain !**
Un jeu d’action 3D en monde ouvert, à Abidjan, pour Mac, PC et téléphone. Conçu par **Isaac Yobou**. Version 2.5.0.

Isaac revient à Abidjan : 7 chapitres, 27 missions d’histoire, 350 missions en ville, 3 fins au choix, 13 communes, taxis et gbakas, commerces, rencontres de rue, voix et musique. Le nom du héros se change librement.

Depuis la version 2.1 : voyages dans six villes de l’intérieur (Yamoussoukro, Bouaké, Korhogo, Man, San-Pédro, Abengourou), messages reçus sur le téléphone, marchés et gares pleins de monde, habitants aux balcons, animaux, roue des armes, film d’ouverture et caméra cinéma.

Nouveau dans la version 2.2 : interface refaite d’après les maquettes d’Isaac Yobou, boutique Blanchon, 36 espèces d’animaux et leurs cris, le parc de la Comoé (éléphants, lions, hippopotames, crocodiles, chimpanzés… loin des villes), la route nationale, et cinq missions de plus : quatre dans le pays (« Sur la piste du nord », « Le convoi de Man », « Les quais de San-Pédro », « Safari photo ») et « Direction Plateau ».

Nouveau dans la version 2.2.1 : la mission 6 ne se fige plus, et tous les personnages parlent avec des voix tirées de l’enregistrement d’Isaac Yobou (dans les installeurs seulement, pas dans ce dépôt public).

Nouveau dans la version 2.3 :

- **Taxi au téléphone** (« Babi Course », marque inventée) : commande, chauffeur qui roule vraiment jusqu’au joueur, appel, trajet, consignes dites ou écrites, prix, paiement fictif, note. Taxi compteur et wôrô-wôrô à héler dans la rue, avec négociation.
- **Conversations libres** avec les habitants, au clavier ou au micro (voir plus bas).
- **Isaac refait** d’après ses deux images, visages plus détaillés, habitacles en vue intérieure, quartier Blanchon (Bingerville) tracé d’après les données OpenStreetMap.

Nouveau dans la version 2.4 :

- **Abidjan grandeur nature** : treize communes et Grand-Bassam à l’échelle 1, d’après les vraies rues et les vrais bâtiments d’OpenStreetMap ; la lagune, les ponts, les communes et leurs distances sont à leur place. On y entre par le menu Jouer, la carte ou une mission « Abidjan ».
- **350 missions** dans cette ville (25 métiers ou services × 14 communes), en plus des 27 missions de l’histoire.
- **Quatorze monuments** modelés d’après les images d’Isaac Yobou (cathédrale, Pyramide, Hôtel Ivoire, Tour F, Cap Sud, stades, ponts, aéroport…).
- **Animaux** tirés de scans et de sculptures libres ; on peut les caresser, les nourrir et adopter un chien ou un chat. Objets qu’on pousse, porte, lance et range.
- Peau accordée du visage aux mains, pièces éclairées derrière les vitres, lampadaires qui éclairent vraiment, pelouses, reprise automatique si la carte graphique décroche.

Nouveau dans la version 2.5 :

- **Jouer sur téléphone** : commandes à l’écran (manche, caméra au doigt, boutons qui changent selon la situation : à pied, arme en main, au volant, en taxi, appareil photo, tirs au but, concert, conversation), image et mémoire réglées pour téléphone.
- **Application Android** (`babi-libre-android/`) : tout le jeu dans un fichier `.apk`, sans connexion.
- **« Jouer sur téléphone »** dans le menu du Mac et du PC : l’ordinateur prête le jeu à un iPhone ou à un Android du même Wi-Fi ; on vise un code avec l’appareil photo. L’adresse contient un code secret tiré au hasard, et le partage ne s’allume que sur demande.

- Ce qui est terminé et ce qui manque encore est dit dans `ETAT-DU-JEU.md`.

Le jeu marche sans Internet et avec Internet. Deux choses seulement demandent une connexion : les conversations en ligne (facultatives) et la station « Mes clips », qui affiche le lecteur officiel YouTube avec les liens du joueur ; hors connexion, la radio du jeu prend le relais. Les chansons ajoutées par le joueur (mp3 ou mp4) restent sur son ordinateur.

## Ce que contient le dépôt

| Dossier | Contenu |
|---|---|
| `babi-libre/` | le jeu : `index.html`, `js/`, `css/`, `img/`, `assets/` (décor, personnages, 1 754 voix, musiques) |
| `babi-libre/assets/sons/moi/` | absent du dépôt : l’enregistrement d’Isaac Yobou et les voix des personnages qui en sont tirées ; sans ce dossier, le jeu prend les voix de `assets/sons/v/` |
| `babi-libre-app/` | l’application Mac et Windows (Electron) et `construire.sh`, qui fabrique les installeurs |
| `babi-libre-android/` | l’application Android et `construire.sh`, qui fabrique le fichier `.apk` (la clé de signature n’est pas dans le dépôt) |
| `scenario-babi-libre.md` | le scénario complet (dévoile les fins) |
| `outils/tests/` | le programme qui joue les missions et contrôle le jeu |
| `outils/voix/` | les scripts qui fabriquent les voix, les ambiances et la musique |
| `outils/images/` | les scripts des affiches, des portraits et de l’icône |
| `outils/installeurs/` | les contrôles des installeurs Mac et Windows |
| `outils/fabrication/` | les scripts qui ont servi pour les textures, les modèles et les animations, gardés pour mémoire |

Les installeurs (`.dmg`, `.exe`, `.apk`) ne sont pas dans le dépôt : ils se refabriquent avec `construire.sh`, et GitHub refuse les fichiers de plus de 100 Mo.

## Les conversations libres

Touches : **E** aborder, **T** écrire, **V** parler au micro, **R** répondre, **Échap** quitter, **Flèche haut** téléphone.

- **Sans connexion, gratuit** : le jeu comprend les phrases avec ses propres règles (`babi-libre/js/cerveau.js`), chaque habitant a une identité, un caractère et une mémoire. Dans l’application, un moteur de parole local (`babi-libre-app/parole.js`) dit les réponses et transcrit le micro. Ces voix sont synthétiques, en français standard ; les missions et les répliques de rue gardent les voix enregistrées.
- **En ligne, facultatif et payant** : dans Paramètres, le joueur peut mettre sa propre clé du service Claude (Anthropic). Les réponses deviennent plus libres. Coût indicatif : de l’ordre d’un centime de dollar américain par réponse ou moins, payé directement au service. La clé est chiffrée sur l’ordinateur. Partent alors la fiche du personnage, la situation dans le jeu et le texte de la conversation, jamais le son du micro. Ce mode n’a été essayé qu’avec un serveur d’imitation.

Pour joindre le moteur de parole aux installeurs : `PAROLE=…` avec `construire.sh` (voir `outils/parole/prepare.sh`).

## Jouer depuis les sources

```
node outils/tests/serveur.mjs
```

puis ouvrir <http://localhost:8123/g/index.html> dans un navigateur récent.

## Tester les missions

Il faut Node et Playwright, et le serveur ci-dessus lancé.

```
outils/tests/suite.sh "01 02 03" 300 0
```

Le premier nombre est la durée maximale en secondes, le second le choix de réponse (0, 1 ou 2).

Pour jouer une mission comme un vrai joueur (à pied, au volant, avec la circulation et les dialogues) et relever la moindre erreur :

```
cd outils/tests && M=06 G=3 V=20 T=900 PAS=0.05 node jeu.cjs conduite.js 640x360
```

Pour vérifier la radio avec et sans connexion : `node jeu.cjs clips.js 1280x720`, puis la même commande avec `SANS=1` ou `REFUS=1`.

Pour vérifier que chaque bouton de chaque page est visible et cliquable, à cinq tailles d’écran :

```
cd outils/tests && node jeu.cjs boutons.js 1280x720
```

## Fabriquer les installeurs

```
OUTILS=… ZIPS=… TMP=… babi-libre-app/construire.sh prep
OUTILS=… ZIPS=… TMP=… babi-libre-app/construire.sh mac-arm64    # ou mac-x64, ou win
```

- `OUTILS` : dossier où `outils/installeurs/package.json` est installé, avec `rcodesign` et `libdmg-hfsplus` ;
- `ZIPS` : archives officielles d’Electron 45.8.2 ;
- `TMP` : dossier de travail. Pour Windows, il faut aussi NSIS et 7-Zip.

Les applications ne sont pas enregistrées auprès d’Apple : au premier lancement, macOS demande une confirmation dans Réglages Système > Confidentialité et sécurité.

### Android

```
JEU=…/app/jeu ANDROID=… BASE=… CLE=… MDP=… SORTIE=… TMP=… babi-libre-android/construire.sh
```

Il faut `javac` et les paquets Ubuntu `aapt`, `dalvik-exchange`, `zipalign`, `apksigner` et `libandroid-23-java`, ainsi que les classes d’Android 14 (`org.robolectric:android-all`, Maven Central). Garder la même clé d’une version à l’autre : sans elle, Android refuse la mise à jour et il faut désinstaller, ce qui efface la partie.

### Tester sur un téléphone simulé

```
cd outils/tests/telephone && node tel.cjs pied.cjs 844x390@2
ANDROID=…/app/jeu node tel.cjs application-android.cjs 844x390@2    # mêmes règles que dans l’application Android
```

## Outils et dossier de travail

Les scripts de `outils/` écrivent dans `travail/` (ignoré par git), ou dans le dossier donné par la variable `BABI_TRAVAIL`. Les modèles de voix, les échantillons d’instruments et les textures d’origine se téléchargent à part.

## Licences

Les éléments libres utilisés (personnages, textures, moteur 3D, polices, sons) et leurs licences sont dans [`babi-libre/licences.txt`](babi-libre/licences.txt).
