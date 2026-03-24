@echo off
REM Setup and Launch Script for Real-time Sentiment Analysis Platform (Windows)

setlocal enabledelayedexpansion

cls
echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║   🎤 Real-time Sentiment Analysis Platform v1.0        ║
echo ║                                                        ║
echo ║   Setup ^& Launch Guide (Windows)                       ║
echo ╚════════════════════════════════════════════════════════╝
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js first.
    echo    Download from: https://nodejs.org/
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo ❌ Python is not installed. Please install Python first.
    echo    Download from: https://www.python.org/
    pause
    exit /b 1
)

REM ============================================
REM STEP 1: Install Frontend Dependencies
REM ============================================
echo.
echo → Installing Frontend Dependencies...
cd frontend
call npm install
if %ERRORLEVEL% neq 0 (
    echo ❌ Failed to install frontend dependencies
    pause
    exit /b 1
)
echo ✅ Frontend dependencies installed
cd ..

REM ============================================
REM STEP 2: Create Python Virtual Environment
REM ============================================
echo.
echo → Setting up Python Virtual Environment...
if not exist "venv\" (
    python -m venv venv
    if %ERRORLEVEL% neq 0 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created
) else (
    echo ⚠️  Virtual environment already exists
)

REM ============================================
REM STEP 3: Activate Virtual Environment
REM ============================================
echo.
echo → Activating Python Virtual Environment...
call venv\Scripts\activate.bat

REM ============================================
REM STEP 4: Install Backend Dependencies
REM ============================================
echo.
echo → Installing Backend Dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo ❌ Failed to install backend dependencies
    pause
    exit /b 1
)
echo ✅ Backend dependencies installed

REM ============================================
REM STEP 5: Initialize ML Model
REM ============================================
echo.
echo → Initializing ML Model...
cd "ML service(scikit-learn)"
python model.py
cd ..
echo ✅ ML model initialized

REM ============================================
REM STEP 6: Create .env files
REM ============================================
echo.
echo → Creating configuration files...

REM Frontend .env
if not exist "frontend\.env" (
    (
        echo VITE_API_URL=http://localhost:8000
        echo VITE_WS_URL=ws://localhost:8000
    ) > frontend\.env
    echo ✅ Created frontend\.env
) else (
    echo ⚠️  frontend\.env already exists
)

REM Backend .env
if not exist ".env" (
    (
        echo # Azure Configuration
        echo AZURE_STORAGE_CONNECTION_STRING=your-connection-string-here
        echo AZURE_CONTAINER_NAME=audio-files
        echo.
        echo # OpenAI Configuration
        echo OPENAI_API_KEY=sk-your-api-key-here
    ) > .env
    echo ⚠️  Created .env - Please add your Azure/OpenAI credentials
) else (
    echo ⚠️  .env already exists
)

REM ============================================
REM STEP 7: Display Launch Instructions
REM ============================================
cls
echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║                    All Setup Complete!                 ║
echo ╚════════════════════════════════════════════════════════╝
echo.
echo ✅ Ready to launch services
echo.
echo 🔧 To launch the application:
echo.
echo 📍 Terminal 1 - Backend API:
echo    cd "BACKEND (FastAPI)"
echo    python main.py
echo    🌐 API: http://localhost:8000
echo.
echo 📍 Terminal 2 - Frontend UI:
echo    cd frontend
echo    npm run dev
echo    🌐 App: http://localhost:5173
echo.
echo ✨ Setup complete! Happy analyzing! ✨
echo.
pause
