# Gmail Setup Guide

This project sends email from `fvachaparambil@gmail.com` to `francisvac@gmail.com` and reads feedback emails sent in the opposite direction. Both operations use Gmail App Passwords.

---

## Step 1: Enable 2-Factor Authentication on fvachaparambil@gmail.com

Gmail App Passwords require 2FA to be active.

1. Go to [myaccount.google.com/security](https://myaccount.google.com/security)
2. Sign in as `fvachaparambil@gmail.com`
3. Under "How you sign in to Google", enable 2-Step Verification if not already on

---

## Step 2: Create a Gmail App Password

1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Sign in as `fvachaparambil@gmail.com`
3. Under "Select app", choose "Mail"
4. Under "Select device", choose "Other" and enter "Baby Tracker"
5. Click Generate
6. Copy the 16-character app password (shown once — save it immediately)

This password is used for both SMTP (sending) and IMAP (receiving) access.

---

## Step 3: Enable IMAP on fvachaparambil@gmail.com

The feedback reader uses IMAP to read incoming emails.

1. Open Gmail as `fvachaparambil@gmail.com`
2. Go to Settings → See all settings → Forwarding and POP/IMAP
3. Under "IMAP access", select "Enable IMAP"
4. Save changes

---

## Step 4: Create ~/.env on the remote server

SSH into `agent1@10.0.0.231` and create `~/.env`:

```bash
ssh agent1@10.0.0.231
cat > ~/.env << 'EOF'
export GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
export GMAIL_SENDER="fvachaparambil@gmail.com"
export GMAIL_RECIPIENT="francisvac@gmail.com"
export GMAIL_FEEDBACK_SENDER="francisvac@gmail.com"
export BABY_DATA_DIR="$HOME/babydevclaw/data"
EOF
chmod 600 ~/.env
```

Replace `xxxx xxxx xxxx xxxx` with the 16-character App Password from Step 2 (spaces optional).

---

## Step 5: Test the setup

SSH into the remote server and test:

```bash
ssh agent1@10.0.0.231
source ~/.env
cd ~/babydevclaw

# Test reading feedback emails
python scripts/read_feedback.py --days 7

# Test sending an email
echo "<p>Test email from baby tracker</p>" | python scripts/send_email.py --subject "Baby Tracker Test"
```

If the test email arrives at `francisvac@gmail.com`, the setup is complete.

---

## Troubleshooting

**SMTPAuthenticationError** — The app password is wrong or IMAP/SMTP isn't enabled. Double-check Step 2.

**IMAP authentication failed** — Make sure IMAP is enabled (Step 3) and you're using the app password, not your regular Gmail password.

**"Less secure app access"** — You do NOT need to enable this. App Passwords bypass this requirement entirely.

**Emails going to spam** — Ask Francis to mark the first email as "Not spam" and add `fvachaparambil@gmail.com` to contacts. This trains Gmail's spam filter.

---

## Updating credentials

If you need to rotate the App Password:
1. Generate a new one at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. SSH into the remote: `ssh agent1@10.0.0.231`
3. Edit `~/.env` and update `GMAIL_APP_PASSWORD`
4. No restart needed — the scripts source ~/.env at runtime
