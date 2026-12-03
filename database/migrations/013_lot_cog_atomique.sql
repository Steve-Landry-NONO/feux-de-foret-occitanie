-- Publication COG atomique : les cinq sorties du manifeste doivent être présentes,
-- conformes et hashées avant toute application dans le DW.

CREATE OR REPLACE FUNCTION infra.jsonb_object_count(p_object JSONB)
RETURNS INTEGER
LANGUAGE SQL IMMUTABLE PARALLEL SAFE AS $count$
    SELECT COUNT(*)::INTEGER FROM jsonb_object_keys(p_object)
$count$;

CREATE TABLE IF NOT EXISTS infra.load_lot (
    load_lot_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_code TEXT NOT NULL,
    scope_hash CHAR(64) NOT NULL,
    manifest_sha256 CHAR(64) NOT NULL,
    expected_artifacts JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'VALIDATING',
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    conformed_at TIMESTAMPTZ,
    applied_at TIMESTAMPTZ,
    CONSTRAINT uq_load_lot_identity UNIQUE (source_code, scope_hash, manifest_sha256),
    CONSTRAINT ck_load_lot_scope_hash CHECK (scope_hash ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_load_lot_manifest_hash CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_load_lot_expected_artifacts CHECK (
        jsonb_typeof(expected_artifacts) = 'object'
        AND infra.jsonb_object_count(expected_artifacts) = 5
        AND expected_artifacts ?& ARRAY[
            'occitanie_communes_2024.csv',
            'occitanie_communes_2025.csv',
            'occitanie_departements_2025.csv',
            'mouvements_communes_2024_2025.csv',
            'ecarts_communes_2024_2025.csv'
        ]
    ),
    CONSTRAINT ck_load_lot_status CHECK (
        status IN ('VALIDATING', 'CONFORME', 'APPLIED', 'FAILED')
    ),
    CONSTRAINT ck_load_lot_dates CHECK (
        (status IN ('VALIDATING', 'FAILED') AND conformed_at IS NULL AND applied_at IS NULL)
        OR (status = 'CONFORME' AND conformed_at IS NOT NULL AND applied_at IS NULL)
        OR (status = 'APPLIED' AND conformed_at IS NOT NULL AND applied_at IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS infra.load_lot_artifact (
    load_lot_artifact_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    load_lot_sk BIGINT NOT NULL REFERENCES infra.load_lot(load_lot_sk),
    artifact_name TEXT NOT NULL,
    output_sha256 CHAR(64) NOT NULL,
    row_count BIGINT NOT NULL,
    validation_status TEXT NOT NULL,
    extraction_sk BIGINT REFERENCES dw.dim_extraction(extraction_sk),
    target_table TEXT,
    registered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_load_lot_artifact UNIQUE (load_lot_sk, artifact_name),
    CONSTRAINT ck_load_lot_artifact_hash CHECK (output_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_load_lot_artifact_rows CHECK (row_count >= 0),
    CONSTRAINT ck_load_lot_artifact_status CHECK (
        validation_status IN ('CONFORME', 'NON_CONFORME')
    ),
    CONSTRAINT ck_load_lot_artifact_target CHECK (
        target_table IS NULL
        OR target_table IN ('dw.dim_commune', 'dw.ref_commune_movement')
    )
);

CREATE OR REPLACE FUNCTION infra.begin_lot(
    p_source_code TEXT,
    p_scope_hash CHAR(64),
    p_manifest_sha256 CHAR(64),
    p_expected_artifacts JSONB
) RETURNS BIGINT
LANGUAGE plpgsql AS $$
DECLARE
    v_id BIGINT;
    v_scope CHAR(64);
    v_manifest CHAR(64);
    v_expected JSONB;
    v_status TEXT;
BEGIN
    IF p_source_code IS NULL OR p_source_code = ''
       OR p_scope_hash !~ '^[0-9a-f]{64}$'
       OR p_manifest_sha256 !~ '^[0-9a-f]{64}$'
       OR jsonb_typeof(p_expected_artifacts) <> 'object'
       OR infra.jsonb_object_count(p_expected_artifacts) <> 5 THEN
        RAISE EXCEPTION 'Identité ou manifeste de lot COG invalide'
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT load_lot_sk, scope_hash, manifest_sha256, expected_artifacts, status
      INTO v_id, v_scope, v_manifest, v_expected, v_status
      FROM infra.load_lot
     WHERE source_code = p_source_code
       AND manifest_sha256 = p_manifest_sha256
     FOR UPDATE;

    IF FOUND THEN
        IF rtrim(v_scope) <> p_scope_hash
           OR v_expected <> p_expected_artifacts THEN
            RAISE EXCEPTION 'Conflit de contenu sur l''identité du lot %', p_source_code
                USING ERRCODE = 'unique_violation';
        END IF;
        IF v_status IN ('CONFORME', 'APPLIED') THEN
            RETURN v_id;
        END IF;
        UPDATE infra.load_lot
           SET status = 'VALIDATING',
               started_at = now(),
               conformed_at = NULL,
               applied_at = NULL
         WHERE load_lot_sk = v_id;
        RETURN v_id;
    END IF;

    INSERT INTO infra.load_lot
        (source_code, scope_hash, manifest_sha256, expected_artifacts)
    VALUES
        (p_source_code, p_scope_hash, p_manifest_sha256, p_expected_artifacts)
    RETURNING load_lot_sk INTO v_id;

    RETURN v_id;
END;
$$;

CREATE OR REPLACE FUNCTION infra.register_lot_artifact(
    p_load_lot_sk BIGINT,
    p_artifact_name TEXT,
    p_output_sha256 CHAR(64),
    p_row_count BIGINT,
    p_validation_status TEXT,
    p_extraction_sk BIGINT DEFAULT NULL,
    p_target_table TEXT DEFAULT NULL
) RETURNS BIGINT
LANGUAGE plpgsql AS $$
DECLARE
    v_expected JSONB;
    v_status TEXT;
    v_id BIGINT;
    v_existing RECORD;
BEGIN
    SELECT expected_artifacts, status
      INTO v_expected, v_status
      FROM infra.load_lot
     WHERE load_lot_sk = p_load_lot_sk
     FOR UPDATE;

    IF NOT FOUND OR v_status <> 'VALIDATING' THEN
        RAISE EXCEPTION 'Lot absent ou non modifiable : %', p_load_lot_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF NOT (v_expected ? p_artifact_name)
       OR p_output_sha256 !~ '^[0-9a-f]{64}$'
       OR p_row_count < 0
       OR p_validation_status NOT IN ('CONFORME', 'NON_CONFORME') THEN
        RAISE EXCEPTION 'Artefact COG non attendu ou métadonnées invalides : %', p_artifact_name
            USING ERRCODE = 'check_violation';
    END IF;

    IF rtrim(v_expected ->> p_artifact_name) <> p_output_sha256 THEN
        RAISE EXCEPTION 'SHA de sortie différent du manifeste pour %', p_artifact_name
            USING ERRCODE = 'unique_violation';
    END IF;

    SELECT * INTO v_existing
      FROM infra.load_lot_artifact
     WHERE load_lot_sk = p_load_lot_sk
       AND artifact_name = p_artifact_name
     FOR UPDATE;

    IF FOUND THEN
        IF rtrim(v_existing.output_sha256) <> p_output_sha256
           OR v_existing.row_count <> p_row_count
           OR v_existing.validation_status <> p_validation_status
           OR v_existing.extraction_sk IS DISTINCT FROM p_extraction_sk
           OR v_existing.target_table IS DISTINCT FROM p_target_table THEN
            RAISE EXCEPTION 'Conflit de contenu sur l''artefact %', p_artifact_name
                USING ERRCODE = 'unique_violation';
        END IF;
        RETURN v_existing.load_lot_artifact_sk;
    END IF;

    INSERT INTO infra.load_lot_artifact (
        load_lot_sk, artifact_name, output_sha256, row_count,
        validation_status, extraction_sk, target_table
    ) VALUES (
        p_load_lot_sk, p_artifact_name, p_output_sha256, p_row_count,
        p_validation_status, p_extraction_sk, p_target_table
    )
    RETURNING load_lot_artifact_sk INTO v_id;

    RETURN v_id;
END;
$$;

CREATE OR REPLACE FUNCTION infra.finish_lot(p_load_lot_sk BIGINT)
RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_expected JSONB;
    v_status TEXT;
    v_count BIGINT;
BEGIN
    SELECT expected_artifacts, status
      INTO v_expected, v_status
      FROM infra.load_lot
     WHERE load_lot_sk = p_load_lot_sk
     FOR UPDATE;

    IF NOT FOUND OR v_status <> 'VALIDATING' THEN
        RAISE EXCEPTION 'Lot absent ou déjà clôturé : %', p_load_lot_sk
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT COUNT(*) INTO v_count
      FROM infra.load_lot_artifact
     WHERE load_lot_sk = p_load_lot_sk;

    IF v_count <> infra.jsonb_object_count(v_expected)
       OR EXISTS (
           SELECT 1
             FROM jsonb_each_text(v_expected) e
             LEFT JOIN infra.load_lot_artifact a
               ON a.load_lot_sk = p_load_lot_sk
              AND a.artifact_name = e.key
            WHERE a.load_lot_artifact_sk IS NULL
               OR a.validation_status <> 'CONFORME'
               OR rtrim(a.output_sha256) <> e.value
       ) THEN
        RAISE EXCEPTION
            'Publication COG refusée : les cinq sorties du manifeste doivent être présentes, conformes et identiques en SHA'
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE infra.load_lot
       SET status = 'CONFORME',
           conformed_at = now()
     WHERE load_lot_sk = p_load_lot_sk;
END;
$$;

CREATE OR REPLACE FUNCTION infra.mark_lot_applied(p_load_lot_sk BIGINT)
RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
BEGIN
    SELECT status INTO v_status
      FROM infra.load_lot
     WHERE load_lot_sk = p_load_lot_sk
     FOR UPDATE;

    IF NOT FOUND OR v_status <> 'CONFORME' THEN
        RAISE EXCEPTION 'Le lot COG doit être CONFORME avant publication DW'
            USING ERRCODE = 'check_violation';
    END IF;

    IF EXISTS (
        SELECT 1
          FROM infra.load_lot_artifact a
         WHERE a.load_lot_sk = p_load_lot_sk
           AND a.target_table IS NOT NULL
           AND NOT EXISTS (
               SELECT 1
                 FROM infra.load_journal j
                WHERE j.extraction_sk = a.extraction_sk
                  AND j.target_table = a.target_table
                  AND j.status = 'RECONCILED'
                  AND j.reconciled_at IS NOT NULL
           )
    ) THEN
        RAISE EXCEPTION 'Tous les artefacts COG ciblés doivent être réconciliés avant publication'
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE infra.load_lot
       SET status = 'APPLIED',
           applied_at = now()
     WHERE load_lot_sk = p_load_lot_sk;
END;
$$;

-- Renforce les fonctions d'application : elles ne peuvent être appelées qu'après
-- validation des cinq sorties déclarées dans le manifeste COG.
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
        RAISE EXCEPTION 'Extraction COG communes non reconnue ou incomplète : %', p_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT j.status INTO v_journal_status
      FROM infra.load_journal j
     WHERE j.extraction_sk = p_extraction_sk
       AND j.target_table = 'dw.dim_commune';

    IF v_journal_status IS DISTINCT FROM 'LOADING'
       OR NOT EXISTS (
           SELECT 1
             FROM infra.load_lot_artifact a
             JOIN infra.load_lot l ON l.load_lot_sk = a.load_lot_sk
            WHERE a.extraction_sk = p_extraction_sk
              AND a.target_table = 'dw.dim_commune'
              AND a.validation_status = 'CONFORME'
              AND l.status = 'CONFORME'
       ) THEN
        RAISE EXCEPTION
            'Le lot COG complet doit être CONFORME avant application de DIM_COMMUNE'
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
       OR v_journal_status IS DISTINCT FROM 'LOADING'
       OR NOT EXISTS (
           SELECT 1
             FROM infra.load_lot_artifact a
             JOIN infra.load_lot l ON l.load_lot_sk = a.load_lot_sk
            WHERE a.extraction_sk = p_extraction_sk
              AND a.target_table = 'dw.ref_commune_movement'
              AND a.validation_status = 'CONFORME'
              AND l.status = 'CONFORME'
       ) THEN
        RAISE EXCEPTION
            'Le lot COG complet doit être CONFORME avant application des mouvements'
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
