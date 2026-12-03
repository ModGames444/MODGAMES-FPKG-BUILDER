@echo off
chcp 65001 >nul
title MODGAMES FPKG Builder - Compilar EXE
cd /d "%~dp0"
python build.py
if errorlevel 1 ( echo. & echo [ERROR] La compilacion fallo. & pause & exit /b 1 )
echo. & echo EXE generado en dist\ & pause
