@echo off
echo ========================================
echo  Criminal ID System — Setup
echo ========================================
echo.

:: Step 1: Create virtual environment
echo [1/5] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

:: Step 2: Install dependencies
echo.
echo [2/5] Installing Python packages...
pip install --upgrade pip
pip install Django Pillow opencv-python numpy web3 python-dotenv deepface

:: Step 3: Migrations
echo.
echo [3/5] Running database migrations...
python manage.py makemigrations
python manage.py migrate

:: Step 4: Create media dirs
echo.
echo [4/5] Creating media directories...
mkdir media\criminal_photos 2>nul
mkdir media\officer_photos 2>nul
mkdir media\search_logs 2>nul
mkdir media\tmp 2>nul

:: Step 5: Done
echo.
echo [5/5] Setup complete!
echo.
echo ========================================
echo  Admin credentials: admin / admin@123
echo  Run server: python manage.py runserver
echo  Open: http://127.0.0.1:8000
echo ========================================
echo.
pause
