#!/bin/bash
set -e

export FLASK_APP=main:app

echo "==> Setting up database migrations..."

if [ ! -f /app/migrations/alembic.ini ]; then
    flask db init
fi

# Bring the database up to the latest migration first. This works for both a
# fresh database (applies the initial schema) and an existing one (applies any
# pending migrations), so a brand-new production DB is handled correctly.
flask db upgrade

if [ ! "$(ls -A /app/migrations/versions 2>/dev/null)" ]; then
    flask db migrate -m "Initial schema"
else
    if flask db migrate -m "Auto schema update" > /tmp/migrate.log 2>&1; then
        NEWEST=$(ls -t /app/migrations/versions/*.py 2>/dev/null | head -n1)
        if [ -n "$NEWEST" ] && ! grep -q "op\." "$NEWEST"; then
            echo "==> No schema changes detected; discarding empty migration."
            rm -f "$NEWEST"
        fi
    else
        echo "==> flask db migrate failed:"
        cat /tmp/migrate.log
        exit 1
    fi
fi

echo "==> Applying migrations..."
flask db upgrade

echo "==> Starting server..."
exec gunicorn --bind 0.0.0.0:5000 --workers 2 main:app