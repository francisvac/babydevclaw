# Jiggy Baby Tracker — Zeroclaw Project

This project runs a daily baby development routine for Jiggy (born 2026-03-17) on the zeroclaw instance at `agent1@10.0.0.231`. It sends a morning activity email and processes feedback emails throughout the day.

---

## What This Does

1. **Every morning at 6am** — Reads `data/baby-memory.json`, incorporates any feedback emails from the previous day, generates personalized activity recommendations for Jiggy's developmental stage, and sends a morning email to `francisvac@gmail.com` from `fvachaparambil@gmail.com`.

2. **Feedback loop** — Francis sends feedback (what worked, what didn't, milestones, questions) in one or more emails from `francisvac@gmail.com` to `fvachaparambil@gmail.com` during the day. The agent reads these emails before generating the next morning's recommendations.

---

## File Layout

```
CLAUDE.md                           ← This file (project briefing)
data/baby-memory.json               ← Persistent baby data (updated by agent)
data/journal/YYYY-MM-DD.md          ← Daily journal entries (keepsakes)
scripts/send_email.py               ← Sends email via Gmail SMTP
scripts/read_feedback.py            ← Reads feedback emails via Gmail IMAP
scripts/requirements.txt            ← Python dependencies
references/developmental-guide.md   ← Age-appropriate activity reference
references/email-setup.md           ← Gmail credential setup instructions
.claude/skills/baby-morning-email/  ← Morning email skill
.claude/skills/baby-feedback-reader/← Feedback processing skill
.claude/skills/deploy/              ← Deploy to agent1@10.0.0.231 skill
```

**On the remote server**, the repo is cloned to `~/babydevclaw`. All paths are relative to that directory.

---

## Email Configuration

Credentials live in `~/.env` on the remote server (NOT in the repo). Load them before running scripts:

```bash
source ~/.env
# GMAIL_APP_PASSWORD  — App password for fvachaparambil@gmail.com
# GMAIL_SENDER        — fvachaparambil@gmail.com (sender)
# GMAIL_RECIPIENT     — francisvac@gmail.com (morning email recipient)
# GMAIL_FEEDBACK_SENDER — francisvac@gmail.com (feedback email sender)
# BABY_DATA_DIR       — ~/babydevclaw/data (where baby-memory.json lives)
```

See `references/email-setup.md` for how to create a Gmail App Password.

---

## Cron Schedule (on remote server)

The zeroclaw cron sends messages to the agent:

| Schedule | Message |
|----------|---------|
| `0 6 * * *` (6am) | Morning baby tracker |

Set up with: `zeroclaw cron add '0 6 * * *' 'Morning baby tracker' --tz America/New_York`

Adjust `--tz` to the appropriate timezone.

---

## Active Skills

Use these skills when working on this project:

- **`baby-morning-email`** — Run the full morning routine (check feedback + generate + send email)
- **`baby-feedback-reader`** — Read and process feedback emails (updates baby-memory.json)
- **`deploy`** — Deploy local changes to agent1@10.0.0.231

---

## Baby Profile

- **Name:** Jiggy
- **Date of birth:** 2026-03-17
- **Birth weight:** 3.9 kg (~8.6 lbs)
- **Age at project start:** 8 days

---

## Key Principles

- **Always read `data/baby-memory.json` first** before generating any recommendations
- **Always process feedback before generating recommendations** — the feedback loop is what makes this system valuable
- **Respect developmental stage** — recommendations must be age-appropriate (use `references/developmental-guide.md`)
- **The tone of emails should be warm, practical, and encouraging** — Francis is a new parent who is sleep-deprived and loves Jiggy deeply
- **If health concerns come up in feedback** — note them but defer to the pediatrician; never diagnose
