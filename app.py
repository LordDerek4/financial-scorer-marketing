#!/usr/bin/env python3
"""Lead capture website for selling one-time financial PDF reports."""

import csv
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from flask import Flask, request, jsonify, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.path.join(BASE_DIR, "leads.csv")
OWNER_EMAIL = "DMFreelance2026@outlook.com"
REPORT_PRICE = "$99"
REPORT_NAME = "Full Financial PDF Report"

app = Flask(__name__, static_folder=BASE_DIR)


def send_owner_email(lead):
    """Send lead notification if SMTP credentials are configured.

    Set these environment variables to enable sending:
      SMTP_HOST=smtp.office365.com
      SMTP_PORT=587
      SMTP_USER=DMFreelance2026@outlook.com
      SMTP_PASS=<Outlook app password>
    """
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    smtp_host = os.getenv("SMTP_HOST", "smtp.office365.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    if not smtp_user or not smtp_pass:
        return False, "SMTP credentials not configured; lead saved locally only."

    msg = EmailMessage()
    msg["Subject"] = f"New PDF Report Request — {lead['company'] or lead['website']}"
    msg["From"] = smtp_user
    msg["To"] = OWNER_EMAIL
    msg.set_content(
        f"New {REPORT_NAME} request ({REPORT_PRICE})\n\n"
        f"Name: {lead['name']}\n"
        f"Email: {lead['email']}\n"
        f"Company: {lead['company']}\n"
        f"Website/Ticker: {lead['website']}\n"
        f"Message: {lead['message']}\n"
        f"Submitted: {lead['timestamp']}\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    return True, "Email sent."


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/lead", methods=["POST"])
def lead():
    data = request.get_json(force=True) or {}
    lead_data = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "name": (data.get("name") or "").strip(),
        "email": (data.get("email") or "").strip(),
        "company": (data.get("company") or "").strip(),
        "website": (data.get("website") or "").strip(),
        "report_type": REPORT_NAME,
        "price": REPORT_PRICE,
        "message": (data.get("message") or "").strip(),
    }

    if not lead_data["email"] or "@" not in lead_data["email"]:
        return jsonify({"ok": False, "error": "Please enter a valid email address."}), 400
    if not lead_data["company"] and not lead_data["website"]:
        return jsonify({"ok": False, "error": "Please enter a company name or website."}), 400

    file_exists = os.path.exists(LEADS_FILE)
    with open(LEADS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "name", "email", "company", "website", "report_type", "price", "message", "send_to"])
        writer.writerow([
            lead_data["timestamp"], lead_data["name"], lead_data["email"], lead_data["company"],
            lead_data["website"], lead_data["report_type"], lead_data["price"], lead_data["message"], OWNER_EMAIL
        ])

    email_sent, email_status = send_owner_email(lead_data)
    return jsonify({
        "ok": True,
        "message": "Request received. We'll email you shortly with next steps.",
        "send_to": OWNER_EMAIL,
        "email_sent": email_sent,
        "email_status": email_status,
    })


if __name__ == "__main__":
    print("Sales website running at http://localhost:8090")
    print(f"Lead notifications target: {OWNER_EMAIL}")
    app.run(host="0.0.0.0", port=8090, debug=True)
