@echo off
chcp 65001 >nul
title MODGAMES FPKG Builder - Ejecutar desde fuente
cd /d "%~dp0"
python app.py
if errorlevel 1 pause
