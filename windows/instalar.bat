@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Instalador - Anonimizador para Moodle
cd /d "%~dp0"

set "SRC=%~dp0"
if not exist "%SRC%anonimizar_aules.py" set "SRC=%~dp0..\src\"
if not exist "%SRC%anonimizar_aules.py" (
  echo.
  echo [X] Primero descomprime el ZIP:
  echo     boton derecho sobre el ZIP descargado ^> Extraer todo...
  echo     y ejecuta instalar.bat desde la carpeta extraida.
  echo.
  pause
  exit /b 1
)

echo ==================================================
echo    INSTALADOR DEL ANONIMIZADOR PARA MOODLE v1.3 (en pruebas)
echo    No cierres esta ventana hasta que ponga LISTO
echo ==================================================
echo.

rem ---------- 1. Python ----------
echo [1/3] Buscando Python...
call :buscar_python
if defined PYCMD goto python_ok

echo       No esta instalado. Descargando Python (unos 25 MB)...
set "INST=%TEMP%\python-instalador-anonimizador.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $ProgressPreference='SilentlyContinue'; try { Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $env:INST } catch { exit 1 }"
if not exist "%INST%" goto probar_winget

echo       Instalando Python (1-2 minutos)...
"%INST%" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 InstallLauncherAllUsers=0 Include_test=0 Include_doc=0
del "%INST%" >nul 2>nul
call :buscar_python
if defined PYCMD goto python_ok

:probar_winget
echo       Probando otro metodo (winget)...
winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
call :buscar_python
if defined PYCMD goto python_ok

echo.
echo [X] No se pudo instalar Python automaticamente.
echo     Instalalo a mano desde https://www.python.org/downloads/
echo     marcando la casilla "Add python.exe to PATH",
echo     y vuelve a ejecutar instalar.bat.
echo.
pause
exit /b 1

:python_ok
echo       Python encontrado:
%PYCMD% --version
echo.

rem ---------- 2. Componentes ----------
echo [2/3] Instalando componentes (Word, LibreOffice, PDF, PowerPoint, Excel y OCR)...
echo       Son unos 300 MB: puede tardar varios minutos.
%PYCMD% -m pip install --user --upgrade --disable-pip-version-check --no-warn-script-location -q pypandoc_binary pymupdf4llm python-pptx openpyxl
if errorlevel 1 (
  echo.
  echo [X] Fallo la instalacion de componentes.
  echo     Comprueba la conexion a internet y vuelve a ejecutar instalar.bat.
  echo.
  pause
  exit /b 1
)
rem El OCR va aparte: si no hay version para este Python, el resto funciona igual
%PYCMD% -m pip install --user --upgrade --disable-pip-version-check --no-warn-script-location -q rapidocr onnxruntime
if errorlevel 1 echo       [!] No se pudo instalar el OCR: no se leeran imagenes ni PDF escaneados.
echo       Componentes instalados.
echo.

rem ---------- 3. Accesos directos ----------
echo [3/3] Creando los iconos del Escritorio...
set "CARPETA=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $w=New-Object -ComObject WScript.Shell; Remove-Item -LiteralPath (Join-Path $d 'Anonimizar Aules.lnk') -ErrorAction SilentlyContinue; foreach($a in @(@('Anonimizar Moodle','anonimizar.bat','Arrastra aqui el ZIP de entregas de Moodle',47),@('Preparar notas','preparar_notas.bat','Arrastra aqui las notas de la IA y la hoja de calificaciones de Moodle',70))){ $s=$w.CreateShortcut((Join-Path $d ($a[0]+'.lnk'))); $s.TargetPath=Join-Path $env:CARPETA $a[1]; $s.WorkingDirectory=$env:CARPETA; $s.IconLocation=$env:SystemRoot+'\System32\shell32.dll,'+$a[3]; $s.Description=$a[2]; $s.Save() }"
if errorlevel 1 (
  echo       No se pudieron crear los iconos. Usa los .bat de esta carpeta.
) else (
  echo       Iconos "Anonimizar Moodle" y "Preparar notas" creados.
)

echo.
echo ==================================================
echo    LISTO
echo    1. Arrastra el ZIP de Moodle sobre "Anonimizar Moodle".
echo    2. Arrastra las notas de la IA sobre "Preparar notas".
echo ==================================================
echo.
pause
exit /b 0

rem ---------- Busca un Python 3.9+ valido ----------
:buscar_python
set "PYCMD="
py -3 -c "import sys;sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul && set "PYCMD=py -3"
if defined PYCMD exit /b 0
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PYCMD="%%D\python.exe""
if not defined PYCMD exit /b 0
%PYCMD% -c "import sys;sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if errorlevel 1 set "PYCMD="
exit /b 0
