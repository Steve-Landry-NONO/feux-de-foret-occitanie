-- DW-FINAL-02 — corriger les identités OLD/NEW et borner l'exception SCD2.
-- Migration additive : ne pas modifier 001–017, déjà exécutées sur des bases de recette.

CREATE OR REPLACE FUNCTION infra.prevent_reconciled_load_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_target_table TEXT;
    v_old_extraction_sk BIGINT;
    v_new_extraction_sk BIGINT;
    v_is_reconciled BOOLEAN := FALSE;
    v_scd2_close_allowed BOOLEAN := FALSE;
BEGIN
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

    IF TG_OP IN ('UPDATE', 'DELETE') THEN
        v_old_extraction_sk := OLD.extraction_sk;
    END IF;
    IF TG_OP IN ('UPDATE', 'INSERT') THEN
        v_new_extraction_sk := NEW.extraction_sk;
    END IF;

    -- Un UPDATE doit vérifier les deux côtés de la transition :
    -- l'identité quittée ET l'identité reçue.
    SELECT EXISTS (
        SELECT 1
          FROM infra.load_journal j
         WHERE j.target_table = v_target_table
           AND j.status = 'RECONCILED'
           AND j.extraction_sk IN (
               v_old_extraction_sk,
               v_new_extraction_sk
           )
    ) INTO v_is_reconciled;

    IF v_is_reconciled
       AND TG_TABLE_SCHEMA = 'dw'
       AND TG_TABLE_NAME = 'dim_commune'
       AND TG_OP = 'UPDATE'
       AND current_setting('dw.allow_scd2_observation_close', TRUE) = 'on' THEN
        -- L'exception n'autorise qu'une fermeture de période d'observation :
        -- aucune identité, donnée métier, preuve, empreinte ou date juridique
        -- ne peut changer dans cette transition.
        v_scd2_close_allowed :=
            OLD.observed_to IS NULL
            AND OLD.is_latest_observed IS TRUE
            AND NEW.observed_to IS NOT NULL
            AND NEW.is_latest_observed IS FALSE
            AND OLD.millesime_cog = 2024
            AND NEW.observed_to = DATE '2025-01-01'
            AND NEW.observed_from = DATE '2024-01-01'
            AND (to_jsonb(NEW) - ARRAY['observed_to', 'is_latest_observed'])
                = (to_jsonb(OLD) - ARRAY['observed_to', 'is_latest_observed']);
    END IF;

    IF v_is_reconciled AND NOT v_scd2_close_allowed THEN
        RAISE EXCEPTION
            'Contenu immuable après RECONCILED : % / ancienne extraction % / nouvelle extraction %',
            v_target_table, v_old_extraction_sk, v_new_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION infra.prevent_reconciled_load_mutation() IS
    'Scelle OLD et NEW après RECONCILED ; seule transition SCD2 admise : fermeture de observed_to/is_latest_observed sans changement des autres colonnes.';
