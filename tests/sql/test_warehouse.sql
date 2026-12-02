-- Fixtures synthétiques isolées : tout est annulé à la fin du test.
-- Aucune ligne de ce fichier ne doit être chargée comme donnée métier.
BEGIN;

DO $block$
BEGIN
    IF dw.ensure_date_range(DATE '2024-06-29', DATE '2024-07-03') <> 5 THEN
        RAISE EXCEPTION 'La dimension date ne contient pas les cinq dates attendues';
    END IF;
END;
$block$;

INSERT INTO dw.dim_source (source_code, source_name, producer, distributor)
VALUES
    ('BDIFF_OFFICIEL_OCCITANIE_TYPE_F', 'Fixture BDIFF', 'Fixture', 'Fixture'),
    ('MDF_ARCHIVES_OCCITANIE', 'Fixture météo', 'Fixture', 'Fixture');

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('b', 64), repeat('a', 64),
       'fixture://bdiff-complete', now(), 'test-1', 'complete', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('b', 64), repeat('c', 64),
       'fixture://bdiff-partial', now(), 'test-1', 'partial', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('d', 64), repeat('e', 64),
       'fixture://mdf-complete', now(), 'test-1', 'complete', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'MDF_ARCHIVES_OCCITANIE';

INSERT INTO dw.dim_extraction_reference
    (source_sk, source_year, scope_hash, extraction_sk)
SELECT source_sk, source_year, scope_hash, extraction_sk
FROM dw.dim_extraction
WHERE source_uri IN ('fixture://bdiff-complete', 'fixture://mdf-complete');

DO $block$
DECLARE
    v_partial BIGINT;
    v_source BIGINT;
BEGIN
    SELECT extraction_sk, source_sk INTO v_partial, v_source
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-partial';

    BEGIN
        INSERT INTO dw.dim_extraction_reference
            (source_sk, source_year, scope_hash, extraction_sk)
        VALUES (v_source, 2024, repeat('b', 64), v_partial);
        RAISE EXCEPTION 'Une extraction partielle a été acceptée comme référence';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

DO $block$
DECLARE
    v_complete BIGINT;
BEGIN
    SELECT extraction_sk INTO v_complete
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';

    BEGIN
        UPDATE dw.dim_extraction
           SET completeness_status = 'partial'
         WHERE extraction_sk = v_complete;
        RAISE EXCEPTION 'Une extraction de référence a pu être déclassée';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

-- Deux versions territoriales adjacentes : [2020, 2025) et [2025, infini).
INSERT INTO dw.dim_departement
    (code_departement, libelle, code_region, valid_from, valid_to, is_current)
VALUES
    ('31', 'Haute-Garonne fixture', '76', DATE '2020-01-01', DATE '2025-01-01', FALSE),
    ('31', 'Haute-Garonne fixture', '76', DATE '2025-01-01', NULL, TRUE);

DO $block$
BEGIN
    BEGIN
        INSERT INTO dw.dim_departement
            (code_departement, valid_from, valid_to, is_current)
        VALUES ('31', DATE '2024-06-01', DATE '2025-06-01', FALSE);
        RAISE EXCEPTION 'Une période territoriale chevauchante a été acceptée';
    EXCEPTION WHEN exclusion_violation THEN
        NULL;
    END;

    BEGIN
        INSERT INTO dw.dim_departement
            (code_departement, valid_from, valid_to, is_current)
        VALUES ('32', DATE '2025-01-01', DATE '2024-01-01', FALSE);
        RAISE EXCEPTION 'Une borne temporelle inversée a été acceptée';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

INSERT INTO dw.f_bdiff_event_version
    (source_sk, extraction_sk, source_year, departement_sk,
     numero_source, code_departement_source, code_insee_source,
     date_premiere_alerte, source_payload, event_payload_sha256)
SELECT s.source_sk, x.extraction_sk, 2024, d.departement_sk,
       v.numero, '31', '31555', DATE '2024-07-01',
       jsonb_build_object('fixture', TRUE, 'numero', v.numero),
       repeat(v.hash_char, 64)
FROM dw.dim_source s
JOIN dw.dim_extraction x ON x.source_sk = s.source_sk
JOIN dw.dim_departement d
  ON d.code_departement = '31'
 AND DATE '2024-07-01' >= d.valid_from
 AND (d.valid_to IS NULL OR DATE '2024-07-01' < d.valid_to)
CROSS JOIN (VALUES ('001', '1'), ('002', '2')) AS v(numero, hash_char)
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND x.source_uri = 'fixture://bdiff-complete';

-- Même événement dans une extraction partielle : conservé, mais non sélectionné.
INSERT INTO dw.f_bdiff_event_version
    (source_sk, extraction_sk, source_year, departement_sk,
     numero_source, code_departement_source, code_insee_source,
     date_premiere_alerte, source_payload, event_payload_sha256)
SELECT s.source_sk, x.extraction_sk, 2024, d.departement_sk,
       '001', '31', '31555', DATE '2024-07-01',
       '{"fixture":true,"numero":"001","revision":"partial"}'::jsonb,
       repeat('f', 64)
FROM dw.dim_source s
JOIN dw.dim_extraction x ON x.source_sk = s.source_sk
JOIN dw.dim_departement d
  ON d.code_departement = '31'
 AND DATE '2024-07-01' >= d.valid_from
 AND (d.valid_to IS NULL OR DATE '2024-07-01' < d.valid_to)
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND x.source_uri = 'fixture://bdiff-partial';

DO $block$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_departement BIGINT;
BEGIN
    SELECT s.source_sk, x.extraction_sk, d.departement_sk
      INTO v_source, v_extraction, v_departement
      FROM dw.dim_source s
      JOIN dw.dim_extraction x ON x.source_sk = s.source_sk
      JOIN dw.dim_departement d
        ON d.code_departement = '31'
       AND DATE '2024-07-01' >= d.valid_from
       AND (d.valid_to IS NULL OR DATE '2024-07-01' < d.valid_to)
     WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
       AND x.source_uri = 'fixture://bdiff-complete'
     LIMIT 1;

    BEGIN
        INSERT INTO dw.f_bdiff_event_version
            (source_sk, extraction_sk, source_year, departement_sk,
             numero_source, code_departement_source, date_premiere_alerte,
             source_payload, event_payload_sha256)
        VALUES
            (v_source, v_extraction, 2024, v_departement, '001', '31',
             DATE '2024-07-01', '{"duplicate":true}'::jsonb, repeat('9', 64));
        RAISE EXCEPTION 'Une clé métier événement × extraction dupliquée a été acceptée';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;

    BEGIN
        INSERT INTO dw.f_bdiff_event_version
            (source_sk, extraction_sk, source_year, departement_sk,
             numero_source, code_departement_source, date_premiere_alerte,
             source_payload, event_payload_sha256)
        VALUES
            (v_source, v_extraction, 2024, 999999, '999', '31',
             DATE '2024-07-01', '{"bad_fk":true}'::jsonb, repeat('8', 64));
        RAISE EXCEPTION 'Une clé étrangère département invalide a été acceptée';
    EXCEPTION WHEN foreign_key_violation THEN
        NULL;
    END;
END;
$block$;

-- Quatre jours prévisionnels : deux jours J1+J2 communs, puis un J1 isolé.
INSERT INTO dw.f_prevision_danger
    (extraction_sk, source_year, departement_sk, code_departement_source,
     date_validite, date_reference, echeance, niveau_danger)
SELECT x.extraction_sk, 2024, d.departement_sk, '31',
       v.date_validite, v.date_reference, v.echeance, v.niveau
FROM dw.dim_extraction x
JOIN dw.dim_source s ON s.source_sk = x.source_sk
JOIN dw.dim_departement d ON d.code_departement = '31'
CROSS JOIN (VALUES
    (DATE '2024-07-01', DATE '2024-06-30', 'J+1', 3),
    (DATE '2024-07-01', DATE '2024-06-29', 'J+2', 2),
    (DATE '2024-07-02', DATE '2024-07-01', 'J+1', 1),
    (DATE '2024-07-02', DATE '2024-06-30', 'J+2', 4),
    (DATE '2024-07-03', DATE '2024-07-02', 'J+1', 3)
) AS v(date_validite, date_reference, echeance, niveau)
WHERE s.source_code = 'MDF_ARCHIVES_OCCITANIE'
  AND x.source_uri = 'fixture://mdf-complete'
  AND v.date_validite >= d.valid_from
  AND (d.valid_to IS NULL OR v.date_validite < d.valid_to);

DO $block$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_current_department BIGINT;
BEGIN
    SELECT s.source_sk, x.extraction_sk, d.departement_sk
      INTO v_source, v_extraction, v_current_department
      FROM dw.dim_source s
      JOIN dw.dim_extraction x ON x.source_sk = s.source_sk
      JOIN dw.dim_departement d
        ON d.code_departement = '31' AND d.is_current
     WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
       AND x.source_uri = 'fixture://bdiff-complete'
     LIMIT 1;

    BEGIN
        INSERT INTO dw.f_bdiff_event_version
            (source_sk, extraction_sk, source_year, departement_sk,
             numero_source, code_departement_source, date_premiere_alerte,
             source_payload, event_payload_sha256)
        VALUES
            (v_source, v_extraction, 2024, v_current_department, 'bad-temporal',
             '31', DATE '2024-07-01', '{"bad_temporal":true}'::jsonb, repeat('7', 64));
        RAISE EXCEPTION 'Un fait BDIFF a été rattaché à une version départementale hors période';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

DO $block$
DECLARE
    v_events INTEGER;
    v_days INTEGER;
    v_eligible INTEGER;
    v_fire INTEGER;
    v_covered INTEGER;
BEGIN
    SELECT COUNT(*) INTO v_events FROM dw.v_bdiff_event_reference;
    IF v_events <> 2 THEN
        RAISE EXCEPTION 'La sélection de photographie doit exposer 2 événements, obtenu=%', v_events;
    END IF;

    SELECT COUNT(*) INTO v_days FROM dw.v_jour_feu_reference;
    IF v_days <> 1 THEN
        RAISE EXCEPTION 'Deux événements le même jour doivent produire une journée feu, obtenu=%', v_days;
    END IF;

    SELECT jours_eligibles, jours_avec_feu_observe, jours_feu_couverts
      INTO v_eligible, v_fire, v_covered
      FROM mart.v_q2_q3_j1_j2
     WHERE annee = 2024 AND territoire = '31'
       AND horizon = 'J+1' AND seuil = 2;

    IF v_eligible <> 2 OR v_fire <> 1 OR v_covered <> 1 THEN
        RAISE EXCEPTION
            'KPI fixture inattendu : eligibles=%, feux=%, couverts=%',
            v_eligible, v_fire, v_covered;
    END IF;
END;
$block$;

ROLLBACK;
