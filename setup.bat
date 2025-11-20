@echo off
echo ========================================
echo  Smart Farm Dashboard - Flask Setup
echo ========================================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
echo ✓ Virtual environment created
echo.

echo Step 2: Activating virtual environment...
call venv\Scripts\activate
echo ✓ Virtual environment activated
echo.

echo Step 3: Installing dependencies...
pip install -r requirements.txt
echo ✓ Dependencies installed
echo.

echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo To run the application:
echo   1. Make sure virtual environment is activated
echo   2. Configure .env file with your API keys
echo   3. Run: python app.py
echo   4. Visit: http://localhost:5000
echo.
echo Press any key to start the application...
pause >nul

python app.py
