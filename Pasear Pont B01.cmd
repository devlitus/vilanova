@echo off
setlocal
cd /d "%~dp0"
echo Pont del Nin - Ensayo de medidas estimadas - Solo B01
python trabajo\ensayo_pont_b01.py %*
if errorlevel 1 (
  if not defined PONT_PRUEBAS pause
  exit /b 1
)
