# assemble tout vers jeu/ (essai)
cd /tmp/claude-0/s/519352208513/scratchpad/hum; node simp2.mjs mo2/ 2>/dev/null | grep -E "${1:-isaac}"; python3 isa/emballe2.py jeu/
