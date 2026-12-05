#!/usr/bin/env bash
# Render build step: install, create the schema, collect static files, migrate.
set -o errexit

pip install -r requirements-prod.txt

python - <<'PY'
import os
import psycopg

schema = os.environ.get("DB_SCHEMA", "kanban")
with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
    conn.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}"')
PY

python manage.py collectstatic --no-input
python manage.py migrate --no-input
