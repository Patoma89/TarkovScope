@echo off
title Iniciando TarkovScope GPU (WebView2)...
cd /d "%~dp0"
if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" TTC_v2.py
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        py TTC_v2.py
    ) else (
        python TTC_v2.py
    )
)
if errorlevel 1 (
    echo.
    echo Hubo un error al iniciar TarkovScope GPU.
    pause
)
