@echo off
REM Weather App Setup Script for Windows

echo ========================================
echo Weather Forecasting Application Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/6] Python found: 
python --version

echo.
echo [2/6] Installing Python dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

cd ..

echo.
echo [3/6] Generating historical weather data...
python backend/generate_data.py
if errorlevel 1 (
    echo ERROR: Failed to generate data
    pause
    exit /b 1
)

echo.
echo [4/6] Training machine learning models...
python backend/train_model.py
if errorlevel 1 (
    echo ERROR: Failed to train models
    pause
    exit /b 1
)

echo.
echo [5/6] Configuration reminder...
echo.
echo IMPORTANT: Update your API key before starting the application!
echo.
echo 1. Go to: backend/config.py
echo 2. Replace 'your_openweather_api_key_here' with your actual API key
echo 3. Get a free API key from: https://openweathermap.org/api
echo.

echo.
echo [6/6] Setup complete!
echo.
echo To start the application:
echo   python backend/app.py
echo.
echo Then open your browser to: http://localhost:5000
echo.
pause
