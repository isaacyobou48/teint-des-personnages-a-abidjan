ICI=$(cd "$(dirname "$0")" && pwd); DEPOT=$(cd "$ICI/../.." && pwd); S=${BABI_TRAVAIL:-$DEPOT/travail}; INSTALLEURS=${INSTALLEURS:-$DEPOT/installeurs}; cd $S; I=$INSTALLEURS/Babi-Libre-Windows.exe; C=$S/wi/drive_c
ls -d $C/users/*/ ; t=$(date +%s); timeout 240 "$ICI/wine.sh" "Z:${I//\//\\}" /S; echo "installation : code $? en $(($(date +%s)-t)) s"
D=$(find $C/users -type d -name "Babi Libre" -path "*Programs/Babi Libre" ! -path "*Start Menu*" | head -1); echo "dossier : ${D#$C}"; diff -rq "$S/cons/win" "$D"; find $C/users $C/ProgramData -name "*.lnk" | sed "s#$C##"
"$ICI/wine.sh" reg query 'HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\BabiLibre' 2>/dev/null
