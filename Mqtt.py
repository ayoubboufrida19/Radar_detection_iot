import json
import time
import random
import paho.mqtt.client as mqtt

# MQTT qu publier json (angle_deg, distance_cm, tof_ms, mode, ts, sensor_id, meta)
broker = "localhost"
topic = "radar/data"
client = mqtt.Client("radar-sim-1")
client.connect(broker)

# Physical constants (ultrasonic)
SPEED_OF_SOUND = 343.0  # m/s

def simulate_angle(min_deg=15, max_deg=165):
    return random.randint(min_deg, max_deg)

def simulate_distance_cm(min_cm=10, max_cm=200):
    return round(random.uniform(min_cm, max_cm), 1)

def distance_cm_to_tof_ms(distance_cm, speed_of_sound=SPEED_OF_SOUND):
    d_m = distance_cm / 100.0
    # round-trip TOF seconds = 2*distance / speed_of_sound
    return (2.0 * d_m / speed_of_sound) * 1000.0

def simulate_snr(distance_cm):
    base = 40.0
    snr = base - 0.05 * distance_cm
    return max(0.1, round(snr + random.uniform(-2, 2), 2))

if __name__ == "__main__":
    while True:
        angle = simulate_angle()
        dist_cm = simulate_distance_cm()
        tof_ms = distance_cm_to_tof_ms(dist_cm)
        payload = {
            "sensor_id": "radar-sim-1",
            "ts": time.time(),
            "mode": "ultrasonic",
            "angle_deg": angle,
            "distance_cm": dist_cm,
            "tof_ms": round(tof_ms, 6),
            "snr_db": simulate_snr(dist_cm),
            "meta": {}
        }
        client.publish(topic, json.dumps(payload))
        print("Published:", payload)
        time.sleep(0.6)