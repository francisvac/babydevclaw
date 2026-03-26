---
name: baby-feedback-reader
description: "Read and process feedback emails from francisvac@gmail.com and update baby-memory.json. Use this skill whenever the user wants to: process feedback emails, update the baby tracker with new feedback, incorporate parent observations into the baby's memory, check for feedback emails, or when the morning routine needs to process yesterday's feedback. Trigger on phrases like 'check feedback', 'process emails', 'update baby memory from emails', or 'did Francis send any feedback'."
---

# Baby Feedback Reader

Read feedback emails from `francisvac@gmail.com` sent to `fvachaparambil@gmail.com` and incorporate them into `data/baby-memory.json`. Francis may send one email or several emails during the day — collect all of them.

---

## Phase 1: Load environment

```bash
source ~/.env
```

---

## Phase 2: Fetch feedback emails

```bash
cd ~/babydevclaw && source ~/.env && python scripts/read_feedback.py --days 1
```

This outputs a JSON array. Each item has:
```json
{
  "subject": "Email subject",
  "date": "RFC 2822 date string",
  "body": "Plain text email body"
}
```

If the output is `[]` (empty array) — there are no new feedback emails. Report this and stop.

If `--days 1` misses emails (e.g. feedback from 2 days ago), re-run with `--days 2`.

---

## Phase 3: Parse the feedback

For each email body, extract:

**Activity feedback:**
- Which activities were tried and how baby responded
- What worked well (baby was engaged, happy, calm)
- What didn't work (baby was fussy, disinterested, or it was difficult)
- Any adaptations that helped

**Development observations:**
- New milestones reached ("he smiled at me!", "she lifted her head!")
- "Almost" milestones — things baby tried but hasn't quite done yet
- Behavioral changes (longer wake windows, different feeding patterns, etc.)

**Health notes:**
- Feeding changes or challenges
- Sleep quality or patterns
- Any physical observations (weight check, health concern)
- Vitamin/medicine notes

**Parent reflections:**
- What was challenging
- What they want to try next
- Questions they have (don't answer medical questions — note them)
- Energy level hints (rough night → suggest easier activities next day)

---

## Phase 4: Update baby-memory.json

Read `~/babydevclaw/data/baby-memory.json`.

1. **Find the most recent daily log entry** (by date). If today's entry doesn't exist yet, find yesterday's.

2. **Merge feedback into the log entry:**
   ```json
   "parent_feedback": {
     "went_well": "Summary of things that worked",
     "challenges": "Summary of difficulties",
     "want_to_try": "Things parent mentioned trying",
     "milestones_noted": ["list of milestones mentioned"],
     "health_notes_from_feedback": "Any health observations"
   }
   ```

3. **Update `activities_done`** based on what was mentioned:
   ```json
   "activities_done": [
     {"name": "activity name", "response": "how baby responded", "notes": "any additional notes"}
   ]
   ```

4. **Update `patterns`** if the feedback reveals consistent trends:
   - If something worked well 2+ times → add to `activities_that_work_well`
   - If something consistently doesn't work → add to `activities_to_avoid_or_modify`
   - Update `sleep_tendencies` if new sleep information was shared
   - Update `feeding_notes` if new feeding information was shared

5. **Write the updated JSON back to `data/baby-memory.json`**

---

## Phase 5: Handle multiple emails

If there were multiple feedback emails from the same day, merge them all into a single coherent update. Don't overwrite — combine.

For example, if Francis sent:
- 10am email: "tummy time went great, he was so alert"
- 3pm email: "rough afternoon nap, seemed too warm"
- 8pm email: "milestone! he tracked my finger for a full second"

Merge all three into one day's `parent_feedback`, capturing each observation.

---

## Reporting

After processing, output a summary:
```
Feedback processed
  Emails found:   N email(s) from francisvac@gmail.com
  Date range:     [date range of emails]
  Activities:     [list of activities mentioned]
  Milestones:     [any milestones noted]
  Patterns updated: [yes/no — what changed]
  Memory saved:   data/baby-memory.json updated
```

If no emails were found:
```
No feedback emails found from francisvac@gmail.com in the last {N} day(s).
```
