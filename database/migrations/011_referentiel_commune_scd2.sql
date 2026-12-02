-- Référentiel COG communal : snapshots 2024/2025 et mouvements INSEE.
-- Les intervalles ci-dessous décrivent la succession des observations annuelles,
-- PAS une validité juridique. Les dates d'effet métier restent portées par les
-- mouvements officiels et ne sont pas extrapolées aux communes sans preuve.

ALTER TABLE infra.load_journal
    DROP CONSTRAINT ck_load_journal_target,
    ADD CONSTRAINT ck_load_journal_target CHECK (
        target_table IN (
            'dw.f_bdiff_event_version',
            'dw.f_prevision_danger',
            'dw.dim_commune',
            'dw.ref_commune_movement'
        )
    );

CREATE TABLE IF NOT EXISTS stg.cog_commune_snapshot (
    stg_cog_commune_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    source_row_number BIGINT NOT NULL,
    code_insee VARCHAR(5) NOT NULL,
    code_departement VARCHAR(3) NOT NULL,
    code_region VARCHAR(2) NOT NULL,
    type_com VARCHAR(4) NOT NULL,
    libelle TEXT NOT NULL,
    ncc TEXT,
    source_payload JSONB NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    staged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_stg_cog_snapshot_extraction FOREIGN KEY (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_stg_cog_snapshot_code UNIQUE (extraction_sk, code_insee),
    CONSTRAINT uq_stg_cog_snapshot_row UNIQUE (extraction_sk, source_row_number),
    CONSTRAINT ck_stg_cog_snapshot_year CHECK (source_year IN (2024, 2025)),
    CONSTRAINT ck_stg_cog_snapshot_insee CHECK (code_insee ~ '^[0-9A-Z]{5}$'),
    CONSTRAINT ck_stg_cog_snapshot_dep CHECK (code_departement ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT ck_stg_cog_snapshot_region CHECK (code_region = '76'),
    CONSTRAINT ck_stg_cog_snapshot_type CHECK (type_com = 'COM'),
    CONSTRAINT ck_stg_cog_snapshot_hash CHECK (payload_sha256 ~ '^[0-9a-f]{64}$')
);

CREATE TABLE IF NOT EXISTS stg.cog_commune_movement (
    stg_cog_movement_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL DEFAULT 2025,
    source_row_number BIGINT NOT NULL,
    date_effect DATE NOT NULL,
    mod VARCHAR(2) NOT NULL,
    typecom_av VARCHAR(4) NOT NULL,
    code_insee_av VARCHAR(5) NOT NULL,
    libelle_av TEXT,
    typecom_ap VARCHAR(4) NOT NULL,
    code_insee_ap VARCHAR(5) NOT NULL,
    libelle_ap TEXT,
    source_payload JSONB NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    staged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_stg_cog_movement_extraction FOREIGN KEY (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_stg_cog_movement_row UNIQUE (extraction_sk, source_row_number),
    CONSTRAINT uq_stg_cog_movement_content UNIQUE (extraction_sk, payload_sha256),
    CONSTRAINT ck_stg_cog_movement_year CHECK (source_year = 2025),
    CONSTRAINT ck_stg_cog_movement_codes CHECK (
        code_insee_av ~ '^[0-9A-Z]{5}$' AND code_insee_ap ~ '^[0-9A-Z]{5}$'
    ),
    CONSTRAINT ck_stg_cog_movement_hash CHECK (payload_sha256 ~ '^[0-9a-f]{64}$')
);

CREATE TABLE IF NOT EXISTS dw.dim_commune (
    commune_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code_insee VARCHAR(5) NOT NULL,
    type_com VARCHAR(4) NOT NULL DEFAULT 'COM',
    libelle TEXT NOT NULL,
    code_departement VARCHAR(3) NOT NULL,
    code_region VARCHAR(2) NOT NULL,
    ncc TEXT,
    millesime_cog SMALLINT NOT NULL,
    snapshot_as_of DATE NOT NULL,
    observed_from DATE NOT NULL,
    observed_to DATE,
    is_latest_observed BOOLEAN NOT NULL DEFAULT TRUE,
    business_valid_from DATE,
    business_valid_to DATE,
    validity_evidence TEXT NOT NULL DEFAULT 'snapshot_only',
    extraction_sk BIGINT NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_dim_commune_extraction FOREIGN KEY (extraction_sk, millesime_cog)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_dim_commune_snapshot UNIQUE (millesime_cog, code_insee),
    CONSTRAINT ck_dim_commune_year CHECK (millesime_cog IN (2024, 2025)),
    CONSTRAINT ck_dim_commune_type CHECK (type_com = 'COM'),
    CONSTRAINT ck_dim_commune_insee CHECK (code_insee ~ '^[0-9A-Z]{5}$'),
    CONSTRAINT ck_dim_commune_dep CHECK (code_departement ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT ck_dim_commune_region CHECK (code_region = '76'),
    CONSTRAINT ck_dim_commune_snapshot_date CHECK (
        snapshot_as_of = make_date(millesime_cog, 1, 1)
        AND observed_from = snapshot_as_of
    ),
    CONSTRAINT ck_dim_commune_observed_period CHECK (
        observed_to IS NULL OR observed_from < observed_to
    ),
    CONSTRAINT ck_dim_commune_latest CHECK (
        is_latest_observed = (observed_to IS NULL)
    ),
    CONSTRAINT ck_dim_commune_business_validity CHECK (
        (
            business_valid_from IS NULL
            AND business_valid_to IS NULL
            AND validity_evidence = 'snapshot_only'
        )
        OR (
            business_valid_from IS NOT NULL
            AND validity_evidence = 'official_movement'
            AND (business_valid_to IS NULL OR business_valid_from < business_valid_to)
        )
    ),
    CONSTRAINT ck_dim_commune_hash CHECK (payload_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ex_dim_commune_observation_no_overlap EXCLUDE USING gist (
        code_insee WITH =,
        daterange(observed_from, observed_to, '[)') WITH &&
    )
);

CREATE INDEX IF NOT EXISTS ix_dim_commune_dep_snapshot
    ON dw.dim_commune (code_departement, snapshot_as_of);
CREATE INDEX IF NOT EXISTS ix_dim_commune_latest
    ON dw.dim_commune (code_insee)
    WHERE is_latest_observed;

CREATE TABLE IF NOT EXISTS dw.ref_commune_movement (
    commune_movement_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL DEFAULT 2025,
    source_row_number BIGINT NOT NULL,
    date_effect DATE NOT NULL,
    mod VARCHAR(2) NOT NULL,
    typecom_av VARCHAR(4) NOT NULL,
    code_insee_av VARCHAR(5) NOT NULL,
    libelle_av TEXT,
    typecom_ap VARCHAR(4) NOT NULL,
    code_insee_ap VARCHAR(5) NOT NULL,
    libelle_ap TEXT,
    source_payload JSONB NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_commune_movement_extraction FOREIGN KEY (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_commune_movement_content UNIQUE (extraction_sk, payload_sha256),
    CONSTRAINT uq_commune_movement_row UNIQUE (extraction_sk, source_row_number),
    CONSTRAINT ck_commune_movement_codes CHECK (
        code_insee_av ~ '^[0-9A-Z]{5}$' AND code_insee_ap ~ '^[0-9A-Z]{5}$'
    ),
    CONSTRAINT ck_commune_movement_hash CHECK (payload_sha256 ~ '^[0-9a-f]{64}$')
);

CREATE OR REPLACE FUNCTION dw.apply_commune_snapshot(p_extraction_sk BIGINT)
RETURNS BIGINT
LANGUAGE plpgsql AS $$
DECLARE
    v_year SMALLINT;
    v_source_code TEXT;
    v_completeness TEXT;
    v_snapshot_date DATE;
    v_count BIGINT;
    v_journal_status TEXT;
BEGIN
    SELECT x.source_year, s.source_code, x.completeness_status
      INTO v_year, v_source_code, v_completeness
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = p_extraction_sk;

    IF v_source_code IS DISTINCT FROM 'COG_INSEE_OCCITANIE_COMMUNES'
       OR v_year NOT IN (2024, 2025)
       OR v_completeness IS DISTINCT FROM 'complete' THEN
        RAISE EXCEPTION 'Extraction COG communes non reconnue : %', p_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT status INTO v_journal_status
      FROM infra.load_journal
     WHERE extraction_sk = p_extraction_sk
       AND target_table = 'dw.dim_commune';

    IF v_journal_status IS DISTINCT FROM 'LOADING' THEN
        RAISE EXCEPTION 'Le lot COG doit être journalisé en LOADING avant application'
            USING ERRCODE = 'check_violation';
    END IF;

    v_snapshot_date := make_date(v_year, 1, 1);

    IF EXISTS (
        SELECT 1 FROM dw.dim_commune
         WHERE snapshot_as_of > v_snapshot_date
    ) AND v_year = 2024 THEN
        RAISE EXCEPTION 'Charger les snapshots COG dans l''ordre chronologique 2024 puis 2025'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM stg.cog_commune_snapshot
         WHERE extraction_sk = p_extraction_sk
    ) THEN
        RAISE EXCEPTION 'Aucune ligne staging COG pour extraction %', p_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    -- Ferme uniquement la période d'observation précédente du snapshot régional.
    -- Ce n'est pas une date d'effet juridique : les dates métier restent NULL.
    UPDATE dw.dim_commune
       SET observed_to = v_snapshot_date,
           is_latest_observed = FALSE
     WHERE code_region = '76'
       AND observed_from < v_snapshot_date
       AND observed_to IS NULL;

    INSERT INTO dw.dim_commune (
        code_insee, type_com, libelle, code_departement, code_region, ncc,
        millesime_cog, snapshot_as_of, observed_from, observed_to,
        is_latest_observed, business_valid_from, business_valid_to,
        validity_evidence, extraction_sk, payload_sha256
    )
    SELECT
        s.code_insee, s.type_com, s.libelle, s.code_departement, s.code_region, s.ncc,
        s.source_year, v_snapshot_date, v_snapshot_date, NULL,
        TRUE, NULL, NULL, 'snapshot_only', s.extraction_sk, s.payload_sha256
    FROM stg.cog_commune_snapshot s
    WHERE s.extraction_sk = p_extraction_sk
    ON CONFLICT (millesime_cog, code_insee) DO NOTHING;

    IF EXISTS (
        SELECT 1
          FROM stg.cog_commune_snapshot s
          JOIN dw.dim_commune d
            ON d.millesime_cog = s.source_year
           AND d.code_insee = s.code_insee
         WHERE s.extraction_sk = p_extraction_sk
           AND (
               d.payload_sha256 <> s.payload_sha256
               OR d.libelle <> s.libelle
               OR d.code_departement <> s.code_departement
           )
    ) THEN
        RAISE EXCEPTION 'Conflit de contenu sur un code INSEE déjà chargé pour le millésime %', v_year
            USING ERRCODE = 'unique_violation';
    END IF;

    SELECT COUNT(*) INTO v_count
      FROM stg.cog_commune_snapshot
     WHERE extraction_sk = p_extraction_sk;

    RETURN v_count;
END;
$$;

CREATE OR REPLACE FUNCTION dw.apply_commune_movements(p_extraction_sk BIGINT)
RETURNS BIGINT
LANGUAGE plpgsql AS $$
DECLARE
    v_source_code TEXT;
    v_completeness TEXT;
    v_journal_status TEXT;
    v_count BIGINT;
BEGIN
    SELECT s.source_code, x.completeness_status
      INTO v_source_code, v_completeness
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = p_extraction_sk
       AND x.source_year = 2025;

    SELECT status INTO v_journal_status
      FROM infra.load_journal
     WHERE extraction_sk = p_extraction_sk
       AND target_table = 'dw.ref_commune_movement';

    IF v_source_code IS DISTINCT FROM 'COG_INSEE_OCCITANIE_MOUVEMENTS'
       OR v_completeness IS DISTINCT FROM 'complete'
       OR v_journal_status IS DISTINCT FROM 'LOADING' THEN
        RAISE EXCEPTION 'Extraction mouvements COG non reconnue : %', p_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO dw.ref_commune_movement (
        extraction_sk, source_year, source_row_number, date_effect, mod,
        typecom_av, code_insee_av, libelle_av,
        typecom_ap, code_insee_ap, libelle_ap,
        source_payload, payload_sha256
    )
    SELECT
        extraction_sk, source_year, source_row_number, date_effect, mod,
        typecom_av, code_insee_av, libelle_av,
        typecom_ap, code_insee_ap, libelle_ap,
        source_payload, payload_sha256
    FROM stg.cog_commune_movement
    WHERE extraction_sk = p_extraction_sk
    ON CONFLICT (extraction_sk, source_row_number) DO NOTHING;

    IF EXISTS (
        SELECT 1
          FROM stg.cog_commune_movement s
          JOIN dw.ref_commune_movement d
            ON d.extraction_sk = s.extraction_sk
           AND d.source_row_number = s.source_row_number
         WHERE s.extraction_sk = p_extraction_sk
           AND d.payload_sha256 <> s.payload_sha256
    ) THEN
        RAISE EXCEPTION 'Conflit de contenu sur une ligne de mouvement COG'
            USING ERRCODE = 'unique_violation';
    END IF;

    SELECT COUNT(*) INTO v_count
      FROM stg.cog_commune_movement
     WHERE extraction_sk = p_extraction_sk;

    RETURN v_count;
END;
$$;
