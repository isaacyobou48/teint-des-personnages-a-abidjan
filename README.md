# teint-des-personnages-a-abidjan

**BABI LIBRE — Abidjan, c’est notre terrain !**
Un jeu d’action 3D en monde ouvert, à Abidjan, pour Mac et PC. Conçu par **Isaac Yobou**. Version 2.2.1.

Isaac revient à Abidjan : 7 chapitres, 27 missions, 3 fins au choix, 13 communes, taxis et gbakas, commerces, rencontres de rue, voix et musique. Le nom du héros se change librement.

Depuis la version 2.1 : voyages dans six villes de l’intérieur (Yamoussoukro, Bouaké, Korhogo, Man, San-Pédro, Abengourou), messages reçus sur le téléphone, marchés et gares pleins de monde, habitants aux balcons, animaux, roue des armes, film d’ouverture et caméra cinéma.

Nouveau dans la version 2.2 : interface refaite d’après les maquettes d’Isaac Yobou, boutique Blanchon, 36 espèces d’animaux et leurs cris, le parc de la Comoé (éléphants, lions, hippopotames, crocodiles, chimpanzés… loin des villes), la route nationale, et cinq missions de plus : quatre dans le pays (« Sur la piste du nord », « Le convoi de Man », « Les quais de San-Pédro », « Safari photo ») et « Direction Plateau ».

Nouveau dans la version 2.2.1 : la mission 6 ne se fige plus, et tous les personnages parlent avec des voix tirées de l’enregistrement d’Isaac Yobou (dans les installeurs seulement, pas dans ce dépôt public).

Le jeu marche sans Internet et avec Internet. Une seule station de radio demande une connexion : « Mes clips », qui affiche le lecteur officiel YouTube avec les liens du joueur ; hors connexion, la radio du jeu prend le relais. Les chansons ajoutées par le joueur (mp3 ou mp4) restent sur son ordinateur.

## Ce que contient le dépôt

| Dossier | Contenu |
|---|---|
| `babi-libre/` | le jeu : `index.html`, `js/`, `css/`, `img/`, `assets/` (décor, personnages, 1 754 voix, musiques) |
| `babi-libre/assets/sons/moi/` | absent du dépôt : l’enregistrement d’Isaac Yobou et les voix des personnages qui en sont tirées ; sans ce dossier, le jeu prend les voix de `assets/sons/v/` |
| `babi-libre-app/` | l’application Mac et Windows (Electron) et `construire.sh`, qui fabrique les installeurs |
| `scenario-babi-libre.md` | le scénario complet (dévoile les fins) |
| `outils/tests/` | le programme qui joue les missions et contrôle le jeu |
| `outils/voix/` | les scripts qui fabriquent les voix, les ambiances et la musique |
| `outils/images/` | les scripts des affiches, des portraits et de l’icône |
| `outils/installeurs/` | les contrôles des installeurs Mac et Windows |
| `outils/fabrication/` | les scripts qui ont servi pour les textures, les modèles et les animations, gardés pour mémoire |

Les installeurs (`.dmg`, `.exe`) ne sont pas dans le dépôt : ils se refabriquent avec `construire.sh`, et GitHub refuse les fichiers de plus de 100 Mo.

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

## Outils et dossier de travail

Les scripts de `outils/` écrivent dans `travail/` (ignoré par git), ou dans le dossier donné par la variable `BABI_TRAVAIL`. Les modèles de voix, les échantillons d’instruments et les textures d’origine se téléchargent à part.

## Licences

Les éléments libres utilisés (personnages, textures, moteur 3D, polices, sons) et leurs licences sont dans [`babi-libre/licences.txt`](babi-libre/licences.txt).
