## Smart Waste Bin Overflow Notifier

End-to-end IoT project:

Ultrasonic Sensor → Raspberry Pi Pico W → Django Backend (DRF) → React Frontend → Email Alert (SMTP)

## Hardware wiring (HC-SR04 → Pico W)

**HC-SR04 pins**
- **VCC** → **VBUS (5V)** on Pico W
- **GND** → **GND**
- **TRIG** → **GP3**
- **ECHO** → **GP2** (**through a voltage divider**)

### ECHO voltage divider (required)

HC-SR04 ECHO outputs ~5V, but Pico GPIO is **3.3V max**.

Use a simple divider:
- ECHO → **R1 = 1kΩ** → junction → **GP2**
- junction → **R2 = 2kΩ** → GND

This scales 5V down to about \(5 * 2/(1+2) = 3.33V\), which is safe.

## Project structure

```
smart_bin/
  manage.py
  requirements.txt
  smart_bin/
    settings.py
    urls.py
    wsgi.py
    asgi.py
  waste_monitor/
    models.py
    serializers.py
    views.py
    urls.py
    email_utils.py
    migrations/
  frontend/
    (React app files)
```

## Backend setup (Django + DRF)

### 1) Install Python

Install **Python 3.11+** and make sure `python` works in your terminal.

### 2) Install dependencies

From the workspace root:

```bash
cd smart_bin
python -m pip install -r requirements.txt
```

### 3) Configure email (Gmail SMTP)

Set environment variables (recommended) before starting the server:

- `GMAIL_USER` = your Gmail address (sender)
- `GMAIL_APP_PASSWORD` = Gmail **App Password** (not your normal password)
- `ALERT_TO_EMAIL` = recipient email address

Windows PowerShell example:

```powershell
$env:GMAIL_USER="your@gmail.com"
$env:GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
$env:ALERT_TO_EMAIL="recipient@example.com"
```

### 4) Migrate + run

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

API endpoints:
- `POST /api/data/` body: `{"distance": 12.3}`
- `GET /api/status/`

## Frontend setup (React)

Install Node.js 18+.

From `smart_bin/frontend`:

```bash
npm install
npm start
```

The UI auto-refreshes every 5 seconds from `http://localhost:8000/api/status/`.

## Pico W (MicroPython / Thonny)

Open `pico_waste_bin.py` in Thonny, fill in:
- WiFi SSID / password
- `SERVER_IP` (your PC/server running Django)

Then run it on your Pico W.

