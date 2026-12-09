-- DW-FINAL-01 — durcissement des cardinalités, des références et des historiques.
-- Migration additive : ne pas réécrire les migrations 001–014 déjà appliquées.

-- 1) Réconciliation calculée depuis les tables réellement persistées.
CREATE OR REPLACE FUNCTION infra.actual_load_cardinality(
    p_extraction_sk BIGINT,
    p_target_table TEXT
) RETURNS TABLE(staged_rows BIGINT, target_rows BIGINT)
LANGUAGE plpgsql AS $$
BEGIN
    CASE p_target_table
    WHEN 'dw.f_prevision_danger' THEN
        SELECT COUNT(*) INTO staged_rows FROM stg.mdf_prevision WHERE extraction_sk = p_extraction_sk;
        SELECT COUNT(*) INTO target_rows FROM dw.f_prevision_danger WHERE extraction_sk = p_extraction_sk;
    WHEN 'dw.f_bdiff_event_version' THEN
        SELECT COUNT(*) INTO staged_rows FROM stg.bdiff_event WHERE extraction_sk = p_extraction_sk;
        SELECT COUNT(*) INTO target_rows FROM dw.f_bdiff_event_version WHERE extraction_sk = p_extraction_sk;
    WHEN 'dw.dim_commune' THEN
        SELECT COUNT(*) INTO staged_rows FROM stg.cog_commune_snapshot WHERE extraction_sk = p_extraction_sk;
        SELECT COUNT(*) INTO target_rows FROM dw.dim_commune WHERE extraction_sk = p_extraction_sk;
    WHEN 'dw.ref_commune_movement' THEN
        SELECT COUNT(*) INTO staged_rows FROM stg.cog_commune_movement WHERE extraction_sk = p_extraction_sk;
        SELECT COUNT(*) INTO target_rows FROM dw.ref_commune_movement WHERE extraction_sk = p_extraction_sk;
    WHEN 'infra.cog_artifact_validation' THEN
        SELECT COUNT(*) INTO staged_rows FROM infra.cog_artifact_validation WHERE extraction_sk = p_extraction_sk;
        SELECT COUNT(*) INTO target_rows FROM infra.cog_artifact_validation WHERE extraction_sk = p_extraction_sk;
    ELSE
        RAISE EXCEPTION 'Cible de réconciliation non prise en charge : %', p_target_table
            USING ERRCODE = 'check_violation';
    END CASE;
    RETURN NEXT;
END;
$$;

CREATE OR REPLACE FUNCTION infra.finish_load(
    p_load_journal_sk BIGINT,
    p_staged_rows BIGINT,
    p_inserted_rows BIGINT,
    p_identical_rows BIGINT,
    p_conflict_rows BIGINT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_expected BIGINT;
    v_extraction_sk BIGINT;
    v_target_table TEXT;
    v_actual_staged BIGINT;
    v_actual_target BIGINT;
BEGIN
    SELECT expected_rows, extraction_sk, target_table
      INTO v_expected, v_extraction_sk, v_target_table
      FROM infra.load_journal
     WHERE load_journal_sk = p_load_journal_sk
       AND status = 'LOADING'
     FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Lot absent ou non chargeable : %', p_load_journal_sk
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT c.staged_rows, c.target_rows
      INTO v_actual_staged, v_actual_target
      FROM infra.actual_load_cardinality(v_extraction_sk, v_target_table) c;

    IF p_staged_rows <> v_expected
       OR p_staged_rows <> v_actual_staged
       OR v_actual_staged <> v_actual_target
       OR p_inserted_rows + p_identical_rows <> v_actual_target
       OR p_conflict_rows <> 0 THEN
        RAISE EXCEPTION
            'Réconciliation refusée pour % / extraction % : attendues %, staging déclaré/réel %/%, cible réelle %, insérées %, identiques %, conflits %',
            v_target_table, v_extraction_sk, v_expected, p_staged_rows, v_actual_staged,
            v_actual_target, p_inserted_rows, p_identical_rows, p_conflict_rows
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE infra.load_journal
       SET staged_rows = p_staged_rows,
           inserted_rows = p_inserted_rows,
           identical_rows = p_identical_rows,
           conflict_rows = p_conflict_rows,
           status = 'RECONCILED',
           reconciled_at = now(),
           failed_at = NULL
     WHERE load_journal_sk = p_load_journal_sk;
END;
$$;

-- 2) Une référence ne doit pas voir sa couverture altérée après promotion,
-- y compris par INSERT d'une nouvelle période (cas non couvert auparavant).
DROP TRIGGER IF EXISTS trg_coverage_immutable ON dw.f_source_coverage;
CREATE TRIGGER trg_coverage_immutable
BEFORE INSERT OR UPDATE OR DELETE ON dw.f_source_coverage
FOR EACH ROW EXECUTE FUNCTION dw.prevent_coverage_change_after_reference();

-- 3) Les artefacts COG de production ont tous une identité d'extraction et une cible.
-- Les deux fichiers de contrôle (départements et écarts) ont une cible de validation
-- dédiée et doivent aussi porter un journal réconcilié.
ALTER TABLE infra.load_journal
    DROP CONSTRAINT ck_load_journal_target,
    ADD CONSTRAINT ck_load_journal_target CHECK (
        target_table IN (
            'dw.f_bdiff_event_version',
            'dw.f_prevision_danger',
            'dw.dim_commune',
            'dw.ref_commune_movement',
            'infra.cog_artifact_validation'
        )
    );

ALTER TABLE infra.load_lot_artifact
    DROP CONSTRAINT ck_load_lot_artifact_target,
    ADD CONSTRAINT ck_load_lot_artifact_target CHECK (
        target_table IN (
            'dw.dim_commune',
            'dw.ref_commune_movement',
            'infra.cog_artifact_validation'
        )
    );

CREATE TABLE IF NOT EXISTS infra.cog_artifact_contract (
    artifact_name TEXT PRIMARY KEY,
    source_code TEXT NOT NULL,
    source_year SMALLINT NOT NULL,
    target_table TEXT NOT NULL,
    CONSTRAINT ck_cog_artifact_contract_target CHECK (
        target_table IN ('dw.dim_commune', 'dw.ref_commune_movement', 'infra.cog_artifact_validation')
    )
);

INSERT INTO infra.cog_artifact_contract (artifact_name, source_code, source_year, target_table)
VALUES
    ('occitanie_communes_2024.csv', 'COG_INSEE_OCCITANIE_COMMUNES', 2024, 'dw.dim_commune'),
    ('occitanie_communes_2025.csv', 'COG_INSEE_OCCITANIE_COMMUNES', 2025, 'dw.dim_commune'),
    ('occitanie_departements_2025.csv', 'COG_INSEE_OCCITANIE_DEPARTEMENTS', 2025, 'infra.cog_artifact_validation'),
    ('mouvements_communes_2024_2025.csv', 'COG_INSEE_OCCITANIE_MOUVEMENTS', 2025, 'dw.ref_commune_movement'),
    ('ecarts_communes_2024_2025.csv', 'COG_INSEE_OCCITANIE_ECARTS', 2025, 'infra.cog_artifact_validation')
ON CONFLICT (artifact_name) DO UPDATE
SET source_code = EXCLUDED.source_code,
    source_year = EXCLUDED.source_year,
    target_table = EXCLUDED.target_table;

CREATE TABLE IF NOT EXISTS infra.cog_artifact_validation (
    cog_artifact_validation_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL UNIQUE REFERENCES dw.dim_extraction(extraction_sk),
    artifact_name TEXT NOT NULL REFERENCES infra.cog_artifact_contract(artifact_name),
    source_row_count BIGINT NOT NULL CHECK (source_row_count >= 0),
    output_sha256 CHAR(64) NOT NULL CHECK (output_sha256 ~ '^[0-9a-f]{64}$'),
    manifest_sha256 CHAR(64) NOT NULL CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$'),
    validation_evidence JSONB NOT NULL,
    validated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION infra.check_cog_artifact_mapping()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_lot_source TEXT;
    v_expected_source TEXT;
    v_expected_year SMALLINT;
    v_expected_target TEXT;
    v_actual_source TEXT;
    v_actual_year SMALLINT;
    v_actual_sha CHAR(64);
BEGIN
    SELECT source_code INTO v_lot_source
      FROM infra.load_lot
     WHERE load_lot_sk = NEW.load_lot_sk;

    IF v_lot_source IS DISTINCT FROM 'COG_INSEE_OCCITANIE' THEN
        RETURN NEW;
    END IF;

    IF NEW.extraction_sk IS NULL OR NEW.target_table IS NULL THEN
        RAISE EXCEPTION 'Artefact COG % sans extraction ou cible explicite', NEW.artifact_name
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT source_code, source_year, target_table
      INTO v_expected_source, v_expected_year, v_expected_target
      FROM infra.cog_artifact_contract
     WHERE artifact_name = NEW.artifact_name;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Artefact COG sans contrat : %', NEW.artifact_name
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT s.source_code, x.source_year, x.file_sha256
      INTO v_actual_source, v_actual_year, v_actual_sha
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = NEW.extraction_sk;

    IF v_actual_source IS DISTINCT FROM v_expected_source
       OR v_actual_year IS DISTINCT FROM v_expected_year
       OR NEW.target_table IS DISTINCT FROM v_expected_target
       OR rtrim(v_actual_sha) IS DISTINCT FROM rtrim(NEW.output_sha256)
       OR NEW.validation_status IS DISTINCT FROM 'CONFORME' THEN
        RAISE EXCEPTION
            'Correspondance artefact/extraction/cible invalide pour % : source %, année %, cible %',
            NEW.artifact_name, v_actual_source, v_actual_year, NEW.target_table
            USING ERRCODE = 'check_violation';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_cog_artifact_mapping ON infra.load_lot_artifact;
CREATE TRIGGER trg_cog_artifact_mapping
BEFORE INSERT OR UPDATE ON infra.load_lot_artifact
FOR EACH ROW EXECUTE FUNCTION infra.check_cog_artifact_mapping();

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
       OR rtrim(v_sha) IS DISTINCT FROM rtrim(NEW.output_sha256) THEN
        RAISE EXCEPTION 'Attestation COG incohérente pour %', NEW.artifact_name
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_cog_artifact_validation_identity ON infra.cog_artifact_validation;
CREATE TRIGGER trg_cog_artifact_validation_identity
BEFORE INSERT OR UPDATE ON infra.cog_artifact_validation
FOR EACH ROW EXECUTE FUNCTION infra.check_cog_artifact_validation();

-- 4) Publication COG : chaque artefact doit avoir son journal, même les artefacts
-- de validation qui ne sont pas matérialisés comme dimensions/faits.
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
                 LEFT JOIN infra.load_journal j
                   ON j.extraction_sk = a.extraction_sk
                  AND j.target_table = a.target_table
                WHERE a.load_lot_sk = p_load_lot_sk
                  AND (
                      a.extraction_sk IS NULL
                      OR a.target_table IS DISTINCT FROM c.target_table
                      OR j.load_journal_sk IS NULL
                      OR j.status IS DISTINCT FROM 'RECONCILED'
                      OR j.reconciled_at IS NULL
                      OR j.expected_rows <> CASE
                          WHEN a.target_table = 'infra.cog_artifact_validation' THEN 1
                          ELSE a.row_count
                      END
                      OR j.staged_rows <> j.expected_rows
                      OR j.inserted_rows + j.identical_rows <> j.expected_rows
                  )
           ) THEN
            RAISE EXCEPTION
                'Publication COG refusée : les cinq artefacts doivent être reliés à une extraction, une cible et un journal réconcilié de cardinalité conforme'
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

-- 5) Les intervalles DIM_DEPARTEMENT sont une contrainte de résolution des faits.
-- Toute modification qui exclurait un fait existant (ou le ferait changer de code)
-- est refusée ; la correction passe par une nouvelle version compatible.
CREATE OR REPLACE FUNCTION dw.prevent_department_history_invalidation()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF EXISTS (SELECT 1 FROM dw.f_bdiff_event_version WHERE departement_sk = OLD.departement_sk)
           OR EXISTS (SELECT 1 FROM dw.f_prevision_danger WHERE departement_sk = OLD.departement_sk) THEN
            RAISE EXCEPTION 'Suppression interdite : des faits utilisent la version départementale %',
                OLD.departement_sk USING ERRCODE = 'foreign_key_violation';
        END IF;
        RETURN OLD;
    END IF;

    IF EXISTS (
        SELECT 1
          FROM dw.f_bdiff_event_version f
         WHERE f.departement_sk = OLD.departement_sk
           AND (
               NEW.validity_evidence = 'unverified'
               OR NEW.validity_source IS NULL
               OR f.code_departement_source IS DISTINCT FROM NEW.code_departement
               OR f.date_premiere_alerte < NEW.valid_from
               OR (NEW.valid_to IS NOT NULL AND f.date_premiere_alerte >= NEW.valid_to)
           )
    ) OR EXISTS (
        SELECT 1
          FROM dw.f_prevision_danger f
         WHERE f.departement_sk = OLD.departement_sk
           AND (
               NEW.validity_evidence = 'unverified'
               OR NEW.validity_source IS NULL
               OR f.code_departement_source IS DISTINCT FROM NEW.code_departement
               OR f.date_validite < NEW.valid_from
               OR (NEW.valid_to IS NOT NULL AND f.date_validite >= NEW.valid_to)
           )
    ) THEN
        RAISE EXCEPTION
            'Modification refusée : elle rendrait au moins un fait existant invisible ou mal rattaché pour departement_sk=%',
            OLD.departement_sk USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_department_history_invalidation ON dw.dim_departement;
CREATE TRIGGER trg_department_history_invalidation
BEFORE UPDATE OF code_departement, valid_from, valid_to, validity_evidence, validity_source
    OR DELETE ON dw.dim_departement
FOR EACH ROW EXECUTE FUNCTION dw.prevent_department_history_invalidation();

COMMENT ON FUNCTION infra.finish_load(BIGINT, BIGINT, BIGINT, BIGINT, BIGINT) IS
    'Réconcilie les comptes déclarés avec les cardinalités effectivement présentes en staging et dans la cible DW.';
COMMENT ON TABLE infra.cog_artifact_contract IS
    'Contrat obligatoire des cinq artefacts COG : extraction source/millésime, SHA du fichier et cible physique ou de validation.';
COMMENT ON TABLE infra.cog_artifact_validation IS
    'Attestation persistée pour les artefacts COG de contrôle (départements et écarts), avec leur SHA et leur effectif source.';
COMMENT ON FUNCTION dw.prevent_department_history_invalidation() IS
    'Interdit toute modification ou suppression d''un intervalle DIM_DEPARTEMENT qui rendrait un fait existant invisible ou mal rattaché.';
