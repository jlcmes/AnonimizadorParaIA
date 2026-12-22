@echo off
rem Generated from windows/instalar.bat by herramientas/crear_instaladores_en.py - do not edit
setlocal EnableExtensions
chcp 65001 >nul
title Installer - Moodle Anonymizer
cd /d "%~dp0"

set "SRC=%~dp0"
if not exist "%SRC%anonimizar_aules.py" set "SRC=%~dp0..\src\"
if not exist "%SRC%anonimizar_aules.py" (
  echo.
  echo [X] First unpack the ZIP:
  echo     right-click the downloaded ZIP ^> Extract All...
  echo     and run install.bat from the extracted folder.
  echo.
  pause
  exit /b 1
)

echo ==================================================
echo    MOODLE ANONYMIZER INSTALLER v1.2 (beta)
echo    Do not close this window until it says DONE
echo ==================================================
echo.

echo [1/3] Looking for Python...
call :buscar_python
if defined PYCMD goto python_ok

echo       Not installed. Downloading Python (about 25 MB)...
set "INST=%TEMP%\python-installer-anonymizer.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $ProgressPreference='SilentlyContinue'; try { Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $env:INST } catch { exit 1 }"
if not exist "%INST%" goto probar_winget

echo       Installing Python (1-2 minutes)...
"%INST%" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 InstallLauncherAllUsers=0 Include_test=0 Include_doc=0
del "%INST%" >nul 2>nul
call :buscar_python
if defined PYCMD goto python_ok

:probar_winget
echo       Trying another method (winget)...
winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
call :buscar_python
if defined PYCMD goto python_ok

echo.
echo [X] Python could not be installed automatically.
echo     Install it by hand from https://www.python.org/downloads/
echo     ticking the box "Add python.exe to PATH",
echo     and run install.bat again.
echo.
pause
exit /b 1

:python_ok
echo       Python found:
%PYCMD% --version
echo.

echo [2/3] Installing components (Word, LibreOffice, PDF, PowerPoint, Excel and OCR)...
echo       About 300 MB: this can take several minutes.
%PYCMD% -m pip install --user --upgrade --disable-pip-version-check --no-warn-script-location -q pypandoc_binary pymupdf4llm python-pptx openpyxl
if errorlevel 1 (
  echo.
  echo [X] The components could not be installed.
  echo     Check your internet connection and run install.bat again.
  echo.
  pause
  exit /b 1
)
%PYCMD% -m pip install --user --upgrade --disable-pip-version-check --no-warn-script-location -q rapidocr onnxruntime
if errorlevel 1 echo       [!] OCR could not be installed: images and scanned PDFs will not be read.
echo       Components installed.
echo.

echo [3/3] Creating the Desktop icons...
set "CARPETA=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $w=New-Object -ComObject WScript.Shell; foreach($a in @(@('Anonymize submissions','anonymize.bat','Drag the Moodle submissions ZIP here',47),@('Prepare grades','prepare_grades.bat','Drag the AI grades and the Moodle grading worksheet here',70))){ $s=$w.CreateShortcut((Join-Path $d ($a[0]+'.lnk'))); $s.TargetPath=Join-Path $env:CARPETA $a[1]; $s.WorkingDirectory=$env:CARPETA; $s.IconLocation=$env:SystemRoot+'\System32\shell32.dll,'+$a[3]; $s.Description=$a[2]; $s.Save() }"
if errorlevel 1 (
  echo       The icons could not be created. Use the .bat files in this folder.
) else (
  echo       Icons "Anonymize submissions" and "Prepare grades" created.
)

echo.
echo ==================================================
echo    DONE
echo    1. Drag the Moodle ZIP onto "Anonymize submissions".
echo    2. Drag the AI grades onto "Prepare grades".
echo ==================================================
echo.
pause
exit /b 0

:buscar_python
set "PYCMD="
py -3 -c "import sys;sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul && set "PYCMD=py -3"
if defined PYCMD exit /b 0
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PYCMD="%%D\python.exe""
if not defined PYCMD exit /b 0
%PYCMD% -c "import sys;sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if errorlevel 1 set "PYCMD="
exit /b 0
