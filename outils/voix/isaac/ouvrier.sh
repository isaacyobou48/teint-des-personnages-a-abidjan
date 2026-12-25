#!/bin/bash
# un ouvrier : se relance tant qu’il s’arrête pour cause de mémoire. ouvrier.sh processeur essai
ICI=$(cd "$(dirname "$0")" && pwd); cd "$BABI_TRAVAIL/hf/tv"; P=${PYTHON:-python3}; export OMP_WAIT_POLICY=PASSIVE FILS=1
for t in $(seq 60); do taskset -c $1 $P -u $ICI/sons.py $1 1 $2 > p2_$1.log 2>&1; c=$?; [ $c = 0 ] && break; done
