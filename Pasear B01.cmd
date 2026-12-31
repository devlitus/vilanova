@echo off
setlocal
cd /d "%~dp0"
echo Preparando Centrevila B01 para Blender...
python trabajo\preparar_paseo_b01.py
if errorlevel 1 (
  echo No se pudo iniciar o completar la prueba.
  if not defined B01_ENSAYO pause
  exit /b 1
)
