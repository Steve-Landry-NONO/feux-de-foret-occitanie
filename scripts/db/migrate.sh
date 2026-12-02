#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "\${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -f .env ]]; then
  echo "Fichier .env absent. Copier .env.example vers .env puis le renseigner." >&2
  exit 1
fi

set -a
# shellcheck disable=SC1091
source ./.env
set +a
: "\${DATABASE_URL:?DATABASE_URL doit être défini dans .env}"

command -v psql >/dev/null || { echo "psql est requis." >&2; exit 1; }

if command -v sha256sum >/dev/null; then
  hash_file() { sha256sum "$1" | awk '{print $1}'; }
else
  hash_file() { shasum -a 256 "$1" | awk '{print $1}'; }
fi

psql "$DATABASE_URL" -v ON_ERROR_STOP=1 <<'SQL'
CREATE SCHEMA IF NOT EXISTS infra;
CREATE TABLE IF NOT EXISTS infra.schema_migrations (
    version TEXT PRIMARY KEY,
    checksum CHAR(64) NOT NULL,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
SQL

shopt -s nullglob
migrations=(database/migrations/*.sql)
(("\${#migrations[@]}" > 0)) || { echo "Aucune migration trouvée." >&2; exit 1; }

for file in "\${migrations[@]}"; do
  version="$(basename "$file")"
  checksum="$(hash_file "$file")"
  applied="$(psql "$DATABASE_URL" -At -v ON_ERROR_STOP=1 \
    -c "SELECT rtrim(checksum) FROM infra.schema_migrations WHERE version = '$version'")"

  if [[ -n "$applied" ]]; then
    if [[ "$applied" != "$checksum" ]]; then
      echo "Migration déjà appliquée mais checksum différent : $version" >&2
      exit 1
    fi
    echo "Déjà appliquée : $version"
    continue
  fi

  echo "Application : $version"
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 \
    -v migration_version="$version" \
    -v migration_checksum="$checksum" <<SQL
BEGIN;
\\i $file
INSERT INTO infra.schema_migrations (version, checksum)
VALUES (:'migration_version', :'migration_checksum');
COMMIT;
SQL
done

echo "Migrations terminées."
