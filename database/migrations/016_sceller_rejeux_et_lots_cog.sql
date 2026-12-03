-- DW-FINAL-01 — sceller les contenus réconciliés et les attestations COG.
-- Migration additive : 001–015 restent inchangées.

-- 1) Une fois RECONCILED, le contenu staging/fait d'une extraction est immuable.
-- Une correction passe par une nouvelle extraction et un nouveau hash.
CREATE OR REPLACE FUNCTION infra.prevent_reconciled_load_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_extraction_sk BIGINT;
    v_target_table TEXT;
    v_status TEXT;
BEGIN
    v_extraction_sk := CASE WHEN TG_OP = 'DELETE' THEN OLD.extraction_sk ELSE NEW.extraction_sk END;

    v_target_table := CASE TG_TABLE_SCHEMA || '.' || TG_TABLE_NAME
        WHEN 'stg.mdf_prevision' THEN 'dw.f_prevision_danger'
        WHEN 'dw.f_prevision_danger' THEN 'dw.f_prevision_danger'
        WHEN 'stg.bdiff_event' THEN 'dw.f_bdiff_event_version'
        WHEN 'dw.f_bdiff_event_version' THEN 'dw.f_bdiff_event_version'
        WHEN 'stg.cog_commune_snapshot' THEN 'dw.dim_commune'
        WHEN 'dw.dim_commune' THEN 'dw.dim_commune'
        WHEN 'stg.cog_commune_movement' THEN 'dw.ref_commune_movement'
        WHEN 'dw.ref_commune_movement' THEN 'dw.ref_commune_movement'
        WHEN 'infra.cog_artifact_validation' THEN 'infra.cog_artifact_validation'
        ELSE NULL
    END;

    IF v_target_table IS NULL THEN
        IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
        RETURN NEW;
    END IF;

    SELECT status INTO v_status
      FROM infra.load_journal
     WHERE extraction_sk = v_extraction_sk
       AND target_table = v_target_table;

    IF v_status = 'RECONCILED' THEN
        -- Seul changement autorisé sur DIM_COMMUNE : fermeture de l'intervalle
        -- d'observation précédent par apply_commune_snapshot().
        IF TG_TABLE_SCHEMA = 'dw'
           AND TG_TABLE_NAME = 'dim_commune'
           AND TG_OP = 'UPDATE'
           AND current_setting('dw.allow_scd2_observation_close', TRUE) = 'on' THEN
            RETURN NEW;
        END IF;

        RAISE EXCEPTION
            'Contenu immuable après RECONCILED : % / extraction %',
            v_target_table, v_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_reconciled_immutable_mdf_stg ON stg.mdf_prevision;
CREATE TRIGGER trg_reconciled_immutable_mdf_stg
BEFORE INSERT OR UPDATE OR DELETE ON stg.mdf_prevision
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_mdf_dw ON dw.f_prevision_danger;
CREATE TRIGGER trg_reconciled_immutable_mdf_dw
BEFORE INSERT OR UPDATE OR DELETE ON dw.f_prevision_danger
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_bdiff_stg ON stg.bdiff_event;
CREATE TRIGGER trg_reconciled_immutable_bdiff_stg
BEFORE INSERT OR UPDATE OR DELETE ON stg.bdiff_event
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_bdiff_dw ON dw.f_bdiff_event_version;
CREATE TRIGGER trg_reconciled_immutable_bdiff_dw
BEFORE INSERT OR UPDATE OR DELETE ON dw.f_bdiff_event_version
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_cog_snapshot_stg ON stg.cog_commune_snapshot;
CREATE TRIGGER trg_reconciled_immutable_cog_snapshot_stg
BEFORE INSERT OR UPDATE OR DELETE ON stg.cog_commune_snapshot
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_cog_commune_dw ON dw.dim_commune;
CREATE TRIGGER trg_reconciled_immutable_cog_commune_dw
BEFORE INSERT OR UPDATE OR DELETE ON dw.dim_commune
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_cog_movement_stg ON stg.cog_commune_movement;
CREATE TRIGGER trg_reconciled_immutable_cog_movement_stg
BEFORE INSERT OR UPDATE OR DELETE ON stg.cog_commune_movement
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_cog_movement_dw ON dw.ref_commune_movement;
CREATE TRIGGER trg_reconciled_immutable_cog_movement_dw
BEFORE INSERT OR UPDATE OR DELETE ON dw.ref_commune_movement
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

DROP TRIGGER IF EXISTS trg_reconciled_immutable_cog_validation ON infra.cog_artifact_validation;
CREATE TRIGGER trg_reconciled_immutable_cog_validation
BEFORE INSERT OR UPDATE OR DELETE ON infra.cog_artifact_validation
FOR EACH ROW EXECUTE FUNCTION infra.prevent_reconciled_load_mutation();

-- 2) La fermeture d'une observation communale antérieure est réservée à la
-- fonction SCD2 ; les payloads/code/territoires des snapshots déjà chargés restent scellés.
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

    PERFORM set_config('dw.allow_scd2_observation_close', 'on', TRUE);
    UPDATE dw.dim_commune
       SET observed_to = v_snapshot_date,
           is_latest_observed = FALSE
     WHERE code_region = '76'
       AND observed_from < v_snapshot_date
       AND observed_to IS NULL;
    PERFORM set_config('dw.allow_scd2_observation_close', 'off', TRUE);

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

-- 3) Le manifeste et les lignes d'attestation doivent correspondre à l'artefact
-- déjà enregistré dans le lot, pas seulement à une extraction ayant le bon SHA.
CREATE OR REPLACE FUNCTION infra.check_cog_artifact_validation()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_source TEXT;
    v_year SMALLINT;
    v_sha CHAR(64);
    v_expected_source TEXT;
    v_expected_year SMALLINT;
BEGIN
    SELECT s.source_code, x.source_year, x.file_sha256
      INTO v_source, v_year, v_sha
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = NEW.extraction_sk;

    SELECT source_code, source_year
      INTO v_expected_source, v_expected_year
      FROM infra.cog_artifact_contract
     WHERE artifact_name = NEW.artifact_name
       AND target_table = 'infra.cog_artifact_validation';

    IF NOT FOUND
       OR v_source IS DISTINCT FROM v_expected_source
       OR v_year IS DISTINCT FROM v_expected_year
       OR rtrim(v_sha) IS DISTINCT FROM rtrim(NEW.output_sha256)
       OR NOT EXISTS (
           SELECT 1
             FROM infra.load_lot_artifact a
             JOIN infra.load_lot l ON l.load_lot_sk = a.load_lot_sk
            WHERE a.extraction_sk = NEW.extraction_sk
              AND a.artifact_name = NEW.artifact_name
              AND a.target_table = 'infra.cog_artifact_validation'
              AND a.validation_status = 'CONFORME'
              AND a.row_count = NEW.source_row_count
              AND rtrim(a.output_sha256) = rtrim(NEW.output_sha256)
              AND rtrim(l.manifest_sha256) = rtrim(NEW.manifest_sha256)
       ) THEN
        RAISE EXCEPTION 'Attestation COG incohérente avec l''artefact et son manifeste : %', NEW.artifact_name
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

-- 4) Les métadonnées des artefacts sont immuables après validation du lot.
CREATE OR REPLACE FUNCTION infra.prevent_cog_artifact_change_after_conform()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
BEGIN
    SELECT status INTO v_status
      FROM infra.load_lot
     WHERE load_lot_sk = CASE WHEN TG_OP = 'DELETE' THEN OLD.load_lot_sk ELSE NEW.load_lot_sk END;

    IF v_status IN ('CONFORME', 'APPLIED') THEN
        RAISE EXCEPTION 'Artefact COG immuable après conformité du lot %',
            CASE WHEN TG_OP = 'DELETE' THEN OLD.load_lot_sk ELSE NEW.load_lot_sk END
            USING ERRCODE = 'check_violation';
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_cog_artifact_immutable_after_conform ON infra.load_lot_artifact;
CREATE TRIGGER trg_cog_artifact_immutable_after_conform
BEFORE UPDATE OR DELETE ON infra.load_lot_artifact
FOR EACH ROW EXECUTE FUNCTION infra.prevent_cog_artifact_change_after_conform();

-- 5) La publication finale vérifie aussi le SHA du journal et la matérialisation
-- des deux attestations de contrôle.
CREATE OR REPLACE FUNCTION infra.mark_lot_applied(p_load_lot_sk BIGINT)
RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
    v_source_code TEXT;
BEGIN
    SELECT status, source_code INTO v_status, v_source_code
      FROM infra.load_lot
     WHERE load_lot_sk = p_load_lot_sk
     FOR UPDATE;

    IF NOT FOUND OR v_status <> 'CONFORME' THEN
        RAISE EXCEPTION 'Le lot COG doit être CONFORME avant publication DW'
            USING ERRCODE = 'check_violation';
    END IF;

    IF v_source_code = 'COG_INSEE_OCCITANIE' THEN
        IF (SELECT COUNT(*) FROM infra.load_lot_artifact WHERE load_lot_sk = p_load_lot_sk) <> 5
           OR EXISTS (
               SELECT 1
                 FROM infra.load_lot_artifact a
                 JOIN infra.cog_artifact_contract c USING (artifact_name)
                 JOIN infra.load_lot l ON l.load_lot_sk = a.load_lot_sk
                 LEFT JOIN infra.load_journal j
                   ON j.extraction_sk = a.extraction_sk
                  AND j.target_table = a.target_table
                WHERE a.load_lot_sk = p_load_lot_sk
                  AND (
                      a.extraction_sk IS NULL
                      OR a.target_table IS DISTINCT FROM c.target_table
                      OR a.validation_status IS DISTINCT FROM 'CONFORME'
                      OR j.load_journal_sk IS NULL
                      OR j.status IS DISTINCT FROM 'RECONCILED'
                      OR j.reconciled_at IS NULL
                      OR rtrim(j.output_sha256) IS DISTINCT FROM rtrim(a.output_sha256)
                      OR j.expected_rows <> CASE
                          WHEN a.target_table = 'infra.cog_artifact_validation' THEN 1
                          ELSE a.row_count
                      END
                      OR j.staged_rows <> j.expected_rows
                      OR j.inserted_rows + j.identical_rows <> j.expected_rows
                      OR (
                          a.target_table = 'infra.cog_artifact_validation'
                          AND NOT EXISTS (
                              SELECT 1 FROM infra.cog_artifact_validation v
                               WHERE v.extraction_sk = a.extraction_sk
                                 AND v.artifact_name = a.artifact_name
                                 AND v.source_row_count = a.row_count
                                 AND rtrim(v.output_sha256) = rtrim(a.output_sha256)
                                 AND rtrim(v.manifest_sha256) = rtrim(l.manifest_sha256)
                          )
                      )
                  )
           ) THEN
            RAISE EXCEPTION
                'Publication COG refusée : les cinq artefacts doivent être reliés à leur extraction, leur cible, leur SHA, leur attestation éventuelle et un journal réconcilié'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSE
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
            RAISE EXCEPTION 'Tous les artefacts ciblés doivent être réconciliés avant publication'
                USING ERRCODE = 'check_violation';
        END IF;
    END IF;

    UPDATE infra.load_lot
       SET status = 'APPLIED',
           applied_at = now()
     WHERE load_lot_sk = p_load_lot_sk;
END;
$$;

COMMENT ON FUNCTION infra.prevent_reconciled_load_mutation() IS
    'Scelle le staging et les faits après réconciliation ; toute correction requiert une nouvelle extraction.';
COMMENT ON FUNCTION infra.prevent_cog_artifact_change_after_conform() IS
    'Empêche la modification des liens SHA/extraction/cible d''un artefact COG après conformité du lot.';
