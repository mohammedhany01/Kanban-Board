@echo off
REM Starts the Kanban backend and frontend in two windows.
REM First time only: run "pip install -r backend\requirements.txt",
REM "python backend\manage.py migrate" and "npm install" inside frontend.
start "Kanban Backend" cmd /k "cd /d %~dp0backend && python manage.py runserver"
start "Kanban Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
