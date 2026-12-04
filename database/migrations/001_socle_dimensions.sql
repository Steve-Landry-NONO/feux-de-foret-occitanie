-- Ticket #39 — socle des dimensions et de la sélection des extractions.
-- Source conceptuelle : PR #29, commit 4eb95bf470031aabfdac76cf389acdc771e0878d,
-- docs/modelisation/modele-decisionnel-v1-ludovic.md, sections 10.1, 10.4 et 10.5.

CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dw;
CREATE SCHEMA IF NOT EXISTS mart;
CREATE SCHEMA IF NOT EXISTS infra;

CREATE TABLE IF NOT EXISTS dw.dim_source (
    source_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_code TEXT NOT NULL UNIQUE,
    source_name TEXT NOT NULL,
    producer TEXT,
    distributor TEXT,
    catalogue_url TEXT,
    licence_reference TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_dim_source_code CHECK (source_code ~ '^[A-Z0-9_]+$')
);

CREATE TABLE IF NOT EXISTS dw.dim_extraction (
    extraction_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_sk BIGINT NOT NULL REFERENCES dw.dim_source(source_sk),
    source_year SMALLINT NOT NULL,
    scope_hash CHAR(64) NOT NULL,
    file_sha256 CHAR(64) NOT NULL,
    source_uri TEXT,
    extracted_at TIMESTAMPTZ NOT NULL,
    parser_version TEXT NOT NULL,
    completeness_status TEXT NOT NULL DEFAULT 'unknown',
    tls_status TEXT NOT NULL DEFAULT 'unknown',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT ck_extraction_year CHECK (source_year BETWEEN 1900 AND 2200),
    CONSTRAINT ck_extraction_scope_hash CHECK (scope_hash ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_extraction_file_hash CHECK (file_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_extraction_completeness CHECK (
        completeness_status IN ('complete', 'partial', 'unknown')
    ),
    CONSTRAINT ck_extraction_tls CHECK (
        tls_status IN ('verified', 'unverified', 'unknown', 'not_applicable')
    ),
    CONSTRAINT uq_extraction_identity UNIQUE
        (source_sk, source_year, scope_hash, file_sha256),
    CONSTRAINT uq_extraction_reference_fk UNIQUE
        (extraction_sk, source_sk, source_year, scope_hash)
);

-- Une seule photographie complète de référence par source, année et périmètre.
-- Aucun MAX(extraction_sk) par événement : la photographie est sélectionnée
-- au niveau du lot complet afin de traiter aussi les événements disparus.
CREATE TABLE IF NOT EXISTS dw.dim_extraction_reference (
    source_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    scope_hash CHAR(64) NOT NULL,
    extraction_sk BIGINT NOT NULL,
    selected_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    selected_by TEXT NOT NULL DEFAULT current_user,
    PRIMARY KEY (source_sk, source_year, scope_hash),
    CONSTRAINT fk_reference_extraction FOREIGN KEY
        (extraction_sk, source_sk, source_year, scope_hash)
        REFERENCES dw.dim_extraction
        (extraction_sk, source_sk, source_year, scope_hash)
);

CREATE OR REPLACE FUNCTION dw.check_reference_extraction_complete()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
BEGIN
    SELECT completeness_status
      INTO v_status
      FROM dw.dim_extraction
     WHERE extraction_sk = NEW.extraction_sk
       AND source_sk = NEW.source_sk
       AND source_year = NEW.source_year
       AND scope_hash = NEW.scope_hash;

    IF v_status IS DISTINCT FROM 'complete' THEN
        RAISE EXCEPTION
            'Une extraction de référence doit être complète (extraction_sk=%)',
            NEW.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_reference_extraction_complete
    ON dw.dim_extraction_reference;
CREATE TRIGGER trg_reference_extraction_complete
BEFORE INSERT OR UPDATE ON dw.dim_extraction_reference
FOR EACH ROW EXECUTE FUNCTION dw.check_reference_extraction_complete();

CREATE TABLE IF NOT EXISTS dw.dim_date (
    date_key DATE PRIMARY KEY,
    annee SMALLINT NOT NULL,
    mois SMALLINT NOT NULL,
    jour SMALLINT NOT NULL,
    trimestre SMALLINT NOT NULL,
    jour_semaine SMALLINT NOT NULL,
    CONSTRAINT ck_dim_date_attributes CHECK (
        annee = EXTRACT(YEAR FROM date_key)::SMALLINT
        AND mois = EXTRACT(MONTH FROM date_key)::SMALLINT
        AND jour = EXTRACT(DAY FROM date_key)::SMALLINT
        AND trimestre = EXTRACT(QUARTER FROM date_key)::SMALLINT
        AND jour_semaine BETWEEN 1 AND 7
    )
);

CREATE OR REPLACE FUNCTION dw.ensure_date_range(p_start DATE, p_end DATE)
RETURNS BIGINT LANGUAGE plpgsql AS $$
DECLARE
    v_count BIGINT;
BEGIN
    IF p_start IS NULL OR p_end IS NULL OR p_end < p_start THEN
        RAISE EXCEPTION 'Intervalle de dates invalide : % - %', p_start, p_end;
    END IF;

    INSERT INTO dw.dim_date (date_key, annee, mois, jour, trimestre, jour_semaine)
    SELECT d::DATE,
           EXTRACT(YEAR FROM d)::SMALLINT,
           EXTRACT(MONTH FROM d)::SMALLINT,
           EXTRACT(DAY FROM d)::SMALLINT,
           EXTRACT(QUARTER FROM d)::SMALLINT,
           EXTRACT(ISODOW FROM d)::SMALLINT
      FROM generate_series(p_start::TIMESTAMP, p_end::TIMESTAMP, INTERVAL '1 day') AS g(d)
    ON CONFLICT (date_key) DO NOTHING;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RETURN v_count;
END;
$$;

-- DIM_DEPARTEMENT est historisable dès le socle. Les codes restent du texte
-- (09, 2A, 971...) ; les intervalles sont semi-ouverts [valid_from, valid_to).
CREATE TABLE IF NOT EXISTS dw.dim_departement (
    departement_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code_departement VARCHAR(3) NOT NULL,
    libelle TEXT,
    code_region VARCHAR(2),
    valid_from DATE NOT NULL,
    valid_to DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_departement_dates CHECK (valid_to IS NULL OR valid_from < valid_to),
    CONSTRAINT ck_departement_current CHECK (is_current = (valid_to IS NULL)),
    CONSTRAINT ck_departement_code CHECK (code_departement ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT uq_departement_version UNIQUE (code_departement, valid_from),
    CONSTRAINT ex_departement_no_overlap EXCLUDE USING gist (
        code_departement WITH =,
        daterange(valid_from, valid_to, '[)') WITH &&
    )
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_departement_current
    ON dw.dim_departement (code_departement)
    WHERE is_current;
