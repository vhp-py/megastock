@echo off
REM Backup diário do banco. Agende no "Agendador de Tarefas" do Windows.
REM Para copiar para uma pasta de rede, use: python manage.py backup_db --dest "\\servidor\backups\megastock"
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
python manage.py backup_db >> backups\backup.log 2>&1
