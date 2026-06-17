import random
import smtplib
from email.mime.text import MIMEText

EMAIL_ADDRESS = "mohammedhasanalikhan7@gmail.com"
EMAIL_PASSWORD = "znyt wetr dtwe crrl"


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp(receiver_email, otp):

    subject = "Blockchain Voting System OTP"

    body = f"""
Your OTP is: {otp}

Do not share this OTP.
"""

    msg = MIMEText(body)

    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = receiver_email

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()

    server.login(
        EMAIL_ADDRESS,
        EMAIL_PASSWORD
    )

    server.send_message(msg)

    server.quit()