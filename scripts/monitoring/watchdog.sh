#!/bin/bash
# Watchdog script for overnight experiment
# Monitors heartbeat and spawns new Claude if stuck

HEARTBEAT_FILE="/tmp/claude_heartbeat"
TIMEOUT_SECONDS=7200  # 2 hours
CHECK_INTERVAL=60     # Check every minute
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "[$(date)] Watchdog started. Monitoring $HEARTBEAT_FILE"
echo "[$(date)] Timeout: ${TIMEOUT_SECONDS}s (2 hours)"

# Create initial heartbeat
touch "$HEARTBEAT_FILE"

while true; do
    sleep $CHECK_INTERVAL

    if [[ -f "$HEARTBEAT_FILE" ]]; then
        age=$(($(date +%s) - $(stat -c %Y "$HEARTBEAT_FILE")))
        age_minutes=$((age / 60))

        if [[ $age -gt $TIMEOUT_SECONDS ]]; then
            echo ""
            echo "=============================================="
            echo "[$(date)] ALERT: Claude stuck for ${age_minutes} minutes!"
            echo "=============================================="
            echo ""
            echo "Spawning new Claude session..."

            # Log to VLT
            cd "$PROJECT_DIR"
            vlt thread push overnight-stage2-overfit "WATCHDOG: Heartbeat stale for ${age_minutes}min, spawning new session"

            # Spawn new Claude session
            cd "$PROJECT_DIR"
            claude --resume -p "RECOVERY: Read $PROJECT_DIR/OVERNIGHT_EXPERIMENT.md - the previous session got stuck. Check 'vlt thread read overnight-stage2-overfit' for current state and continue the experiment. Touch /tmp/claude_heartbeat immediately to reset watchdog."

            # Reset heartbeat after spawn
            touch "$HEARTBEAT_FILE"
            echo "[$(date)] New session spawned, heartbeat reset"
        else
            # Status update every 10 minutes
            if [[ $((age_minutes % 10)) -eq 0 ]] && [[ $age_minutes -gt 0 ]]; then
                echo "[$(date)] Heartbeat age: ${age_minutes}min (OK)"
            fi
        fi
    else
        echo "[$(date)] WARNING: Heartbeat file missing, creating..."
        touch "$HEARTBEAT_FILE"
    fi
done
