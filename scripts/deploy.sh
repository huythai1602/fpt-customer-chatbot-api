#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$HOME/fastapi-devops-pipeline"
BRANCH="main"
REPO_URL="${REPO_URL:-https://github.com/huythai1602/fpt-customer-chatbot-api.git}"

require_env() {
  local name="$1"
  if [ -z "${!name:-}" ]; then
    echo "Missing required environment variable: ${name}" >&2
    exit 1
  fi
}

require_env "DATABASE_URL"
require_env "AWS_ACCESS_KEY_ID"
require_env "AWS_SECRET_ACCESS_KEY"
require_env "AWS_REGION"
require_env "S3_BUCKET_NAME"

if [ ! -d "$APP_DIR/.git" ]; then
  rm -rf "$APP_DIR"
  git clone --branch "$BRANCH" "$REPO_URL" "$APP_DIR"
fi

cd "$APP_DIR"
git fetch origin "$BRANCH"
git reset --hard "origin/$BRANCH"

if [ -z "${SECRET_KEY:-}" ]; then
  if [ -f .env ] && grep -q '^SECRET_KEY=' .env; then
    SECRET_KEY="$(grep '^SECRET_KEY=' .env | tail -n 1 | cut -d '=' -f 2-)"
  else
    SECRET_KEY="$(python3 - <<'PY'
import secrets
print(secrets.token_urlsafe(48))
PY
)"
  fi
fi

cat > .env <<EOF
PROJECT_NAME=fpt-customer-chatbot-api
DATABASE_URL=${DATABASE_URL}
SECRET_KEY=${SECRET_KEY}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
AWS_REGION=${AWS_REGION}
AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
S3_BUCKET_NAME=${S3_BUCKET_NAME}
S3_UPLOAD_PREFIX=${S3_UPLOAD_PREFIX:-uploads}
AI_CORE_URL=${AI_CORE_URL:-http://localhost:8001}
EOF
chmod 600 .env

docker compose down --remove-orphans
docker compose up -d --build
docker ps

curl -f http://localhost:8000/health
echo "Deployment completed successfully."
