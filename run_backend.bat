@echo off
title AI Scout — Backend Server
cd /d "%~dp0backend"
echo ===================================================
echo Starting AI Scout Platform on http://localhost:8000
echo Dashboard available at: http://localhost:8000/dashboard
echo API Documentation at:   http://localhost:8000/docs
echo ===================================================
python -m uvicorn app.main:app --reload --port 8000
pause
