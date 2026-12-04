-- Empêcher qu'une extraction déjà sélectionnée comme référence soit déclassée.
CREATE OR REPLACE FUNCTION dw.prevent_reference_extraction_demotion()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.completeness_status <> 'complete'
       AND EXISTS (
           SELECT 1
             FROM dw.dim_extraction_reference r
            WHERE r.extraction_sk = OLD.extraction_sk
       ) THEN
        RAISE EXCEPTION
            'Impossible de déclasser une extraction actuellement référencée (extraction_sk=%)',
            OLD.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_prevent_reference_demotion ON dw.dim_extraction;
CREATE TRIGGER trg_prevent_reference_demotion
BEFORE UPDATE OF completeness_status ON dw.dim_extraction
FOR EACH ROW EXECUTE FUNCTION dw.prevent_reference_extraction_demotion();
