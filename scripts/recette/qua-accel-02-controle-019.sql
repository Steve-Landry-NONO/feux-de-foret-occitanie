\set ON_ERROR_STOP on
BEGIN;
SELECT current_user, rolsuper,
       pg_get_userbyid(c.relowner) AS journal_owner
FROM pg_roles JOIN pg_class c ON c.oid='infra.load_journal'::regclass
WHERE rolname=current_user;

SELECT tgname, pg_get_triggerdef(oid)
FROM pg_trigger
WHERE tgname IN ('trg_guard_load_journal_metadata','trg_guard_load_lot_metadata','trg_extraction_metadata_immutable')
ORDER BY tgname;

DO $$
DECLARE
    j infra.load_journal%ROWTYPE;
    l infra.load_lot%ROWTYPE;
    x dw.dim_extraction%ROWTYPE;
BEGIN
    SELECT * INTO STRICT j FROM infra.load_journal WHERE status='RECONCILED' ORDER BY load_journal_sk LIMIT 1;
    SELECT * INTO STRICT l FROM infra.load_lot WHERE status='APPLIED' AND source_code='COG_INSEE_OCCITANIE';
    SELECT * INTO STRICT x FROM dw.dim_extraction WHERE extraction_sk=j.extraction_sk;
    BEGIN
        UPDATE infra.load_journal SET status='FAILED', failed_at=now(), error_code='TEST'
        WHERE load_journal_sk=j.load_journal_sk;
        RAISE EXCEPTION 'journal RECONCILED rétrogradé';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N1: rétrogradation journal refusée (%)', SQLSTATE;
    END;
    BEGIN
        DELETE FROM infra.load_journal WHERE load_journal_sk=j.load_journal_sk;
        RAISE EXCEPTION 'journal supprimé';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N2: suppression journal refusée (%)', SQLSTATE;
    END;
    BEGIN
        UPDATE infra.load_lot SET manifest_sha256=repeat('0',64) WHERE load_lot_sk=l.load_lot_sk;
        RAISE EXCEPTION 'manifeste modifié';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N3: mutation manifeste refusée (%)', SQLSTATE;
    END;
    BEGIN
        UPDATE infra.load_lot SET status='VALIDATING', conformed_at=NULL, applied_at=NULL
        WHERE load_lot_sk=l.load_lot_sk;
        RAISE EXCEPTION 'lot APPLIED rétrogradé';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N4: rétrogradation lot refusée (%)', SQLSTATE;
    END;
    BEGIN
        DELETE FROM infra.load_lot WHERE load_lot_sk=l.load_lot_sk;
        RAISE EXCEPTION 'lot supprimé';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N5: suppression lot refusée (%)', SQLSTATE;
    END;
    BEGIN
        UPDATE dw.dim_extraction SET metadata=jsonb_build_object('test',true)
        WHERE extraction_sk=x.extraction_sk;
        RAISE EXCEPTION 'métadonnées d’extraction modifiées';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N6: mutation extraction refusée (%)', SQLSTATE;
    END;
    BEGIN
        DELETE FROM dw.dim_extraction WHERE extraction_sk=x.extraction_sk;
        RAISE EXCEPTION 'extraction supprimée';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'N7: suppression extraction refusée (%)', SQLSTATE;
    END;
    ASSERT (SELECT t FROM infra.load_journal t WHERE t.load_journal_sk=j.load_journal_sk) IS NOT DISTINCT FROM j;
    ASSERT (SELECT t FROM infra.load_lot t WHERE t.load_lot_sk=l.load_lot_sk) IS NOT DISTINCT FROM l;
    ASSERT (SELECT t FROM dw.dim_extraction t WHERE t.extraction_sk=x.extraction_sk) IS NOT DISTINCT FROM x;
    RAISE NOTICE 'N1-N7: contenu avant/après identique';
END;
$$;

DO $$
DECLARE
    source_id bigint;
    x bigint;
    x_invalid bigint;
    j bigint;
    lot bigint;
    cycle bigint;
    h text := repeat('a',64);
    arts jsonb := jsonb_build_object('occitanie_communes_2024.csv', repeat('a',64),
        'occitanie_communes_2025.csv', repeat('b',64), 'occitanie_departements_2025.csv', repeat('c',64),
        'mouvements_communes_2024_2025.csv', repeat('d',64), 'ecarts_communes_2024_2025.csv',repeat('e',64));
BEGIN
    INSERT INTO dw.dim_source(source_code,source_name) VALUES ('QUA02_FIXTURE','Fixture qualité 019')
      RETURNING source_sk INTO source_id;
    INSERT INTO dw.dim_extraction(source_sk,source_year,scope_hash,file_sha256,source_uri,extracted_at,
              parser_version,completeness_status,tls_status)
    VALUES (source_id,2025,h,h,'fixture://qua-02',now(),'qua-test','complete','not_applicable')
      RETURNING extraction_sk INTO x;
    PERFORM infra.record_load_failure(x,'dw.f_prevision_danger',h,'qua-test',0,'INJECTION','échec de test');
    SELECT load_journal_sk INTO STRICT j FROM infra.load_journal
      WHERE extraction_sk=x AND status='FAILED' AND failed_at IS NOT NULL AND error_code='INJECTION';
    ASSERT infra.begin_load(x,'dw.f_prevision_danger',h,'qua-test',0)=j;
    ASSERT EXISTS (SELECT 1 FROM infra.load_journal WHERE load_journal_sk=j AND status='LOADING'
                  AND failed_at IS NULL AND error_code IS NULL);
    PERFORM infra.finish_load(j,0,0,0,0);
    ASSERT EXISTS (SELECT 1 FROM infra.load_journal WHERE load_journal_sk=j AND status='RECONCILED');
    PERFORM infra.record_load_failure(x,'dw.f_prevision_danger',h,'qua-test',0,'INJECTION','après réconciliation');
    ASSERT EXISTS (SELECT 1 FROM infra.load_journal WHERE load_journal_sk=j AND status='RECONCILED' AND failed_at IS NULL);
    RAISE NOTICE 'T1 FAILED -> LOADING -> RECONCILED, même journal et état terminal conservé';

    INSERT INTO infra.load_lot(source_code,scope_hash,manifest_sha256,expected_artifacts,status)
    VALUES ('QUA02_FIXTURE',h,h,arts,'FAILED') RETURNING load_lot_sk INTO lot;
    cycle:=infra.begin_lot('QUA02_FIXTURE',h,h,arts);
    ASSERT cycle=lot;
    ASSERT EXISTS (SELECT 1 FROM infra.load_lot WHERE load_lot_sk=lot AND status='VALIDATING');
    BEGIN
        UPDATE infra.load_lot SET status='CONFORME',conformed_at=now() WHERE load_lot_sk=lot;
        RAISE EXCEPTION 'lot incomplet déclaré conforme';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'T2 reprise FAILED -> VALIDATING ; conformité sans artefacts refusée (%)', SQLSTATE;
    END;
    BEGIN
        UPDATE infra.load_lot SET status='APPLIED',conformed_at=now(),applied_at=now() WHERE load_lot_sk=lot;
        RAISE EXCEPTION 'promotion hors ordre acceptée';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'T3 promotion directe VALIDATING -> APPLIED refusée (%)', SQLSTATE;
    END;

    INSERT INTO dw.dim_extraction(source_sk,source_year,scope_hash,file_sha256,source_uri,extracted_at,
              parser_version,completeness_status,tls_status)
    VALUES (source_id,2026,h,h,'fixture://qua-02-failed-vide',now(),'qua-test','complete','not_applicable')
      RETURNING extraction_sk INTO x_invalid;
    BEGIN
        PERFORM infra.record_load_failure(x_invalid,'dw.f_prevision_danger',h,'qua-test',0,'','fixture négative');
        RAISE NOTICE 'A1 premier FAILED avec code vide accepté = %',
           EXISTS (SELECT 1 FROM infra.load_journal WHERE extraction_sk=x_invalid AND status='FAILED' AND error_code='');
        PERFORM infra.record_load_failure(x_invalid,'dw.f_prevision_danger',h,'qua-test',0,'','fixture négative');
        RAISE NOTICE 'A1 deuxième FAILED avec code vide accepté';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'A1 refus check_violation au chemin de mise à jour : %', SQLERRM;
    END;
END;
$$;

CREATE ROLE qua02_lecteur NOLOGIN NOSUPERUSER NOCREATEROLE NOCREATEDB;
GRANT USAGE ON SCHEMA infra TO qua02_lecteur;
GRANT SELECT ON infra.load_journal TO qua02_lecteur;
SET LOCAL ROLE qua02_lecteur;
DO $$
BEGIN
    ASSERT NOT (SELECT rolsuper FROM pg_roles WHERE rolname=current_user);
    ASSERT has_table_privilege(current_user,'infra.load_journal','SELECT');
    ASSERT NOT has_table_privilege(current_user,'infra.load_journal','UPDATE');
    ASSERT NOT has_table_privilege(current_user,'infra.load_journal','TRUNCATE');
    BEGIN
        UPDATE infra.load_journal SET error_detail='test' WHERE status='RECONCILED';
        RAISE EXCEPTION 'le compte de lecture peut écrire';
    EXCEPTION WHEN insufficient_privilege THEN
        RAISE NOTICE 'R1 lecture autorisée, écriture refusée (%) pour le rôle de test', SQLSTATE;
    END;
END;
$$;
RESET ROLE;
ROLLBACK;
