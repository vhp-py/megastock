@echo off
REM Inicia o MegaStock em produção com waitress (Windows).
REM Uso: scripts\iniciar_servidor.bat   (a partir da pasta do projeto)
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
python manage.py migrate --noinput
python manage.py collectstatic --noinput
waitress-serve --listen=0.0.0.0:8000 --threads=8 config.wsgi:application
