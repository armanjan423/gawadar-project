@echo off
title Admin Panel Launcher
echo ==================================================
echo   STARTING ADMIN PANEL (Using Python 3.13)
echo ==================================================
echo.

:: Check if py launcher exists
where py >nul 2>nul
if %errorlevel% equ 0 (
    py -3.13 admin_panel.py
) else (
    "C:\Program Files\Python313\python.exe" admin_panel.py
)

if %errorlevel% neq 0 (
    echo.
    echo --------------------------------------------------
    echo   ERROR: Application could not start.
    echo   Please make sure Python 3.13 is installed.
    echo --------------------------------------------------
)

echo.
pause
