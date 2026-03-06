import subprocess
import smtplib
import socket
import logging
from email.message import EmailMessage
from pathlib import Path

# --- Configuration ---
REPO_PATH   = r"\\server\share\your-repo"   # UNC path or mapped drive, e.g. Z:\repos\myrepo
LOG_FILE    = Path("logs/git_pull.log")

SMTP_HOST   = "smtp.gmail.com"
SMTP_PORT   = 587
SMTP_USER   = "you@gmail.com"
SMTP_PASS   = "your_app_password"
EMAIL_FROM  = "you@gmail.com"
EMAIL_TO    = "you@gmail.com"
# ---------------------

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

_fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

logger = logging.getLogger("git_pull")
logger.setLevel(logging.INFO)

_fh = logging.FileHandler(LOG_FILE)
_fh.setFormatter(_fmt)
logger.addHandler(_fh)

_sh = logging.StreamHandler()
_sh.setFormatter(_fmt)
logger.addHandler(_sh)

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

if result.returncode == 0:
    logger.info("Pull successful: %s", REPO_PATH)
else:
    error_text = (
        f"Repo: {REPO_PATH}\n"
        f"Return code: {result.returncode}\n\n"
        f"stdout:\n{result.stdout}\n"
        f"stderr:\n{result.stderr}"
    )
    logger.error("Pull failed: %s", error_text)
    send_error_email(error_text)
