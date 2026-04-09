import os
import smtplib
from email.message import EmailMessage
from datetime import datetime


def send_bin_full_email_alert(
    *,
    status: str,
    threshold_cm: float,
    timestamp_iso=None,
) -> bool:
    """
    Sends an email alert when the bin becomes FULL.

    Uses Gmail SMTP with an App Password.
    Required environment variables:
    - `GMAIL_USER` (your Gmail address)
    - `GMAIL_APP_PASSWORD` (16-char App Password)
    - `ALERT_TO_EMAIL` (recipient address)
    """

    gmail_user = os.getenv("GMAIL_USER")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")
    to_email = os.getenv("ALERT_TO_EMAIL")

    if not gmail_user or not gmail_app_password or not to_email:
        print(
            "❌ Email not configured. Set GMAIL_USER, GMAIL_APP_PASSWORD, "
            "and ALERT_TO_EMAIL environment variables."
        )
        return False

    if not timestamp_iso:
        timestamp_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    subject = "🚨 Smart Waste Bin Alert - Bin Full"
    body = f"""Hello,

This is an automated notification from your Smart Waste Bin Monitoring System.

⚠️ ALERT: The dustbin is FULL.

📊 Details:
- Status: {status}
- Threshold: distance < {threshold_cm} cm
- Timestamp: {timestamp_iso}

🛠 Action Required:
Please clean the dustbin immediately.

Thank you,
Smart Waste Management System
"""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg.set_content(body)

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.starttls()
            server.login(gmail_user, gmail_app_password)
            server.send_message(msg)

        print("✅ Email alert sent successfully!")
        return True
    except Exception as e:
        print("❌ Email sending failed:", e)
        return False