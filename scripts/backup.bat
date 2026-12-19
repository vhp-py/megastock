@echo off
REM Backup diário do banco. Agende no "Agendador de Tarefas" do Windows.
REM Para copiar para uma pasta de rede, use: python manage.py backup_db --dest "\\servidor\backups\megastock"
cd /d "%~dp0.."
if not exist backups mkdir backups
set "VENV=.venv"
if not exist "%VENV%\Scripts\python.exe" set "VENV=venv"
if not exist "%VENV%\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado: crie .venv ou venv.>> backups\backup.log
    exit /b 1
)
"%VENV%\Scripts\python.exe" manage.py backup_db >> backups\backup.log 2>&1
exit /b %errorlevel%
