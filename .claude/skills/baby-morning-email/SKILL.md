---
name: baby-morning-email
description: "Run the morning baby tracker routine for Jiggy. Use this skill whenever the zeroclaw cron fires with 'Morning baby tracker', or whenever the user wants to: send Jiggy's morning email, generate today's baby activity recommendations, run the morning routine, or send the daily baby plan. This skill checks feedback emails from the previous day, generates personalized activity recommendations, sends a morning HTML email to francisvac@gmail.com, and updates data/baby-memory.json."
---

# Morning Baby Tracker Routine

Run this every morning at 6am. Follow all phases in order.

---

## Phase 1: Load environment and data

```bash
source ~/.env
```

Read `~/babydevclaw/data/baby-memory.json`. This file contains:
- `baby` — profile (name, date of birth, birth weight)
- `daily_logs` — history of previous days
- `patterns` — accumulated knowledge about what works

Calculate today's date and Jiggy's exact age:
- `age_days = (today - 2026-03-17).days`
- Express as "X weeks and Y days old" if over 7 days

---

## Phase 2: Check for unprocessed feedback emails

Run the feedback reader to pick up any emails from `francisvac@gmail.com` sent **yesterday**:

```bash
cd ~/babydevclaw && source ~/.env && python scripts/read_feedback.py --days 1
```

The script outputs a JSON array of feedback emails. If feedback exists:
1. Parse each email for:
   - Activities that went well or poorly
   - Sleep and feeding observations
   - Milestones or notable moments
   - Questions or things the parent wants to try
2. Incorporate this into today's recommendations (see Phase 3)
3. Update `data/baby-memory.json`:
   - Find the most recent `daily_logs` entry and add/merge `parent_feedback`
   - Update `patterns` based on the new feedback
   - Write the updated JSON back to `data/baby-memory.json`

If no feedback emails are found, proceed with what's already in `baby-memory.json`.

---

## Phase 3: Generate today's activity recommendations

Using the baby's current age, the accumulated patterns, and any fresh feedback from Phase 2, generate **5-6 activity recommendations** for today.

Read `~/babydevclaw/references/developmental-guide.md` for age-appropriate activities.

Each recommendation must include:
- **Name** — short, memorable title
- **Domain** — e.g., `motor/visual`, `sensory/bonding`, `language/cognitive`
- **What to do** — 2-3 clear sentences a tired parent can follow
- **Why it matters** — brief developmental rationale
- **Signs it's working** — what to look for
- **Adaptation tip** — what to do if baby isn't into it

Principles:
- Build on what feedback says is working (e.g., if tummy time was great, suggest a progression)
- Mix developmental domains — don't cluster 5 motor activities
- Be realistic for Jiggy's age (currently newborn — activities are gentle sensory exposure, bonding, physical support)
- Factor in known patterns (temperature-sensitive sleep, gas after feeds, tracking emerging)

---

## Phase 4: Compose the morning email

Compose a warm, practical HTML email. Subject: `Good morning — Jiggy Day {age_days}: {today_date}`

Use this structure:

```html
<!DOCTYPE html>
<html>
<head>
  <style>
    body { font-family: Georgia, serif; max-width: 600px; margin: 0 auto; color: #333; }
    h1 { color: #4a7c59; font-size: 1.4em; }
    h2 { color: #6b5b45; font-size: 1.1em; border-bottom: 1px solid #e0d5c5; padding-bottom: 4px; }
    .activity { background: #faf8f5; border-left: 3px solid #4a7c59; padding: 10px 14px; margin: 10px 0; border-radius: 0 6px 6px 0; }
    .activity-title { font-weight: bold; color: #4a7c59; }
    .domain { font-size: 0.8em; color: #888; text-transform: uppercase; letter-spacing: 1px; }
    .reminder { background: #fff8e7; border-left: 3px solid #f0a500; padding: 8px 14px; margin: 8px 0; border-radius: 0 6px 6px 0; font-size: 0.9em; }
    .footer { font-size: 0.85em; color: #999; margin-top: 24px; padding-top: 12px; border-top: 1px solid #e0d5c5; }
  </style>
</head>
<body>
  <h1>Good morning! Jiggy — Day {age_days}</h1>
  <p><em>{day_of_week}, {full_date} &mdash; {age_weeks} weeks and {age_remainder_days} days old</em></p>

  <!-- If feedback was received yesterday, include a brief recap -->
  <h2>Yesterday's recap</h2>
  <p>{brief_feedback_summary_or_"No feedback received yesterday — starting fresh."}</p>

  <h2>Today's plan</h2>
  <!-- One .activity block per recommendation -->
  <div class="activity">
    <div class="domain">{domain}</div>
    <div class="activity-title">{activity_name}</div>
    <p>{what_to_do}</p>
    <p><strong>Why:</strong> {why_it_matters}</p>
    <p><strong>Signs it's working:</strong> {signs}</p>
    <p><em>If baby isn't into it: {adaptation_tip}</em></p>
  </div>

  <!-- Reminders based on known patterns -->
  <h2>Reminders</h2>
  <div class="reminder">{feeding_reminder_e.g._extra_burping_vitamin_D}</div>
  <div class="reminder">{sleep_reminder_e.g._temperature_preference}</div>

  <div class="footer">
    <p>Reply to this email with how things go today — what worked, what didn't, any milestones or questions. Your feedback shapes tomorrow's plan.</p>
    <p><em>"You are your baby's favorite toy."</em></p>
  </div>
</body>
</html>
```

Fill in all template placeholders with real content. Do NOT send a template with unfilled `{placeholders}`.

---

## Phase 5: Send the email

```bash
cd ~/babydevclaw && source ~/.env && python scripts/send_email.py --subject "Good morning — Jiggy Day {age_days}: {today_date}" <<'EOF'
{the HTML email content}
EOF
```

Confirm the script exits successfully (exit code 0). If it fails, report the error — do not retry silently.

---

## Phase 6: Update baby-memory.json

Update `data/baby-memory.json` with today's log entry:

```json
{
  "date": "YYYY-MM-DD",
  "age_days": N,
  "feeding": "From patterns or feedback",
  "sleep": "From patterns or feedback",
  "activities_done": [],
  "milestones": [],
  "health_notes": "",
  "parent_feedback": {},
  "recommended_activities": [
    {"name": "...", "domain": "...", "description": "..."}
  ],
  "weight_kg": null,
  "length_cm": null
}
```

Only add a new entry if today doesn't already have one (don't duplicate). Keep up to 30 daily logs; summarize older entries into `patterns`.

Write the updated JSON back:
```bash
# Read the current file, modify in Python or via the agent's write tool, save back
```

---

## Phase 7: Write the journal entry

Save a beautifully formatted markdown file to `~/babydevclaw/data/journal/YYYY-MM-DD.md`:

```markdown
# Jiggy's Day — {full_date}

**Day {age_days} — {age_weeks} weeks and {age_remainder_days} days old**

---

## Today's Snapshot
{2-3 sentences capturing the mood of the day based on known patterns and what's known so far}

## Yesterday's Feedback
{Brief summary of feedback received, or "No feedback yet for yesterday."}

## Today's Plan
{Numbered list of recommended activities with brief descriptions}

## Reminders
- {feeding_note}
- {sleep_note}
- {any_other_patterns}

---
*Reply to today's morning email with how things went.*
```

---

## Reporting

After completing all phases, output a brief summary:
```
Morning routine complete
  Date:       YYYY-MM-DD
  Jiggy age:  Day N (X weeks, Y days)
  Feedback:   N email(s) processed / No feedback found
  Email:      Sent to francisvac@gmail.com
  Journal:    data/journal/YYYY-MM-DD.md written
```

If any phase fails, report exactly which phase failed and what the error was.
