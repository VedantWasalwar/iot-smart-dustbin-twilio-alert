"""
Smart Waste Bin Overflow Notifier (Pico W + HC-SR04)

HARDWARE WIRING (HC-SR04 → Raspberry Pi Pico W)

- VCC  → VBUS (5V)
- GND  → GND
- TRIG → GP3
- ECHO → GP2  (IMPORTANT: ECHO is ~5V, Pico GPIO is 3.3V max!)

ECHO VOLTAGE DIVIDER (required)
Use a divider on ECHO to protect the Pico:
  HC-SR04 ECHO --- R1(1kΩ) ---+--- GP2 (ECHO input)
                             |
                            R2(2kΩ)
                             |
                            GND

This scales 5V to about 3.33V.
"""

import time
import network
import machine

try:
    import urequests as requests
except ImportError:
    requests = None


# -------------------------
# USER CONFIG
# -------------------------
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

SERVER_IP = "192.168.1.100"  # <-- CHANGE: the PC/server running Django
POST_URL = "http://{}:8000/api/data/".format(SERVER_IP)

TRIG_PIN = 3  # GP3
ECHO_PIN = 2  # GP2 (via voltage divider)

POST_INTERVAL_SECONDS = 5


# -------------------------
# WIFI
# -------------------------
def connect_wifi(ssid, password, timeout_s=20):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if wlan.isconnected():
        print("WiFi already connected:", wlan.ifconfig())
        return wlan

    print("Connecting to WiFi:", ssid)
    wlan.connect(ssid, password)

    start = time.time()
    while not wlan.isconnected():
        if time.time() - start > timeout_s:
            raise RuntimeError("WiFi connection timeout")
        time.sleep(0.3)

    print("WiFi connected:", wlan.ifconfig())
    return wlan


# -------------------------
# ULTRASONIC (HC-SR04)
# -------------------------
trig = machine.Pin(TRIG_PIN, machine.Pin.OUT)
echo = machine.Pin(ECHO_PIN, machine.Pin.IN)


def read_distance_cm():
    # Ensure TRIG is low
    trig.low()
    time.sleep_us(2)

    # 10us pulse to TRIG starts measurement
    trig.high()
    time.sleep_us(10)
    trig.low()

    # Measure ECHO pulse length (in microseconds)
    # Timeout: 30ms (~5m range); adjust if needed
    pulse_us = machine.time_pulse_us(echo, 1, 30000)
    if pulse_us < 0:
        # -1 timeout waiting for pulse, -2 timeout during pulse
        raise RuntimeError("Ultrasonic read timeout (pulse_us={})".format(pulse_us))

    # Speed of sound ~343 m/s = 0.0343 cm/us
    # Distance is half the travel (out and back)
    distance_cm = (pulse_us * 0.0343) / 2
    return distance_cm


# -------------------------
# MAIN LOOP
# -------------------------
def main():
    if requests is None:
        raise RuntimeError("urequests not found. In Thonny: Tools → Manage packages → install 'micropython-urequests'")

    connect_wifi(WIFI_SSID, WIFI_PASSWORD)

    while True:
        try:
            distance = read_distance_cm()
            print("Distance: {:.1f} cm".format(distance))

            payload = {"distance": distance}
            resp = requests.post(POST_URL, json=payload)
            try:
                print("Sent to API:", resp.status_code, resp.text)
            finally:
                resp.close()

        except Exception as e:
            print("Error:", e)

        time.sleep(POST_INTERVAL_SECONDS)


main()

