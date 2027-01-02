#!/bin/bash
# Babi Libre — fabrique les installeurs. Usage : OUTILS=… ZIPS=… TMP=… ./construire.sh prep|win|mac-arm64|mac-x64
# PAROLE (facultatif) : moteur de parole, voir outils/parole/prepare.sh ; sans lui, les conversations libres restent écrites
# PY (facultatif) : python avec Pillow (AVIF) et numpy, pour alleger.py ; ffmpeg avec libopus
# OUTILS : dossier avec node_modules (@electron/packager, @electron/asar, resedit, esbuild, @anthropic-ai/sdk), rc/bin/rcodesign et libdmg-hfsplus/b ; ZIPS : archives officielles d’Electron
set -euo pipefail
ICI=$(cd "$(dirname "$0")" && pwd); JEU=${JEU:-$ICI/../babi-libre}; SORTIE=${SORTIE:-$ICI/../installeurs}; EV=45.8.2; V=$(node -p "require('$ICI/package.json').version"); mkdir -p "$SORTIE" "$TMP"
case $1 in
prep)
  cp "$ICI"/{exe,mac}.mjs "$OUTILS/"; rm -rf "$TMP/app"; mkdir -p "$TMP/app"; cp "$ICI"/{package.json,main.js,preload.js,parole.js,telephone.js} "$TMP/app/"; cp -r "$ICI/tiers" "$TMP/app/"; (cd "$OUTILS" && NODE_PATH=$OUTILS/node_modules node_modules/esbuild/bin/esbuild "$ICI/ia.js" --bundle --platform=node --target=node22 --external:electron --charset=utf8 --legal-comments=inline --log-level=warning --outfile="$TMP/app/ia.js"); cp -r "$JEU" "$TMP/app/jeu"
  SO=$TMP/app/jeu/assets/sons; if [ -d "$SO/moi/v" ]; then for f in "$SO"/moi/v/*.mp3; do rm -f "$SO/v/$(basename "$f")"; done; echo "voix d’Isaac : $(ls "$SO/moi/v" | wc -l), voix du dépôt gardées : $(ls "$SO/v" | wc -l)"; fi
  "${PY:-python3}" "$ICI/alleger.py" "$TMP/app/jeu"; echo prêt ;;
win)
  W=$TMP/win; rm -rf "$W"; mkdir -p "$W"; (cd "$W" && 7z x -y -bso0 "$ZIPS/electron-v$EV-win32-x64.zip"); rm "$W/resources/default_app.asar"; rm -f "$W"/dxcompiler.dll "$W"/dxil.dll # ne servent qu’à WebGPU, que le jeu n’utilise pas
  (cd "$OUTILS" && node node_modules/@electron/asar/bin/asar.* pack "$TMP/app" "$W/resources/app.asar")
  [ -z "${PAROLE:-}" ] || "$ICI/../outils/parole/prepare.sh" win-x64 "$W/resources/parole"
  find "$W/locales" -name '*.pak' ! -name fr.pak ! -name en-US.pak -delete
  (cd "$OUTILS" && node exe.mjs "$W/electron.exe" "$W/Babi Libre.exe" "$ICI/icones/icone.ico" "$V"); rm "$W/electron.exe"; mv "$W/LICENSE" "$W/LICENSE.electron.txt"
  python3 - "$W" "$TMP/liste.nsh" <<'P'
import os,sys
S,L=sys.argv[1:]; o=[]
for r,d,f in os.walk(S,topdown=False):
    q=os.path.relpath(r,S).replace('/','\\'); q='' if q=='.' else q+'\\'
    o+=[f'Delete "$INSTDIR\\{q}{x}"' for x in sorted(f)]
    if q: o.append(f'RMDir "$INSTDIR\\{q[:-1]}"')
open(L,'w',encoding='utf-8-sig').write('\n'.join(o)+'\n')
P
  cd "$ICI"; LC_ALL=C.UTF-8 makensis -V2 -INPUTCHARSET UTF8 "-DVERSION=$V" "-DSOURCE=$W" "-DICONE=$ICI/icones/icone.ico" "-DCOTE=$ICI/icones/cote.bmp" "-DLISTE=$TMP/liste.nsh" "-DSORTIE=$TMP/Babi-Libre-Windows.exe" installeur.nsi
  mv "$TMP/Babi-Libre-Windows.exe" "$SORTIE/"; ls -la "$SORTIE/Babi-Libre-Windows.exe" ;;
mac-*)
  A=${1#mac-}; D=$TMP/$1; rm -rf "$D"; mkdir -p "$D/vol";
  (cd "$OUTILS" && node mac.mjs "$TMP/app" "$ZIPS" "$D" "$A" "$ICI/icones/icone.icns" "$EV" "$V"); APP=$(ls -d "$D"/*/"Babi Libre.app")
  find "$APP/Contents/Frameworks/Electron Framework.framework/Versions/A/Resources" -maxdepth 1 -name '*.lproj' ! -name fr.lproj ! -name en.lproj ! -name Base.lproj -exec rm -rf {} +
  [ -z "${PAROLE:-}" ] || "$ICI/../outils/parole/prepare.sh" "darwin-$A" "$APP/Contents/Resources/parole"
  "$OUTILS/rc/bin/rcodesign" sign "$APP" 2>&1 | tail -2
  mv "$APP" "$D/vol/"; ln -s /Applications "$D/vol/Applications"; cp "$ICI/lisez-moi-mac.txt" "$D/vol/À lire avant d’ouvrir.txt"; python3 "$ICI/fenetre_dmg.py" "$D/vol/.DS_Store"
  N=$(( $(du -sm "$D/vol" | cut -f1) * 112 / 100 + 20 )); truncate -s ${N}M "$D/v.img"; mkfs.hfsplus -v "Babi Libre" "$D/v.img" >/dev/null
  "$OUTILS/libdmg-hfsplus/b/hfs/hfsplus" --symlinks clone_link "$D/v.img" addall "$D/vol" / > "$D/hfs.log"
  O=$SORTIE/Babi-Libre-Mac-$([ "$A" = arm64 ] && echo Apple-Silicon || echo Intel).dmg; "$OUTILS/libdmg-hfsplus/b/dmg/dmg" --compression lzma --run-sectors 2048 build "$D/v.img" "$D/v.dmg" > "$D/dmg.log"; mv "$D/v.dmg" "$O"; rm "$D/v.img"; ls -la "$O" ;;
esac
