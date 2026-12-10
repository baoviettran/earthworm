#!/usr/bin/env bash
# First deployment on the server: Logto data, DB migrations and the course seed.
# Run from deploy/ after init-env.sh. Rerunning is refused once Logto data exists.
set -euo pipefail
cd "$(dirname "$0")"
dc() { docker compose "$@"; }

if [[ -d .volumes/logto_db ]]; then
  echo ".volumes/logto_db already exists; first-run has been done" >&2
  exit 1
fi

mkdir -p .volumes
unzip -q ../logto_db_init_data.zip -d .volumes/
rm -f .volumes/logto_db/postmaster.pid

# The seeded Logto database still carries upstream's published postgres password;
# set ours through the container's trusted local socket.
dc up -d logto-db
until dc exec -T logto-db pg_isready -U postgres >/dev/null 2>&1; do sleep 1; done
pw=$(grep '^LOGTO_PG_PASSWORD=' .env | cut -d= -f2-)
dc exec -T logto-db psql -q -U postgres -c "ALTER USER postgres PASSWORD '$pw';"

docker image inspect earthworm-api earthworm-web >/dev/null 2>&1 || dc build
dc up -d db redis logto
until curl -fsS -o /dev/null "http://127.0.0.1:$(grep '^LOGTO_PORT=' .env | cut -d= -f2-)/api/status"; do sleep 2; done

python3 logto_setup.py setup

dc run --rm --no-deps api sh -c 'cd /app && pnpm -F @earthworm/db init:ci && pnpm db:upload'
dc up -d
dc ps
