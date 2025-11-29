import os, json
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import psycopg2

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "radardb")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "ayoub")

OUT_DIR = "models"
os.makedirs(OUT_DIR, exist_ok=True)

def read_db():
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASS)
    df = pd.read_sql("SELECT angle_deg, distance_cm, tof_ms, snr_db FROM radar_readings", conn)
    conn.close()
    return df

def preprocess(df):
    df = df.dropna(subset=["angle_deg","distance_cm"]).copy()
    df["angle_deg"] = pd.to_numeric(df["angle_deg"], errors="coerce")
    df["distance_cm"] = pd.to_numeric(df["distance_cm"], errors="coerce")
    df["tof_ms"] = pd.to_numeric(df.get("tof_ms", 0), errors="coerce").fillna(0)
    df["snr_db"] = pd.to_numeric(df.get("snr_db", np.nan), errors="coerce")
    if df["snr_db"].isna().all():
        df["snr_db"] = 30.0
    else:
        df["snr_db"] = df["snr_db"].fillna(df["snr_db"].median())
    # circular encoding for angle
    df["angle_sin"] = np.sin(np.deg2rad(df["angle_deg"]))
    df["angle_cos"] = np.cos(np.deg2rad(df["angle_deg"]))
    X = df[["angle_sin","angle_cos","distance_cm","tof_ms","snr_db"]]
    # labels: distance zones and angle sectors
    dist_bins = [0, 20, 60, 200, np.inf]
    dist_labels = ["near","mid","far","veryfar"]
    df["distance_zone"] = pd.cut(df["distance_cm"], bins=dist_bins, labels=dist_labels, include_lowest=True)
    sector_edges = list(range(0, 181, 30))
    sector_labels = [f"{i}-{i+30}" for i in sector_edges[:-1]]
    df["angle_sector"] = pd.cut(df["angle_deg"].clip(0,180), bins=sector_edges, labels=sector_labels, include_lowest=True, right=False)
    df = df.dropna(subset=["distance_zone","angle_sector"])
    return X, df["distance_zone"].astype(str), df["angle_sector"].astype(str)

def train():
    df = read_db()
    print("Rows in DB:", len(df))
    X, y_dist, y_ang = preprocess(df)
    print("After preprocess:", X.shape[0])
    if X.shape[0] < 30:
        raise SystemExit("Not enough data to train (need >=30 rows).")
    # encode labels
    le_dist = LabelEncoder().fit(y_dist)
    le_ang = LabelEncoder().fit(y_ang)
    y_dist_enc = le_dist.transform(y_dist)
    y_ang_enc = le_ang.transform(y_ang)
    X_train, X_test, yd_train, yd_test, ya_train, ya_test = train_test_split(X, y_dist_enc, y_ang_enc, test_size=0.2, random_state=42)
    clf_dist = RandomForestClassifier(n_estimators=200, random_state=42)
    clf_ang = RandomForestClassifier(n_estimators=200, random_state=42)
    clf_dist.fit(X_train, yd_train)
    clf_ang.fit(X_train, ya_train)
    p_dist = clf_dist.predict(X_test)
    p_ang = clf_ang.predict(X_test)
    # compute labels actually present in y_true and y_pred to avoid
    # mismatch between number of classes and provided target_names
    labels_dist = np.unique(np.concatenate([yd_test, p_dist]))
    target_names_dist = le_dist.inverse_transform(labels_dist)
    print("Distance zone report:\n",
          classification_report(yd_test, p_dist, labels=labels_dist, target_names=target_names_dist))

    labels_ang = np.unique(np.concatenate([ya_test, p_ang]))
    target_names_ang = le_ang.inverse_transform(labels_ang)
    print("Angle sector report:\n",
          classification_report(ya_test, p_ang, labels=labels_ang, target_names=target_names_ang))
    joblib.dump(clf_dist, os.path.join(OUT_DIR, "clf_distance.joblib"))
    joblib.dump(clf_ang, os.path.join(OUT_DIR, "clf_angle.joblib"))
    joblib.dump(le_dist, os.path.join(OUT_DIR, "le_distance.joblib"))
    joblib.dump(le_ang, os.path.join(OUT_DIR, "le_angle.joblib"))
    print("Models saved to", OUT_DIR)

if __name__ == "__main__":
    train()