@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Anonimizador para Moodle
set "ANONIMIZADOR_IDIOMA=es"

set "SRC=%~dp0"
if not exist "%SRC%anonimizar_aules.py" set "SRC=%~dp0..\src\"
if not exist "%SRC%anonimizar_aules.py" (
  echo [X] Primero descomprime el ZIP del programa y ejecuta instalar.bat.
  pause
  exit /b 1
)

call :buscar_python
if not defined PYCMD (
  echo [X] No encuentro Python. Ejecuta primero instalar.bat.
  pause
  exit /b 1
)

if "%~1"=="" (
  echo.
  echo  Arrastra el ZIP de entregas de Moodle encima de este icono.
  echo  ^(No hace falta abrirlo con doble clic.^)
  echo.
  pause
  exit /b 0
)

:siguiente
if "%~1"=="" goto fin
echo.
echo ==================================================
rem con for, un nombre de archivo con simbolos raros no rompe el echo
for %%F in ("%~1") do echo  Procesando: %%~nxF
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
