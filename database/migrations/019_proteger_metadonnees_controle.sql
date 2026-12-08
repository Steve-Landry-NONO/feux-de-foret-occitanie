-- DW-ACCEL-02 — protéger les métadonnées de contrôle après réconciliation.
-- Migration additive : ne modifie pas les migrations 001–018.
-- Les transitions nominales restent portées par begin_load/finish_load,
-- begin_lot/finish_lot et mark_lot_applied ; les contrôles ci-dessous les
-- revalident au niveau des tables, même en cas d'UPDATE SQL direct.

CREATE OR REPLACE FUNCTION infra.guard_load_journal_metadata()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_actual_staged BIGINT;
    v_actual_target BIGINT;
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status = 'RECONCILED' THEN
            RAISE EXCEPTION 'Un journal RECONCILED est immuable'
                USING ERRCODE = 'check_violation';
        END IF;
        RAISE EXCEPTION 'Les journaux de chargement sont conservés ; utiliser la reprise'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.load_journal_sk IS DISTINCT FROM OLD.load_journal_sk
       OR NEW.extraction_sk IS DISTINCT FROM OLD.extraction_sk
       OR NEW.target_table IS DISTINCT FROM OLD.target_table
       OR NEW.output_sha256 IS DISTINCT FROM OLD.output_sha256 THEN
        RAISE EXCEPTION 'Identité, cible et SHA du journal immuables'
            USING ERRCODE = 'check_violation';
    END IF;

    IF OLD.status = 'RECONCILED' THEN
        IF NEW IS DISTINCT FROM OLD THEN
            RAISE EXCEPTION 'Un journal RECONCILED ne peut être rétrogradé ni réécrit'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.status = 'RECONCILED' THEN
        SELECT c.staged_rows, c.target_rows
          INTO v_actual_staged, v_actual_target
          FROM infra.actual_load_cardinality(NEW.extraction_sk, NEW.target_table) c;
        IF NEW.reconciled_at IS NULL
           OR NEW.failed_at IS NOT NULL
           OR NEW.conflict_rows <> 0
           OR NEW.staged_rows <> NEW.expected_rows
           OR NEW.staged_rows <> v_actual_staged
           OR v_actual_staged <> v_actual_target
           OR NEW.inserted_rows + NEW.identical_rows <> v_actual_target THEN
            RAISE EXCEPTION 'Transition RECONCILED refusée : cardinalités ou métadonnées non conformes'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSIF NEW.status = 'FAILED' THEN
        IF NEW.failed_at IS NULL OR NULLIF(NEW.error_code, '') IS NULL THEN
            RAISE EXCEPTION 'Une transition FAILED exige failed_at et error_code'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSIF NEW.status = 'LOADING' THEN
        IF OLD.status NOT IN ('LOADING', 'FAILED') THEN
            RAISE EXCEPTION 'Transition de journal interdite : % -> %', OLD.status, NEW.status
                USING ERRCODE = 'check_violation';
        END IF;
        IF NEW.reconciled_at IS NOT NULL OR NEW.failed_at IS NOT NULL
           OR NEW.conflict_rows <> 0 THEN
            RAISE EXCEPTION 'Reprise LOADING incohérente'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSE
        RAISE EXCEPTION 'Statut de journal inconnu : %', NEW.status
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_guard_load_journal_metadata ON infra.load_journal;
CREATE TRIGGER trg_guard_load_journal_metadata
BEFORE UPDATE OR DELETE ON infra.load_journal
FOR EACH ROW EXECUTE FUNCTION infra.guard_load_journal_metadata();

CREATE OR REPLACE FUNCTION infra.guard_load_lot_metadata()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_count BIGINT;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Les lots de chargement sont conservés'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.load_lot_sk IS DISTINCT FROM OLD.load_lot_sk
       OR NEW.source_code IS DISTINCT FROM OLD.source_code
       OR NEW.scope_hash IS DISTINCT FROM OLD.scope_hash
       OR NEW.manifest_sha256 IS DISTINCT FROM OLD.manifest_sha256
       OR NEW.expected_artifacts IS DISTINCT FROM OLD.expected_artifacts THEN
        RAISE EXCEPTION 'Identité et manifeste du lot immuables'
            USING ERRCODE = 'check_violation';
    END IF;

    IF OLD.status = 'APPLIED' THEN
        IF NEW IS DISTINCT FROM OLD THEN
            RAISE EXCEPTION 'Un lot APPLIED est immuable'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.status = 'VALIDATING' THEN
        IF OLD.status NOT IN ('VALIDATING', 'FAILED') THEN
            RAISE EXCEPTION 'Reprise de lot interdite : % -> VALIDATING', OLD.status
                USING ERRCODE = 'check_violation';
        END IF;
        IF NEW.conformed_at IS NOT NULL OR NEW.applied_at IS NOT NULL THEN
            RAISE EXCEPTION 'Métadonnées de reprise du lot incohérentes'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSIF NEW.status = 'CONFORME' THEN
        IF OLD.status <> 'VALIDATING' THEN
            RAISE EXCEPTION 'Seul un lot VALIDATING peut devenir CONFORME'
                USING ERRCODE = 'check_violation';
        END IF;
        SELECT COUNT(*) INTO v_count
          FROM infra.load_lot_artifact
         WHERE load_lot_sk = OLD.load_lot_sk
           AND validation_status = 'CONFORME';
        IF v_count <> infra.jsonb_object_count(OLD.expected_artifacts)
           OR EXISTS (
               SELECT 1
                 FROM jsonb_each_text(OLD.expected_artifacts) e
                 LEFT JOIN infra.load_lot_artifact a
                   ON a.load_lot_sk = OLD.load_lot_sk
                  AND a.artifact_name = e.key
                WHERE a.load_lot_artifact_sk IS NULL
                   OR a.validation_status <> 'CONFORME'
                   OR rtrim(a.output_sha256) <> e.value
           )
           OR NEW.conformed_at IS NULL OR NEW.applied_at IS NOT NULL THEN
            RAISE EXCEPTION 'Conformité du lot non démontrée par les cinq artefacts'
                USING ERRCODE = 'check_violation';
        END IF;
    ELSIF NEW.status = 'APPLIED' THEN
        IF OLD.status <> 'CONFORME' OR NEW.applied_at IS NULL
           OR NEW.conformed_at IS DISTINCT FROM OLD.conformed_at THEN
            RAISE EXCEPTION 'Promotion APPLIED du lot invalide'
                USING ERRCODE = 'check_violation';
        END IF;
        IF OLD.source_code = 'COG_INSEE_OCCITANIE' THEN
            IF (SELECT COUNT(*) FROM infra.load_lot_artifact
                 WHERE load_lot_sk = OLD.load_lot_sk) <> infra.jsonb_object_count(OLD.expected_artifacts)
               OR EXISTS (
                   SELECT 1
                     FROM jsonb_each_text(OLD.expected_artifacts) e
                     LEFT JOIN infra.load_lot_artifact a
                       ON a.load_lot_sk = OLD.load_lot_sk
                      AND a.artifact_name = e.key
                     LEFT JOIN infra.cog_artifact_contract c
                       ON c.artifact_name = e.key
                    WHERE a.load_lot_artifact_sk IS NULL
                       OR a.validation_status IS DISTINCT FROM 'CONFORME'
                       OR rtrim(a.output_sha256) IS DISTINCT FROM e.value
                       OR a.target_table IS DISTINCT FROM c.target_table
                       OR a.extraction_sk IS NULL
                       OR NOT EXISTS (
                           SELECT 1
                             FROM infra.load_journal j
                            WHERE j.extraction_sk = a.extraction_sk
                              AND j.target_table = a.target_table
                              AND j.status = 'RECONCILED'
                              AND j.reconciled_at IS NOT NULL
                              AND rtrim(j.output_sha256) = rtrim(a.output_sha256)
                              AND j.expected_rows = CASE
                                  WHEN a.target_table = 'infra.cog_artifact_validation' THEN 1
                                  ELSE a.row_count
                              END
                              AND j.staged_rows = j.expected_rows
                              AND j.inserted_rows + j.identical_rows = j.expected_rows
                       )
                       OR (
                           a.target_table = 'infra.cog_artifact_validation'
                           AND NOT EXISTS (
                               SELECT 1
                                 FROM infra.cog_artifact_validation v
                                 JOIN infra.load_lot l ON l.load_lot_sk = a.load_lot_sk
                                WHERE v.extraction_sk = a.extraction_sk
                                  AND v.artifact_name = a.artifact_name
                                  AND v.source_row_count = a.row_count
                                  AND rtrim(v.output_sha256) = rtrim(a.output_sha256)
                                  AND rtrim(v.manifest_sha256) = rtrim(l.manifest_sha256)
                           )
                       )
               ) THEN
                RAISE EXCEPTION 'Promotion APPLIED COG refusée : cinq artefacts, SHA, cibles, journaux et attestations doivent être réconciliés'
                    USING ERRCODE = 'check_violation';
            END IF;
        ELSE
            -- Les lots génériques conservent le contrat antérieur de 016 :
            -- seuls les artefacts ciblant une table DW exigent un journal réconcilié.
            IF EXISTS (
                SELECT 1
                  FROM infra.load_lot_artifact a
                 WHERE a.load_lot_sk = OLD.load_lot_sk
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
                RAISE EXCEPTION 'Promotion APPLIED refusée : journal cible non réconcilié'
                    USING ERRCODE = 'check_violation';
            END IF;
        END IF;
    ELSE
        RAISE EXCEPTION 'Transition de lot interdite : % -> %', OLD.status, NEW.status
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_guard_load_lot_metadata ON infra.load_lot;
CREATE TRIGGER trg_guard_load_lot_metadata
BEFORE UPDATE OR DELETE ON infra.load_lot
FOR EACH ROW EXECUTE FUNCTION infra.guard_load_lot_metadata();

CREATE OR REPLACE FUNCTION infra.prevent_extraction_metadata_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Une extraction est une identité immuable ; créer une nouvelle extraction pour corriger ses métadonnées'
        USING ERRCODE = 'check_violation';
END;
$$;

DROP TRIGGER IF EXISTS trg_extraction_metadata_immutable ON dw.dim_extraction;
CREATE TRIGGER trg_extraction_metadata_immutable
BEFORE UPDATE OR DELETE ON dw.dim_extraction
FOR EACH ROW EXECUTE FUNCTION infra.prevent_extraction_metadata_mutation();

COMMENT ON FUNCTION infra.guard_load_journal_metadata() IS
    'Interdit toute réécriture après RECONCILED et valide les transitions LOADING/FAILED/RECONCILED.';
COMMENT ON FUNCTION infra.guard_load_lot_metadata() IS
    'Protège identité/manifeste du lot et valide VALIDATING→CONFORME→APPLIED ainsi que la reprise FAILED→VALIDATING.';
COMMENT ON FUNCTION infra.prevent_extraction_metadata_mutation() IS
    'Les métadonnées d’extraction sont append-only ; correction par nouvelle identité/hash.';
