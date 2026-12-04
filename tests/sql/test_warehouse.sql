-- Tests PostgreSQL 16 : fixtures synthétiques strictement transactionnelles.
-- Aucun enregistrement de ce fichier n'est une donnée métier du projet.
BEGIN;

DO $block$
BEGIN
    IF dw.ensure_date_range(DATE '2024-06-29', DATE '2025-01-02') <> 188 THEN
        RAISE EXCEPTION 'La dimension date ne contient pas l''intervalle attendu';
    END IF;
END;
$block$;

INSERT INTO dw.dim_source (source_code, source_name, producer, distributor)
VALUES
    ('BDIFF_OFFICIEL_OCCITANIE_TYPE_F', 'Fixture BDIFF', 'Fixture', 'Fixture'),
    ('MDF_ARCHIVES_OCCITANIE', 'Fixture météo', 'Fixture', 'Fixture'),
    ('COG_INSEE_OCCITANIE_COMMUNES', 'Fixture COG communes', 'INSEE', 'Fixture'),
    ('COG_INSEE_OCCITANIE_MOUVEMENTS', 'Fixture COG mouvements', 'INSEE', 'Fixture');

-- Dimensions départementales : le code est du texte et la résolution est datée.
INSERT INTO dw.dim_departement
    (code_departement, libelle, code_region, valid_from, valid_to, is_current,
     validity_evidence, validity_source)
VALUES
    ('31', 'Haute-Garonne fixture', '76', DATE '2020-01-01', DATE '2025-01-01', FALSE,
     'verified_source', 'fixture://verified-department-history'),
    ('31', 'Haute-Garonne fixture', '76', DATE '2025-01-01', NULL, TRUE,
     'verified_source', 'fixture://verified-department-history'),
    ('32', 'Gers fixture', '76', DATE '2020-01-01', NULL, TRUE,
     'verified_source', 'fixture://verified-department-history'),
    ('09', 'Ariege fixture without proof', '76', DATE '2020-01-01', NULL, TRUE,
     'unverified', NULL);

-- Une extraction BDIFF complète, une partielle et un second scope complet
-- destiné à démontrer le blocage de périmètres chevauchants.
INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('b', 64), repeat('a', 64),
       'fixture://bdiff-complete', TIMESTAMPTZ '2026-12-02 10:00:00+00',
       'test-1', 'complete', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('b', 64), repeat('c', 64),
       'fixture://bdiff-partial', TIMESTAMPTZ '2026-12-02 10:01:00+00',
       'test-1', 'partial', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('d', 64), repeat('e', 64),
       'fixture://bdiff-overlapping-scope', TIMESTAMPTZ '2026-12-02 10:02:00+00',
       'test-1', 'complete', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('f', 64), repeat('1', 64),
       'fixture://mdf-complete', TIMESTAMPTZ '2026-12-02 10:03:00+00',
       'test-1', 'complete', 'not_applicable'
FROM dw.dim_source WHERE source_code = 'MDF_ARCHIVES_OCCITANIE';

-- Extractions COG : deux snapshots datés et un fichier de mouvements séparé.
INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2024, repeat('1', 64), repeat('2', 64),
       'fixture://cog-communes-2024', TIMESTAMPTZ '2026-11-27 20:47:30+00',
       'cog-fixture-1', 'complete', 'verified'
FROM dw.dim_source WHERE source_code = 'COG_INSEE_OCCITANIE_COMMUNES';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2025, repeat('3', 64), repeat('4', 64),
       'fixture://cog-communes-2025', TIMESTAMPTZ '2026-11-27 20:47:30+00',
       'cog-fixture-1', 'complete', 'verified'
FROM dw.dim_source WHERE source_code = 'COG_INSEE_OCCITANIE_COMMUNES';

INSERT INTO dw.dim_extraction
    (source_sk, source_year, scope_hash, file_sha256, source_uri,
     extracted_at, parser_version, completeness_status, tls_status)
SELECT source_sk, 2025, repeat('5', 64), repeat('6', 64),
       'fixture://cog-mouvements-2025', TIMESTAMPTZ '2026-11-27 20:47:30+00',
       'cog-fixture-1', 'complete', 'verified'
FROM dw.dim_source WHERE source_code = 'COG_INSEE_OCCITANIE_MOUVEMENTS';

-- La référence est refusée avant chargement/réconciliation, même si l'extraction
-- est complète et que sa déclaration de couverture est déjà présente.
INSERT INTO dw.f_source_coverage
    (extraction_sk, source_sk, source_year, departement_sk,
     coverage_period, coverage_status, evidence)
SELECT x.extraction_sk, x.source_sk, x.source_year, d.departement_sk,
       daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
       'complete', '{"fixture":true,"coverage":"annual"}'::jsonb
FROM dw.dim_extraction x
JOIN dw.dim_departement d ON d.code_departement = '31' AND d.valid_from = DATE '2020-01-01'
WHERE x.source_uri = 'fixture://bdiff-complete';

DO $block$
DECLARE
    v_source BIGINT;
    v_scope CHAR(64);
    v_extraction BIGINT;
BEGIN
    SELECT source_sk, scope_hash, extraction_sk
      INTO v_source, v_scope, v_extraction
      FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';

    BEGIN
        INSERT INTO dw.dim_extraction_reference
            (source_sk, source_year, scope_hash, extraction_sk)
        VALUES (v_source, 2024, v_scope, v_extraction);
        RAISE EXCEPTION 'Une extraction sans journal réconcilié a été promue';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

-- Déclarer les scopes avant promotion pour tester ensuite l'intersection au moment
-- de sélectionner la deuxième photographie.
INSERT INTO dw.f_source_coverage
    (extraction_sk, source_sk, source_year, departement_sk,
     coverage_period, coverage_status, evidence)
SELECT x.extraction_sk, x.source_sk, x.source_year, d.departement_sk,
       daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
       'complete', '{"fixture":true,"coverage":"same-period-different-scope"}'::jsonb
FROM dw.dim_extraction x
JOIN dw.dim_departement d ON d.code_departement = '31' AND d.valid_from = DATE '2020-01-01'
WHERE x.source_uri = 'fixture://bdiff-overlapping-scope';

-- Couverture MDF explicitement déclarée pour les deux départements du test.
INSERT INTO dw.f_source_coverage
    (extraction_sk, source_sk, source_year, departement_sk,
     coverage_period, coverage_status, evidence)
SELECT x.extraction_sk, x.source_sk, x.source_year, d.departement_sk,
       daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
       'complete', '{"fixture":true,"coverage":"forecast-archive"}'::jsonb
FROM dw.dim_extraction x
JOIN dw.dim_departement d ON d.code_departement IN ('31', '32')
WHERE x.source_uri = 'fixture://mdf-complete';

-- Démonstration du journal : le même SHA est idempotent ; un SHA différent
-- pour la même extraction/cible est un conflit de contenu.
DO $block$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_id BIGINT;
    v_again BIGINT;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';

    v_id := infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                             repeat('7', 64), 'test-1', 2);
    v_again := infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                                repeat('7', 64), 'test-1', 2);
    IF v_id <> v_again THEN
        RAISE EXCEPTION 'Le rejeu du début de chargement a créé un nouveau journal';
    END IF;

    BEGIN
        PERFORM infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                                 repeat('8', 64), 'test-1', 2);
        RAISE EXCEPTION 'Un SHA de sortie différent a été accepté pour la même identité';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;
END;
$block$;

-- Une date de département sans preuve ne peut pas résoudre un fait, même si
-- le code est dans le périmètre et qu'une période a été renseignée.
DO $block$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_department BIGINT;
BEGIN
    SELECT source_sk INTO v_source
    FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';
    SELECT departement_sk INTO v_department
    FROM dw.dim_departement WHERE code_departement = '09';

    BEGIN
        INSERT INTO dw.f_bdiff_event_version
            (source_sk, extraction_sk, source_year, departement_sk,
             numero_source, code_departement_source, date_premiere_alerte,
             source_payload, event_payload_sha256)
        VALUES
            (v_source, v_extraction, 2024, v_department, 'unverified-department',
             '09', DATE '2024-07-01', '{"fixture":true,"unverified":true}'::jsonb,
             repeat('6', 64));
        RAISE EXCEPTION 'Un fait a été chargé avec une validité départementale non prouvée';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

-- BDIFF : deux événements observés le même jour, mais une seule journée feu.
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
CROSS JOIN (VALUES ('001', 'a'), ('002', 'b')) AS v(numero, hash_char)
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND x.source_uri = 'fixture://bdiff-complete';

-- Le staging source doit porter les mêmes deux événements que la cible DW.
INSERT INTO stg.bdiff_event
    (extraction_sk, source_year, source_row_number, numero_source,
     code_departement_source, code_insee_source, date_premiere_alerte,
     source_payload, payload_sha256)
SELECT x.extraction_sk, 2024, v.row_number, v.numero, '31', '31555',
       DATE '2024-07-01',
       jsonb_build_object('fixture', TRUE, 'numero', v.numero),
       repeat(v.hash_char, 64)
FROM dw.dim_extraction x
CROSS JOIN (VALUES (1::BIGINT, '001', 'a'), (2::BIGINT, '002', 'b'))
    AS v(row_number, numero, hash_char)
WHERE x.source_uri = 'fixture://bdiff-complete';

-- Le journal ne passe à RECONCILED que si les cardinalités s'équilibrent.
DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';
    SELECT load_journal_sk INTO v_journal
    FROM infra.load_journal
    WHERE extraction_sk = v_extraction
      AND target_table = 'dw.f_bdiff_event_version';

    PERFORM infra.finish_load(v_journal, 2, 2, 0, 0);
END;
$block$;

-- L'extraction partielle peut être chargée et réconciliée, mais jamais promue.
INSERT INTO dw.f_source_coverage
    (extraction_sk, source_sk, source_year, departement_sk,
     coverage_period, coverage_status, evidence)
SELECT x.extraction_sk, x.source_sk, x.source_year, d.departement_sk,
       daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
       'partial', '{"fixture":true,"coverage":"partial"}'::jsonb
FROM dw.dim_extraction x
JOIN dw.dim_departement d ON d.code_departement = '31' AND d.valid_from = DATE '2020-01-01'
WHERE x.source_uri = 'fixture://bdiff-partial';

DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_source BIGINT;
    v_scope CHAR(64);
BEGIN
    SELECT extraction_sk, source_sk, scope_hash
      INTO v_extraction, v_source, v_scope
      FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-partial';

    v_journal := infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                                  repeat('9', 64), 'test-1', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    BEGIN
        INSERT INTO dw.dim_extraction_reference
            (source_sk, source_year, scope_hash, extraction_sk)
        VALUES (v_source, 2024, v_scope, v_extraction);
        RAISE EXCEPTION 'Une extraction partielle a été promue';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

-- La première extraction complète peut devenir la référence après réconciliation.
INSERT INTO dw.dim_extraction_reference
    (source_sk, source_year, scope_hash, extraction_sk)
SELECT source_sk, source_year, scope_hash, extraction_sk
FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';

-- Un deuxième scope complet, chargé et réconcilié, ne peut pas recouvrir les
-- mêmes dates et le même département que la photographie déjà sélectionnée.
DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_source BIGINT;
    v_scope CHAR(64);
BEGIN
    SELECT extraction_sk, source_sk, scope_hash
      INTO v_extraction, v_source, v_scope
      FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-overlapping-scope';

    v_journal := infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                                  repeat('a', 64), 'test-1', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    BEGIN
        INSERT INTO dw.dim_extraction_reference
            (source_sk, source_year, scope_hash, extraction_sk)
        VALUES (v_source, 2024, v_scope, v_extraction);
        RAISE EXCEPTION 'Deux périmètres de référence chevauchants ont été acceptés';
    EXCEPTION WHEN exclusion_violation THEN
        NULL;
    END;
END;
$block$;

-- Prévisions MDF : une ligne source 42 donne bien deux lignes, J+1 et J+2.
-- Les autres lignes fournissent les paires par jour de validité.
INSERT INTO stg.mdf_prevision
    (extraction_sk, source_year, source_row_number, code_departement_source,
     date_reference, date_validite, echeance, niveau_danger,
     source_reference_at, source_payload, payload_sha256)
SELECT x.extraction_sk, 2024, v.row_number, v.department_code,
       v.reference_date, v.validity_date, v.horizon, v.level,
       v.reference_at, jsonb_build_object('fixture', true, 'row', v.row_number,
                                          'horizon', v.horizon),
       repeat(v.hash_char, 64)
FROM dw.dim_extraction x
CROSS JOIN (VALUES
    (40::BIGINT, '31', DATE '2024-06-29', DATE '2024-07-01', TIMESTAMPTZ '2024-06-29 17:00:00+00', 'J+2', 2, 'c'),
    (42::BIGINT, '31', DATE '2024-06-30', DATE '2024-07-01', TIMESTAMPTZ '2024-06-30 17:00:00+00', 'J+1', 3, 'd'),
    (42::BIGINT, '31', DATE '2024-06-30', DATE '2024-07-02', TIMESTAMPTZ '2024-06-30 17:00:00+00', 'J+2', 4, 'e'),
    (43::BIGINT, '31', DATE '2024-07-01', DATE '2024-07-02', TIMESTAMPTZ '2024-07-01 17:00:00+00', 'J+1', 1, 'f'),
    (44::BIGINT, '32', DATE '2024-06-30', DATE '2024-07-01', TIMESTAMPTZ '2024-06-30 17:00:00+00', 'J+1', 3, '1'),
    (45::BIGINT, '32', DATE '2024-06-29', DATE '2024-07-01', TIMESTAMPTZ '2024-06-29 17:00:00+00', 'J+2', 2, '2')
) AS v(row_number, department_code, reference_date, validity_date, reference_at,
       horizon, level, hash_char)
WHERE x.source_uri = 'fixture://mdf-complete';

-- Le brut est national, mais le premier lot SQL n'accepte que les 13 départements Occitanie.
DO $block$
DECLARE
    v_mdf_extraction BIGINT;
    v_bdiff_extraction BIGINT;
BEGIN
    SELECT extraction_sk INTO v_mdf_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://mdf-complete';
    SELECT extraction_sk INTO v_bdiff_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://bdiff-complete';

    BEGIN
        INSERT INTO stg.mdf_prevision
            (extraction_sk, source_year, source_row_number, code_departement_source,
             date_reference, date_validite, echeance, niveau_danger,
             source_reference_at, source_payload, payload_sha256)
        VALUES
            (v_mdf_extraction, 2024, 998, '75', DATE '2024-07-02', DATE '2024-07-03',
             'J+1', 3, TIMESTAMPTZ '2024-07-02 17:00:00+00',
             '{"fixture":true,"outside_scope":true}'::jsonb, repeat('8', 64));
        RAISE EXCEPTION 'Une prévision hors des 13 départements a été acceptée';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    BEGIN
        INSERT INTO stg.bdiff_event
            (extraction_sk, source_year, source_row_number, numero_source,
             code_departement_source, code_insee_source, date_premiere_alerte,
             source_payload, payload_sha256)
        VALUES
            (v_bdiff_extraction, 2024, 998, 'outside-75',
             '75', '75056', DATE '2024-07-01',
             '{"fixture":true,"outside_scope":true}'::jsonb, repeat('7', 64));
        RAISE EXCEPTION 'Un événement BDIFF hors des 13 départements a été accepté';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END;
$block$;

DO $block$
DECLARE
    v_extraction BIGINT;
    v_count INTEGER;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://mdf-complete';

    SELECT COUNT(*) INTO v_count
      FROM stg.mdf_prevision
     WHERE extraction_sk = v_extraction
       AND source_row_number = 42;

    IF v_count <> 2 THEN
        RAISE EXCEPTION 'Une ligne source doit accepter J+1 et J+2 ; obtenu=%', v_count;
    END IF;

    -- Rejeu identique : même hash, ON CONFLICT DO NOTHING, aucun doublon.
    INSERT INTO stg.mdf_prevision
        (extraction_sk, source_year, source_row_number, code_departement_source,
         date_reference, date_validite, echeance, niveau_danger,
         source_reference_at, source_payload, payload_sha256)
    SELECT extraction_sk, source_year, source_row_number, code_departement_source,
           date_reference, date_validite, echeance, niveau_danger,
           source_reference_at, source_payload, payload_sha256
      FROM stg.mdf_prevision
     WHERE extraction_sk = v_extraction
       AND source_row_number = 42
       AND echeance = 'J+1'
    ON CONFLICT DO NOTHING;

    BEGIN
        INSERT INTO stg.mdf_prevision
            (extraction_sk, source_year, source_row_number, code_departement_source,
             date_reference, date_validite, echeance, niveau_danger,
             source_reference_at, source_payload, payload_sha256)
        SELECT extraction_sk, source_year, source_row_number, code_departement_source,
               date_reference, date_validite, echeance, niveau_danger,
               source_reference_at, source_payload, repeat('9', 64)
          FROM stg.mdf_prevision
         WHERE extraction_sk = v_extraction
           AND source_row_number = 42
           AND echeance = 'J+1';
        RAISE EXCEPTION 'Un contenu divergent pour une même clé staging a été accepté';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;

    SELECT COUNT(*) INTO v_count
      FROM stg.mdf_prevision
     WHERE extraction_sk = v_extraction
       AND source_row_number = 42;
    IF v_count <> 2 THEN
        RAISE EXCEPTION 'Le rejeu staging a modifié la cardinalité de la ligne source';
    END IF;
END;
$block$;

-- Chargement des faits météo : une ligne par département × validité × échéance
-- et extraction ; plusieurs productions ambiguës dans ce grain sont rejetées.
INSERT INTO dw.f_prevision_danger
    (extraction_sk, source_year, departement_sk, code_departement_source,
     date_validite, date_reference, echeance, niveau_danger,
     source_reference_at, source_payload, payload_sha256)
SELECT x.extraction_sk, 2024, d.departement_sk, s.code_departement_source,
       s.date_validite, s.date_reference, s.echeance, s.niveau_danger,
       s.source_reference_at, s.source_payload, s.payload_sha256
FROM stg.mdf_prevision s
JOIN dw.dim_extraction x ON x.extraction_sk = s.extraction_sk
JOIN dw.dim_departement d
  ON d.code_departement = s.code_departement_source
 AND s.date_validite >= d.valid_from
 AND (d.valid_to IS NULL OR s.date_validite < d.valid_to)
WHERE x.source_uri = 'fixture://mdf-complete';

DO $block$
DECLARE
    v_extraction BIGINT;
    v_department BIGINT;
BEGIN
    SELECT x.extraction_sk, d.departement_sk
      INTO v_extraction, v_department
      FROM dw.dim_extraction x
      JOIN dw.dim_departement d ON d.code_departement = '31'
     WHERE x.source_uri = 'fixture://mdf-complete'
       AND d.valid_from = DATE '2020-01-01';

    BEGIN
        INSERT INTO dw.f_prevision_danger
            (extraction_sk, source_year, departement_sk, code_departement_source,
             date_validite, date_reference, echeance, niveau_danger,
             source_reference_at, source_payload, payload_sha256)
        VALUES
            (v_extraction, 2024, v_department, '31',
             DATE '2024-07-01', DATE '2024-06-30', 'J+1', 4,
             TIMESTAMPTZ '2024-06-30 17:00:00+00',
             '{"fixture":true,"ambiguous":true}'::jsonb, repeat('9', 64));
        RAISE EXCEPTION 'Une seconde production divergente sur le même grain a été acceptée';
    EXCEPTION WHEN unique_violation THEN
        NULL;
    END;
END;
$block$;

DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://mdf-complete';

    v_journal := infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                                  repeat('b', 64), 'test-1', 6);
    PERFORM infra.finish_load(v_journal, 6, 6, 0, 0);
END;
$block$;

INSERT INTO dw.dim_extraction_reference
    (source_sk, source_year, scope_hash, extraction_sk)
SELECT source_sk, source_year, scope_hash, extraction_sk
FROM dw.dim_extraction WHERE source_uri = 'fixture://mdf-complete';

-- La vue ne doit jamais utiliser MAX(niveau_danger) pour masquer une ambiguïté.
-- Le grain et les clés garantissent au plus une prévision par échéance.
DO $block$
DECLARE
    v_q2_calculable BOOLEAN;
    v_q2_denominator INTEGER;
    v_q2_numerator INTEGER;
    v_q2_status TEXT;
    v_q3_eligible INTEGER;
    v_q3_surveillance INTEGER;
BEGIN
    SELECT q2_calculable, q2_jours_feu_denominateur,
           q2_jours_feu_couverts, q2_statut_couverture_bdiff,
           q3_jours_eligibles, q3_jours_surveillance
      INTO v_q2_calculable, v_q2_denominator, v_q2_numerator, v_q2_status,
           v_q3_eligible, v_q3_surveillance
      FROM mart.v_q2_q3_j1_j2
     WHERE annee = 2024 AND territoire = '31'
       AND horizon = 'J+1' AND seuil = 2;

    IF v_q2_calculable IS DISTINCT FROM TRUE
       OR v_q2_denominator <> 1
       OR v_q2_numerator <> 1
       OR v_q2_status <> 'COMPLETE' THEN
        RAISE EXCEPTION 'Q2 attendu calculable sous couverture complète ; valeurs %, %, %, %',
            v_q2_calculable, v_q2_denominator, v_q2_numerator, v_q2_status;
    END IF;

    IF v_q3_eligible <> 2 OR v_q3_surveillance <> 1 THEN
        RAISE EXCEPTION 'Q3 doit compter les prévisions indépendamment de Q2 ; valeurs %, %',
            v_q3_eligible, v_q3_surveillance;
    END IF;

    SELECT q2_calculable, q2_jours_feu_denominateur,
           q2_statut_couverture_bdiff, q3_jours_eligibles, q3_jours_surveillance
      INTO v_q2_calculable, v_q2_denominator, v_q2_status,
           v_q3_eligible, v_q3_surveillance
      FROM mart.v_q2_q3_j1_j2
     WHERE annee = 2024 AND territoire = '32'
       AND horizon = 'J+1' AND seuil = 2;

    IF v_q2_calculable IS DISTINCT FROM FALSE
       OR v_q2_denominator IS NOT NULL
       OR v_q2_status <> 'ABSENTE' THEN
        RAISE EXCEPTION 'Q2 doit rester inconnu sans couverture BDIFF : %, %, %',
            v_q2_calculable, v_q2_denominator, v_q2_status;
    END IF;

    IF v_q3_eligible <> 1 OR v_q3_surveillance <> 1 THEN
        RAISE EXCEPTION 'Q3 doit rester calculable sans BDIFF : %, %',
            v_q3_eligible, v_q3_surveillance;
    END IF;
END;
$block$;

-- Une transaction qui échoue ne doit laisser aucune ligne partielle.
DO $block$
DECLARE
    v_extraction BIGINT;
    v_before INTEGER;
    v_after INTEGER;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://mdf-complete';

    SELECT COUNT(*) INTO v_before
    FROM stg.mdf_prevision WHERE extraction_sk = v_extraction;

    BEGIN
        INSERT INTO stg.mdf_prevision
            (extraction_sk, source_year, source_row_number, code_departement_source,
             date_reference, date_validite, echeance, niveau_danger,
             source_reference_at, source_payload, payload_sha256)
        VALUES
            (v_extraction, 2024, 999, '31', DATE '2024-07-02', DATE '2024-07-03',
             'J+1', 3, TIMESTAMPTZ '2024-07-01 17:00:00+00',
             '{"fixture":true,"rollback":true}'::jsonb, repeat('c', 64));
        RAISE EXCEPTION 'échec simulé pour vérifier le rollback';
    EXCEPTION WHEN raise_exception OR check_violation THEN
        NULL;
    END;

    SELECT COUNT(*) INTO v_after
    FROM stg.mdf_prevision WHERE extraction_sk = v_extraction;

    IF v_after <> v_before THEN
        RAISE EXCEPTION 'La transaction en erreur a laissé des lignes staging';
    END IF;
END;
$block$;

-- Référentiel COG : les snapshots restent distincts. Les intervalles observés
-- ne sont pas des validités métier ; celles-ci restent NULL sans preuve DATE_EFF.
INSERT INTO stg.cog_commune_snapshot
    (extraction_sk, source_year, source_row_number, code_insee,
     code_departement, code_region, type_com, libelle, ncc,
     source_payload, payload_sha256)
SELECT x.extraction_sk, 2024, v.row_number, v.code, v.dep, '76', 'COM',
       v.label, upper(v.label),
       jsonb_build_object('fixture', true, 'code', v.code, 'label', v.label),
       repeat(v.hash_char, 64)
FROM dw.dim_extraction x
CROSS JOIN (VALUES
    (1::BIGINT, '09001', '09', 'Aigues-Juntes', '1'),
    (2::BIGINT, '31001', '31', 'Commune test 31', '2')
) AS v(row_number, code, dep, label, hash_char)
WHERE x.source_uri = 'fixture://cog-communes-2024';

INSERT INTO stg.cog_commune_snapshot
    (extraction_sk, source_year, source_row_number, code_insee,
     code_departement, code_region, type_com, libelle, ncc,
     source_payload, payload_sha256)
SELECT x.extraction_sk, 2025, v.row_number, v.code, v.dep, '76', 'COM',
       v.label, upper(v.label),
       jsonb_build_object('fixture', true, 'code', v.code, 'label', v.label),
       repeat(v.hash_char, 64)
FROM dw.dim_extraction x
CROSS JOIN (VALUES
    (1::BIGINT, '09001', '31', 'Aigues-Juntes — rattachement modifié (fixture)', '4'),
    (2::BIGINT, '31001', '31', 'Commune test 31 renommée', '4')
) AS v(row_number, code, dep, label, hash_char)
WHERE x.source_uri = 'fixture://cog-communes-2025';

-- Mouvement officiel conservé comme relation avant/après, sans jointure directe
-- aux faits et sans fabriquer une correspondance 1:1.
INSERT INTO stg.cog_commune_movement
    (extraction_sk, source_year, source_row_number, date_effect, mod,
     typecom_av, code_insee_av, libelle_av, typecom_ap, code_insee_ap,
     libelle_ap, source_payload, payload_sha256)
SELECT extraction_sk, 2025, 1, DATE '2025-01-01', '32',
       'COM', '09287', 'Senconac', 'COM', '09088',
       'Caychax-et-Senconac',
       '{"fixture":true,"DATE_EFF":"2025-01-01","COM_AV":"09287","COM_AP":"09088"}'::jsonb,
       repeat('f', 64)
FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-mouvements-2025';



-- Le lot COG n'est publiable qu'après conformité des cinq sorties du manifeste.
DO $block$
DECLARE
    v_lot BIGINT;
    v_extraction_2024 BIGINT;
    v_extraction_2025 BIGINT;
    v_extraction_mvt BIGINT;
    v_expected JSONB := jsonb_build_object(
        'occitanie_communes_2024.csv', repeat('a', 64),
        'occitanie_communes_2025.csv', repeat('b', 64),
        'occitanie_departements_2025.csv', repeat('c', 64),
        'mouvements_communes_2024_2025.csv', repeat('d', 64),
        'ecarts_communes_2024_2025.csv', repeat('e', 64)
    );
BEGIN
    SELECT extraction_sk INTO v_extraction_2024
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-communes-2024';
    SELECT extraction_sk INTO v_extraction_2025
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-communes-2025';
    SELECT extraction_sk INTO v_extraction_mvt
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-mouvements-2025';

    v_lot := infra.begin_lot(
        'COG_INSEE_OCCITANIE_LOT', repeat('9', 64), repeat('8', 64), v_expected
    );

    PERFORM infra.register_lot_artifact(
        v_lot, 'occitanie_communes_2024.csv', repeat('a', 64), 2,
        'CONFORME', v_extraction_2024, 'dw.dim_commune'
    );
    PERFORM infra.register_lot_artifact(
        v_lot, 'occitanie_communes_2025.csv', repeat('b', 64), 2,
        'CONFORME', v_extraction_2025, 'dw.dim_commune'
    );
    PERFORM infra.register_lot_artifact(
        v_lot, 'occitanie_departements_2025.csv', repeat('c', 64), 13,
        'CONFORME', NULL, NULL
    );
    PERFORM infra.register_lot_artifact(
        v_lot, 'mouvements_communes_2024_2025.csv', repeat('d', 64), 1,
        'CONFORME', v_extraction_mvt, 'dw.ref_commune_movement'
    );

    BEGIN
        PERFORM infra.finish_lot(v_lot);
        RAISE EXCEPTION 'Un lot COG incomplet a été publié';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    PERFORM infra.register_lot_artifact(
        v_lot, 'ecarts_communes_2024_2025.csv', repeat('e', 64), 1,
        'CONFORME', NULL, NULL
    );
    PERFORM infra.finish_lot(v_lot);
END;
$block$;

-- Une erreur après application du premier snapshot annule tout le sous-lot COG.
DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_count BIGINT;
    v_dimension_rows INTEGER;
    v_journal_rows INTEGER;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-communes-2024';

    BEGIN
        v_journal := infra.begin_load(v_extraction, 'dw.dim_commune',
                                      repeat('d', 64), 'cog-fixture-1', 2);
        v_count := dw.apply_commune_snapshot(v_extraction);
        PERFORM infra.finish_load(v_journal, v_count, v_count, 0, 0);
        RAISE EXCEPTION 'échec simulé après le premier snapshot COG';
    EXCEPTION WHEN raise_exception THEN
        NULL;
    END;

    SELECT COUNT(*) INTO v_dimension_rows FROM dw.dim_commune;
    SELECT COUNT(*) INTO v_journal_rows
      FROM infra.load_journal
     WHERE extraction_sk = v_extraction
       AND target_table = 'dw.dim_commune';

    IF v_dimension_rows <> 0 OR v_journal_rows <> 0 THEN
        RAISE EXCEPTION
            'Le rollback du sous-lot COG a laissé des lignes dimension=% journal=%',
            v_dimension_rows, v_journal_rows;
    END IF;
END;
$block$;

DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_count BIGINT;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-communes-2024';
    v_journal := infra.begin_load(v_extraction, 'dw.dim_commune',
                                  repeat('d', 64), 'cog-fixture-1', 2);
    v_count := dw.apply_commune_snapshot(v_extraction);
    PERFORM infra.finish_load(v_journal, v_count, v_count, 0, 0);

    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-communes-2025';
    v_journal := infra.begin_load(v_extraction, 'dw.dim_commune',
                                  repeat('e', 64), 'cog-fixture-1', 2);
    v_count := dw.apply_commune_snapshot(v_extraction);
    PERFORM infra.finish_load(v_journal, v_count, v_count, 0, 0);
END;
$block$;

DO $block$
DECLARE
    v_old_end DATE;
    v_business_from DATE;
    v_latest BOOLEAN;
    v_dep_2024 VARCHAR(3);
    v_dep_2025 VARCHAR(3);
BEGIN
    SELECT observed_to, business_valid_from
      INTO v_old_end, v_business_from
      FROM dw.dim_commune
     WHERE code_insee = '31001' AND millesime_cog = 2024;

    SELECT is_latest_observed INTO v_latest
      FROM dw.dim_commune
     WHERE code_insee = '31001' AND millesime_cog = 2025;

    SELECT code_departement INTO v_dep_2024
      FROM dw.dim_commune WHERE code_insee = '09001' AND millesime_cog = 2024;
    SELECT code_departement INTO v_dep_2025
      FROM dw.dim_commune WHERE code_insee = '09001' AND millesime_cog = 2025;

    IF v_old_end <> DATE '2025-01-01'
       OR v_business_from IS NOT NULL
       OR v_latest IS DISTINCT FROM TRUE
       OR v_dep_2024 IS DISTINCT FROM '09'
       OR v_dep_2025 IS DISTINCT FROM '31' THEN
        RAISE EXCEPTION
            'SCD2 COG incohérent : fin observation %, validité métier %, latest %, département 2024/2025 %/%',
            v_old_end, v_business_from, v_latest, v_dep_2024, v_dep_2025;
    END IF;
END;
$block$;

-- Le GUC ne doit jamais autoriser une modification de payload ni une fermeture
-- hors de la transition d'observation strictement prévue (COG 2024 -> 2025).
DO $block$
DECLARE
    v_rejected BOOLEAN := FALSE;
BEGIN
    PERFORM set_config('dw.allow_scd2_observation_close', 'on', TRUE);

    BEGIN
        UPDATE dw.dim_commune
           SET libelle = libelle || ' modification interdite'
         WHERE code_insee = '31001' AND millesime_cog = 2024;
        RAISE EXCEPTION 'Le GUC SCD2 a autorisé une modification de payload';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    PERFORM set_config('dw.allow_scd2_observation_close', 'off', TRUE);
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Le payload communal réconcilié reste modifiable';
    END IF;

    v_rejected := FALSE;
    PERFORM set_config('dw.allow_scd2_observation_close', 'on', TRUE);
    BEGIN
        UPDATE dw.dim_commune
           SET observed_to = DATE '2026-01-01',
               is_latest_observed = FALSE
         WHERE code_insee = '31001' AND millesime_cog = 2025;
        RAISE EXCEPTION 'Une fermeture SCD2 2025 -> 2026 non supportée a été autorisée';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    PERFORM set_config('dw.allow_scd2_observation_close', 'off', TRUE);
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'L''exception SCD2 accepte une transition non autorisée';
    END IF;
END;
$block$;


DO $block$
DECLARE
    v_extraction BIGINT;
    v_journal BIGINT;
    v_count BIGINT;
    v_effect DATE;
    v_lot BIGINT;
    v_lot_status TEXT;
BEGIN
    SELECT extraction_sk INTO v_extraction
    FROM dw.dim_extraction WHERE source_uri = 'fixture://cog-mouvements-2025';

    v_journal := infra.begin_load(v_extraction, 'dw.ref_commune_movement',
                                  repeat('a', 64), 'cog-fixture-1', 1);
    v_count := dw.apply_commune_movements(v_extraction);
    PERFORM infra.finish_load(v_journal, v_count, v_count, 0, 0);

    SELECT date_effect INTO v_effect
    FROM dw.ref_commune_movement WHERE extraction_sk = v_extraction;

    SELECT load_lot_sk INTO v_lot
    FROM infra.load_lot WHERE source_code = 'COG_INSEE_OCCITANIE_LOT';
    PERFORM infra.mark_lot_applied(v_lot);

    SELECT status INTO v_lot_status
    FROM infra.load_lot WHERE load_lot_sk = v_lot;

    IF v_count <> 1 OR v_effect <> DATE '2025-01-01'
       OR v_lot_status <> 'APPLIED' THEN
        RAISE EXCEPTION 'Le mouvement INSEE ou la publication atomique du lot COG a échoué';
    END IF;
END;
$block$;

-- Exécuter les scripts d'audit Q2/Q3 sur les fixtures sélectionnées en référence.
-- Ces résultats sont uniquement des tests de mécanique SQL, jamais des KPI réels.
\i scripts/db/reconcile-j1-j2.sql
\i scripts/db/reconcile-q3.sql

-- Promotion d'une nouvelle photographie pour le même scope : remplacement atomique
-- de la référence après réconciliation. Les versions et faits historiques restent.
DO $block$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_journal BIGINT;
    v_event_count INTEGER;
BEGIN
    SELECT source_sk INTO v_source
    FROM dw.dim_source WHERE source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2024, repeat('b', 64), repeat('7', 64),
         'fixture://bdiff-refresh', TIMESTAMPTZ '2026-12-02 10:10:00+00',
         'test-1', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    v_journal := infra.begin_load(v_extraction, 'dw.f_bdiff_event_version',
                                  repeat('c', 64), 'test-1', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    -- La suppression et la réinsertion sont dans la même transaction :
    -- aucune session ne voit un état intermédiaire sans photographie.
    DELETE FROM dw.dim_extraction_reference
     WHERE source_sk = v_source
       AND source_year = 2024
       AND scope_hash = repeat('b', 64);

    INSERT INTO dw.f_source_coverage
        (extraction_sk, source_sk, source_year, departement_sk,
         coverage_period, coverage_status, evidence)
    SELECT v_extraction, v_source, 2024, d.departement_sk,
           daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
           'complete', '{"fixture":true,"coverage":"replacement-snapshot"}'::jsonb
      FROM dw.dim_departement d
     WHERE d.code_departement = '31'
       AND d.valid_from = DATE '2020-01-01';

    INSERT INTO dw.dim_extraction_reference
        (source_sk, source_year, scope_hash, extraction_sk)
    VALUES (v_source, 2024, repeat('b', 64), v_extraction);

    SELECT COUNT(*) INTO v_event_count
      FROM dw.v_bdiff_event_reference
     WHERE source_year = 2024;

    IF v_event_count <> 0 THEN
        RAISE EXCEPTION
            'La vue de référence doit lire uniquement la nouvelle photographie, obtenu=%',
            v_event_count;
    END IF;

    -- Un remplacement qui échoue après suppression doit restaurer l'ancienne
    -- référence par rollback de la sous-transaction.
    BEGIN
        DELETE FROM dw.dim_extraction_reference
         WHERE source_sk = v_source AND source_year = 2024;
        INSERT INTO dw.dim_extraction_reference
            (source_sk, source_year, scope_hash, extraction_sk)
        SELECT source_sk, source_year, scope_hash, extraction_sk
          FROM dw.dim_extraction
         WHERE source_uri = 'fixture://bdiff-partial';
        RAISE EXCEPTION 'Une extraction partielle a été promue pendant le remplacement';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    IF NOT EXISTS (
        SELECT 1 FROM dw.dim_extraction_reference
         WHERE source_sk = v_source
           AND source_year = 2024
           AND extraction_sk = v_extraction
    ) THEN
        RAISE EXCEPTION 'Le rollback du remplacement n''a pas restauré l''ancienne référence';
    END IF;
END;
$block$;

ROLLBACK;
