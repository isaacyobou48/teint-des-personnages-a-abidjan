; Babi Libre — installeur Windows (sans droits administrateur)
Unicode true
SetCompressor /SOLID /FINAL lzma
SetCompressorDictSize 64
!include MUI2.nsh
!include FileFunc.nsh
!include x64.nsh
!define NOM "Babi Libre"
!define EXE "Babi Libre.exe"
!define CLE "Software\Microsoft\Windows\CurrentVersion\Uninstall\BabiLibre"
Name "${NOM}"
OutFile "${SORTIE}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Babi Libre"
InstallDirRegKey HKCU "${CLE}" "InstallLocation"
ManifestDPIAware true
BrandingText "Babi Libre ${VERSION}"
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1036 "ProductName" "${NOM}"
VIAddVersionKey /LANG=1036 "FileDescription" "Installation de Babi Libre"
VIAddVersionKey /LANG=1036 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1036 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=1036 "LegalCopyright" "© 2026 Isaac Yobou"
VIAddVersionKey /LANG=1036 "CompanyName" "Isaac Yobou"
!define MUI_ICON "${ICONE}"
!define MUI_UNICON "${ICONE}"
!define MUI_ABORTWARNING
!define MUI_WELCOMEFINISHPAGE_BITMAP "${COTE}"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "${COTE}"
!define MUI_WELCOMEPAGE_TITLE "Bienvenue à Babi !"
!define MUI_WELCOMEPAGE_TEXT "Ce programme va installer Babi Libre sur votre ordinateur.$\r$\n$\r$\nAbidjan, c’est notre terrain !$\r$\nUn jeu conçu par Isaac Yobou.$\r$\n$\r$\nLe jeu fonctionne sans connexion internet.$\r$\n$\r$\nCliquez sur Suivant pour continuer."
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Lancer Babi Libre"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "French"

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "Babi Libre demande un Windows 64 bits." /SD IDOK
    Abort
  ${EndIf}
FunctionEnd

Section
  SetOutPath "$INSTDIR"
  ClearErrors
  ${If} ${FileExists} "$INSTDIR\${EXE}"
    ; mise à jour : le fichier est verrouillé si le jeu tourne encore
    reessayer:
    Delete "$INSTDIR\${EXE}"
    ${If} ${FileExists} "$INSTDIR\${EXE}"
      MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "Babi Libre est ouvert. Fermez le jeu, puis réessayez." /SD IDCANCEL IDRETRY reessayer
      Abort
    ${EndIf}
  ${EndIf}
  File /r "${SOURCE}/*"
  WriteUninstaller "$INSTDIR\Désinstaller Babi Libre.exe"
  CreateShortcut "$DESKTOP\Babi Libre.lnk" "$INSTDIR\${EXE}"
  CreateDirectory "$SMPROGRAMS\Babi Libre"
  CreateShortcut "$SMPROGRAMS\Babi Libre\Babi Libre.lnk" "$INSTDIR\${EXE}"
  CreateShortcut "$SMPROGRAMS\Babi Libre\Désinstaller Babi Libre.lnk" "$INSTDIR\Désinstaller Babi Libre.exe"
  WriteRegStr HKCU "${CLE}" "DisplayName" "${NOM}"
  WriteRegStr HKCU "${CLE}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${CLE}" "Publisher" "Isaac Yobou"
  WriteRegStr HKCU "${CLE}" "DisplayIcon" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${CLE}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${CLE}" "UninstallString" '"$INSTDIR\Désinstaller Babi Libre.exe"'
  WriteRegStr HKCU "${CLE}" "QuietUninstallString" '"$INSTDIR\Désinstaller Babi Libre.exe" /S'
  WriteRegDWORD HKCU "${CLE}" "NoModify" 1
  WriteRegDWORD HKCU "${CLE}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD HKCU "${CLE}" "EstimatedSize" "$0"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\${EXE}"
  ${If} ${FileExists} "$INSTDIR\${EXE}"
    MessageBox MB_ICONEXCLAMATION "Babi Libre est ouvert. Fermez le jeu, puis recommencez." /SD IDOK
    Abort
  ${EndIf}
  ; seulement les fichiers installés par ce programme
  !include "${LISTE}"
  Delete "$INSTDIR\Désinstaller Babi Libre.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Babi Libre.lnk"
  Delete "$SMPROGRAMS\Babi Libre\Babi Libre.lnk"
  Delete "$SMPROGRAMS\Babi Libre\Désinstaller Babi Libre.lnk"
  RMDir "$SMPROGRAMS\Babi Libre"
  DeleteRegKey HKCU "${CLE}"
SectionEnd
