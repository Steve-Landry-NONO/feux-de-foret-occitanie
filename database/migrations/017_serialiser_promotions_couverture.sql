-- DW-FINAL-01 — sérialiser les promotions et les changements de couverture.
-- La clé de verrou est le producteur source : les scopes/millésimes d'une source
-- sont sérialisés afin d'empêcher deux transactions de promouvoir des périmètres
-- chevauchants après avoir simultanément observé l'absence de conflit.

CREATE OR REPLACE FUNCTION dw.lock_reference_source_scope(p_source_sk BIGINT)
RETURNS VOID
LANGUAGE plpgsql AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(
        hashtextextended('dw-reference-source:' || p_source_sk::TEXT, 0)
    );
END;
$$;

CREATE OR REPLACE FUNCTION dw.check_reference_loaded_and_reconciled()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
    v_source_code TEXT;
    v_target TEXT;
BEGIN
    IF TG_OP = 'UPDATE'
       AND (
           OLD.source_sk IS DISTINCT FROM NEW.source_sk
           OR OLD.source_year IS DISTINCT FROM NEW.source_year
           OR OLD.scope_hash IS DISTINCT FROM NEW.scope_hash
           OR OLD.extraction_sk IS DISTINCT FROM NEW.extraction_sk
       ) THEN
        RAISE EXCEPTION
            'L''identité d''une référence est immuable ; supprimer puis promouvoir atomiquement une nouvelle photographie'
            USING ERRCODE = 'check_violation';
    END IF;

    PERFORM dw.lock_reference_source_scope(NEW.source_sk);

    SELECT x.completeness_status, s.source_code
      INTO v_status, v_source_code
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = NEW.extraction_sk
       AND x.source_sk = NEW.source_sk
       AND x.source_year = NEW.source_year
       AND x.scope_hash = NEW.scope_hash;

    IF v_status IS DISTINCT FROM 'complete' THEN
        RAISE EXCEPTION 'Extraction % non complète : promotion interdite', NEW.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    v_target := CASE v_source_code
        WHEN 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F' THEN 'dw.f_bdiff_event_version'
        WHEN 'MDF_ARCHIVES_OCCITANIE' THEN 'dw.f_prevision_danger'
        ELSE NULL
    END;

    IF v_target IS NULL OR NOT EXISTS (
        SELECT 1
          FROM infra.load_journal j
         WHERE j.extraction_sk = NEW.extraction_sk
           AND j.target_table = v_target
           AND j.status = 'RECONCILED'
           AND j.reconciled_at IS NOT NULL
    ) THEN
        RAISE EXCEPTION
            'Extraction % non chargée et réconciliée dans la cible attendue (%)',
            NEW.extraction_sk, v_target
            USING ERRCODE = 'check_violation';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM dw.f_source_coverage c
         WHERE c.extraction_sk = NEW.extraction_sk
           AND c.source_sk = NEW.source_sk
           AND c.source_year = NEW.source_year
    ) THEN
        RAISE EXCEPTION
            'Extraction % sans déclaration explicite de couverture territoriale',
            NEW.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    -- Le verrou source est déjà acquis : ce contrôle reste vrai face à une
    -- promotion concurrente sur un autre millésime ou un autre scope.
    IF EXISTS (
        SELECT 1
          FROM dw.dim_extraction_reference r
          JOIN dw.f_source_coverage old_c
            ON old_c.extraction_sk = r.extraction_sk
          JOIN dw.f_source_coverage new_c
            ON new_c.extraction_sk = NEW.extraction_sk
           AND new_c.departement_sk = old_c.departement_sk
           AND new_c.coverage_period && old_c.coverage_period
         WHERE r.source_sk = NEW.source_sk
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Le périmètre de l''extraction % chevauche une photographie déjà référencée',
            NEW.extraction_sk
            USING ERRCODE = 'exclusion_violation';
    END IF;

    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION dw.lock_reference_delete()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    PERFORM dw.lock_reference_source_scope(OLD.source_sk);
    RETURN OLD;
END;
$$;

DROP TRIGGER IF EXISTS trg_reference_scope_delete ON dw.dim_extraction_reference;
CREATE TRIGGER trg_reference_scope_delete
BEFORE DELETE ON dw.dim_extraction_reference
FOR EACH ROW EXECUTE FUNCTION dw.lock_reference_delete();

CREATE OR REPLACE FUNCTION dw.prevent_coverage_change_after_reference()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_extraction_sk BIGINT;
    v_source_sk BIGINT;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_extraction_sk := OLD.extraction_sk;
    ELSE
        v_extraction_sk := NEW.extraction_sk;
    END IF;

    IF TG_OP = 'UPDATE'
       AND (
           OLD.extraction_sk IS DISTINCT FROM NEW.extraction_sk
           OR OLD.source_sk IS DISTINCT FROM NEW.source_sk
           OR OLD.source_year IS DISTINCT FROM NEW.source_year
       ) THEN
        RAISE EXCEPTION 'L''identité d''une ligne de couverture est immuable'
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT source_sk INTO v_source_sk
      FROM dw.dim_extraction
     WHERE extraction_sk = v_extraction_sk;

    IF v_source_sk IS NULL THEN
        RAISE EXCEPTION 'Extraction absente pour la couverture %', v_extraction_sk
            USING ERRCODE = 'foreign_key_violation';
    END IF;

    PERFORM dw.lock_reference_source_scope(v_source_sk);

    IF EXISTS (
        SELECT 1 FROM dw.dim_extraction_reference r
         WHERE r.extraction_sk = v_extraction_sk
    ) THEN
        RAISE EXCEPTION
            'La couverture d''une extraction référencée est immuable (extraction_sk=%)',
            v_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION dw.prevent_reference_scope_overlap_on_coverage()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_source_sk BIGINT;
BEGIN
    SELECT source_sk INTO v_source_sk
      FROM dw.dim_extraction
     WHERE extraction_sk = NEW.extraction_sk;

    IF v_source_sk IS NULL THEN
        RAISE EXCEPTION 'Extraction absente pour la couverture %', NEW.extraction_sk
            USING ERRCODE = 'foreign_key_violation';
    END IF;

    PERFORM dw.lock_reference_source_scope(v_source_sk);

    IF EXISTS (
        SELECT 1
          FROM dw.dim_extraction_reference r
          JOIN dw.f_source_coverage c
            ON c.extraction_sk = r.extraction_sk
           AND c.departement_sk = NEW.departement_sk
           AND c.coverage_period && NEW.coverage_period
         WHERE r.source_sk = v_source_sk
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Couverture chevauchante avec une extraction déjà référencée pour source %',
            v_source_sk
            USING ERRCODE = 'exclusion_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_coverage_no_reference_overlap ON dw.f_source_coverage;
CREATE TRIGGER trg_coverage_no_reference_overlap
BEFORE INSERT OR UPDATE ON dw.f_source_coverage
FOR EACH ROW EXECUTE FUNCTION dw.prevent_reference_scope_overlap_on_coverage();

COMMENT ON FUNCTION dw.lock_reference_source_scope(BIGINT) IS
    'Verrou transactionnel commun à toute promotion/couverture d''une source, pour éviter les courses entre scopes chevauchants.';
COMMENT ON FUNCTION dw.check_reference_loaded_and_reconciled() IS
    'Vérifie la promotion sous verrou transactionnel source : extraction complète, journal cible réconcilié, couverture présente et absence de chevauchement.';
