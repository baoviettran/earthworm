#!/usr/bin/env bash
# Creates deploy/.env with random passwords. Safe to rerun: an existing .env is kept.
set -euo pipefail
cd "$(dirname "$0")"

if [[ -f .env ]]; then
  echo ".env already exists, leaving it untouched"
  exit 0
fi

rand() { openssl rand -hex 24; }
seeded_secret=$(grep '^LOGTO_CLIENT_SECRET=' ../apps/api/.env.example | cut -d= -f2- | tr -d '"')

sed -e "s/^PG_PASSWORD=.*/PG_PASSWORD=$(rand)/" \
    -e "s/^LOGTO_PG_PASSWORD=.*/LOGTO_PG_PASSWORD=$(rand)/" \
    -e "s/^API_SECRET=.*/API_SECRET=$(rand)/" \
    .env.example > .env
echo "SEEDED_M2M_SECRET=$seeded_secret" >> .env
chmod 600 .env
echo "wrote deploy/.env"
