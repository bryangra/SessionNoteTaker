@echo off
echo ====================================
echo SessionNoteTaker Installation
echo ====================================
echo.

echo Step 1: Upgrading pip and setuptools...
python -m pip install --upgrade pip setuptools wheel
echo.

echo Step 2: Installing dependencies...
pip install -r requirements.txt
echo.

echo ====================================
echo Installation Complete!
echo ====================================
echo.
echo To run the application:
echo   python app.py
echo.
pause