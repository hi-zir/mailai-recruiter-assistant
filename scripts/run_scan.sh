#!/bin/zsh

PROJECT_DIR="/Users/alperturker/mailai-recruiter-assistant"
LOG_FILE="$PROJECT_DIR/logs/scans.log"
CURL="/usr/bin/curl"
DATE="/bin/date"

cd "$PROJECT_DIR" || exit 1

HOUR="$($DATE +%H)"
MINUTE="$($DATE +%M)"

# The 8:00 AM scan checks a larger batch for overnight recruiter emails.
if [[ "$HOUR" == "08" && "$MINUTE" == "00" ]]; then
    MAX_RESULTS=50
else
    MAX_RESULTS=25
fi

echo "" >> "$LOG_FILE"
echo "===== $($DATE '+%Y-%m-%d %H:%M:%S') =====" >> "$LOG_FILE"

$CURL \
    --silent \
    --show-error \
    --max-time 600 \
    --request POST \
    "http://127.0.0.1:8000/scan?max_results=$MAX_RESULTS" \
    >> "$LOG_FILE" 2>&1

echo "" >> "$LOG_FILE"
