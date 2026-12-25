@echo off
chcp 65001 >nul
title Compilar ElenaMichiWidget.exe (Opcional - Para PC sin Python)
color 0B

echo.
echo  ====================================================
echo     ✨ GENERAR EJECUTABLE (.EXE) STANDALONE ✨
echo  ====================================================
echo.
echo  Esto crea un archivo ElenaMichiWidget.exe que puedes
echo  pasarle a Elena para que lo abra sin instalar Python.
echo  Al abrirse por primera vez, el propio .exe activa su
echo  auto-arranque al encender el portatil.
echo.

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo  [X] Necesitas tener Python instalado en ESTE ordenador para compilar el .exe.
    pause
    exit /b 1
)

echo  [1/2] Comprobando PyInstaller...
python -m pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo  Instalando PyInstaller...
    python -m pip install --upgrade pyinstaller
)

echo  [2/2] Compilando ElenaMichiWidget.exe...
cd /d "%~dp0"
python -m PyInstaller --noconfirm --onefile --windowed --name "ElenaMichiWidget" "elena_michi_widget.pyw"

if exist "%~dp0dist\ElenaMichiWidget.exe" (
    echo.
    echo  [OK] ¡Listo! Tu ejecutable esta en:
    echo       %~dp0dist\ElenaMichiWidget.exe
    echo.
    echo  Solo tienes que copiar ese .exe a una carpeta fija en el
    echo  portatil de Elena ^(por ejemplo Documentos^) y darle doble clic.
    echo.
    explorer "%~dp0dist"
) else (
    echo  [X] Hubo un error al compilar. Revisa los mensajes de arriba.
)
pause
