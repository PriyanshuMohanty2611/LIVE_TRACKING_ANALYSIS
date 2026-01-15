@echo off
echo Starting YOLO Traffic Analyzer...

echo Starting Backend (FastAPI)...
start cmd /k "cd backend && uvicorn main:app --reload --port 8000"

echo Starting Frontend (React)...
start cmd /k "cd frontend && npm run dev"

echo System Started!
echo Open http://localhost:5173 in your browser.
pause
