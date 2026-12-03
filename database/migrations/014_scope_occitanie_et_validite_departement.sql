-- Le brut MDF/BDIFF reste national et immuable ; le premier lot SQL est strictement
-- limité aux 13 départements d'Occitanie (région 76).
ALTER TABLE stg.mdf_prevision
    ADD CONSTRAINT ck_stg_mdf_occitanie_scope CHECK (
        code_departement_source IN (
            '09', '11', '12', '30', '31', '32', '34',
            '46', '48', '65', '66', '81', '82'
        )
    );

ALTER TABLE dw.f_prevision_danger
    ADD CONSTRAINT ck_prevision_occitanie_scope CHECK (
        code_departement_source IN (
            '09', '11', '12', '30', '31', '32', '34',
            '46', '48', '65', '66', '81', '82'
        )
    );

ALTER TABLE stg.bdiff_event
    ADD CONSTRAINT ck_stg_bdiff_occitanie_scope CHECK (
        code_departement_source IN (
            '09', '11', '12', '30', '31', '32', '34',
            '46', '48', '65', '66', '81', '82'
        )
    );

ALTER TABLE dw.f_bdiff_event_version
    ADD CONSTRAINT ck_bdiff_occitanie_scope CHECK (
        code_departement_source IN (
            '09', '11', '12', '30', '31', '32', '34',
            '46', '48', '65', '66', '81', '82'
        )
    );

COMMENT ON COLUMN dw.dim_departement.valid_from IS
    'Date de validité métier étayée par une source officielle ; ne pas déduire une validité 2024 du seul snapshot COG 2025.';
COMMENT ON COLUMN dw.dim_departement.valid_to IS
    'Borne supérieure exclusive de validité métier étayée ; les faits non résolus à leur date restent en staging/quarantaine.';
COMMENT ON TABLE dw.dim_departement IS
    'Référentiel de résolution temporelle métier. Les snapshots COG sans date d effet démontrée ne doivent pas être convertis en valid_from/valid_to.';


-- La date de validité d'un département doit être accompagnée d'une preuve.
-- Un snapshot COG 2025 seul ne constitue pas une preuve de début de validité.
ALTER TABLE dw.dim_departement
    ADD COLUMN validity_evidence TEXT NOT NULL DEFAULT 'unverified',
    ADD COLUMN validity_source TEXT;

ALTER TABLE dw.dim_departement
    ADD CONSTRAINT ck_departement_validity_evidence CHECK (
        validity_evidence IN (
            'unverified', 'official_movement', 'official_reference', 'verified_source'
        )
        AND (
            (validity_evidence = 'unverified' AND validity_source IS NULL)
            OR
            (validity_evidence <> 'unverified'
                AND validity_source IS NOT NULL
                AND btrim(validity_source) <> '')
        )
    );

CREATE OR REPLACE FUNCTION dw.check_bdiff_department_temporality()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE
    v_code VARCHAR(3);
    v_from DATE;
    v_to DATE;
    v_evidence TEXT;
    v_source TEXT;
BEGIN
    SELECT code_departement, valid_from, valid_to,
           validity_evidence, validity_source
      INTO v_code, v_from, v_to, v_evidence, v_source
      FROM dw.dim_departement
     WHERE departement_sk = NEW.departement_sk;

    IF NOT FOUND THEN
        RETURN NEW;
    END IF;

    IF v_evidence = 'unverified' OR v_source IS NULL THEN
        RAISE EXCEPTION
            'Validité départementale non prouvée pour le code % ; fait BDIFF mis en attente',
            NEW.code_departement_source
            USING ERRCODE = 'check_violation';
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
    v_evidence TEXT;
    v_source TEXT;
BEGIN
    SELECT code_departement, valid_from, valid_to,
           validity_evidence, validity_source
      INTO v_code, v_from, v_to, v_evidence, v_source
      FROM dw.dim_departement
     WHERE departement_sk = NEW.departement_sk;

    IF NOT FOUND THEN
        RETURN NEW;
    END IF;

    IF v_evidence = 'unverified' OR v_source IS NULL THEN
        RAISE EXCEPTION
            'Validité départementale non prouvée pour le code % ; prévision mise en attente',
            NEW.code_departement_source
            USING ERRCODE = 'check_violation';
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

CREATE OR REPLACE VIEW dw.v_bdiff_event_reference AS
SELECT
    e.event_version_sk,
    e.source_sk,
    s.source_code,
    e.extraction_sk,
    e.source_year,
    e.numero_source,
    e.departement_sk,
    d.code_departement,
    e.code_departement_source,
    e.code_insee_source,
    e.date_premiere_alerte,
    e.source_payload,
    e.event_payload_sha256
FROM dw.f_bdiff_event_version AS e
JOIN dw.dim_source AS s ON s.source_sk = e.source_sk
JOIN dw.dim_extraction AS x
  ON x.extraction_sk = e.extraction_sk
 AND x.source_sk = e.source_sk
 AND x.source_year = e.source_year
JOIN dw.dim_extraction_reference AS r
  ON r.extraction_sk = x.extraction_sk
 AND r.source_sk = x.source_sk
 AND r.source_year = x.source_year
 AND r.scope_hash = x.scope_hash
JOIN dw.dim_departement AS d ON d.departement_sk = e.departement_sk
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND d.validity_evidence <> 'unverified'
  AND d.validity_source IS NOT NULL
  AND e.date_premiere_alerte >= d.valid_from
  AND (d.valid_to IS NULL OR e.date_premiere_alerte < d.valid_to);

CREATE OR REPLACE VIEW dw.v_prevision_danger_reference AS
SELECT
    p.prevision_sk,
    p.extraction_sk,
    p.source_year,
    p.departement_sk,
    d.code_departement,
    p.date_validite,
    p.date_reference,
    p.echeance,
    p.niveau_danger,
    p.source_reference_at,
    p.payload_sha256
FROM dw.f_prevision_danger AS p
JOIN dw.dim_extraction AS x
  ON x.extraction_sk = p.extraction_sk
 AND x.source_year = p.source_year
JOIN dw.dim_source AS s ON s.source_sk = x.source_sk
JOIN dw.dim_extraction_reference AS r
  ON r.extraction_sk = x.extraction_sk
 AND r.source_sk = x.source_sk
 AND r.source_year = x.source_year
 AND r.scope_hash = x.scope_hash
JOIN dw.dim_departement AS d ON d.departement_sk = p.departement_sk
WHERE s.source_code = 'MDF_ARCHIVES_OCCITANIE'
  AND d.validity_evidence <> 'unverified'
  AND d.validity_source IS NOT NULL
  AND p.date_validite >= d.valid_from
  AND (d.valid_to IS NULL OR p.date_validite < d.valid_to);

COMMENT ON COLUMN dw.dim_departement.validity_evidence IS
    'Preuve de validité métier ; un snapshot COG seul ne permet pas de renseigner une période rétroactive.';
COMMENT ON COLUMN dw.dim_departement.validity_source IS
    'Référence vérifiable du document, jeu de données ou mouvement justifiant valid_from/valid_to.';
