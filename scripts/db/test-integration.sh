#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

bash ./scripts/db/migrate.sh
set -a
# shellcheck disable=SC1091
source ./.env
set +a

psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f tests/sql/test_warehouse.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f tests/sql/test_dw_final.sql
