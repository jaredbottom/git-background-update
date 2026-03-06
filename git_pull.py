import subprocess
import smtplib
import socket
from email.message import EmailMessage

# --- Configuration ---
REPO_PATH   = r"\\server\share\your-repo"   # UNC path or mapped drive, e.g. Z:\repos\myrepo

SMTP_HOST   = "smtp.gmail.com"
SMTP_PORT   = 587
SMTP_USER   = "you@gmail.com"
SMTP_PASS   = "your_app_password"
EMAIL_FROM  = "you@gmail.com"
EMAIL_TO    = "you@gmail.com"
# ---------------------

def send_error_email(error_output):
    msg = EmailMessage()
    msg["Subject"] = f"git pull failed on {socket.gethostname()}"
    msg["From"]    = EMAIL_FROM
    msg["To"]      = EMAIL_TO
    msg.set_content(error_output)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)

result = subprocess.run(
    ["git", "pull"],
    capture_output=True,
    text=True,
    cwd=REPO_PATH
)

if result.returncode != 0:
    error_text = (
        f"Repo: {REPO_PATH}\n"
        f"Return code: {result.returncode}\n\n"
        f"stdout:\n{result.stdout}\n"
        f"stderr:\n{result.stderr}"
    )
    send_error_email(error_text)
