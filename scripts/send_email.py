#!/usr/bin/env python3
"""Send morning baby tracker email via Gmail SMTP.

Usage:
    python scripts/send_email.py --subject "Subject line" < email_body.html
    python scripts/send_email.py --subject "Subject line" <<EOF
    <html>...</html>
    EOF

Environment variables (loaded from ~/.env by the caller):
    GMAIL_APP_PASSWORD  — Gmail app password for the sender account
    GMAIL_SENDER        — Sender email (default: fvachaparambil@gmail.com)
    GMAIL_RECIPIENT     — Recipient email (default: francisvac@gmail.com)
"""
import argparse
import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email(subject: str, html_body: str) -> None:
    sender = os.environ.get("GMAIL_SENDER", "fvachaparambil@gmail.com")
    recipient = os.environ.get("GMAIL_RECIPIENT", "francisvac@gmail.com")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")

    if not app_password:
        print("ERROR: GMAIL_APP_PASSWORD environment variable is not set.", file=sys.stderr)
        print("Run 'source ~/.env' before calling this script, or set the variable directly.", file=sys.stderr)
        sys.exit(1)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender, app_password)
            server.sendmail(sender, recipient, msg.as_string())
        print(f"Email sent: '{subject}' → {recipient}")
    except smtplib.SMTPAuthenticationError:
        print("ERROR: Gmail authentication failed.", file=sys.stderr)
        print("Check that GMAIL_APP_PASSWORD is correct and that 2FA + App Passwords are enabled.", file=sys.stderr)
        sys.exit(1)
    except smtplib.SMTPException as e:
        print(f"ERROR: Failed to send email: {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Send morning baby tracker email")
    parser.add_argument("--subject", required=True, help="Email subject line")
    args = parser.parse_args()

    html_body = sys.stdin.read().strip()
    if not html_body:
        print("ERROR: Email body is empty. Pipe HTML content to stdin.", file=sys.stderr)
        sys.exit(1)

    send_email(args.subject, html_body)


if __name__ == "__main__":
    main()
