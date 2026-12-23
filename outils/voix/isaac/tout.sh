#!/bin/bash
# Fait dire toutes les répliques du jeu avec la voix d’un seul enregistrement (jamais mis dans le dépôt).
# Il faut : $BABI_TRAVAIL/hf/cbsrc (dépôt resemble-ai/chatterbox), hf/chat (poids Chatterbox Multilingual V3), vc/spk.onnx (empreinte de voix, sherpa-onnx),
# son/dl/sherpa-onnx-whisper-small, espeak-ng, et l’enregistrement nettoyé hf/tv/ref48.wav (une dizaine de secondes, une seule personne, avec son accord).
# D’abord : textes.py (répliques -> son/vx/*.txt), puis python3 voix75.py dans hf/tv (un timbre par personnage) ; à la fin : emballe.py.
# toute la chaîne : essais successifs, chacun ne refait que les phrases encore mauvaises. tout.sh [premier essai] ; nw.txt : nombre d’ouvriers
ICI=$(cd "$(dirname "$0")" && pwd); cd "$BABI_TRAVAIL/hf/tv"; P=${PYTHON:-python3}; export PYTHONPATH=$ICI; [ -f nw.txt ] || echo 3 > nw.txt; export OMP_WAIT_POLICY=PASSIVE; V=../../son/vx2
for A in 0 1 2 3 4; do
  N=$(cat nw.txt); rien=refaire.txt; [ $A = 0 ] && rien=
  FILS=$N taskset -c 0-$((N-1)) $P -u $ICI/jetons.py $A $rien > p1.log 2>&1
  for f in pris/*.$A; do [ -f $V/$(basename $f).json ] || rm -f $f; done
  while [ $(ls jt/*.$A.npy | wc -l) -gt $(ls $V/*.$A.json | wc -l) ]; do
    a0=$(ls $V/*.$A.json 2>/dev/null | wc -l); N=$(cat nw.txt); for i in $(seq 0 $((N-1))); do $ICI/ouvrier.sh $i $A & done; wait
    for f in pris/*.$A; do [ -f $V/$(basename $f).json ] || rm -f $f; done
    [ $(ls $V/*.$A.json | wc -l) = $a0 ] && break
  done
  $P $ICI/choix.py $A > c$A.log 2>&1
done; $P $ICI/choix.py fin > cfin.log 2>&1; echo FINI > tout.fin
