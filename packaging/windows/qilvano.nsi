; Per-user installer for the test version of Qilvano Wallet. No administrator rights.
; makensis -DBIN=<folder with stripped programs> -DROOT=<project folder> -DVERSION=x.y.z -DOUT=<file> qilvano.nsi
Unicode true
!include MUI2.nsh
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Qilvano Wallet"
Name "Qilvano Wallet (test)"
OutFile "${OUT}"
RequestExecutionLevel user
SetCompressor /SOLID lzma
; The wallets are in $LOCALAPPDATA\Qilvano. The program must never be installed there.
InstallDir "$LOCALAPPDATA\Programs\Qilvano Wallet"
!define MUI_ICON "${ROOT}/qilvano-core/share/pixmaps/bitcoin.ico"
!define MUI_UNICON "${ROOT}/qilvano-core/share/pixmaps/bitcoin.ico"
!define MUI_WELCOMEPAGE_TEXT "$(Intro)"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION Launch
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${ROOT}/qilvano-core/COPYING"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
LangString Intro ${LANG_ENGLISH} "Test version: the coins have no value and the software has not had a security audit.$\r$\n$\r$\nThe program is installed for your account only."
LangString Kept ${LANG_ENGLISH} "Your wallets were kept in $LOCALAPPDATA\Qilvano."
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=0 ProductName "Qilvano Wallet (test)"
VIAddVersionKey /LANG=0 FileDescription "Qilvano Wallet installer"
VIAddVersionKey /LANG=0 FileVersion "${VERSION}"
VIAddVersionKey /LANG=0 ProductVersion "${VERSION}"
VIAddVersionKey /LANG=0 LegalCopyright "See COPYING"
; natpmp=0: never ask the home router to open a port. Mainnet does not start.
!define ARGS "-testnet -server=1 -natpmp=0 -fallbackfee=0.0001"

Function Launch
  Exec '"$INSTDIR\qilvano-qt.exe" ${ARGS}'
FunctionEnd

Section
  SetOutPath "$INSTDIR"
  File "${BIN}/qilvano-qt.exe"
  File "${BIN}/qilvanod.exe"
  File "${BIN}/qilvano-cli.exe"
  File "${ROOT}/qilvano-core/COPYING"
  CreateShortcut "$SMPROGRAMS\Qilvano Wallet (test).lnk" "$INSTDIR\qilvano-qt.exe" "${ARGS}" "$INSTDIR\qilvano-qt.exe" 1
  CreateShortcut "$DESKTOP\Qilvano Wallet (test).lnk" "$INSTDIR\qilvano-qt.exe" "${ARGS}" "$INSTDIR\qilvano-qt.exe" 1
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKCU "${KEY}" DisplayName "Qilvano Wallet (test)"
  WriteRegStr HKCU "${KEY}" DisplayVersion "${VERSION}"
  WriteRegStr HKCU "${KEY}" DisplayIcon "$INSTDIR\qilvano-qt.exe"
  WriteRegStr HKCU "${KEY}" UninstallString '"$INSTDIR\uninstall.exe"'
  WriteRegDWORD HKCU "${KEY}" NoModify 1
  WriteRegDWORD HKCU "${KEY}" NoRepair 1
SectionEnd

Section Uninstall
  ; Only the files listed above. The data folder with the wallets is never touched.
  Delete "$INSTDIR\qilvano-qt.exe"
  Delete "$INSTDIR\qilvanod.exe"
  Delete "$INSTDIR\qilvano-cli.exe"
  Delete "$INSTDIR\COPYING"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Qilvano Wallet (test).lnk"
  Delete "$DESKTOP\Qilvano Wallet (test).lnk"
  DeleteRegKey HKCU "${KEY}"
  DetailPrint "$(Kept)"
  IfSilent +2
  MessageBox MB_OK "$(Kept)"
SectionEnd
