@echo off
echo ============================================
echo   CrimeRadar AI v2.0 - Windows Setup
echo ============================================
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo.
echo ========================================
echo   OPEN: http://localhost:5000
echo   MOBILE: http://YOUR_LAN_IP:5000
echo   Login: officer1 / police123
echo ========================================
cd backend
python app.py
