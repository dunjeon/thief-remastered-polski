@echo off
rem Thief Remastered - polski patch / Polish patch
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0patcher\patch.ps1" install %*
echo.
pause
