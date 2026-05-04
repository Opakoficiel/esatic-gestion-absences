#!/bin/bash

export FLASK_APP=run.py

echo "=== ESATIC Backend Starting ==="

# Wait for DB
echo "[1/4] Attente PostgreSQL..."
MAX_RETRIES=30
COUNT=0
until python -c "
import psycopg2, os, sys
try:
    psycopg2.connect(os.environ.get('DATABASE_URL','postgresql://esatic:esatic_pass@db:5432/esatic_absences'))
    sys.exit(0)
except Exception as e:
    print(f'DB not ready: {e}')
    sys.exit(1)
" 2>&1; do
  COUNT=$((COUNT+1))
  if [ $COUNT -ge $MAX_RETRIES ]; then
    echo "FATAL: DB unreachable after $MAX_RETRIES attempts"
    exit 1
  fi
  echo "   Tentative $COUNT/$MAX_RETRIES... retry in 2s"
  sleep 2
done
echo "[1/4] PostgreSQL OK"

# Migrations
echo "[2/4] Migrations..."
if [ ! -d "migrations" ]; then
    echo "   flask db init..."
    flask db init
    if [ $? -ne 0 ]; then echo "WARN: flask db init failed"; fi
fi

if [ -z "$(ls -A migrations/versions/ 2>/dev/null)" ]; then
    echo "   flask db migrate..."
    flask db migrate -m "initial_schema"
    if [ $? -ne 0 ]; then echo "WARN: flask db migrate failed"; fi
fi

flask db upgrade
if [ $? -ne 0 ]; then
    echo "WARN: flask db upgrade failed - trying direct table creation"
    python -c "
from run import app
from app.extensions import db
with app.app_context():
    db.create_all()
    print('Tables created via db.create_all()')
"
fi
echo "[2/4] Migrations OK"

# Seed
echo "[3/4] Seed..."
python seed.py
if [ $? -eq 0 ]; then
    echo "[3/4] Seed OK"
else
    echo "[3/4] Seed skipped (deja effectue ou erreur)"
fi

# Start
echo "[4/4] Demarrage Gunicorn..."
exec gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 --log-level info "run:app"
