import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()


def send_email(to_email, guest_name, checkin, checkout, code, property_name):
    if not to_email:
        print(f"⚠️  Sin email para {guest_name}, saltando notificación por email.")
        return False

    subject = f"🔑 Tu código de acceso — {property_name}"
    body = f"""
Hola {guest_name} 👋

¡Estamos emocionados de recibirte! Aquí están los detalles de tu acceso:

━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 Código de acceso: {code}
📅 Check-in:  {checkin.strftime('%d/%m/%Y')}
📅 Check-out: {checkout.strftime('%d/%m/%Y')}
━━━━━━━━━━━━━━━━━━━━━━━━━

¿Cómo usar el código?
1. Acércate a la puerta
2. Toca el teclado para activarlo
3. Ingresa el código: {code}
4. Presiona ✔️ para confirmar

⚠️ El código es válido ÚNICAMENTE durante tu estadía.
   Expira automáticamente el día del check-out.

¿Tienes alguna pregunta? Responde este mensaje.

¡Que disfrutes tu estancia! 🏡
"""

    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = os.getenv("EMAIL_FROM")
    msg["To"] = to_email
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT"))) as server:
            server.starttls()
            server.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASS"))
            server.sendmail(os.getenv("EMAIL_FROM"), to_email, msg.as_string())
            print(f"✅ Email enviado a {to_email}")
            return True
    except Exception as e:
        print(f"❌ Error enviando email: {e}")
        return False
