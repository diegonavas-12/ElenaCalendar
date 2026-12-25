@echo off
chcp 65001 >nul
title Desinstalar Widget de Elena y Michi

echo  Desinstalando Widget de Elena y Michi...
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "ElenaMichiWidget" /f >nul 2>&1
del /F /Q "%USERPROFILE%\Desktop\Michi - Mis Horas.lnk" >nul 2>&1
rmdir /S /Q "%LOCALAPPDATA%\ElenaMichiWidget" >nul 2>&1
echo  [OK] Desinstalado correctamente. Si el widget sigue abierto, cierralo con la X.
pause
