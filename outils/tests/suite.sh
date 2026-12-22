# rejoue une liste de missions, 3 à la fois : ./suite.sh "01 02 …" DUREE_MAX CHOIX   (le serveur doit tourner : node serveur.mjs)
cd "$(dirname "$0")"; export BABI_TRAVAIL=${BABI_TRAVAIL:-$(cd ../.. && pwd)/travail}; J=$BABI_TRAVAIL/it; mkdir -p "$J"; T=${2:-90}; H=${3:-0}
une() { CH=$H X=s$H M=$1 T=$T node jeu.cjs ./missions.js 480x270 > "$J/mission_$1.c$H.log" 2>&1; }
n=0; for m in $1; do une $m & n=$((n+1)); [ $n -ge 3 ] && { wait -n; n=$((n-1)); }; done; wait; grep -aH "fin :" "$J"/mission_*.c$H.log
