@echo off
rem Generated from windows/anonimizar.bat by herramientas/crear_instaladores_en.py - do not edit
setlocal EnableExtensions
chcp 65001 >nul
title Moodle Anonymizer
set "ANONIMIZADOR_IDIOMA=en"

set "SRC=%~dp0"
if not exist "%SRC%anonimizar_aules.py" set "SRC=%~dp0..\src\"
if not exist "%SRC%anonimizar_aules.py" (
  echo [X] First unpack the program ZIP and run install.bat.
  pause
  exit /b 1
)

call :buscar_python
if not defined PYCMD (
  echo [X] Python was not found. Run install.bat first.
  pause
  exit /b 1
)

if "%~1"=="" (
  echo.
  echo  Drag the Moodle submissions ZIP onto this icon.
  echo  ^(You do not need to open it with a double click.^)
  echo.
  pause
  exit /b 0
)

:siguiente
if "%~1"=="" goto fin
echo.
echo ==================================================
for %%F in ("%~1") do echo  Processing: %%~nxF
echo ==================================================
%PYCMD% "%SRC%anonimizar_aules.py" "%~1"
shift
goto siguiente

:fin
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
