-- Résolution stricte des faits vers la version départementale valable à la date métier.
ALTER TABLE dw.f_prevision_danger
    ADD COLUMN code_departement_source VARCHAR(3);

UPDATE dw.f_prevision_danger p
   SET code_departement_source = d.code_departement
  FROM dw.dim_departement d
 WHERE d.departement_sk = p.departement_sk;

ALTER TABLE dw.f_prevision_danger
    ALTER COLUMN code_departement_source SET NOT NULL,
    ADD CONSTRAINT ck_prevision_source_department_code
        CHECK (code_departement_source ~ '^[0-9A-Z]{2,3}$');

CREATE OR REPLACE FUNCTION dw.check_bdiff_department_temporality()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE
    v_code VARCHAR(3);
    v_from DATE;
    v_to DATE;
BEGIN
    SELECT code_departement, valid_from, valid_to
      INTO v_code, v_from, v_to
      FROM dw.dim_departement
     WHERE departement_sk = NEW.departement_sk;

    IF v_code IS DISTINCT FROM NEW.code_departement_source
       OR NEW.date_premiere_alerte < v_from
       OR (v_to IS NOT NULL AND NEW.date_premiere_alerte >= v_to) THEN
        RAISE EXCEPTION
            'Rattachement départemental BDIFF incohérent pour la date % et le code %',
            NEW.date_premiere_alerte, NEW.code_departement_source
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION dw.check_prevision_department_temporality()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE
    v_code VARCHAR(3);
    v_from DATE;
    v_to DATE;
BEGIN
    SELECT code_departement, valid_from, valid_to
      INTO v_code, v_from, v_to
      FROM dw.dim_departement
     WHERE departement_sk = NEW.departement_sk;

    IF v_code IS DISTINCT FROM NEW.code_departement_source
       OR NEW.date_validite < v_from
       OR (v_to IS NOT NULL AND NEW.date_validite >= v_to) THEN
        RAISE EXCEPTION
            'Rattachement départemental météo incohérent pour la date % et le code %',
            NEW.date_validite, NEW.code_departement_source
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_bdiff_department_temporality
    ON dw.f_bdiff_event_version;
CREATE TRIGGER trg_bdiff_department_temporality
BEFORE INSERT OR UPDATE OF departement_sk, code_departement_source, date_premiere_alerte
ON dw.f_bdiff_event_version
FOR EACH ROW EXECUTE FUNCTION dw.check_bdiff_department_temporality();

DROP TRIGGER IF EXISTS trg_prevision_department_temporality
    ON dw.f_prevision_danger;
CREATE TRIGGER trg_prevision_department_temporality
BEFORE INSERT OR UPDATE OF departement_sk, code_departement_source, date_validite
ON dw.f_prevision_danger
FOR EACH ROW EXECUTE FUNCTION dw.check_prevision_department_temporality();
