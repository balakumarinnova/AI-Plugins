@echo off
REM =============================================================
REM AI Plugins - Start All Services (Windows)
REM =============================================================
REM Starts all 3 microservices + API Gateway in separate windows.
REM
REM Usage:   start_all.bat
REM =============================================================

echo.
echo ══════════════════════════════════════════════════
echo    AI Plugins - Starting All Services
echo ══════════════════════════════════════════════════
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo         Run setup_env.bat first.
    pause
    exit /b 1
)

REM Start AI Recommendation Service (Port 5001)
echo [1/4] Starting AI Recommendation Service (Port 5001)...
start "AI Recommendation - Port 5001" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && cd services\ai_recommendation && python api_server.py"

REM Start Demand Forecast Service (Port 5002)
echo [2/4] Starting Demand Forecast Service (Port 5002)...
start "Demand Forecast - Port 5002" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && cd services\demand_forecast && set PORT=5002 && python app.py"

REM Start Forecast Graph Service (Port 5003)
echo [3/4] Starting Forecast Graph Service (Port 5003)...
start "Forecast Graph - Port 5003" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && cd services\forecast_graph && set PORT=5003 && python app.py"

REM Wait for services to start before launching gateway
timeout /t 3 /nobreak >nul

REM Start API Gateway (Port 5000)
echo [4/4] Starting API Gateway (Port 5000)...
start "API Gateway - Port 5000" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && cd gateway && python app.py"

echo.
echo ══════════════════════════════════════════════════
echo    All Services Started!
echo ══════════════════════════════════════════════════
echo.
echo    API Gateway:          http://localhost:5000
echo    AI Recommendation:    http://localhost:5001
echo    Demand Forecast:      http://localhost:5002
echo    Forecast Graph:       http://localhost:5003
echo.
echo    Health Check:         http://localhost:5000/health
echo.
echo    Close individual service windows to stop them.
echo.
pause
