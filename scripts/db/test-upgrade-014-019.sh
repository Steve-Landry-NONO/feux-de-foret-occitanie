#!/usr/bin/env bash
# Teste une montée de version 014 -> 019 sur une base dédiée déjà alimentée.
# La base de recette principale n'est jamais modifiée.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${DATABASE_URL:?DATABASE_URL doit pointer vers la base PostgreSQL de test}"
command -v psql >/dev/null || { echo "psql est requis." >&2; exit 1; }

UPGRADE_DB="feux_upgrade_014_019"
UPGRADE_URL="$(python -c 'import os; from urllib.parse import urlsplit,urlunsplit; u=urlsplit(os.environ["DATABASE_URL"]); print(urlunsplit((u.scheme,u.netloc,"/" + "feux_upgrade_014_019",u.query,u.fragment)))')"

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

for file in database/migrations/*.sql; do
  version="$(basename "$file")"
  [[ "$version" < "015_" ]] || continue
  checksum="$(hash_file "$file")"
  psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 \
    -v migration_version="$version" -v migration_checksum="$checksum" <<SQL
BEGIN;
\\i $file
INSERT INTO infra.schema_migrations(version, checksum)
VALUES (:'migration_version', :'migration_checksum');
COMMIT;
SQL
done

# Alimenter réellement le modèle au niveau 014 : un fait, son staging,
# un journal réconcilié, une couverture et une référence déjà sélectionnée.
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
BEGIN;
INSERT INTO dw.dim_source(source_code, source_name)
VALUES ('MDF_ARCHIVES_OCCITANIE', 'Fixture upgrade 014 vers 019')
RETURNING source_sk \gset

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
VALUES
    (:source_sk, 2024, repeat('a',64), repeat('b',64),
     'fixture://upgrade-014-019/mdf-2024', TIMESTAMPTZ '2026-12-04 08:00:00+00',
     'upgrade-014', 'complete', 'not_applicable')
RETURNING extraction_sk \gset

INSERT INTO dw.dim_departement
    (code_departement, libelle, code_region, valid_from, valid_to, is_current,
     validity_evidence, validity_source)
VALUES ('31', 'Haute-Garonne upgrade fixture', '76',
        DATE '2020-01-01', NULL, TRUE,
        'official_reference', 'fixture://upgrade-014-019/department-proof')
RETURNING departement_sk \gset

SELECT dw.ensure_date_range(DATE '2024-01-01', DATE '2024-01-05');

INSERT INTO stg.mdf_prevision
    (extraction_sk, source_year, source_row_number, code_departement_source,
     date_reference, date_validite, echeance, niveau_danger, source_reference_at,
     source_payload, payload_sha256)
VALUES
    (:extraction_sk, 2024, 1, '31', DATE '2024-01-02', DATE '2024-01-03',
     'J+1', 3, TIMESTAMPTZ '2024-01-02 08:00:00+00',
     '{"upgrade_fixture":true}'::jsonb, repeat('c',64));

INSERT INTO dw.f_prevision_danger
    (extraction_sk, source_year, departement_sk, code_departement_source,
     date_validite, date_reference, echeance, niveau_danger, source_reference_at,
     source_payload, payload_sha256)
VALUES
    (:extraction_sk, 2024, :departement_sk, '31', DATE '2024-01-03', DATE '2024-01-02',
     'J+1', 3, TIMESTAMPTZ '2024-01-02 08:00:00+00',
     '{"upgrade_fixture":true}'::jsonb, repeat('c',64));

SELECT infra.begin_load(:extraction_sk, 'dw.f_prevision_danger', repeat('c',64), 'upgrade-014', 1) AS journal_sk \gset
SELECT infra.finish_load(:journal_sk, 1, 1, 0, 0);

INSERT INTO dw.f_source_coverage
    (extraction_sk, source_sk, source_year, departement_sk,
     coverage_period, coverage_status, evidence)
VALUES
    (:extraction_sk, :source_sk, 2024, :departement_sk,
     daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
     'complete', '{"upgrade_fixture":true}'::jsonb);

INSERT INTO dw.dim_extraction_reference(source_sk, source_year, scope_hash, extraction_sk)
VALUES (:source_sk, 2024, repeat('a',64), :extraction_sk);
COMMIT;
SQL

# Vérifier l'état réellement alimenté avant la montée de version.
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 -At -c \
  "SELECT CASE WHEN (SELECT count(*) FROM dw.f_prevision_danger)=1 AND (SELECT count(*) FROM dw.v_prevision_danger_reference)=1 THEN 'PRE_014_OK' ELSE 'PRE_014_FAIL' END" \
  | grep -qx PRE_014_OK

for file in database/migrations/015_*.sql database/migrations/016_*.sql database/migrations/017_*.sql database/migrations/018_*.sql database/migrations/019_*.sql; do
  checksum="$(hash_file "$file")"
  version="$(basename "$file")"
  psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 \
    -v migration_version="$version" -v migration_checksum="$checksum" <<SQL
BEGIN;
\\i $file
INSERT INTO infra.schema_migrations(version, checksum)
VALUES (:'migration_version', :'migration_checksum');
COMMIT;
SQL
done

psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
DO $$
DECLARE
    v_extraction BIGINT;
    v_new_extraction BIGINT;
    v_source BIGINT;
    v_rejected BOOLEAN := FALSE;
BEGIN
    SELECT extraction_sk INTO v_extraction
      FROM dw.dim_extraction WHERE source_uri = 'fixture://upgrade-014-019/mdf-2024';
    SELECT source_sk INTO v_source FROM dw.dim_extraction WHERE extraction_sk = v_extraction;

    IF (SELECT count(*) FROM stg.mdf_prevision WHERE extraction_sk = v_extraction) <> 1
       OR (SELECT count(*) FROM dw.f_prevision_danger WHERE extraction_sk = v_extraction) <> 1
       OR (SELECT count(*) FROM dw.v_prevision_danger_reference WHERE extraction_sk = v_extraction) <> 1
       OR (SELECT status FROM infra.load_journal WHERE extraction_sk = v_extraction
            AND target_table = 'dw.f_prevision_danger') <> 'RECONCILED' THEN
        RAISE EXCEPTION 'La montée de version a perdu ou masqué le lot préexistant';
    END IF;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES (v_source, 2024, repeat('d',64), repeat('e',64),
            'fixture://upgrade-014-019/new-identity', now(), 'upgrade-019',
            'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_new_extraction;

    BEGIN
        UPDATE dw.f_prevision_danger
           SET extraction_sk = v_new_extraction
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION 'Le scellement OLD n''a pas protégé le fait préexistant';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Le fait préexistant a pu changer d''identité après upgrade';
    END IF;
END;
$$;
SQL

echo "Upgrade 014 -> 019 réussi sur une base déjà alimentée ; données et référence préservées."


# La migration 019 doit conserver les lignes et refuser les mutations de métadonnées.
psql "$UPGRADE_URL" -v ON_ERROR_STOP=1 <<'SQL'
DO $$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_rejected BOOLEAN := FALSE;
BEGIN
    SELECT extraction_sk INTO v_extraction
      FROM dw.dim_extraction
     WHERE source_uri = 'fixture://upgrade-014-019/mdf-2024';
    SELECT load_journal_sk INTO v_journal
      FROM infra.load_journal
     WHERE extraction_sk = v_extraction
       AND target_table = 'dw.f_prevision_danger';

    BEGIN
        UPDATE infra.load_journal
           SET status = 'FAILED', failed_at = now(),
               error_code = 'FORGED', error_detail = 'upgrade regression'
         WHERE load_journal_sk = v_journal;
        RAISE EXCEPTION '019 a autorisé RECONCILED → FAILED';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION '019 ne protège pas le journal préexistant';
    END IF;

    v_rejected := FALSE;
    BEGIN
        UPDATE dw.dim_extraction
           SET file_sha256 = repeat('f',64)
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION '019 a autorisé la mutation de l’identité d’extraction';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION '019 ne protège pas les métadonnées d’extraction';
    END IF;
END;
$$;
SQL

echo "Garde 019 vérifiée sur un lot préexistant après upgrade 014 → 019."
