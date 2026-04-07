"""
Generate all required dummy datasets for CrimeRadar
Run this once to populate the dataset/ folder
"""

import pandas as pd
import numpy as np
import os
import hashlib
import uuid
from datetime import datetime, timedelta
import random

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'dataset')
os.makedirs(DATA, exist_ok=True)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ─── USERS ───────────────────────────────────────────────────────────────────
users = [
    {"username": "admin",     "password": hash_password("admin123"),  "role": "admin",   "name": "Admin Officer", "district": "Chennai HQ"},
    {"username": "officer1",  "password": hash_password("police123"), "role": "police",  "name": "SI Rajesh Kumar", "district": "T Nagar"},
    {"username": "officer2",  "password": hash_password("police456"), "role": "police",  "name": "ASI Priya Devi", "district": "Anna Nagar"},
    {"username": "citizen1",  "password": hash_password("user123"),   "role": "citizen", "name": "Rajkumar M",     "district": "Chennai"},
    {"username": "citizen2",  "password": hash_password("user456"),   "role": "citizen", "name": "Meenakshi S",    "district": "Coimbatore"},
]
pd.DataFrame(users).to_csv(os.path.join(DATA, 'users.csv'), index=False)
print("✅ Users created")

# ─── FIR DATA ─────────────────────────────────────────────────────────────────
districts = [
    ("T Nagar", 13.0418, 80.2337),
    ("Anna Nagar", 13.0850, 80.2101),
    ("Guindy", 13.0100, 80.2209),
    ("Velachery", 12.9750, 80.2200),
    ("Tambaram", 12.9249, 80.1000),
    ("Adyar", 13.0012, 80.2565),
    ("Perambur", 13.1186, 80.2434),
    ("Chromepet", 12.9516, 80.1462),
    ("Coimbatore North", 11.0168, 76.9558),
    ("Madurai Central", 9.9252, 78.1198),
    ("Salem", 11.6643, 78.1460),
    ("Tiruchirappalli", 10.7905, 78.7047),
]

crime_types = [
    ("Theft", "IPC-379", 70),
    ("Robbery", "IPC-392", 90),
    ("Murder", "IPC-302", 98),
    ("Assault", "IPC-324", 80),
    ("Harassment", "IPC-354", 82),
    ("Rape", "IPC-376", 97),
    ("Kidnapping", "IPC-363", 93),
    ("Fraud", "IPC-420", 60),
    ("Drug", "NDPS-20", 85),
    ("Accident", "MV Act", 65),
    ("Burglary", "IPC-457", 75),
    ("Dacoity", "IPC-395", 95),
]

firs = []
for i in range(250):
    dist = random.choice(districts)
    crime = random.choice(crime_types)
    days_ago = random.randint(0, 90)
    dt = datetime.now() - timedelta(days=days_ago)
    hour = random.choice([0,1,2,21,22,23,10,11,14,15,16,17,18,19,20])
    firs.append({
        "id": f"FIR{str(uuid.uuid4())[:6].upper()}",
        "crime_type": crime[0],
        "ipc_section": crime[1],
        "location": dist[0] + " " + random.choice(["Main Rd", "Cross St", "Market", "Bus Stand", "Junction"]),
        "district": dist[0],
        "latitude": dist[1] + random.uniform(-0.02, 0.02),
        "longitude": dist[2] + random.uniform(-0.02, 0.02),
        "date": dt.strftime('%Y-%m-%d'),
        "time": f"{hour:02d}:{random.randint(0,59):02d}",
        "risk": min(100, crime[2] + random.randint(-10, 10)),
        "status": random.choice(["Open", "Under Investigation", "Closed", "Closed"]),
        "officer": random.choice(["SI Rajesh", "ASI Priya", "HC Mohan", "PC Suresh"]),
        "victims": str(random.randint(1, 3)),
        "description": f"Reported {crime[0]} incident at {dist[0]}"
    })

pd.DataFrame(firs).to_csv(os.path.join(DATA, 'fir_data.csv'), index=False)
print(f"✅ {len(firs)} FIR records created")

# ─── ACCIDENT DATA ───────────────────────────────────────────────────────────
accidents = [
    {"location": "Guindy Flyover", "district": "Guindy", "latitude": 13.0100, "longitude": 80.2209, "count": 23, "severity": "High"},
    {"location": "Tambaram Junction", "district": "Tambaram", "latitude": 12.9249, "longitude": 80.1000, "count": 18, "severity": "High"},
    {"location": "OMR Sholinganallur", "district": "Velachery", "latitude": 12.9000, "longitude": 80.2200, "count": 31, "severity": "Critical"},
    {"location": "Anna Salai Roundabout", "district": "Anna Nagar", "latitude": 13.0650, "longitude": 80.2101, "count": 14, "severity": "Medium"},
    {"location": "Chromepet Railway Gate", "district": "Chromepet", "latitude": 12.9516, "longitude": 80.1462, "count": 20, "severity": "High"},
    {"location": "Perambur Bridge", "district": "Perambur", "latitude": 13.1186, "longitude": 80.2434, "count": 11, "severity": "Medium"},
    {"location": "Coimbatore Bypass", "district": "Coimbatore North", "latitude": 11.0168, "longitude": 76.9558, "count": 27, "severity": "Critical"},
    {"location": "Salem NH Highway", "district": "Salem", "latitude": 11.6643, "longitude": 78.1460, "count": 16, "severity": "High"},
]
pd.DataFrame(accidents).to_csv(os.path.join(DATA, 'accident_data.csv'), index=False)
print("✅ Accident black spots created")

# ─── WOMEN SAFETY DATA ───────────────────────────────────────────────────────
women_safety = [
    {"location": "T Nagar", "district": "T Nagar", "latitude": 13.0418, "longitude": 80.2337, "risk": 85, "time_slot": "night", "reason": "Isolated lanes, low lighting"},
    {"location": "Guindy Industrial", "district": "Guindy", "latitude": 13.0100, "longitude": 80.2209, "risk": 90, "time_slot": "late night", "reason": "Deserted after 9PM"},
    {"location": "Perambur Market", "district": "Perambur", "latitude": 13.1186, "longitude": 80.2434, "risk": 75, "time_slot": "night", "reason": "Repeated complaints"},
    {"location": "Tambaram East", "district": "Tambaram", "latitude": 12.9300, "longitude": 80.1050, "risk": 70, "time_slot": "evening", "reason": "Poor connectivity"},
    {"location": "Chromepet", "district": "Chromepet", "latitude": 12.9516, "longitude": 80.1462, "risk": 65, "time_slot": "late night", "reason": "Highway proximity"},
]
pd.DataFrame(women_safety).to_csv(os.path.join(DATA, 'women_safety.csv'), index=False)
print("✅ Women safety data created")

# ─── PATROL UNITS ─────────────────────────────────────────────────────────────
patrol_units = [
    {"unit_id": "UNIT-01", "officer": "SI Rajesh Kumar", "district": "T Nagar", "latitude": 13.0418, "longitude": 80.2337, "status": "Active", "phone": "9876543201"},
    {"unit_id": "UNIT-02", "officer": "ASI Priya Devi", "district": "Anna Nagar", "latitude": 13.0850, "longitude": 80.2101, "status": "Active", "phone": "9876543202"},
    {"unit_id": "UNIT-03", "officer": "HC Mohan", "district": "Guindy", "latitude": 13.0100, "longitude": 80.2209, "status": "Active", "phone": "9876543203"},
    {"unit_id": "UNIT-04", "officer": "PC Suresh", "district": "Velachery", "latitude": 12.9750, "longitude": 80.2200, "status": "On Break", "phone": "9876543204"},
    {"unit_id": "UNIT-05", "officer": "SI Karthik", "district": "Tambaram", "latitude": 12.9249, "longitude": 80.1000, "status": "Active", "phone": "9876543205"},
]
pd.DataFrame(patrol_units).to_csv(os.path.join(DATA, 'patrol_units.csv'), index=False)
print("✅ Patrol units created")

print("\n🎉 All datasets generated successfully!")
print("📁 Check the dataset/ folder")
