import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()

def send_pdf_email(recipient_email: str, pdf_file_path: str, search_topic: str) -> bool:
    print(f"\n=== [SMTP Engine] Packaging document for delivery to: {recipient_email} ===")
    
    smtp_server = "smtp.gmail.com"
    
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    sender_email = os.getenv("SMTP_SENDER_EMAIL")
    sender_password = os.getenv("SMTP_SENDER_PASSWORD") 
    
    if not all([sender_email, sender_password]):
        print("[SMTP Engine] Missing email configuration inside .env. Skipping step.")
        return False

    if not os.path.exists(pdf_file_path):
        print(f"[SMTP Engine] File attachment missing at target directory: {pdf_file_path}")
        return False

    try:
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = recipient_email
        message["Subject"] = f"Automated Technical Research Analysis: {search_topic}"
        
        body = f"Hello,\n\nYour Multi-Agent AI system has finished compiling its report on '{search_topic}'.\n\nPlease find your complete, styled technical PDF attached below.\n\nBest regards,\nAI Agent Network"
        message.attach(MIMEText(body, "plain"))

        with open(pdf_file_path, "rb") as file_asset:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(file_asset.read())
            
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename= {os.path.basename(pdf_file_path)}")
        message.attach(part)

        print(f"[SMTP Engine] Initiating connection to server endpoint {smtp_server}:{smtp_port}...")
        session = smtplib.SMTP(smtp_server, smtp_port)
        session.starttls() 
        
        session.login(sender_email, sender_password)
        session.send_message(message)
        session.quit()
        
        print("✨ [SMTP Engine] Email transmitted successfully! Check your inbox.")
        return True
    except Exception as network_error:
        print(f"[❌ SMTP Engine] Transmission channel dropped: {network_error}")
        return False



# import os
# import base64
# from email.mime.multipart import MIMEMultipart
# from email.mime.text import MIMEText
# from email.mime.base import MIMEBase
# from email import encoders
# from google.oauth2.credentials import Credentials
# from googleapiclient.discovery import build
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request

# SCOPES = ['https://googleapis.com']

# def get_gmail_service():
#     """
#     Handles the secure OAuth2 token handshake with Google's API servers.
#     Reads credentials.json and saves user login memory to token.json.
#     """
#     creds = None
#     if os.path.exists('token.json'):
#         creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
#             creds = flow.run_local_server(port=8080)
  
#         with open('token.json', 'w') as token:
#             token.write(creds.to_json())

#     return build('gmail', 'v1', credentials=creds)

# def send_pdf_email(recipient_email: str, pdf_file_path: str, search_topic: str) -> bool:
#     print(f"\n=== [Gmail API Engine] Constructing secure HTTP message packet for: {recipient_email} ===")
    
#     if not os.path.exists(pdf_file_path):
#         print(f"[Gmail API Engine] Attachment file not found: {pdf_file_path}")
#         return False

#     try:
#         service = get_gmail_service()

#         message = MIMEMultipart()
#         message["to"] = recipient_email
#         message["subject"] = f"Automated AI Research Report: {search_topic}"
        
#         email_body = (
#             f"Hello,\n\n"
#             f"Your Multi-Agent Research System has completed its analysis on: '{search_topic}'.\n\n"
#             f"Please find your complete styled evaluation report attached as a PDF document below.\n\n"
#             f"Best regards,\n"
#             f"Your Agentic Backend Framework Pipeline"
#         )
#         message.attach(MIMEText(email_body, "plain"))

#         with open(pdf_file_path, "rb") as attachment:
#             part = MIMEBase("application", "octet-stream")
#             part.set_payload(attachment.read())
            
#         encoders.encode_base64(part)
#         filename = os.path.basename(pdf_file_path)
#         part.add_header("Content-Disposition", f"attachment; filename= {filename}")
#         message.attach(part)

#         raw_message_string = message.as_string()
#         raw_message_bytes = raw_message_string.encode("utf-8")
#         encoded_message = base64.urlsafe_b64encode(raw_message_bytes).decode("utf-8")
 
#         api_payload = {'raw': encoded_message}

#         print("[Gmail API Engine] Transmitting message payload to Google web services...")
#         service.users().messages().send(userId="me", body=api_payload).execute()
        
#         print("✨ [Gmail API Engine] Document emailed successfully via REST Web API channels!")
#         return True

#     except Exception as api_error:
#         print(f"[❌ Gmail API Engine] Secure web request delivery workflow failed: {api_error}")
#         return False