#!/usr/bin/env bash
set -euo pipefail

API_URL="${API_URL:-http://localhost/api/v1/health}"

printf "Checking API health... "
if curl -fsS "${API_URL}" > /dev/null; then
  echo "OK"
else
  echo "FAILED"
  exit 1
fi

printf "Checking PostgreSQL health... "
if docker compose -f docker-compose.prod.yml exec -T postgres pg_isready -U "${POSTGRES_USER:-gsai}" -d "${POSTGRES_DB:-gsai}" > /dev/null; then
  echo "OK"
else
  echo "FAILED"
  exit 1
fi

echo "All critical services are healthy."
