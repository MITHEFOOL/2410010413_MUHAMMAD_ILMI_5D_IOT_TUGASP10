"""
Simulasi perangkat IoT (pengganti ESP32) - Tugas Pertemuan 10
- Kirim suhu setiap 3 detik
- Terima perintah relay (ON/OFF)  -> simulasi GPIO 26
- Terima nilai PWM (0-255)        -> simulasi kecerahan LED GPIO 2
"""
import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI (2410010413_MUHAMMAD ILMI) =================
NIM = "2410010413"
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
INTERVAL_PUBLISH = 3  # detik

TOPIC_SUHU  = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM   = f"iot/{NIM}/aktuator/pwm"

relay_state = "OFF"
pwm_value = 0


def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print("[MQTT] Terhubung ke broker")
        client.subscribe(TOPIC_RELAY)
        client.subscribe(TOPIC_PWM)
        print(f"[MQTT] Subscribe: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe: {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {rc}")


def on_message(client, userdata, msg):
    global relay_state, pwm_value
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload.upper() in ("ON", "1"):
            relay_state = "ON"
            print("[GPIO 26] RELAY MENYALA")
        elif payload.upper() in ("OFF", "0"):
            relay_state = "OFF"
            print("[GPIO 26] RELAY MATI")
        else:
            print(f"[GPIO 26] Perintah tidak dikenal: {payload}")

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
            nilai = max(0, min(255, nilai))  # batasi 0-255
            pwm_value = nilai
            persen = round(nilai / 255 * 100)
            print(f"[GPIO 2] PWM LED = {nilai}/255 ({persen}%)")
        except ValueError:
            print(f"[GPIO 2] Nilai PWM tidak valid: {payload}")


def on_disconnect(client, userdata, *args):
    print("[MQTT] Terputus. Mencoba reconnect otomatis...")


def baca_suhu():
    # Simulasi DHT22: suhu acak sekitar 27 derajat
    return round(27.0 + random.uniform(-1.5, 1.5), 2)


def publish_loop(client):
    while True:
        try:
            suhu = baca_suhu()
            client.publish(TOPIC_SUHU, str(suhu))
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} C")
        except Exception as e:
            print(f"[SENSOR] Error: {e}")
        time.sleep(INTERVAL_PUBLISH)


def main():
    try:  # paho-mqtt versi 2.x
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                             client_id=f"PythonDevice-{NIM}")
    except AttributeError:  # paho-mqtt versi 1.x
        client = mqtt.Client(client_id=f"PythonDevice-{NIM}")

    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()
    time.sleep(1)

    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Program dihentikan")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
