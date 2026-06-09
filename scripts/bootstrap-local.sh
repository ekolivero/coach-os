#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Edit HERMES_API_SERVER_KEY and WEBUI_SECRET_KEY before running again."
  exit 1
fi

if grep -q "change-me-at-least-8-chars\\|change-me-too" .env; then
  echo "Set real secrets in .env first. Example: openssl rand -hex 32"
  exit 1
fi

mkdir -p .data/hermes .data/open-webui workspace/uploads skills

if [ ! -f .data/hermes/config.yaml ]; then
  cp hermes/config.yaml .data/hermes/config.yaml
fi

if [ ! -f .data/hermes/SOUL.md ]; then
  cp hermes/SOUL.md .data/hermes/SOUL.md
fi

docker compose up -d --build

echo "Open WebUI: http://localhost:${OPEN_WEBUI_PORT:-3000}"
echo "Hermes API: http://localhost:${HERMES_API_PORT:-8642}/health"
echo "Hermes dashboard: http://localhost:${HERMES_DASHBOARD_PORT:-9119}"
