#!/bin/bash
# Babi Libre — fabrique l’application Android. Usage : JEU=… ANDROID=… BASE=… CLE=… MDP=… SORTIE=… TMP=… ./construire.sh
# JEU : le jeu allégé (app/jeu de « construire.sh prep », voir babi-libre-app) ; ANDROID : classes d’Android 14 (org.robolectric:android-all sur Maven Central, ou android.jar) ; BASE : android.jar qui contient java.* (paquet libandroid-23-java) ; CLE : trousseau de signature (jamais dans le dépôt) ; MDP : fichier du mot de passe
# Outils : javac, aapt, dalvik-exchange, zipalign, apksigner (paquets Ubuntu du même nom)
set -euo pipefail
ICI=$(cd "$(dirname "$0")" && pwd); V=$(node -p "require('$ICI/../babi-libre-app/package.json').version"); CODE=$(node -p "'$V'.split('.').reduce((a,b)=>a*100+ +b,0)"); T=$TMP/android; rm -rf "$T"; mkdir -p "$T/c" "$T/assets" "$T/bin" "$SORTIE"
sed "s/@VERSION@/$V/;s/@CODE@/$CODE/" "$ICI/AndroidManifest.xml" > "$T/AndroidManifest.xml"; cp -rl "$JEU" "$T/assets/jeu"
javac -Xlint:-options -source 8 -target 8 -bootclasspath "$ANDROID:$BASE" -d "$T/c" "$ICI"/src/ci/babilibre/jeu/*.java
dalvik-exchange --dex --min-sdk-version=26 --output="$T/bin/classes.dex" "$T/c"
# images, sons et données déjà compressés : rangés tels quels, lus plus vite
aapt package -f -M "$T/AndroidManifest.xml" -S "$ICI/res" -A "$T/assets" -I "${RESSOURCES:-$ANDROID}" -0 arsc -0 webp -0 jpg -0 png -0 mp3 -0 woff2 -0 avif -0 ogg -F "$T/a.apk"
(cd "$T/bin" && aapt add "$T/a.apk" classes.dex > /dev/null); zipalign -f -p 4 "$T/a.apk" "$T/b.apk"
apksigner sign --ks "$CLE" --ks-pass "file:$MDP" --v4-signing-enabled false --out "$SORTIE/Babi-Libre-Android.apk" "$T/b.apk"; apksigner verify --print-certs "$SORTIE/Babi-Libre-Android.apk" | head -3; ls -la "$SORTIE/Babi-Libre-Android.apk"
