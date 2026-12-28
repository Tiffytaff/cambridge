@echo off
cd /d "%~dp0"
rem Python environment: .venv here (target PC), or an existing ..\.venv (development).
set "VENV=%~dp0.venv"
if not exist "%VENV%" if exist "%~dp0..\.venv" set "VENV=%~dp0..\.venv"
if not exist "%VENV%" python -m venv "%VENV%" || goto nopython
"%VENV%\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
rem ffmpeg and MediaMTX: downloaded into this folder unless already there.
"%VENV%\Scripts\python.exe" get_tools.py || goto failed
rem Settings: from the example next to this file (target PC) or in ..\cambridge (repository).
set "EXAMPLE=cambridge.example.toml"
if not exist "%EXAMPLE%" set "EXAMPLE=..\cambridge\cambridge.example.toml"
if not exist cambridge.toml copy "%EXAMPLE%" cambridge.toml || goto failed
echo.
echo Next: adjust cambridge.toml, then start.bat
pause
exit /b 0
:nopython
echo Python not found - install it from python.org (tick "Add python.exe to PATH").
pause
exit /b 1
:failed
echo.
echo Setup failed - see the messages above, fix the cause and run setup.bat again.
pause
exit /b 1
