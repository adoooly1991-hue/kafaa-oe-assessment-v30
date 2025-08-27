
import smtplib, ssl
from email.message import EmailMessage

def send_email(host:str, port:int, user:str, password:str, to:str, subject:str, body:str):
    msg = EmailMessage()
    msg["From"] = user
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(host, port, context=context) as server:
        server.login(user, password)
        server.send_message(msg)
    return True
