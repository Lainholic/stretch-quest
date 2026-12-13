@echo off
cd /d "%~dp0.."
start "" pythonw.exe app\main.py %*
