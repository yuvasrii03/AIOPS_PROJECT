import os
import base64
from email import policy
from email.parser import BytesParser


from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

#CREDENTIALS_FILE = "credentials.json"
#TOKEN_FILE = "token.json"
#EMAIL_LIMIT = 5
#SCOPES = ["https://googleapis.com"]

def fetch_unread_emails(token,limit):


    # ➕ ADDED: Load saved token.json, auto-refresh if expired, or log in once
 #   creds = None
  #  if os.path.exists(TOKEN_FILE):
   #     creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

#    if not creds or not creds.valid:
 #       if creds and creds.expired and creds.refresh_token:
  #          creds.refresh(Request())
   #     else:
    #        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
     #       creds = flow.run_local_server(
      #          port=0, access_type="offline", prompt="consent"
       #     )
        #with open(TOKEN_FILE, "w") as f:
         #   f.write(creds.to_json())

    service=build("gmail","v1",credentials=Credentials(token))
    os.makedirs("attachments", exist_ok=True)
    emails=[]
    msg = service.users().messages().list(userId="me",q="is:unread",maxResults=limit).execute().get("messages",[])
    for m in msg:
        raw=service.users().messages().get(userId="me",id=m["id"],format="raw").execute()["raw"]
        mail = BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(raw))

        sent_attachment=[]
        for attachment in mail.iter_attachments():
            name = attachment.get_filename()
            if name:
                file_path = os.path.join("attachments", f"{m['id']}_{os.path.basename(name)}")
                with open(file_path,"wb")as f:
                    f.write(attachment.get_payload(decode=True))
                sent_attachment.append(file_path)

        body_part = mail.get_body(preferencelist=("html", "plain"))
        body_text = body_part.get_content().strip() if body_part else ""

        emails.append({
            "subject": mail["subject"],
            "from": mail["from"],
           "body": body_text,
           "files": sent_attachment,
        })

        service.users().messages().modify(userId="me", id=m["id"], body={"removeLabelIds": ["UNREAD"]}).execute()

    print(f"Fetched {len(emails)} unread email(s).")
    return emails


