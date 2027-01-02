@echo off
cd /d "%~dp0"
rem Program: next to this file (target PC) or in ..\cam2stream (repository).
set "PROG=%~dp0cam2stream.py"
if not exist "%PROG%" set "PROG=%~dp0..\cam2stream\cam2stream.py"
rem Python: .venv next to this file (target PC) or ..\.venv (development).
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=%~dp0..\.venv\Scripts\python.exe"
rem Settings and data (uploads, black files, log) are always in this folder.
rem conhost.exe: classic console window, only this one can be hidden reliably
start "" conhost.exe "%PY%" "%PROG%" --config "%~dp0cam2stream.toml" --data "%~dp0."
