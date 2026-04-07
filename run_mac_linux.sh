#!/bin/bash
echo "CrimeRadar AI v2.0 — Mac/Linux Setup"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo ""
echo "Open: http://localhost:5000"
MY_IP=$(hostname -I 2>/dev/null | awk '{print $1}' || ipconfig getifaddr en0)
echo "Mobile: http://$MY_IP:5000"
echo "Login: officer1 / police123"
echo ""
cd backend && python app.py
