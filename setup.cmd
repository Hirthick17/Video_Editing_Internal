@echo off
rem Double-click to set up this repo (installs tools, ChatCut Desktop and the agent connection).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
pause
