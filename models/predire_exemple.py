import os, glob, joblib, pandas as pd
from math import sin, cos, radians

BASE = os.path.dirname(__file__)
# cherche les joblib dans ce dossier (ou sous-dossiers)
def find_model(name):
    candidates = glob.glob(os.path.join(BASE, "**", name), recursive=True)
    return candidates[0] if candidates else None

clf_dist_path = find_model("clf_distance.joblib")
if not clf_dist_path:
    raise FileNotFoundError("clf_distance.joblib not found in models folder. Run training script first.")
clf_dist = joblib.load(clf_dist_path)
clf_ang  = joblib.load(find_model("clf_angle.joblib"))
le_dist  = joblib.load(find_model("le_distance.joblib"))
le_ang   = joblib.load(find_model("le_angle.joblib"))

angle_deg = 45
distance_cm = 120.0
tof_ms = (2 * (distance_cm/100.0) / 343.0) * 1000.0
snr_db = 30.0

df = pd.DataFrame([[sin(radians(angle_deg)), cos(radians(angle_deg)), distance_cm, tof_ms, snr_db]],
                  columns=["angle_sin","angle_cos","distance_cm","tof_ms","snr_db"])

p_dist = clf_dist.predict(df)
p_ang = clf_ang.predict(df)

print("distance_zone:", le_dist.inverse_transform(p_dist)[0])
print("angle_sector:", le_ang.inverse_transform(p_ang)[0])