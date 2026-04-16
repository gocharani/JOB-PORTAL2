@echo off
echo Starting Job Portal...
cd /d "%~dp0"

:: Start the Python server in a new command window
start "Job Portal Server" cmd /c "python app.py"

:: Wait for 3 seconds to let the server start
timeout /t 3 /nobreak > NUL

:: Open the default web browser to the application
start http://localhost:5000
