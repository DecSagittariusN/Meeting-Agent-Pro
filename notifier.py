import requests
import smtplib
from email.mime.text import MIMEText
from config import FEISHU_WEBHOOK, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_TO


def send_feishu(text: str):
    if not FEISHU_WEBHOOK:
        return False

    payload = {"msg_type": "text", "content": {"text": text}}
    r = requests.post(FEISHU_WEBHOOK, json=payload)
    return r.status_code == 200


def send_email(subject: str, text: str):
    if not all([SMTP_HOST, SMTP_USER, SMTP_PASS, SMTP_TO]):
        return False

    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = SMTP_TO

    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    server.starttls()
    server.login(SMTP_USER, SMTP_PASS)
    server.sendmail(SMTP_USER, [SMTP_TO], msg.as_string())
    server.quit()
    return True
