#!/bin/zsh

PROJECT_DIR="/Users/alperturker/mailai-recruiter-assistant"

cd "$PROJECT_DIR" || exit 1

set -a
source "$PROJECT_DIR/.env"
set +a

exec "$PROJECT_DIR/.venv/bin/uvicorn" \
    app:app \
    --host 127.0.0.1 \
    --port 8000
