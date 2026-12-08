#!/usr/bin/env bash
# Vérifie l'upgrade d'une base déjà migrée 001–019 contenant un FAILED invalide historique.
# La base de recette principale n'est jamais modifiée.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${DATABASE_URL:?DATABASE_URL doit pointer vers la base PostgreSQL de test}"
command -v psql >/dev/null || { echo "psql est requis." >&2; exit 1; }

UPGRADE_DB="feux_upgrade_019_020"
UPGRADE_URL="$(python -c 'import os; from urllib.parse import urlsplit,urlunsplit; u=urlsplit(os.environ["DATABASE_URL"]); print(urlunsplit((u.scheme,u.netloc,"/" + "feux_upgrade_019_020",u.query,u.fragment)))')"

cleanup() {
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $UPGRADE_DB WITH (FORCE)" >/dev/null
}
trap cleanup EXIT

psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $UPGRADE_DB WITH (FORCE)"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "CREATE DATABASE $UPGRADE_DB"

psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
CREATE SCHEMA IF NOT EXISTS infra;
CREATE TABLE infra.schema_migrations (
    version TEXT PRIMARY KEY,
    checksum CHAR(64) NOT NULL,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
SQL

hash_file() {
  if command -v sha256sum >/dev/null; then sha256sum "$1" | awk '{print $1}';
  else shasum -a 256 "$1" | awk '{print $1}'; fi
}

# Construire un état réel au niveau 019, sans réécrire les migrations historiques.
for file in database/migrations/*.sql; do
  version="$(basename "$file")"
  [[ "$version" < "020_" ]] || continue
  checksum="$(hash_file "$file")"
  psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 \
    -v migration_version="$version" -v migration_checksum="$checksum" <<SQL
BEGIN;
\i $file
INSERT INTO infra.schema_migrations(version, checksum)
VALUES (:'migration_version', :'migration_checksum');
COMMIT;
SQL
done

# Reproduire le défaut historique : 001–019 acceptaient un premier FAILED vide.
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
INSERT INTO dw.dim_source(source_code, source_name)
VALUES ('DW_CLOSURE_03_UPGRADE', 'Fixture upgrade 019 vers 020')
RETURNING source_sk \gset

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
VALUES
    (:source_sk, 2025, repeat('1',64), repeat('2',64),
     'fixture://upgrade-019-020/legacy-failed', now(),
     'upgrade-019', 'complete', 'not_applicable')
RETURNING extraction_sk \gset

SELECT infra.record_load_failure(
    :extraction_sk, 'dw.f_prevision_danger', repeat('a',64),
    'upgrade-019', 0, '', 'legacy empty error_code'
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM infra.load_journal
         WHERE extraction_sk = (SELECT extraction_sk FROM dw.dim_extraction
                                 WHERE source_uri = 'fixture://upgrade-019-020/legacy-failed')
           AND status = 'FAILED'
           AND error_code = ''
    ) THEN
        RAISE EXCEPTION 'La fixture 001–019 n''a pas reproduit le FAILED historique vide';
    END IF;
END;
$$;
SQL

# Appliquer uniquement 020 au-dessus de la base 001–019 et enregistrer son checksum.
checksum="$(hash_file database/migrations/020_coherer_code_erreur_failed.sql)"
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 \
  -v migration_version="020_coherer_code_erreur_failed.sql" \
  -v migration_checksum="$checksum" <<'SQL'
BEGIN;
\i database/migrations/020_coherer_code_erreur_failed.sql
INSERT INTO infra.schema_migrations(version, checksum)
VALUES (:'migration_version', :'migration_checksum');
COMMIT;
SQL

# Vérifier le backfill explicite, le refus sans nouvelle ligne, la répétition
# valide, puis FAILED -> LOADING -> FAILED -> LOADING -> RECONCILED.
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
DO $$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_target TEXT;
    v_code TEXT;
    v_rejected BOOLEAN;
BEGIN
    SELECT extraction_sk INTO v_extraction
      FROM dw.dim_extraction
     WHERE source_uri = 'fixture://upgrade-019-020/legacy-failed';

    SELECT load_journal_sk, error_code INTO v_journal, v_code
      FROM infra.load_journal
     WHERE extraction_sk = v_extraction
       AND target_table = 'dw.f_prevision_danger';

    IF v_journal IS NULL OR v_code <> 'LEGACY_ERROR_CODE_MISSING'
       OR (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'FAILED'
       OR (SELECT failed_at FROM infra.load_journal WHERE load_journal_sk = v_journal) IS NULL THEN
        RAISE EXCEPTION '020 n''a pas qualifié et conservé le journal FAILED historique';
    END IF;

    FOREACH v_code IN ARRAY ARRAY[NULL::TEXT, '', '   ', E' \\t\\n ']
    LOOP
        v_rejected := FALSE;
        BEGIN
            PERFORM infra.record_load_failure(
                v_extraction, 'dw.f_prevision_danger', repeat('a',64),
                'upgrade-020', 0, v_code, 'invalid after upgrade'
            );
        EXCEPTION WHEN check_violation THEN
            v_rejected := TRUE;
        END;
        IF NOT v_rejected THEN
            RAISE EXCEPTION '020 a accepté error_code=% après upgrade', quote_nullable(v_code);
        END IF;
        IF (SELECT COUNT(*) FROM infra.load_journal
             WHERE extraction_sk = v_extraction
               AND target_table = 'dw.f_prevision_danger') <> 1 THEN
            RAISE EXCEPTION 'Un appel rejeté a créé un journal supplémentaire';
        END IF;
    END LOOP;

    -- Les appels répétés valides restent acceptés et conservent une seule identité.
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'upgrade-020', 0, 'ERR_RETRY', 'valid repeated failure'
    );
    IF (SELECT error_code FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'ERR_RETRY' THEN
        RAISE EXCEPTION 'La répétition valide n''a pas actualisé le journal FAILED';
    END IF;

    PERFORM infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                             repeat('a',64), 'upgrade-020-retry', 0);
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'upgrade-020-retry', 0, 'ERR_SECOND_ATTEMPT', 'second valid failure'
    );
    PERFORM infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                             repeat('a',64), 'upgrade-020-retry', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    IF (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'RECONCILED' THEN
        RAISE EXCEPTION 'La reprise après upgrade 019→020 a échoué';
    END IF;

    IF EXISTS (
        SELECT 1 FROM infra.load_journal
         WHERE status = 'FAILED'
           AND NULLIF(regexp_replace(error_code, '^[[:space:]]+|[[:space:]]+
    ) THEN
        RAISE EXCEPTION 'Un journal FAILED invalide subsiste après migration 020';
    END IF;
END;
$$;
SQL

echo "Upgrade 019 -> 020 réussi : legacy FAILED conservé/qualifié, codes invalides refusés sans écriture, répétition et reprise valides."
, '', 'g'), '') IS NULL
    ) THEN
        RAISE EXCEPTION 'Un journal FAILED invalide subsiste après migration 020';
    END IF;
END;
$$;
SQL

echo "Upgrade 019 -> 020 réussi : legacy FAILED conservé/qualifié, codes invalides refusés sans écriture, répétition et reprise valides."
