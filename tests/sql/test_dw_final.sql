-- DW-FINAL-01 — scénarios PostgreSQL 16 sur les protections finales.
-- Exécuté après test_warehouse.sql ; toutes les données sont synthétiques et annulées.
BEGIN;

DO $$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_department BIGINT;
    v_journal BIGINT;
    v_reference_rejected BOOLEAN := FALSE;
    v_lock_before INTEGER;
    v_lock_after INTEGER;
    v_other_extraction BIGINT;
    v_rejected BOOLEAN := FALSE;
BEGIN
    INSERT INTO dw.dim_source (source_code, source_name)
    VALUES ('DW_FINAL_MDF', 'Fixture DW-FINAL-01')
    RETURNING source_sk INTO v_source;

    SELECT COUNT(*) INTO v_lock_before
      FROM pg_locks WHERE locktype = 'advisory' AND pid = pg_backend_pid();
    PERFORM dw.lock_reference_source_scope(v_source);
    SELECT COUNT(*) INTO v_lock_after
      FROM pg_locks WHERE locktype = 'advisory' AND pid = pg_backend_pid();
    IF v_lock_after <= v_lock_before THEN
        RAISE EXCEPTION 'Le verrou transactionnel de promotion par source n''a pas été acquis';
    END IF;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2024, repeat('a', 64), repeat('b', 64), 'fixture://dw-final-fact',
         TIMESTAMPTZ '2026-12-03 12:00:00+00', 'dw-final-1', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    INSERT INTO dw.dim_departement
        (code_departement, libelle, code_region, valid_from, valid_to, is_current,
         validity_evidence, validity_source)
    VALUES ('31', 'Haute-Garonne fixture', '76', DATE '2020-01-01', NULL, TRUE,
            'official_reference', 'fixture://preuve-departement-31')
    RETURNING departement_sk INTO v_department;

    PERFORM dw.ensure_date_range(DATE '2024-01-01', DATE '2024-01-05');

    INSERT INTO dw.f_prevision_danger
        (extraction_sk, source_year, departement_sk, code_departement_source,
         date_validite, date_reference, echeance, niveau_danger, source_reference_at,
         source_payload, payload_sha256)
    VALUES
        (v_extraction, 2024, v_department, '31', DATE '2024-01-03', DATE '2024-01-02',
         'J+1', 3, TIMESTAMPTZ '2024-01-02 08:00:00+00',
         '{"fixture":true}'::jsonb, repeat('c', 64));

    INSERT INTO stg.mdf_prevision
        (extraction_sk, source_year, source_row_number, code_departement_source,
         date_reference, date_validite, echeance, niveau_danger, source_reference_at,
         source_payload, payload_sha256)
    VALUES
        (v_extraction, 2024, 1, '31', DATE '2024-01-02', DATE '2024-01-03',
         'J+1', 3, TIMESTAMPTZ '2024-01-02 08:00:00+00',
         '{"fixture":true}'::jsonb, repeat('c', 64));

    v_journal := infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                                  repeat('c',64), 'dw-final-1', 1);
    PERFORM infra.finish_load(v_journal, 1, 1, 0, 0);

    -- Le même contenu ne peut plus être modifié après réconciliation.
    BEGIN
        UPDATE dw.f_prevision_danger SET niveau_danger = 4
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION 'Un fait réconcilié a été modifié';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
    BEGIN
        UPDATE stg.mdf_prevision SET niveau_danger = 4
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION 'Un staging réconcilié a été modifié';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    -- Un UPDATE doit sceller l'identité OLD si elle est RECONCILED,
    -- même lorsque NEW pointe vers une extraction non réconciliée.
    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2024, repeat('d', 64), repeat('e', 64), 'fixture://dw-final-old-identity',
         TIMESTAMPTZ '2026-12-04 08:00:00+00', 'dw-final-2', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_other_extraction;

    BEGIN
        UPDATE dw.f_prevision_danger
           SET extraction_sk = v_other_extraction
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION 'Un UPDATE a déplacé un fait hors de son identité OLD réconciliée';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Le scellement ne contrôle pas l''identité OLD';
    END IF;

    -- Inversement, l'identité NEW doit être contrôlée même si OLD n'est pas réconciliée.
    INSERT INTO dw.f_prevision_danger
        (extraction_sk, source_year, departement_sk, code_departement_source,
         date_validite, date_reference, echeance, niveau_danger, source_reference_at,
         source_payload, payload_sha256)
    VALUES
        (v_other_extraction, 2024, v_department, '31', DATE '2024-01-04', DATE '2024-01-03',
         'J+1', 2, TIMESTAMPTZ '2024-01-03 08:00:00+00',
         '{"fixture":true,"row":"new-identity"}'::jsonb, repeat('d', 64));

    v_rejected := FALSE;
    BEGIN
        UPDATE dw.f_prevision_danger
           SET extraction_sk = v_extraction
         WHERE extraction_sk = v_other_extraction;
        RAISE EXCEPTION 'Un UPDATE a déplacé un fait vers une identité NEW réconciliée';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Le scellement ne contrôle pas l''identité NEW';
    END IF;

    -- Réduire la borne haute au jour du fait rendrait celui-ci hors intervalle [from,to).
    BEGIN
        UPDATE dw.dim_departement
           SET valid_to = DATE '2024-01-03', is_current = FALSE
         WHERE departement_sk = v_department;
    EXCEPTION WHEN check_violation THEN
        v_reference_rejected := TRUE;
    END;
    IF NOT v_reference_rejected THEN
        RAISE EXCEPTION 'Une borne historique a rendu un fait existant invisible';
    END IF;

    v_reference_rejected := FALSE;
    BEGIN
        UPDATE dw.dim_departement
           SET validity_evidence = 'unverified', validity_source = NULL
         WHERE departement_sk = v_department;
    EXCEPTION WHEN check_violation THEN
        v_reference_rejected := TRUE;
    END;
    IF NOT v_reference_rejected THEN
        RAISE EXCEPTION 'Une preuve de validité a été retirée malgré un fait existant';
    END IF;
END;
$$;

-- La cardinalité déclarée par l'appelant doit correspondre aux lignes réelles
-- présentes en staging ET dans la cible, pas seulement à deux nombres transmis.
DO $$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_journal BIGINT;
    v_rejected BOOLEAN := FALSE;
BEGIN
    INSERT INTO dw.dim_source (source_code, source_name)
    VALUES ('DW_FINAL_CARDINALITY', 'Fixture cardinalité')
    RETURNING source_sk INTO v_source;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2025, repeat('d', 64), repeat('e', 64), 'fixture://dw-final-cardinality',
         TIMESTAMPTZ '2026-12-03 12:00:00+00', 'dw-final-1', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    INSERT INTO stg.mdf_prevision
        (extraction_sk, source_year, source_row_number, code_departement_source,
         date_reference, date_validite, echeance, niveau_danger, source_reference_at,
         source_payload, payload_sha256)
    VALUES
        (v_extraction, 2025, 1, '31', DATE '2025-07-01', DATE '2025-07-02',
         'J+1', 3, TIMESTAMPTZ '2025-07-01 08:00:00+00',
         '{"fixture":true}'::jsonb, repeat('f', 64));

    v_journal := infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                                  repeat('1', 64), 'dw-final-1', 1);
    BEGIN
        PERFORM infra.finish_load(v_journal, 1, 1, 0, 0);
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'finish_load a accepté une cible vide avec un staging réel';
    END IF;
END;
$$;

-- Après promotion, même l'ajout d'une période de couverture est interdit.
DO $$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_department BIGINT;
    v_journal BIGINT;
    v_rejected BOOLEAN := FALSE;
BEGIN
    INSERT INTO dw.dim_source (source_code, source_name)
    VALUES ('MDF_ARCHIVES_OCCITANIE', 'Fixture couverture DW-FINAL-01')
    RETURNING source_sk INTO v_source;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2024, repeat('2',64), repeat('3',64), 'fixture://dw-final-coverage',
         TIMESTAMPTZ '2026-12-03 12:00:00+00', 'dw-final-1', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    SELECT departement_sk INTO v_department
      FROM dw.dim_departement WHERE code_departement = '31';

    v_journal := infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                                  repeat('4',64), 'dw-final-1', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    INSERT INTO dw.f_source_coverage
        (extraction_sk, source_sk, source_year, departement_sk,
         coverage_period, coverage_status, evidence)
    VALUES
        (v_extraction, v_source, 2024, v_department,
         daterange(DATE '2024-01-01', DATE '2024-02-01', '[)'),
         'complete', '{"fixture":true,"coverage":"initial"}'::jsonb);

    INSERT INTO dw.dim_extraction_reference
        (source_sk, source_year, scope_hash, extraction_sk)
    VALUES (v_source, 2024, repeat('2',64), v_extraction);

    BEGIN
        INSERT INTO dw.f_source_coverage
            (extraction_sk, source_sk, source_year, departement_sk,
             coverage_period, coverage_status, evidence)
        VALUES
            (v_extraction, v_source, 2024, v_department,
             daterange(DATE '2024-02-01', DATE '2024-03-01', '[)'),
             'complete', '{"fixture":true,"coverage":"late-addition"}'::jsonb);
        RAISE EXCEPTION 'Une couverture a été ajoutée après promotion';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'La couverture d''une référence n''est pas immuable';
    END IF;
END;
$$;

-- Le contrat de production COG exige les cinq correspondances exactes.
DO $$
DECLARE
    v_lot BIGINT;
    v_expected JSONB := jsonb_build_object(
        'occitanie_communes_2024.csv', repeat('a', 64),
        'occitanie_communes_2025.csv', repeat('b', 64),
        'occitanie_departements_2025.csv', repeat('c', 64),
        'mouvements_communes_2024_2025.csv', repeat('d', 64),
        'ecarts_communes_2024_2025.csv', repeat('e', 64)
    );
    v_artifact RECORD;
    v_source BIGINT;
    v_extraction BIGINT;
    v_journal BIGINT;
    v_mapping JSONB := jsonb_build_array(
        jsonb_build_object('artifact','occitanie_communes_2024.csv','source','COG_INSEE_OCCITANIE_COMMUNES','year',2024,'target','dw.dim_commune','sha',repeat('a',64),'rows',0),
        jsonb_build_object('artifact','occitanie_communes_2025.csv','source','COG_INSEE_OCCITANIE_COMMUNES','year',2025,'target','dw.dim_commune','sha',repeat('b',64),'rows',0),
        jsonb_build_object('artifact','occitanie_departements_2025.csv','source','COG_INSEE_OCCITANIE_DEPARTEMENTS','year',2025,'target','infra.cog_artifact_validation','sha',repeat('c',64),'rows',13),
        jsonb_build_object('artifact','mouvements_communes_2024_2025.csv','source','COG_INSEE_OCCITANIE_MOUVEMENTS','year',2025,'target','dw.ref_commune_movement','sha',repeat('d',64),'rows',0),
        jsonb_build_object('artifact','ecarts_communes_2024_2025.csv','source','COG_INSEE_OCCITANIE_ECARTS','year',2025,'target','infra.cog_artifact_validation','sha',repeat('e',64),'rows',15)
    );
    v_missing_journal_rejected BOOLEAN := FALSE;
    v_mutation_rejected BOOLEAN := FALSE;
BEGIN
    v_lot := infra.begin_lot('COG_INSEE_OCCITANIE', repeat('9',64), repeat('8',64), v_expected);

    FOR v_artifact IN SELECT * FROM jsonb_array_elements(v_mapping) AS x(value)
    LOOP
        INSERT INTO dw.dim_source (source_code, source_name)
        VALUES (v_artifact.value->>'source', 'Fixture COG DW-FINAL-01')
        ON CONFLICT (source_code) DO NOTHING;
        SELECT source_sk INTO v_source FROM dw.dim_source
         WHERE source_code = v_artifact.value->>'source';

        INSERT INTO dw.dim_extraction
            (source_sk, source_year, scope_hash, file_sha256, source_uri,
             extracted_at, parser_version, completeness_status, tls_status)
        VALUES
            (v_source, (v_artifact.value->>'year')::smallint, repeat('7',64),
             v_artifact.value->>'sha', 'fixture://dw-final-cog/' || (v_artifact.value->>'artifact'),
             TIMESTAMPTZ '2026-12-03 12:00:00+00', 'dw-final-cog-1', 'complete', 'not_applicable')
        RETURNING extraction_sk INTO v_extraction;

        PERFORM infra.register_lot_artifact(
            v_lot, v_artifact.value->>'artifact', v_artifact.value->>'sha',
            (v_artifact.value->>'rows')::bigint, 'CONFORME', v_extraction,
            v_artifact.value->>'target'
        );
    END LOOP;

    -- Un mauvais rattachement cible doit être refusé avant toute publication.
    BEGIN
        PERFORM infra.register_lot_artifact(
            v_lot, 'occitanie_departements_2025.csv', repeat('c',64), 13,
            'CONFORME', NULL, NULL
        );
        RAISE EXCEPTION 'Un artefact COG sans extraction/cible a été accepté';
    EXCEPTION WHEN check_violation OR unique_violation THEN
        NULL;
    END;

    PERFORM infra.finish_lot(v_lot);

    BEGIN
        PERFORM infra.mark_lot_applied(v_lot);
    EXCEPTION WHEN check_violation THEN
        v_missing_journal_rejected := TRUE;
    END;
    IF NOT v_missing_journal_rejected THEN
        RAISE EXCEPTION 'Le lot COG a été publié sans journaux réconciliés pour les cinq artefacts';
    END IF;

    -- Journaux DW : zéro ligne pour cette fixture ; attestations de validation :
    -- une ligne persistée par artefact, avec le nombre de lignes source conservé séparément.
    FOR v_artifact IN SELECT * FROM jsonb_array_elements(v_mapping) AS x(value)
    LOOP
        SELECT x.extraction_sk INTO v_extraction
          FROM dw.dim_extraction x
          JOIN dw.dim_source s ON s.source_sk = x.source_sk
         WHERE s.source_code = v_artifact.value->>'source'
           AND x.file_sha256 = v_artifact.value->>'sha';

        IF v_artifact.value->>'target' = 'infra.cog_artifact_validation' THEN
            INSERT INTO infra.cog_artifact_validation
                (extraction_sk, artifact_name, source_row_count, output_sha256,
                 manifest_sha256, validation_evidence)
            VALUES
                (v_extraction, v_artifact.value->>'artifact',
                 (v_artifact.value->>'rows')::bigint, v_artifact.value->>'sha',
                 repeat('8',64), jsonb_build_object('fixture',true));
            v_journal := infra.begin_load(v_extraction, 'infra.cog_artifact_validation',
                                          v_artifact.value->>'sha', 'dw-final-cog-1', 1);
            PERFORM infra.finish_load(v_journal, 1, 1, 0, 0);
        ELSE
            v_journal := infra.begin_load(v_extraction, v_artifact.value->>'target',
                                          v_artifact.value->>'sha', 'dw-final-cog-1', 0);
            PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);
        END IF;
    END LOOP;

    PERFORM infra.mark_lot_applied(v_lot);
    IF (SELECT status FROM infra.load_lot WHERE load_lot_sk = v_lot) <> 'APPLIED' THEN
        RAISE EXCEPTION 'Le lot COG n''a pas atteint APPLIED après réconciliation complète';
    END IF;

    BEGIN
        UPDATE infra.cog_artifact_validation
           SET source_row_count = source_row_count + 1
         WHERE artifact_name = 'occitanie_departements_2025.csv';
        RAISE EXCEPTION 'Une attestation COG réconciliée a été modifiée';
    EXCEPTION WHEN check_violation THEN
        v_mutation_rejected := TRUE;
    END;
    IF NOT v_mutation_rejected THEN
        RAISE EXCEPTION 'Le contenu d''une attestation COG réconciliée n''est pas scellé';
    END IF;

    v_mutation_rejected := FALSE;
    BEGIN
        UPDATE infra.load_lot_artifact
           SET row_count = row_count + 1
         WHERE load_lot_sk = v_lot
           AND artifact_name = 'occitanie_departements_2025.csv';
        RAISE EXCEPTION 'Un lien d''artefact COG conforme a été modifié';
    EXCEPTION WHEN check_violation THEN
        v_mutation_rejected := TRUE;
    END;
    IF NOT v_mutation_rejected THEN
        RAISE EXCEPTION 'Le contrat d''artefact COG n''est pas immuable après conformité';
    END IF;
END;
$$;

ROLLBACK;


-- DW-ACCEL-02 — les métadonnées de contrôle ne peuvent plus désactiver le scellement.
DO $$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_journal BIGINT;
    v_lot BIGINT;
    v_rejected BOOLEAN := FALSE;
    v_expected JSONB := jsonb_build_object(
        'occitanie_communes_2024.csv', repeat('a',64),
        'occitanie_communes_2025.csv', repeat('b',64),
        'occitanie_departements_2025.csv', repeat('c',64),
        'mouvements_communes_2024_2025.csv', repeat('d',64),
        'ecarts_communes_2024_2025.csv', repeat('e',64)
    );
BEGIN
    INSERT INTO dw.dim_source (source_code, source_name)
    VALUES ('DW_ACCEL_METADATA', 'Fixture DW-ACCEL-02')
    RETURNING source_sk INTO v_source;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2025, repeat('a',64), repeat('b',64), 'fixture://dw-accel-metadata',
         now(), 'dw-accel-2', 'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    -- Reproduit la tentative de modification des métadonnées d'extraction.
    BEGIN
        UPDATE dw.dim_extraction
           SET file_sha256 = repeat('c',64)
         WHERE extraction_sk = v_extraction;
        RAISE EXCEPTION 'Une identité d’extraction a été modifiée';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'La modification de dw.dim_extraction.file_sha256 n’a pas été bloquée';
    END IF;

    -- Une reprise vide est une transition nominale LOADING → RECONCILED.
    v_journal := infra.begin_load(v_extraction, 'dw.f_prevision_danger',
                                  repeat('d',64), 'dw-accel-2', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);

    -- Reproduit exactement RECONCILED → FAILED : doit échouer avant tout changement.
    v_rejected := FALSE;
    BEGIN
        UPDATE infra.load_journal
           SET status = 'FAILED', failed_at = now(),
               error_code = 'FORGED', error_detail = 'mutation directe'
         WHERE load_journal_sk = v_journal;
        RAISE EXCEPTION 'Un journal RECONCILED a été rétrogradé en FAILED';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'La rétrogradation RECONCILED → FAILED n’a pas été bloquée';
    END IF;
    IF (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'RECONCILED' THEN
        RAISE EXCEPTION 'Le statut du journal a changé malgré le refus';
    END IF;

    INSERT INTO infra.load_lot
        (source_code, scope_hash, manifest_sha256, expected_artifacts)
    VALUES ('COG_INSEE_OCCITANIE', repeat('e',64), repeat('f',64), v_expected)
    RETURNING load_lot_sk INTO v_lot;

    -- L'identité du manifeste ne peut pas être remplacée après création.
    v_rejected := FALSE;
    BEGIN
        UPDATE infra.load_lot
           SET manifest_sha256 = repeat('0',64)
         WHERE load_lot_sk = v_lot;
        RAISE EXCEPTION 'Le manifeste d’un lot a été remplacé';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'La mutation de infra.load_lot.manifest_sha256 n’a pas été bloquée';
    END IF;

    -- Une transition arbitraire VALIDATING → FAILED est également interdite.
    v_rejected := FALSE;
    BEGIN
        UPDATE infra.load_lot
           SET status = 'FAILED'
         WHERE load_lot_sk = v_lot;
        RAISE EXCEPTION 'Le statut du lot a été modifié hors transition autorisée';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Une transition illégitime du lot a été acceptée';
    END IF;
END;
$$;


-- DW-CLOSURE-03 / 019-05 — aucun FAILED ne peut naître avec un code NULL/blanc.
BEGIN;
DO $$
DECLARE
    v_source BIGINT;
    v_extraction BIGINT;
    v_journal BIGINT;
    v_rejected BOOLEAN;
    v_code TEXT;
    v_target TEXT;
BEGIN
    INSERT INTO dw.dim_source (source_code, source_name)
    VALUES ('DW_CLOSURE_03', 'Fixture DW-CLOSURE-03')
    RETURNING source_sk INTO v_source;

    INSERT INTO dw.dim_extraction
        (source_sk, source_year, scope_hash, file_sha256, source_uri,
         extracted_at, parser_version, completeness_status, tls_status)
    VALUES
        (v_source, 2025, repeat('1',64), repeat('2',64),
         'fixture://dw-closure-03/failed-code', now(), 'dw-closure-03',
         'complete', 'not_applicable')
    RETURNING extraction_sk INTO v_extraction;

    -- Premier appel : NULL, chaîne vide et espaces seuls doivent échouer
    -- avant l'INSERT, sur trois identités/cibles distinctes.
    FOREACH v_code IN ARRAY ARRAY[NULL::TEXT, '', '   ']
    LOOP
        v_target := CASE
            WHEN v_code IS NULL THEN 'dw.f_prevision_danger'
            WHEN v_code = '' THEN 'dw.dim_commune'
            ELSE 'dw.f_bdiff_event_version'
        END;
        v_rejected := FALSE;
        BEGIN
            PERFORM infra.record_load_failure(
                v_extraction, v_target, repeat('a',64), 'dw-closure-03',
                0, v_code, 'fixture invalid error code'
            );
        EXCEPTION WHEN check_violation THEN
            v_rejected := TRUE;
        END;
        IF NOT v_rejected THEN
            RAISE EXCEPTION 'record_load_failure a accepté error_code=%', quote_nullable(v_code);
        END IF;
        IF EXISTS (
            SELECT 1 FROM infra.load_journal
             WHERE extraction_sk = v_extraction AND target_table = v_target
        ) THEN
            RAISE EXCEPTION 'Un journal invalide a été créé après rejet pour %', v_target;
        END IF;
    END LOOP;

    -- Tabulations et retours à la ligne seuls sont également des codes blancs.
    v_rejected := FALSE;
    BEGIN
        PERFORM infra.record_load_failure(
            v_extraction, 'dw.f_prevision_danger', repeat('a',64),
            'dw-closure-03', 0, E' \\t\\n ', 'tab/newline only'
        );
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected OR EXISTS (
        SELECT 1 FROM infra.load_journal
         WHERE extraction_sk = v_extraction
           AND target_table = 'dw.f_prevision_danger'
    ) THEN
        RAISE EXCEPTION 'Les caractères blancs autres que l’espace simple ont été acceptés';
    END IF;

    -- La garde protège également les INSERT SQL directs, pas seulement la fonction.
    v_rejected := FALSE;
    BEGIN
        INSERT INTO infra.load_journal
            (extraction_sk, target_table, output_sha256, parser_version,
             expected_rows, status, failed_at, error_code, error_detail)
        VALUES
            (v_extraction, 'dw.f_bdiff_event_version', repeat('b',64),
             'dw-closure-03', 0, 'FAILED', now(), '   ', 'direct insert invalid');
        RAISE EXCEPTION 'Un INSERT direct FAILED avec espaces a été accepté';
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'La garde INSERT FAILED n''a pas refusé un code blanc';
    END IF;
    IF EXISTS (
        SELECT 1 FROM infra.load_journal
         WHERE extraction_sk = v_extraction
           AND target_table = 'dw.f_bdiff_event_version'
    ) THEN
        RAISE EXCEPTION 'Un journal direct invalide subsiste après rejet';
    END IF;

    -- Premier appel valide, puis appel répété : une seule ligne et code actualisé.
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'dw-closure-03', 0, 'ERR_INITIAL', 'first failure'
    );
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'dw-closure-03', 0, 'ERR_REPEATED', 'repeated failure'
    );
    SELECT load_journal_sk, error_code
      INTO v_journal, v_code
      FROM infra.load_journal
     WHERE extraction_sk = v_extraction
       AND target_table = 'dw.f_prevision_danger';
    IF v_journal IS NULL OR v_code <> 'ERR_REPEATED'
       OR (SELECT COUNT(*) FROM infra.load_journal
            WHERE extraction_sk = v_extraction
              AND target_table = 'dw.f_prevision_danger') <> 1 THEN
        RAISE EXCEPTION 'Les appels FAILED répétés ne sont pas idempotents';
    END IF;

    -- Un appel répété invalide est refusé sans altérer le FAILED valide existant.
    v_rejected := FALSE;
    BEGIN
        PERFORM infra.record_load_failure(
            v_extraction, 'dw.f_prevision_danger', repeat('a',64),
            'dw-closure-03', 0, E' \t ', 'invalid repeated failure'
        );
    EXCEPTION WHEN check_violation THEN
        v_rejected := TRUE;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'Un appel répété avec error_code blanc a été accepté';
    END IF;
    IF (SELECT error_code FROM infra.load_journal
         WHERE load_journal_sk = v_journal) <> 'ERR_REPEATED' THEN
        RAISE EXCEPTION 'Un appel invalide a modifié le FAILED valide existant';
    END IF;

    -- Reprise légitime FAILED -> LOADING, nouvelle panne, puis nouvelle reprise.
    IF infra.begin_load(v_extraction, 'dw.f_prevision_danger', repeat('a',64),
                        'dw-closure-03-retry', 0) <> v_journal THEN
        RAISE EXCEPTION 'La reprise n''a pas conservé l''identité du journal';
    END IF;
    IF (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'LOADING' THEN
        RAISE EXCEPTION 'FAILED -> LOADING a échoué';
    END IF;
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'dw-closure-03-retry', 0, 'ERR_SECOND_FAILURE', 'second failure'
    );
    PERFORM infra.begin_load(v_extraction, 'dw.f_prevision_danger', repeat('a',64),
                             'dw-closure-03-retry', 0);
    PERFORM infra.finish_load(v_journal, 0, 0, 0, 0);
    IF (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'RECONCILED' THEN
        RAISE EXCEPTION 'La reprise FAILED -> LOADING -> RECONCILED a échoué';
    END IF;

    -- Un échec tardif ne rétrograde toujours pas un journal RECONCILED.
    PERFORM infra.record_load_failure(
        v_extraction, 'dw.f_prevision_danger', repeat('a',64),
        'dw-closure-03-retry', 0, 'ERR_AFTER_RECONCILED', 'late failure report'
    );
    IF (SELECT status FROM infra.load_journal WHERE load_journal_sk = v_journal) <> 'RECONCILED' THEN
        RAISE EXCEPTION 'record_load_failure a rétrogradé un journal RECONCILED';
    END IF;

    IF EXISTS (
        SELECT 1 FROM infra.load_journal
         WHERE extraction_sk = v_extraction
           AND status = 'FAILED'
           AND NULLIF(regexp_replace(error_code, '^[[:space:]]+|[[:space:]]+
    ) THEN
        RAISE EXCEPTION 'Un journal FAILED invalide subsiste après les scénarios';
    END IF;
END;
$$;
ROLLBACK;
, '', 'g'), '') IS NULL
    ) THEN
        RAISE EXCEPTION 'Un journal FAILED invalide subsiste après les scénarios';
    END IF;
END;
$$;
ROLLBACK;
