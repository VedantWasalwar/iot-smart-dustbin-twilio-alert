# 🗑️ IoT Smart Dustbin with Twilio SMS Alert

## 📌 Project Overview
This project is an IoT-based Smart Dustbin system that detects garbage level using an ultrasonic sensor and sends SMS alerts using Twilio when the bin is full. It also includes a real-time dashboard for monitoring.

---

## 🚀 Features
- 📡 Real-time garbage level monitoring
- 📲 SMS alerts using Twilio API
- 🌐 Web dashboard interface
- 🔄 Auto-refresh system
- ⚠️ Full bin detection alert

---

## 🖥️ Dashboard Preview

![Smart Waste Bin Dashboard](dashboard.png)

---

## 🛠️ Technologies Used
- Raspberry Pi Pico
- NodeMCU (ESP8266)
- Ultrasonic Sensor (HC-SR04)
- Twilio API (SMS)
- HTML, CSS, JavaScript (Dashboard)
- Python / Embedded C

---

## ⚙️ Working Principle
1. Ultrasonic sensor measures the distance inside the dustbin
2. If distance < threshold → bin is FULL
3. Raspberry Pi Pico sends signal to NodeMCU
4. NodeMCU sends SMS via Twilio API
5. Dashboard displays real-time status

---

## 📊 Sample Output
- Distance: 5.9 cm
- Status: FULL
- SMS Alert: "Alert! Dustbin is full. Please empty it."

---

## 📁 Project Structure
iot-smart-dustbin-twilio-alert/
│── pico_code/
│── nodemcu_code/
│── images/
│── README.md


---

## ⚠️ Note
Make sure to:
- Configure Wi-Fi credentials
- Add Twilio Account SID & Auth Token
- Verify phone number in Twilio (trial account)

---

## 🔮 Future Enhancements
- Mobile app integration
- Cloud database (Firebase)
- Automatic lid opening system
- AI-based waste classification


## ⭐ If you like this project
Give it a ⭐ on GitHub!
