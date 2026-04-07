"""
CrimeRadar AI - Machine Learning Model Training
Crime prediction using Random Forest + XGBoost
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'dataset')
MODELS_DIR = os.path.join(BASE, '..', 'ml_models')
os.makedirs(MODELS_DIR, exist_ok=True)

def train_crime_prediction_model():
    """Train AI crime prediction model"""
    print("🤖 Training Crime Prediction Model...")

    df = pd.read_csv(os.path.join(DATA, 'fir_data.csv'))

    # Feature engineering
    df['hour'] = pd.to_datetime(df['time'], format='%H:%M', errors='coerce').dt.hour.fillna(12)
    df['day_of_week'] = pd.to_datetime(df['date'], errors='coerce').dt.dayofweek.fillna(0)
    df['month'] = pd.to_datetime(df['date'], errors='coerce').dt.month.fillna(1)
    df['is_night'] = ((df['hour'] >= 20) | (df['hour'] <= 5)).astype(int)
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

    le = LabelEncoder()
    df['crime_encoded'] = le.fit_transform(df['crime_type'])
    joblib.dump(le, os.path.join(MODELS_DIR, 'label_encoder.pkl'))

    features = ['latitude', 'longitude', 'hour', 'day_of_week', 'month', 'is_night', 'is_weekend']
    X = df[features].fillna(0)
    y = df['crime_encoded']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Random Forest
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)
    rf_acc = accuracy_score(y_test, rf.predict(X_test))
    print(f"   Random Forest Accuracy: {rf_acc:.2%}")

    # Risk regression model
    from sklearn.ensemble import GradientBoostingRegressor
    risk_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    y_risk = df['risk'].fillna(50)
    risk_model.fit(X_train, y_risk[:len(X_train)])
    print(f"   Risk Model trained successfully")

    joblib.dump(rf, os.path.join(MODELS_DIR, 'crime_model.pkl'))
    joblib.dump(risk_model, os.path.join(MODELS_DIR, 'risk_model.pkl'))
    joblib.dump(features, os.path.join(MODELS_DIR, 'features.pkl'))

    print(f"✅ Models saved to ml_models/")
    print(f"   crime_model.pkl — predicts crime type")
    print(f"   risk_model.pkl — predicts risk score")
    print(f"   label_encoder.pkl — maps classes")

    return rf_acc

def train_hotspot_model():
    """Train hotspot density model"""
    print("\n🗺️  Training Hotspot Model...")
    from sklearn.cluster import DBSCAN

    df = pd.read_csv(os.path.join(DATA, 'fir_data.csv'))
    coords = df[['latitude', 'longitude']].dropna().values

    db = DBSCAN(eps=0.02, min_samples=3, metric='haversine')
    db.fit(np.radians(coords))

    labels = db.labels_
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    print(f"   Detected {n_clusters} crime hotspot clusters")

    joblib.dump(db, os.path.join(MODELS_DIR, 'hotspot_model.pkl'))
    print("✅ Hotspot model saved")

if __name__ == '__main__':
    print("=" * 50)
    print("  CrimeRadar AI - Model Training Pipeline")
    print("=" * 50)
    acc = train_crime_prediction_model()
    train_hotspot_model()
    print("\n🎉 All models trained successfully!")
    print(f"   Overall accuracy: {acc:.2%}")
