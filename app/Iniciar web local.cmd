@echo off
cd /d "%~dp0"
echo Para abrir el paseo en el navegador integrado, usa http://127.0.0.1:4178/
echo Manten esta ventana abierta mientras uses el enlace. Para terminar pulsa Ctrl+C.
node proyecto\herramientas\servidor.mjs
if errorlevel 1 pause
