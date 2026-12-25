@echo off
chcp 65001 >nul
title Instalador - Widget Kawaii de Elena y Michi
color 0D

echo.
echo  ====================================================
echo     🌸 INSTALADOR: WIDGET KAWAII DE ELENA Y MICHI 🌸
echo  ====================================================
echo.

:: Comprobar Python
where pythonw >nul 2>&1
if %errorlevel% neq 0 (
    where python >nul 2>&1
    if %errorlevel% neq 0 (
        echo  [!] No se ha detectado Python en este portatil.
        echo.
        echo  Opciones:
        echo   1) Instala Python gratis desde Microsoft Store o python.org
        echo      ^(marca "Add Python to PATH"^) y vuelve a ejecutar este archivo.
        echo   2) O pide a Diego que ejecute "Compilar_a_EXE_Opcional.bat"
        echo      en su PC para generarte un .exe que no necesite Python.
        echo.
        pause
        exit /b 1
    )
    set "PY_CMD=python"
) else (
    set "PY_CMD=pythonw"
)

set "INSTALL_DIR=%LOCALAPPDATA%\ElenaMichiWidget"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

copy /Y "%~dp0elena_michi_widget.pyw" "%INSTALL_DIR%\elena_michi_widget.pyw" >nul
if %errorlevel% neq 0 (
    echo  [X] Error al copiar el archivo del widget.
    pause
    exit /b 1
)

:: Registrar auto-arranque en Windows (HKCU\...\Run)
for /f "delims=" %%i in ('where %PY_CMD%') do set "PY_FULL=%%i"
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "ElenaMichiWidget" /t REG_SZ /d "\"%PY_FULL%\" \"%INSTALL_DIR%\elena_michi_widget.pyw\"" /f >nul

:: Crear acceso directo en el Escritorio
powershell -NoProfile -Command "$ws = New-Object -ComObject WScript.Shell; $sc = $ws.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\Michi - Mis Horas.lnk'); $sc.TargetPath = '%PY_FULL%'; $sc.Arguments = '\"%INSTALL_DIR%\elena_michi_widget.pyw\"'; $sc.WorkingDirectory = '%INSTALL_DIR%'; $sc.Description = 'Widget kawaii de horas de Elena y Michi'; $sc.Save()" >nul 2>&1

echo  [OK] Widget instalado en: %INSTALL_DIR%
echo  [OK] Configurado para arrancar automaticamente con Windows.
echo  [OK] Acceso directo creado en el Escritorio.
echo.
echo  Lanzando a Michi en tu barra de tareas... 🌸
start "" "%PY_FULL%" "%INSTALL_DIR%\elena_michi_widget.pyw"
timeout /t 2 >nul
exit /b 0
