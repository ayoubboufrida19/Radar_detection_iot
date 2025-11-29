import serial
import time
import json
import paho.mqtt.client as mqtt
import serial
# lit COM3 (ESP32) et publie les mêmes JSON sur le topic MQTT
SERIAL_PORT = "COM3"
BAUD = 115200
MQTT_BROKER = "localhost"
MQTT_TOPIC = "radar/data"
SENSOR_ID = "radar-esp32-01"

def parse_line(line):
    # attend format "angle , distance cm" ou "angle,distance" (ex: "45 , 120 cm")
    s = line.strip().replace(" cm", "").replace("CM", "")
    parts = [p.strip() for p in s.replace(" ", "").split(',')]
    if len(parts) < 2:
        return None
    try:
        angle = int(parts[0])
        distance_cm = float(parts[1])
        return {"angle_deg": angle, "distance_cm": distance_cm}
    except:
        return None

def distance_cm_to_tof_ms(distance_cm, speed_of_sound=343.0):
    # distance_cm -> distance_m
    d_m = distance_cm / 100.0
    # TOF (round trip) seconds = 2 * d_m / speed_of_sound
    return (2.0 * d_m / speed_of_sound) * 1000.0

def main():
    client = mqtt.Client("serial-bridge")
    client.connect(MQTT_BROKER)
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD, timeout=1)
    except Exception as e:
        print("Erreur ouverture port série:", e)
        return

    print("Bridge started, reading serial and publishing to MQTT...")
    while True:
        try:
            raw = ser.readline().decode(errors='ignore')
            if not raw:
                continue
            parsed = parse_line(raw)
            if parsed is None:
                continue
            payload = {
                "sensor_id": SENSOR_ID,
                "ts": time.time(),
                "mode": "ultrasonic",
                "angle_deg": parsed["angle_deg"],
                "distance_cm": parsed["distance_cm"],
                "tof_ms": round(distance_cm_to_tof_ms(parsed["distance_cm"]), 6),
                "meta": {}
            }
            client.publish(MQTT_TOPIC, json.dumps(payload))
            print("Published:", payload)
        except Exception as e:
            print("Erreur loop:", e)
            time.sleep(1)

if __name__ == "__main__":
    main()