# reconstruit le corps, la tenue et les accessoires d'Isaac
cd /tmp/claude-0/s/519352208513/scratchpad/hum/isa; python3 corps_isa.py | grep b_isaac; python3 silhouette.py; python3 col.py | tail -2; python3 poches.py|tail -1; python3 foulard.py | tail -1; ./asm.sh "isaac|foul|poch"
