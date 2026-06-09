#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

HERMES_API_PORT="${HERMES_API_PORT:-8642}"
HERMES_API_SERVER_KEY="${HERMES_API_SERVER_KEY:-}"

if [ -z "$HERMES_API_SERVER_KEY" ]; then
  echo "HERMES_API_SERVER_KEY is not set."
  exit 1
fi

echo "Checking Hermes health..."
curl -fsS "http://127.0.0.1:${HERMES_API_PORT}/health"
echo

echo "Checking Hermes model listing..."
curl -fsS \
  -H "Authorization: Bearer ${HERMES_API_SERVER_KEY}" \
  "http://127.0.0.1:${HERMES_API_PORT}/v1/models"
echo

echo "Checking containers..."
docker compose ps
