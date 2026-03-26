#!/usr/bin/env bash
# setup.sh — Initial setup for baby-tracker on agent1@10.0.0.231
# Run this once after cloning the repo on the remote server.
# Usage: bash setup.sh

set -euo pipefail

REMOTE="agent1@10.0.0.231"
REPO_NAME="babydevclaw"

echo "=== Baby Tracker Remote Setup ==="
echo "Target: $REMOTE"
echo ""

# Check SSH connectivity
if ! ssh -o ConnectTimeout=5 "$REMOTE" "echo 'SSH OK'" 2>/dev/null; then
    echo "ERROR: Cannot reach $REMOTE via SSH. Check VPN/network and try again."
    exit 1
fi

# Clone repo if not already there
REPO_URL=$(git remote get-url origin 2>/dev/null || echo "")
if [ -z "$REPO_URL" ]; then
    echo "ERROR: No git remote 'origin' found. Push this repo to GitHub first, then re-run."
    exit 1
fi

echo "Checking if repo exists on remote..."
if ssh "$REMOTE" "test -d ~/$REPO_NAME/.git"; then
    echo "  Repo already cloned — pulling latest..."
    ssh "$REMOTE" "cd ~/$REPO_NAME && git pull"
else
    echo "  Cloning $REPO_URL to ~/$REPO_NAME..."
    ssh "$REMOTE" "git clone $REPO_URL ~/$REPO_NAME"
fi

# Install Python dependencies (all stdlib — nothing to install, but keeps the step consistent)
echo ""
echo "Installing Python dependencies..."
ssh "$REMOTE" "cd ~/$REPO_NAME && python3 -m pip install -r scripts/requirements.txt 2>&1 | tail -5"

# Check credentials
echo ""
echo "Checking credentials..."
if ssh "$REMOTE" "test -f ~/.env"; then
    echo "  ~/.env found"
else
    echo "  WARNING: ~/.env not found on $REMOTE"
    echo ""
    echo "  Create it manually:"
    echo "    ssh $REMOTE"
    echo "    cat > ~/.env << 'EOF'"
    echo "    export GMAIL_APP_PASSWORD=\"xxxx xxxx xxxx xxxx\""
    echo "    export GMAIL_SENDER=\"fvachaparambil@gmail.com\""
    echo "    export GMAIL_RECIPIENT=\"francisvac@gmail.com\""
    echo "    export GMAIL_FEEDBACK_SENDER=\"francisvac@gmail.com\""
    echo "    export BABY_DATA_DIR=\"\$HOME/$REPO_NAME/data\""
    echo "    EOF"
    echo "    chmod 600 ~/.env"
    echo ""
    echo "  See references/email-setup.md for full instructions."
fi

# Set up zeroclaw cron
echo ""
echo "Setting up zeroclaw cron job..."
EXISTING_CRON=$(ssh "$REMOTE" "zeroclaw cron list 2>/dev/null || echo 'ERROR'" || echo "ERROR")

if echo "$EXISTING_CRON" | grep -qi "morning baby tracker"; then
    echo "  Morning cron job already exists — skipping"
else
    echo ""
    echo "  What timezone is the 6am morning email for?"
    echo "  Examples: America/New_York, America/Chicago, America/Los_Angeles, America/Toronto"
    read -r -p "  Enter timezone [America/New_York]: " TZ_INPUT
    TIMEZONE="${TZ_INPUT:-America/New_York}"

    echo "  Adding cron: '0 6 * * *' in $TIMEZONE..."
    if ssh "$REMOTE" "zeroclaw cron add '0 6 * * *' 'Morning baby tracker' --tz '$TIMEZONE'"; then
        echo "  Cron job added successfully"
    else
        echo "  WARNING: Failed to add cron job. You may need to add it manually:"
        echo "    ssh $REMOTE"
        echo "    zeroclaw cron add '0 6 * * *' 'Morning baby tracker' --tz '$TIMEZONE'"
    fi
fi

echo ""
echo "=== Setup complete ==="
echo ""
echo "Next steps:"
echo "  1. If ~/.env was missing, create it now (see above)"
echo "  2. Test email sending:"
echo "     ssh $REMOTE 'cd ~/$REPO_NAME && source ~/.env && echo \"<p>Test</p>\" | python3 scripts/send_email.py --subject \"Baby Tracker Test\"'"
echo "  3. Test feedback reading:"
echo "     ssh $REMOTE 'cd ~/$REPO_NAME && source ~/.env && python3 scripts/read_feedback.py --days 7'"
echo "  4. Check cron jobs:"
echo "     ssh $REMOTE 'zeroclaw cron list'"
echo ""
echo "The morning email will be sent automatically at 6am."
echo "See references/email-setup.md if you need to configure Gmail credentials."
