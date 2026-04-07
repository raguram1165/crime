"""
CrimeRadar AI — Tamil Nadu Smart Policing Platform
Backend v2.0 — SQLite DB + Real AI Prediction + SMS Simulation
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import sqlite3, os, hashlib, uuid, math
from datetime import datetime, timedelta
import random

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = "crimeradar_tn_2026_secure"
CORS(app, supports_credentials=True)

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, '..', 'crimeradar.db')

def _hash(pw): return hashlib.sha256(pw.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def risk_color(risk):
    if risk >= 80: return "red"
    if risk >= 55: return "orange"
    return "green"

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1); dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def send_sms(phone, message):
    """SMS stub — swap in Twilio/MSG91 for production"""
    print(f"[SMS] To:{phone} | {message}")
    return True

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'citizen', name TEXT NOT NULL,
            district TEXT DEFAULT 'Chennai', phone TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS fir (
            id TEXT PRIMARY KEY, crime_type TEXT NOT NULL, ipc_section TEXT DEFAULT '',
            location TEXT NOT NULL, district TEXT NOT NULL,
            latitude REAL NOT NULL, longitude REAL NOT NULL,
            date TEXT NOT NULL, time TEXT NOT NULL,
            risk INTEGER DEFAULT 50, status TEXT DEFAULT 'Open',
            officer TEXT DEFAULT 'Unknown', victims INTEGER DEFAULT 1,
            description TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS sos_alerts (
            id TEXT PRIMARY KEY, user_name TEXT, latitude REAL, longitude REAL,
            nearest_station TEXT, status TEXT DEFAULT 'Active',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS patrol_units (
            unit_id TEXT PRIMARY KEY, officer TEXT, district TEXT,
            latitude REAL, longitude REAL, status TEXT DEFAULT 'Active', phone TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS accident_spots (
            id INTEGER PRIMARY KEY AUTOINCREMENT, location TEXT, district TEXT,
            latitude REAL, longitude REAL, count INTEGER DEFAULT 0, severity TEXT DEFAULT 'Medium'
        );
        CREATE TABLE IF NOT EXISTS women_zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT, location TEXT, district TEXT,
            latitude REAL, longitude REAL, risk INTEGER DEFAULT 50,
            time_slot TEXT, reason TEXT
        );
        """)

        if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            db.executemany("INSERT INTO users(username,password,role,name,district,phone) VALUES(?,?,?,?,?,?)",[
                ('admin',    _hash('admin123'),  'admin',   'Admin Officer',   'Chennai HQ',  '9000000001'),
                ('officer1', _hash('police123'), 'police',  'SI Rajesh Kumar', 'T Nagar',     '9000000002'),
                ('officer2', _hash('police456'), 'police',  'ASI Priya Devi',  'Anna Nagar',  '9000000003'),
                ('citizen1', _hash('user123'),   'citizen', 'Rajkumar M',      'Chennai',     '9000000004'),
                ('citizen2', _hash('user456'),   'citizen', 'Meenakshi S',     'Coimbatore',  '9000000005'),
            ])

        if db.execute("SELECT COUNT(*) FROM patrol_units").fetchone()[0] == 0:
            db.executemany("INSERT INTO patrol_units VALUES(?,?,?,?,?,?,?)",[
                ('UNIT-01','SI Rajesh Kumar','T Nagar',13.0418,80.2337,'Active','9100000001'),
                ('UNIT-02','ASI Priya Devi','Anna Nagar',13.0850,80.2101,'Active','9100000002'),
                ('UNIT-03','HC Mohan','Guindy',13.0100,80.2209,'Active','9100000003'),
                ('UNIT-04','PC Suresh','Velachery',12.9750,80.2200,'On Break','9100000004'),
                ('UNIT-05','SI Karthik','Tambaram',12.9249,80.1000,'Active','9100000005'),
                ('UNIT-06','HC Anand','Perambur',13.1186,80.2434,'Active','9100000006'),
            ])

        if db.execute("SELECT COUNT(*) FROM accident_spots").fetchone()[0] == 0:
            db.executemany("INSERT INTO accident_spots(location,district,latitude,longitude,count,severity) VALUES(?,?,?,?,?,?)",[
                ('Guindy Flyover','Guindy',13.0100,80.2209,23,'High'),
                ('Tambaram Junction','Tambaram',12.9249,80.1000,18,'High'),
                ('OMR Sholinganallur','Velachery',12.9000,80.2200,31,'Critical'),
                ('Anna Salai Roundabout','Chennai',13.0650,80.2101,14,'Medium'),
                ('Chromepet Railway Gate','Chromepet',12.9516,80.1462,20,'High'),
                ('Perambur Bridge','Perambur',13.1186,80.2434,11,'Medium'),
                ('Coimbatore Bypass','Coimbatore',11.0168,76.9558,27,'Critical'),
                ('Salem NH Highway','Salem',11.6643,78.1460,16,'High'),
                ('Velachery Lake Road','Velachery',12.9780,80.2180,19,'High'),
                ('Porur Junction','Chennai',13.0381,80.1573,22,'Critical'),
            ])

        if db.execute("SELECT COUNT(*) FROM women_zones").fetchone()[0] == 0:
            db.executemany("INSERT INTO women_zones(location,district,latitude,longitude,risk,time_slot,reason) VALUES(?,?,?,?,?,?,?)",[
                ('T Nagar Bus Stand','T Nagar',13.0418,80.2337,85,'night','Isolated lanes, low lighting'),
                ('Guindy Industrial Area','Guindy',13.0100,80.2209,90,'late night','Deserted after 9 PM'),
                ('Perambur Market','Perambur',13.1186,80.2434,75,'night','Repeated complaints'),
                ('Tambaram East','Tambaram',12.9300,80.1050,70,'evening','Poor connectivity'),
                ('Chromepet Station','Chromepet',12.9516,80.1462,65,'late night','Highway proximity'),
                ('Madurai East','Madurai',9.9400,78.1300,80,'night','Poor street lighting'),
            ])

        if db.execute("SELECT COUNT(*) FROM fir").fetchone()[0] == 0:
            _seed_firs(db)

        db.commit()

def _seed_firs(db):
    districts = [
        ('T Nagar',13.0418,80.2337),('Anna Nagar',13.0850,80.2101),
        ('Guindy',13.0100,80.2209),('Velachery',12.9750,80.2200),
        ('Tambaram',12.9249,80.1000),('Adyar',13.0012,80.2565),
        ('Perambur',13.1186,80.2434),('Chromepet',12.9516,80.1462),
        ('Coimbatore',11.0168,76.9558),('Madurai',9.9252,78.1198),
        ('Salem',11.6643,78.1460),('Tiruchirappalli',10.7905,78.7047),
        ('Tirunelveli',8.7273,77.7028),('Vellore',12.9165,79.1325),
        ('Erode',11.3410,77.7172),('Dindigul',10.3673,77.9803),
    ]
    crimes = [
        ('Theft','IPC-379',70),('Robbery','IPC-392',90),('Murder','IPC-302',98),
        ('Assault','IPC-324',80),('Harassment','IPC-354',82),('Rape','IPC-376',97),
        ('Kidnapping','IPC-363',93),('Fraud','IPC-420',60),('Drug','NDPS-20',85),
        ('Accident','MV-Act',65),('Burglary','IPC-457',75),('Dacoity','IPC-395',95),
    ]
    officers = ['SI Rajesh Kumar','ASI Priya Devi','HC Mohan','PC Suresh','SI Karthik']
    base_date = datetime.now() - timedelta(days=120)
    rows = []
    for _ in range(210):
        dist = random.choice(districts)
        crime = random.choice(crimes)
        dt = base_date + timedelta(days=random.randint(0,119))
        hour = random.choice([0,1,2,20,21,22,23,10,11,14,15,16,17,18,19])
        risk = min(100, crime[2] + random.randint(-8,8))
        status = random.choice(['Open','Open','Under Investigation','Closed'])
        rows.append((
            'FIR'+str(uuid.uuid4())[:6].upper(), crime[0], crime[1],
            dist[0]+' '+random.choice(['Main Rd','Cross St','Market','Bus Stand','Junction']),
            dist[0], round(dist[1]+random.uniform(-0.02,0.02),4),
            round(dist[2]+random.uniform(-0.02,0.02),4),
            dt.strftime('%Y-%m-%d'), f"{hour:02d}:{random.randint(0,59):02d}",
            risk, status, random.choice(officers), random.randint(1,3),
            f"Reported {crime[0]} incident at {dist[0]}"
        ))
    db.executemany("""INSERT INTO fir(id,crime_type,ipc_section,location,district,
        latitude,longitude,date,time,risk,status,officer,victims,description)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", rows)

# ── AUTH ──────────────────────────────────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def login():
    d = request.get_json()
    with get_db() as db:
        row = db.execute("SELECT * FROM users WHERE username=? AND password=?",
                         (d.get('username',''), _hash(d.get('password','')))).fetchone()
    if row:
        session.update({'user':row['username'],'role':row['role'],
                        'name':row['name'],'phone':row['phone']})
        return jsonify({"success":True,"role":row['role'],"name":row['name']})
    return jsonify({"success":False,"message":"Invalid credentials"}), 401

@app.route('/api/logout')
def logout():
    session.clear(); return jsonify({"success":True})

@app.route('/api/me')
def me():
    if 'user' in session:
        return jsonify({"logged_in":True,"role":session['role'],"name":session['name']})
    return jsonify({"logged_in":False})

# ── STATS (100% real DB) ──────────────────────────────────────────────────────
@app.route('/api/stats')
def stats():
    today = datetime.now().strftime('%Y-%m-%d')
    with get_db() as db:
        total    = db.execute("SELECT COUNT(*) FROM fir").fetchone()[0]
        today_c  = db.execute("SELECT COUNT(*) FROM fir WHERE date=?",(today,)).fetchone()[0]
        high_r   = db.execute("SELECT COUNT(*) FROM fir WHERE risk>=80").fetchone()[0]
        resolved = db.execute("SELECT COUNT(*) FROM fir WHERE status='Closed'").fetchone()[0]
        active_p = db.execute("SELECT COUNT(*) FROM patrol_units WHERE status='Active'").fetchone()[0]
        ct_rows  = db.execute("SELECT crime_type,COUNT(*) c FROM fir GROUP BY crime_type ORDER BY c DESC").fetchall()
        m_rows   = db.execute("SELECT strftime('%Y-%m',date) ym,COUNT(*) c FROM fir GROUP BY ym ORDER BY ym").fetchall()
        h_rows   = db.execute("SELECT CAST(substr(time,1,2) AS INT) hr,COUNT(*) c FROM fir GROUP BY hr ORDER BY hr").fetchall()
        dr_rows  = db.execute("SELECT district,ROUND(AVG(risk),1) r FROM fir GROUP BY district").fetchall()
    return jsonify({
        "total":total,"today":today_c,"high_risk":high_r,"resolved":resolved,"active_patrols":active_p,
        "crime_types":{r['crime_type']:r['c'] for r in ct_rows},
        "monthly":[{"month":r['ym'],"count":r['c']} for r in m_rows],
        "peak_hours":[{"hour":f"{r['hr']:02d}:00","crimes":r['c']} for r in h_rows],
        "district_risk":{r['district']:r['r'] for r in dr_rows}
    })

# ── FIR ───────────────────────────────────────────────────────────────────────
@app.route('/api/fir', methods=['GET'])
def get_firs():
    district   = request.args.get('district','')
    crime_type = request.args.get('crime_type','')
    status     = request.args.get('status','')
    q = "SELECT * FROM fir WHERE 1=1"; p=[]
    if district:   q+=" AND district=?";   p.append(district)
    if crime_type: q+=" AND crime_type=?"; p.append(crime_type)
    if status:     q+=" AND status=?";     p.append(status)
    q+=" ORDER BY date DESC,time DESC"
    with get_db() as db:
        rows = db.execute(q,p).fetchall()
    result=[{**dict(r),'color':risk_color(r['risk'])} for r in rows]
    return jsonify(result)

@app.route('/api/fir', methods=['POST'])
def add_fir():
    d = request.get_json()
    crime = (d.get('crime_type') or '').lower()
    risk_map={'murder':98,'robbery':95,'rape':97,'kidnapping':93,'dacoity':95,
              'assault':85,'harassment':82,'theft':70,'accident':65,
              'fraud':60,'gambling':45,'drug':88,'burglary':75}
    risk = risk_map.get(crime,60)
    fir_id='FIR'+str(uuid.uuid4())[:6].upper()
    today=datetime.now().strftime('%Y-%m-%d')
    with get_db() as db:
        db.execute("""INSERT INTO fir(id,crime_type,ipc_section,location,district,
            latitude,longitude,date,time,risk,status,officer,victims,description)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (fir_id,d.get('crime_type'),d.get('ipc_section',''),
             d.get('location','Unknown'),d.get('district','Chennai'),
             float(d.get('latitude',13.0827)),float(d.get('longitude',80.2707)),
             d.get('date',today),d.get('time',datetime.now().strftime('%H:%M')),
             risk,'Open',session.get('name','Unknown'),
             int(d.get('victims',1)),d.get('description','')))
        db.commit()
    if session.get('phone'):
        send_sms(session['phone'],f"CrimeRadar: FIR {fir_id} registered. Crime:{d.get('crime_type')} Risk:{risk}/100")
    return jsonify({"success":True,"fir_id":fir_id,"risk":risk,"date":today})

# ── HEATMAP ───────────────────────────────────────────────────────────────────
@app.route('/api/heatmap')
def heatmap():
    with get_db() as db:
        rows=db.execute("SELECT latitude,longitude,risk FROM fir").fetchall()
    return jsonify([[r['latitude'],r['longitude'],r['risk']/100] for r in rows])

# ── AI PREDICTION (data-driven, deterministic) ────────────────────────────────
@app.route('/api/predict')
def predict():
    hour=datetime.now().hour; dow=datetime.now().weekday()
    with get_db() as db:
        rows=db.execute("""SELECT district,crime_type,AVG(risk) ar,COUNT(*) cnt,
            AVG(latitude) lat,AVG(longitude) lng FROM fir GROUP BY district,crime_type""").fetchall()
    dd={}
    for r in rows:
        d=r['district']
        if d not in dd: dd[d]={'lat':r['lat'],'lng':r['lng'],'crimes':{},'sum_risk':0,'total':0}
        dd[d]['crimes'][r['crime_type']]=r['cnt']
        dd[d]['sum_risk']+=r['ar']*r['cnt']; dd[d]['total']+=r['cnt']
    preds=[]
    for dist,info in dd.items():
        if info['total']==0: continue
        base=info['sum_risk']/info['total']
        if 21<=hour or hour<=3: base=min(100,base*1.25)
        elif 4<=hour<=8:        base=max(10,base*0.75)
        if dow>=5:              base=min(100,base*1.12)
        top_crime=max(info['crimes'],key=info['crimes'].get)
        score=int(min(100,base))
        preds.append({"location":dist,"lat":info['lat'],"lng":info['lng'],
            "predicted_crime":top_crime,"probability":round(min(0.99,base/100),2),
            "risk_score":score,"time_window":f"{hour:02d}:00–{(hour+3)%24:02d}:00",
            "total_firs":info['total'],"color":risk_color(score)})
    preds.sort(key=lambda x:x['risk_score'],reverse=True)
    return jsonify(preds[:16])

# ── FORECAST (data-driven) ────────────────────────────────────────────────────
@app.route('/api/forecast')
def forecast():
    with get_db() as db:
        rows=db.execute("""SELECT CAST(substr(time,1,2) AS INT) hr,
            COUNT(*) cnt,AVG(risk) ar FROM fir GROUP BY hr ORDER BY hr""").fetchall()
    hd={r['hr']:{'cnt':r['cnt'],'risk':r['ar']} for r in rows}
    result=[]
    for i in range(24):
        h=(datetime.now().hour+i)%24
        d=hd.get(h,{'cnt':1,'risk':45})
        risk=int(min(100,d['risk']))
        result.append({"hour":f"{h:02d}:00","risk":risk,
                        "predicted_crimes":max(1,int(d['cnt']*0.6)),"color":risk_color(risk)})
    return jsonify(result)

# ── PATROL ROUTE (Dijkstra greedy from real hotspots) ─────────────────────────
@app.route('/api/patrol_route')
def patrol_route():
    rtype=request.args.get('type','standard')
    with get_db() as db:
        hotspots=db.execute("""SELECT district,AVG(latitude) lat,AVG(longitude) lng,
            COUNT(*) cnt,AVG(risk) ar FROM fir GROUP BY district ORDER BY cnt DESC LIMIT 8""").fetchall()

    base={"name":"Police HQ Chennai","lat":13.0604,"lng":80.2496,"priority":"base"}

    def priority(risk):
        return "critical" if risk>=85 else "high" if risk>=70 else "medium"

    def greedy_route(stops):
        ordered=[base]; remaining=list(stops); cur=base
        while remaining:
            near=min(remaining,key=lambda s:haversine(cur['lat'],cur['lng'],s['lat'],s['lng']))
            ordered.append(near); remaining.remove(near); cur=near
        km=sum(haversine(ordered[i]['lat'],ordered[i]['lng'],
                          ordered[i+1]['lat'],ordered[i+1]['lng'])
               for i in range(len(ordered)-1))
        return ordered,round(km,1)

    if rtype=='women_safety':
        with get_db() as db:
            zones=db.execute("SELECT * FROM women_zones ORDER BY risk DESC LIMIT 5").fetchall()
        stops=[{"name":z['location'],"lat":z['latitude'],"lng":z['longitude'],"priority":"high"} for z in zones]
        name="Women Safety Patrol Route"
    elif rtype=='highway':
        stops=[{"name":r['district']+" Zone","lat":r['lat'],"lng":r['lng'],
                "priority":priority(r['ar'])} for r in hotspots[3:7]]
        stops+=[{"name":"Tambaram Check Post","lat":12.9249,"lng":80.1000,"priority":"medium"}]
        name="Highway Patrol Route"
    else:
        stops=[{"name":r['district']+" Hotspot","lat":r['lat'],"lng":r['lng'],
                "priority":priority(r['ar'])} for r in hotspots[:5]]
        name="AI-Optimized Standard Patrol"

    route_stops,km=greedy_route(stops)
    return jsonify({"name":name,"stops":route_stops,"distance_km":km,
                    "duration_min":int(km*3.2),"crime_covered":len(route_stops)-1,
                    "algorithm":"Greedy Nearest-Neighbour (Dijkstra-variant)"})

# ── PATROL UNITS ──────────────────────────────────────────────────────────────
@app.route('/api/patrol_units')
def patrol_units():
    with get_db() as db:
        rows=db.execute("SELECT * FROM patrol_units").fetchall()
    return jsonify([dict(r) for r in rows])

# ── SOS ───────────────────────────────────────────────────────────────────────
@app.route('/api/sos', methods=['POST'])
def sos():
    d=request.get_json()
    lat=float(d.get('latitude',13.0827)); lng=float(d.get('longitude',80.2707))
    stations=[
        {"name":"Anna Nagar PS","lat":13.0850,"lng":80.2101,"phone":"9100000002"},
        {"name":"T Nagar PS","lat":13.0418,"lng":80.2337,"phone":"9100000001"},
        {"name":"Guindy PS","lat":13.0100,"lng":80.2209,"phone":"9100000003"},
        {"name":"Velachery PS","lat":12.9750,"lng":80.2200,"phone":"9100000004"},
        {"name":"Tambaram PS","lat":12.9249,"lng":80.1000,"phone":"9100000005"},
    ]
    nearest=min(stations,key=lambda s:haversine(lat,lng,s['lat'],s['lng']))
    dist_km=round(haversine(lat,lng,nearest['lat'],nearest['lng']),1)
    eta=max(2,int(dist_km*2.5))
    alert_id='SOS'+uuid.uuid4().hex[:6].upper()
    with get_db() as db:
        db.execute("INSERT INTO sos_alerts(id,user_name,latitude,longitude,nearest_station) VALUES(?,?,?,?,?)",
                   (alert_id,session.get('name','Anonymous'),lat,lng,nearest['name']))
        db.commit()
    send_sms(nearest['phone'],f"SOS ALERT {alert_id}: Help needed at ({round(lat,4)},{round(lng,4)}). Dispatch immediately!")
    if session.get('phone'):
        send_sms(session['phone'],f"CrimeRadar SOS {alert_id}: Dispatching from {nearest['name']}. ETA {eta}min.")
    return jsonify({"success":True,"alert_id":alert_id,"nearest_station":nearest,
                    "patrol_unit":"Nearest Active Unit","eta_minutes":eta,"distance_km":dist_km})

# ── ACCIDENTS ─────────────────────────────────────────────────────────────────
@app.route('/api/accidents')
def accidents():
    with get_db() as db:
        rows=db.execute("SELECT * FROM accident_spots ORDER BY count DESC").fetchall()
    return jsonify([dict(r) for r in rows])

# ── WOMEN ZONES ───────────────────────────────────────────────────────────────
@app.route('/api/women_zones')
def women_zones():
    with get_db() as db:
        rows=db.execute("SELECT * FROM women_zones ORDER BY risk DESC").fetchall()
    return jsonify([dict(r) for r in rows])

# ── TRENDS (real DB) ──────────────────────────────────────────────────────────
@app.route('/api/trends')
def trends():
    with get_db() as db:
        m=db.execute("SELECT strftime('%Y-%m',date) ym,COUNT(*) c FROM fir GROUP BY ym ORDER BY ym").fetchall()
        t=db.execute("SELECT crime_type,COUNT(*) c FROM fir GROUP BY crime_type ORDER BY c DESC").fetchall()
        h=db.execute("SELECT CAST(substr(time,1,2) AS INT) hr,COUNT(*) c FROM fir GROUP BY hr ORDER BY hr").fetchall()
        w=db.execute("""SELECT
            SUM(CASE WHEN strftime('%w',date) IN ('0','6') THEN 1 ELSE 0 END) weekend,
            SUM(CASE WHEN strftime('%w',date) NOT IN ('0','6') THEN 1 ELSE 0 END) weekday
            FROM fir""").fetchone()
    return jsonify({
        "monthly":[{"month":r['ym'],"count":r['c']} for r in m],
        "by_type":{r['crime_type']:r['c'] for r in t},
        "peak_hours":[{"hour":f"{r['hr']:02d}:00","crimes":r['c']} for r in h],
        "weekend":w['weekend'],"weekday":w['weekday']
    })

# ── RISK SCORES (real DB) ─────────────────────────────────────────────────────
@app.route('/api/risk_scores')
def risk_scores():
    with get_db() as db:
        rows=db.execute("""SELECT district,ROUND(AVG(risk),0) ar,COUNT(*) total,
            AVG(latitude) lat,AVG(longitude) lng,
            SUM(CASE WHEN status='Open' THEN 1 ELSE 0 END) open_cases
            FROM fir GROUP BY district ORDER BY ar DESC""").fetchall()
    return jsonify([{**dict(r),"score":int(r['ar']),"color":risk_color(int(r['ar']))} for r in rows])

# ── CHATBOT ───────────────────────────────────────────────────────────────────
@app.route('/api/chat', methods=['POST'])
def chat():
    d=request.get_json(); msg=(d.get('message') or '').lower()
    today=datetime.now().strftime('%Y-%m-%d')
    with get_db() as db:
        total=db.execute("SELECT COUNT(*) FROM fir").fetchone()[0]
        today_c=db.execute("SELECT COUNT(*) FROM fir WHERE date=?",(today,)).fetchone()[0]
        top_d=db.execute("SELECT district FROM fir GROUP BY district ORDER BY COUNT(*) DESC LIMIT 1").fetchone()
        top_c=db.execute("SELECT crime_type FROM fir GROUP BY crime_type ORDER BY COUNT(*) DESC LIMIT 1").fetchone()
    td=top_d['district'] if top_d else 'T Nagar'
    tc=top_c['crime_type'] if top_c else 'Theft'
    replies={
        'hotspot':f"🔴 Top hotspot: {td}. Based on {total} real FIR records.",
        'safe':"🟢 Safer areas: Adyar, Besant Nagar, Thiruvanmiyur. Avoid late nights alone.",
        'sos':"🚨 Emergency? Tap the SOS button. Police: 100 | Women: 1091 | National: 112",
        'predict':f"🤖 AI predicts high {tc} risk in {td} tonight. Data-driven from {total} FIRs.",
        'patrol':"🚓 6 units active. Unit-01(T Nagar), Unit-02(Anna Nagar), Unit-03(Guindy), Unit-05(Tambaram), Unit-06(Perambur).",
        'women':"👮 Women safety zones mapped across TN. SOS button dispatches nearest unit. Helpline: 1091.",
        'accident':"⚠️ Black spots: OMR Sholinganallur(31), Guindy Flyover(23), Porur Junction(22 incidents).",
        'fir':f"📋 Total FIRs: {total}. Today: {today_c}. Most common: {tc} in {td}.",
        'today':f"📅 Today's FIRs: {today_c} registered.",
        'crime':f"📊 Most reported: {tc}. Highest risk district: {td}.",
    }
    for k,v in replies.items():
        if k in msg: return jsonify({"reply":v})
    return jsonify({"reply":f"CrimeRadar AI: {total} FIRs tracked. Ask about hotspots, predictions, patrol, accidents, or women safety!"})

# ── IPC ───────────────────────────────────────────────────────────────────────
@app.route('/api/ipc')
def ipc_sections():
    return jsonify({
        "IPC-302":"Murder","IPC-307":"Attempt to Murder","IPC-354":"Assault on Woman",
        "IPC-376":"Rape","IPC-379":"Theft","IPC-392":"Robbery","IPC-395":"Dacoity",
        "IPC-420":"Fraud","IPC-498A":"Cruelty by Husband","IPC-363":"Kidnapping",
        "IPC-304B":"Dowry Death","IPC-506":"Criminal Intimidation","IPC-324":"Hurt by Weapon",
        "IPC-457":"House-breaking at Night","NDPS-20":"Drug Possession","NDPS-21":"Drug Sale",
        "ARMS-25":"Illegal Arms","GAMBLING-13":"Gambling Act","EXCISE-60":"Excise Violation",
        "SC-ST-3":"SC/ST Atrocity Act"
    })

@app.route('/')
def index():
    return render_template('index.html')

init_db()

if __name__ == '__main__':
    print("="*50)
    print("  CrimeRadar AI — http://localhost:5000")
    print("="*50)
    app.run(debug=False, host='0.0.0.0', port=5000)
