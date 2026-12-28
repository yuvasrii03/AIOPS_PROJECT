import json


from pathlib import Path
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from json2html import json2html

def send_mail(body,attachment,contenttype,filepath=None):

    SMTP_HOST = os.getenv("SMTP_HOST")
    port= int(os.getenv("SMTP_PORT",587))
    username=os.getenv("SMTP_USER")
    password=os.getenv("SMTP_PASSWORD")

    message = EmailMessage()
    message["From"]="yuvasrii03@gmail.com"
    message["To"]="poojashanmuga@gmail.com"
    message["Subject"]="Test mail"

    if body:
        if contenttype=="table":
            body=json2html.convert(json=body)
            message.add_alternative(
                f"Hi Team, <html><table>Please find the status of the email alert /n{body}</html></table>",
                subtype="html",
            )

        else:
            message.set_content(
                f"Hi Team, Please find the status of the email alert /n{json.dumps(body,indent=2)}"
            )
    if attachment and filepath and os.path.exists(filepath):
        with open(filepath,"rb")as f:
            message.add_attachment(
                f.read(),
                filename=os.path.basename(filepath),
                maintype="application",
                subtype="json"
            )

    #send mail
    try:
        with smtplib.SMTP(SMTP_HOST,port,timeout=30)as s:
            s.ehlo()
            s.starttls()
            s.ehlo()
            s.login(username,password)
            s.send_message(message)
            print("Mail send successfully")
    except Exception as e:
        print(f"Mail error: {e}")





send_mail("test",True,"text",filepath="test.txt")