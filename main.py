
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
import time, json

app = FastAPI()

class RadarPayload(BaseModel):
    sensor_id: str
    ts: float = None
    mode: str = None
    tof_ms: float = None
    freq_shift_hz: float = None
    angle_deg: int = None
    distance_cm: float = None
    meta: dict = {}

def compute_distance_from_tof(tof_ms):
    if tof_ms is None:
        return None
    tof_s = tof_ms / 1000.0
    return 343.0 * tof_s / 2.0

@app.post("/radar/ingest")
def ingest(payload: RadarPayload):
    # ensure timestamp
    ts = payload.ts or time.time()
    # prefer distance_cm if provided, else compute from tof
    if payload.distance_cm is not None:
        dist_m = payload.distance_cm / 100.0
    else:
        dist_m = compute_distance_from_tof(payload.tof_ms)

    # write to Postgres (use connection pooling in prod)
    conn = psycopg2.connect("dbname=sensordb user=postgres password=pass")
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO radar_readings (sensor_id, ts, mode, angle_deg, distance_cm, tof_ms, freq_shift_hz, distance_m, meta)
      VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        payload.sensor_id,
        time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(ts)),
        payload.mode,
        payload.angle_deg,
        payload.distance_cm,
        payload.tof_ms,
        payload.freq_shift_hz,
        dist_m,
        json.dumps(payload.meta)
    ))
    conn.commit()
    cur.close(); conn.close()
    return {"status":"ok","distance_m":dist_m}
