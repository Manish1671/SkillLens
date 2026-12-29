#!/bin/sh
set -eu

echo "SkillLens start: checking environment"

if [ -z "${DATABASE_URL:-}" ]; then
  echo "FATAL: DATABASE_URL is missing. Add it in Render → Environment."
  exit 1
fi

key="${JWT_SECRET_KEY:-}"
if [ "${#key}" -lt 32 ]; then
  echo "FATAL: JWT_SECRET_KEY must be at least 32 characters. Add it in Render → Environment."
  exit 1
fi

cd /app/backend
echo "Running migrations"
python -m alembic upgrade head
echo "Updating content (learner data is kept)"
python -m app.seed.bootstrap

echo "Starting API on 127.0.0.1:8000"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "Waiting for API health"
i=0
until curl -sf http://127.0.0.1:8000/api/health >/dev/null; do
  if ! kill -0 "$API_PID" 2>/dev/null; then
    echo "FATAL: API stopped while starting. The reason is above."
    exit 1
  fi
  i=$((i + 1))
  # A free instance has a small share of a CPU, so a cold start can take a minute or more.
  if [ "$i" -ge 180 ]; then
    echo "FATAL: API did not become healthy"
    exit 1
  fi
  sleep 1
done

if [ -f /app/web/server.js ]; then
  cd /app/web
elif [ -f /app/web/frontend/server.js ]; then
  cd /app/web/frontend
else
  echo "FATAL: Next.js server.js not found"
  ls -la /app/web || true
  exit 1
fi

export HOSTNAME=0.0.0.0
export PORT="${PORT:-7860}"
echo "Starting web on port ${PORT}"
exec node server.js
