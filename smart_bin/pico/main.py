# Smart Waste Bin Overflow Notifier (Raspberry Pi Pico W + HC-SR04)
#
# Thonny setup:
# 1) Connect Pico W via USB
# 2) Open Thonny -> Tools -> Options -> Interpreter: MicroPython (Select your device)
# 3) Paste this code into Thonny and press "Run" (or "Save" as main.py)
#
# Wiring:
# - HC-SR04 TRIG -> Pico pin (change TRIG_PIN below)
# - HC-SR04 ECHO -> Pico pin (change ECHO_PIN below)
# - HC-SR04 VCC -> 5V (or 3.3V depending on your sensor module)
# - HC-SR04 GND -> Pico GND
#
# IMPORTANT:
# - Change SSID, WIFI_PASSWORD
# - Change LAPTOP_IP to your laptop/server IPv4
# - Make sure Pico and laptop are on the SAME WiFi (no VPN)

import machine
import network
import time
import urequests
import ujson

from machine import Pin

# ====== BEGIN: CHANGE THESE ======
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

LAPTOP_IP = "192.168.1.100"  # <-- your laptop IPv4 (not 127.0.0.1)
API_URL = "http://" + LAPTOP_IP + ":8000/api/data/"

# HC-SR04 pins (choose pins that match your wiring)
TRIG_PIN = 15
ECHO_PIN = 14

FULL_THRESHOLD_CM = 15.0  # distance < 15 => FULL
# ====== END: CHANGE THESE ======


def connect_wifi(ssid: str, password: str, timeout_ms: int = 20000) -> None:
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(ssid, password)

        start = time.ticks_ms()
        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), start) > timeout_ms:
                raise OSError("WiFi connect timeout")
            time.sleep(0.2)

    print("WiFi connected. IP:", wlan.ifconfig()[0])


def read_distance_cm(trig_pin: int, echo_pin: int, timeout_us: int = 30000):
    trig = Pin(trig_pin, Pin.OUT)
    echo = Pin(echo_pin, Pin.IN)

    # Send a short 10us trigger pulse
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    try:
        # Measure time (microseconds) until echo pin goes high -> low
        duration_us = machine.time_pulse_us(echo, 1, timeout_us)
    except Exception as e:
        print("Echo read error:", e)
        return None

    # time_pulse_us returns -1 on timeout in many MicroPython builds
    if duration_us is None or duration_us < 0:
        return None

    # HC-SR04: distance_cm = duration_us / 58
    return duration_us / 58.0


def post_distance(distance_cm: float) -> None:
    payload = {"distance": distance_cm}

    # Some MicroPython versions don't support explicit timeout in urequests.
    # This default socket timeout helps avoid long hangs.
    try:
        import socket

        socket.setdefaulttimeout(5)
    except Exception:
        pass

    try:
        r = urequests.post(
            API_URL,
            data=ujson.dumps(payload),
            headers={"Content-Type": "application/json"},
        )
        print("HTTP POST -> status:", r.status_code)
        try:
            print("Response:", r.text)
        except Exception:
            # If response reading fails, still close properly
            pass
        r.close()
    except OSError as e:
        # Covers Errno -2 host unreachable and other network issues
        print("POST failed (OSError):", e)
    except Exception as e:
        print("POST failed:", e)


def main():
    connect_wifi(WIFI_SSID, WIFI_PASSWORD)
    print("Starting measurement loop...")

    while True:
        d = read_distance_cm(TRIG_PIN, ECHO_PIN)
        if d is not None:
            # Print for debugging
            status = "FULL" if d < FULL_THRESHOLD_CM else "EMPTY"
            print("Distance:", "{:.1f}".format(d), "cm ->", status)

            # Send only distance (backend calculates FULL/EMPTY)
            post_distance(d)
        else:
            print("Distance read failed; skipping POST")

        # Send every ~2 seconds
        time.sleep(2)


main()

