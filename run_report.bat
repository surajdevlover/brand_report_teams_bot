@echo off

cd /d D:\brand_report_teams_bot

if not exist "logs" mkdir "logs"

echo [%date% %time%] Report started >> "logs\scheduler.log"

"C:\Program Files\Python311\python.exe" main.py >> "logs\scheduler.log" 2>&1

echo [%date% %time%] Report finished with exit code %ERRORLEVEL% >> "logs\scheduler.log"

exit /b %ERRORLEVEL%