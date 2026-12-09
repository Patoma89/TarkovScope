@echo off
title Iniciando TarkovScope...
cd /d "%~dp0"
if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" TarkovScope.py
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        py TarkovScope.py
    ) else (
        python TarkovScope.py
    )
)
if errorlevel 1 (
    echo.
    echo Hubo un error al iniciar TarkovScope.
    pause
)
