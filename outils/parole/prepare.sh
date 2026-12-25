#!/bin/bash
# Babi Libre — rassemble le moteur de parole (voix des conversations libres et micro), à côté du jeu, hors de l’archive.
# Usage : PAROLE=dossier outils/parole/prepare.sh darwin-arm64|darwin-x64|win-x64|linux-x64 dossier_de_sortie
# PAROLE contient, téléchargés chez leurs éditeurs (rien n’est gardé dans ce dépôt) :
#   m/super   https://huggingface.co/Supertone/supertonic-3 (version int8 pour sherpa-onnx) + voix30.bin (30 timbres) + licences
#   m/kroko   https://huggingface.co/csukuangfj/sherpa-onnx-streaming-zipformer-fr-kroko-2025-08-06 (écoute du français, 71 Mo)
#   npm/node_modules/{sherpa-onnx-node,sherpa-onnx-darwin-arm64,sherpa-onnx-darwin-x64,sherpa-onnx-win-x64,sherpa-onnx-linux-x64} (npm, 2.0.4)
set -euo pipefail
P=$1; O=$2; ICI=$(cd "$(dirname "$0")" && pwd); M=$PAROLE/m; N=$PAROLE/npm/node_modules
rm -rf "$O"; mkdir -p "$O"/{modeles/voix,modeles/oreille,node_modules,licences}
cp "$ICI/../../babi-libre-app/parole/moteur.js" "$O/"
for f in duration_predictor.int8.onnx text_encoder.int8.onnx vector_estimator.int8.onnx vocoder.int8.onnx tts.json unicode_indexer.bin voix30.bin; do cp -L "$M/super/$f" "$O/modeles/voix/"; done
for f in encoder.onnx decoder.onnx joiner.onnx tokens.txt; do cp -L "$M/kroko/$f" "$O/modeles/oreille/"; done
for q in sherpa-onnx-node "sherpa-onnx-$P"; do cp -rL "$N/$q" "$O/node_modules/"; done; chmod -R u+rwX,go+rX "$O"
cp -L "$M/super/LICENCE-MODELE.txt" "$O/licences/Supertonic 3 (modele, OpenRAIL-M).txt"; cp -L "$M/super/LICENSE" "$O/licences/Supertonic (code, MIT).txt"; cp "$ICI/licences.txt" "$O/licences/A lire.txt"
du -sm "$O" | cut -f1 | sed 's/$/ Mo : moteur de parole '"$P"'/'
