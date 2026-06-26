import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler
import json

OWNER_EMAIL = "DMFreelance2026@outlook.com"
REPORT_PRICE = "$99"
REPORT_NAME = "Full Financial PDF Report"


def send_owner_email(lead):
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    smtp_host = os.getenv("SMTP_HOST", "smtp.office365.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    if not smtp_user or not smtp_pass:
        return False, "SMTP credentials not configured."

    msg = EmailMessage()
    msg["Subject"] = f"New PDF Report Request — {lead.get('company') or lead.get('website')}"
    msg["From"] = smtp_user
    msg["To"] = OWNER_EMAIL
    msg.set_content(
        f"New {REPORT_NAME} request ({REPORT_PRICE})\n\n"
        f"Name: {lead.get('name','')}\n"
        f"Email: {lead.get('email','')}\n"
        f"Company: {lead.get('company','')}\n"
        f"Website/Ticker: {lead.get('website','')}\n"
        f"Message: {lead.get('message','')}\n"
        f"Submitted: {lead.get('timestamp','')}\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    return True, "Email sent."


class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(200, {"ok": True})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw or "{}")
            lead = {
                "timestamp": datetime.utcnow().isoformat(timespec="seconds") + "Z",
                "name": (data.get("name") or "").strip(),
                "email": (data.get("email") or "").strip(),
                "company": (data.get("company") or "").strip(),
                "website": (data.get("website") or "").strip(),
                "message": (data.get("message") or "").strip(),
            }
            if not lead["email"] or "@" not in lead["email"]:
                return self._send(400, {"ok": False, "error": "Please enter a valid email address."})
            if not lead["company"] and not lead["website"]:
                return self._send(400, {"ok": False, "error": "Please enter a company name or website."})

            email_sent, email_status = send_owner_email(lead)
            return self._send(200, {
                "ok": True,
                "message": "Request received. We'll email you shortly with next steps.",
                "send_to": OWNER_EMAIL,
                "email_sent": email_sent,
                "email_status": email_status,
            })
        except Exception as e:
            return self._send(500, {"ok": False, "error": str(e)})
