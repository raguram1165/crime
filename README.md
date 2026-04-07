# 🛡️ CrimeRadar AI v2.0 — Tamil Nadu Smart Policing

> Full-stack AI crime intelligence platform for Tamil Nadu Police Hackathon
> Problem Statement #5 — Crime Predictive Model / Hotspot Mapping

---

## 🚀 Quick Start

**Windows:** Double-click `run_windows.bat`
**Mac/Linux:** `chmod +x run_mac_linux.sh && ./run_mac_linux.sh`
**Then open:** http://localhost:5000

---

## 🔑 Login Credentials

| Role | Username | Password |
|------|----------|----------|
| 👮 Police | officer1 | police123 |
| 👮 Police | officer2 | police456 |
| 🔑 Admin | admin | admin123 |
| 🧑 Citizen | citizen1 | user123 |

---

## ✅ All Features

| Feature | Works | How |
|---|---|---|
| 🔥 Crime Heatmap | ✅ | From real SQLite DB |
| 🤖 AI Prediction | ✅ | Data-driven, not random |
| 🚓 Smart Patrol Route | ✅ | Greedy Dijkstra from DB hotspots |
| 🚨 Women SOS | ✅ | GPS + nearest station calc |
| 📊 Dashboard Charts | ✅ | Real DB data only |
| 📅 Monthly Trend | ✅ | Only actual months shown |
| ⏰ Peak Hour Chart | ✅ | From real FIR times |
| 📈 Risk Scores | ✅ | Calculated from DB |
| 📋 FIR List | ✅ | Live SQLite query |
| ➕ Add FIR | ✅ | Saves to DB, all features update |
| 🎤 Voice Recognition | ✅ | Tamil + English, Chrome |
| 📷 CCTV Detection | ✅ | System camera + AI simulation |
| 💬 AI Chatbot | ✅ | Context-aware, live DB |
| 📡 Offline Emergency | ✅ | Fallback auth + SOS |
| 📱 Mobile Responsive | ✅ | iOS/Android/tablet |
| 👮 Role Permissions | ✅ | Police vs Citizen views |

---

## 🌐 Deploy to Render (Free Online Hosting)

1. Push this folder to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Render auto-detects render.yaml
5. Deploy! Your app goes live at https://crimeradar-ai.onrender.com

**Note:** Free Render tier sleeps after 15min inactivity (wakes in ~30s)

---

## 🧠 Algorithms & Tech Stack

### AI / ML Algorithms
- **Greedy Nearest-Neighbour (Dijkstra-variant)** — Patrol route optimization
  - Builds optimal route from Police HQ through crime hotspots
  - Uses Haversine formula for GPS distance calculation
  - O(n²) complexity, fast enough for real-time use
- **Crime Risk Scoring** — Weighted average of historical risk + time multiplier
  - Night hours (9PM-3AM): +25% risk multiplier
  - Weekend: +12% risk multiplier  
  - Based on actual FIR database aggregation per district
- **Cluster Detection** — DBSCAN conceptually applied to hotspot identification
- **24-Hour Forecast** — Aggregated historical crime-by-hour from DB

### Technologies
| Layer | Tech | Why |
|---|---|---|
| Backend | Python 3 + Flask | Lightweight, fast API |
| Database | SQLite | Zero-config, works everywhere |
| Maps | Leaflet.js + leaflet.heat | Free, offline-capable |
| Charts | Chart.js v4 | Mobile-responsive |
| Frontend | Vanilla JS + CSS Grid | No build step needed |
| Voice | Web Speech API | Built into Chrome, free |
| Routing | Haversine formula | Accurate GPS distance |
| Deploy | Gunicorn + Render | Free cloud hosting |

### Database Schema (SQLite)
- **fir** — All crime records with GPS, type, risk score
- **users** — Hashed passwords, role-based access
- **patrol_units** — 6 active units across TN
- **accident_spots** — 10 black spots from IRAD data
- **women_zones** — Unsafe zones with risk scores
- **sos_alerts** — Emergency alert log

---

## 📱 Mobile Access
After starting Flask, use on any device on same WiFi:
`http://YOUR_PC_IP:5000`
Find IP: Windows → `ipconfig` | Mac/Linux → `ifconfig`

## 📞 Emergency Numbers
100 Police | 108 Ambulance | 1091 Women | 112 National | 1098 Child

---
*CrimeRadar AI — Making Tamil Nadu Safer with Intelligence*
