@echo off
REM Inicia o MegaStock em produção com waitress (Windows).
REM Uso: scripts\iniciar_servidor.bat   (a partir da pasta do projeto)
cd /d "%~dp0.."
set "VENV=.venv"
if not exist "%VENV%\Scripts\python.exe" set "VENV=venv"
if not exist "%VENV%\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado: crie .venv ou venv.
    exit /b 1
)
"%VENV%\Scripts\python.exe" manage.py migrate --noinput || exit /b 1
"%VENV%\Scripts\python.exe" manage.py collectstatic --noinput || exit /b 1
"%VENV%\Scripts\python.exe" -m waitress --listen=0.0.0.0:8000 --threads=8 config.wsgi:application
