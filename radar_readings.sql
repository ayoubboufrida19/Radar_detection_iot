
CREATE TABLE IF NOT EXISTS radar_readings (
  id SERIAL PRIMARY KEY,
  sensor_id TEXT,
  ts TIMESTAMP WITH TIME ZONE,
  mode TEXT,
  angle_deg INTEGER,
  distance_cm REAL,
  tof_ms REAL,
  distance_m REAL,
  snr_db REAL,
  meta JSONB,
  created_at TIMESTAMP DEFAULT now()
);