---
name: deploy
description: "Deploy local changes to the remote zeroclaw instance. Use this skill whenever the user wants to deploy, push, ship, sync, or update the remote server — even if they say things like 'push this out', 'deploy my changes', 'ship it', 'get this on the server', 'update the agent', or 'apply changes to prod'. This skill handles: commit guard, git push, remote git pull, pip install, and zeroclaw cron setup on agent1@10.0.0.231."
---

# Deploy Skill — Baby Tracker Project

Deploy local changes to the zeroclaw instance on `agent1@10.0.0.231`. Run each phase in order and stop on failure.

---

## Phase 1: Pre-flight checks

```bash
# Are there uncommitted changes?
git status --short

# Is the branch up to date with remote?
git rev-parse --abbrev-ref --symbolic-full-name @{u} 2>/dev/null && git log @{u}..HEAD --oneline
```

If there are **uncommitted changes**, stop and tell the user. Do not auto-commit.

If the branch has **no upstream**, the push step needs `-u origin <branch>`.

---

## Phase 2: Push to git

```bash
git push
# or if no upstream:
git push -u origin $(git branch --show-current)
```

If push fails (remote ahead), surface the error and stop. Do not force-push.

---

## Phase 3: Pull on the remote

```bash
ssh agent1@10.0.0.231 "cd babydevclaw && git pull"
```

If `git pull` reports conflicts or errors, surface the full output and stop.

---

## Phase 4: Install Python dependencies on the remote

```bash
ssh agent1@10.0.0.231 "cd babydevclaw && pip install -r scripts/requirements.txt"
```

If pip is not found, try:
```bash
ssh agent1@10.0.0.231 "cd babydevclaw && python3 -m pip install -r scripts/requirements.txt"
```

---

## Phase 5: Verify zeroclaw cron is set up

Check whether the morning cron job exists:

```bash
ssh agent1@10.0.0.231 "zeroclaw cron list"
```

Look for a job containing "Morning baby tracker" or similar. If it **does not exist**, add it:

```bash
ssh agent1@10.0.0.231 "zeroclaw cron add '0 6 * * *' 'Morning baby tracker' --tz America/New_York"
```

Ask the user to confirm the timezone before adding the cron — the default is `America/New_York` but they may want to change it.

If it **already exists**, skip this step and note it in the report.

---

## Phase 6: Verify credentials on the remote

Check that `~/.env` exists on the remote:

```bash
ssh agent1@10.0.0.231 "test -f ~/.env && echo 'exists' || echo 'MISSING'"
```

If **missing**, warn the user:
```
WARNING: ~/.env not found on agent1@10.0.0.231
The morning email will fail until credentials are configured.
See references/email-setup.md for instructions.
```

Do NOT create or fill in credentials automatically — these are sensitive.

---

## Reporting

After completing all phases:
```
Deploy complete
  Branch:       <branch-name>
  Commit:       <short-sha> <commit-title>
  Remote:       agent1@10.0.0.231
  Dependencies: pip install OK
  Cron:         [added / already exists]
  Credentials:  [~/.env found / MISSING — see email-setup.md]
```

---

## Edge Cases

- **Nothing to push** (remote already up to date): skip Phase 2, continue from Phase 3.
- **SSH unreachable**: report the connection error. Suggest the user check VPN/network to 10.0.0.231.
- **zeroclaw not found**: try `~/.cargo/bin/zeroclaw` or `./target/release/zeroclaw` on the remote.
- **Python not in PATH for non-interactive SSH**: try `ssh agent1@10.0.0.231 "cd babydevclaw && python3 -m pip ..."`.
