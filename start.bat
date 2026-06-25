@echo off
title Spanish Learning App

echo Starting FastAPI...
start cmd /k "cd services && .venv\Scripts\activate && python main.py"

timeout /t 3 >nul

echo Starting Node Server...
start cmd /k "npm start"

timeout /t 2 >nul

echo Opening browser...
start http://localhost:3000

exit