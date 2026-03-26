#!/usr/bin/env python3
"""Read feedback emails from francisvac@gmail.com via Gmail IMAP.

Outputs a JSON array of feedback emails to stdout. Each item contains:
  - subject: email subject
  - date: RFC 2822 date string
  - body: plain text body

Usage:
    python scripts/read_feedback.py                   # last 1 day (default)
    python scripts/read_feedback.py --days 2          # last 2 days
    python scripts/read_feedback.py --days 7          # last 7 days

Environment variables (loaded from ~/.env by the caller):
    GMAIL_APP_PASSWORD      — App password for the receiving account
    GMAIL_SENDER            — fvachaparambil@gmail.com (the IMAP account to log into)
    GMAIL_FEEDBACK_SENDER   — francisvac@gmail.com (who sends feedback)
"""
import argparse
import email
import email.message
import imaplib
import json
import os
import sys
from datetime import datetime, timedelta
from email.header import decode_header


def decode_str(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def get_plain_text(msg: email.message.Message) -> str:
    """Extract plain text from email, preferring text/plain over text/html."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                charset = part.get_content_charset() or "utf-8"
                return payload.decode(charset, errors="replace").strip()
        # Fall back to text/html if no plain text found
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True)
                charset = part.get_content_charset() or "utf-8"
                return payload.decode(charset, errors="replace").strip()
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            return payload.decode(charset, errors="replace").strip()
    return ""


def read_feedback_emails(days_back: int = 1) -> list[dict]:
    imap_host = "imap.gmail.com"
    username = os.environ.get("GMAIL_SENDER", "fvachaparambil@gmail.com")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    feedback_sender = os.environ.get("GMAIL_FEEDBACK_SENDER", "francisvac@gmail.com")

    if not app_password:
        print("ERROR: GMAIL_APP_PASSWORD environment variable is not set.", file=sys.stderr)
        print("Run 'source ~/.env' before calling this script.", file=sys.stderr)
        sys.exit(1)

    since_date = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")

    try:
        with imaplib.IMAP4_SSL(imap_host) as mail:
            mail.login(username, app_password)
            mail.select("INBOX")

            # Search for emails from the feedback sender since the cutoff date
            search_criteria = f'(SINCE {since_date} FROM "{feedback_sender}")'
            _, message_numbers = mail.search(None, search_criteria)

            if not message_numbers[0]:
                return []

            feedbacks = []
            for num in message_numbers[0].split():
                _, msg_data = mail.fetch(num, "(RFC822)")
                if not msg_data or not msg_data[0]:
                    continue

                raw_msg = msg_data[0][1]
                msg = email.message_from_bytes(raw_msg)

                # Decode subject
                raw_subject = msg.get("Subject", "")
                subject_parts = decode_header(raw_subject)
                subject = ""
                for part, charset in subject_parts:
                    if isinstance(part, bytes):
                        subject += part.decode(charset or "utf-8", errors="replace")
                    else:
                        subject += part

                feedbacks.append({
                    "subject": subject.strip(),
                    "date": msg.get("Date", ""),
                    "body": get_plain_text(msg),
                })

            return feedbacks

    except imaplib.IMAP4.error as e:
        print(f"ERROR: IMAP error: {e}", file=sys.stderr)
        print("Check that IMAP is enabled in Gmail settings and the app password is correct.", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read feedback emails from Gmail")
    parser.add_argument("--days", type=int, default=1, help="How many days back to search (default: 1)")
    args = parser.parse_args()

    feedbacks = read_feedback_emails(days_back=args.days)
    print(json.dumps(feedbacks, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
