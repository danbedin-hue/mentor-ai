@echo off
REM Stage 2 Database Builder - Visible CMD Window
REM This script runs stage2_database.py in a new CMD window with live progress visible
REM To monitor GPU in real-time, open another CMD and run: nvidia-smi dmon -s pcmu

cd /d "%~dp0"
color 0A
title Mentor AI - Stage 2 Database Builder
echo.
echo ==============================================================
echo   Mentor AI — Stage 2 Database Builder (GPU Investigation)
echo ==============================================================
echo.
echo Batch Size: 256 (investigating GPU bottleneck)
echo Timing Logs: Enabled (chunks/sec will show GPU efficiency)
echo.
echo To monitor GPU in real-time, open another CMD and run:
echo   nvidia-smi dmon -s pcmu
echo.
echo ==============================================================
echo.
pause

REM Run the Python script
python stage2_database.py

echo.
echo ==============================================================
echo Stage 2 Complete! Check timing logs above to see GPU efficiency.
echo ==============================================================
pause
