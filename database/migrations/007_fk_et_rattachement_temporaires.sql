-- Laisser les FK natives signaler un département inexistant ; le trigger
-- ne contrôle la cohérence temporelle que lorsqu'une dimension existe.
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

    IF NOT FOUND THEN
        RETURN NEW;
    END IF;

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

    IF NOT FOUND THEN
        RETURN NEW;
    END IF;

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
