-- DW-CLOSURE-03 — cohérence du code d'erreur FAILED dès la première écriture.
-- Migration additive : ne réécrit aucune migration 001–019.
-- Les anciens FAILED sans code exploitable sont conservés et explicitement
-- qualifiés ; aucun journal d'audit n'est supprimé.

-- Réparer les lignes historiques invalides avant d'installer la garde INSERT.
-- Le marqueur rend visible la dette historique sans inventer la cause métier.
UPDATE infra.load_journal
   SET error_code = 'LEGACY_ERROR_CODE_MISSING',
       error_detail = concat_ws(
           E'\n',
           NULLIF(error_detail, ''),
           'DW-CLOSURE-03: ancien journal FAILED sans error_code non blanc ; code technique de régularisation, cause initiale non disponible.'
       )
 WHERE status = 'FAILED'
   AND NULLIF(regexp_replace(error_code, '^[[:space:]]+|[[:space:]]+ IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(regexp_replace(NEW.error_code, '^[[:space:]]+|[[:space:]]+ IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(regexp_replace(p_error_code, '^[[:space:]]+|[[:space:]]+;
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(BTRIM(NEW.error_code), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(regexp_replace(NEW.error_code, '^[[:space:]]+|[[:space:]]+ IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(BTRIM(NEW.error_code), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(regexp_replace(p_error_code, '^[[:space:]]+|[[:space:]]+;
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(regexp_replace(NEW.error_code, '^[[:space:]]+|[[:space:]]+ IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(regexp_replace(p_error_code, '^[[:space:]]+|[[:space:]]+;
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(regexp_replace(NEW.error_code, '^[[:space:]]+|[[:space:]]+ IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL;

CREATE OR REPLACE FUNCTION infra.validate_failed_journal_error_code()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.status = 'FAILED'
       AND NULLIF(regexp_replace(NEW.error_code, '^[[:space:]]+|[[:space:]]+ IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(regexp_replace(p_error_code, '^[[:space:]]+|[[:space:]]+;
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(BTRIM(p_error_code), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '') IS NULL THEN
        RAISE EXCEPTION
            'Un journal FAILED exige un error_code non NULL et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_00_validate_failed_journal_error_code
    ON infra.load_journal;
CREATE TRIGGER trg_00_validate_failed_journal_error_code
BEFORE INSERT OR UPDATE OF status, error_code ON infra.load_journal
FOR EACH ROW
EXECUTE FUNCTION infra.validate_failed_journal_error_code();

CREATE OR REPLACE FUNCTION infra.record_load_failure(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT,
    p_error_code TEXT,
    p_error_detail TEXT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_error_code TEXT := NULLIF(regexp_replace(p_error_code, '^[[:space:]]+|[[:space:]]+;
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
, '', 'g'), '');
BEGIN
    -- Valider avant INSERT/UPSERT : un premier appel invalide ne doit jamais
    -- créer un journal que la garde UPDATE refuserait ensuite de rejouer.
    IF v_error_code IS NULL THEN
        RAISE EXCEPTION
            'Échec non journalisable : error_code obligatoire et non blanc'
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), v_error_code, p_error_detail
    )
    ON CONFLICT (extraction_sk, target_table) DO UPDATE
       SET status = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.status
               ELSE 'FAILED'
           END,
           failed_at = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.failed_at
               ELSE now()
           END,
           error_code = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_code
               ELSE EXCLUDED.error_code
           END,
           error_detail = CASE
               WHEN infra.load_journal.status = 'RECONCILED'
                   THEN infra.load_journal.error_detail
               ELSE EXCLUDED.error_detail
           END
     WHERE infra.load_journal.output_sha256 = EXCLUDED.output_sha256;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Échec non journalisable : identité de contenu différente'
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

COMMENT ON FUNCTION infra.record_load_failure(BIGINT, TEXT, CHAR, TEXT, BIGINT, TEXT, TEXT) IS
    'Journalise un échec uniquement avec un error_code non NULL/non blanc ; validation avant toute écriture, répétition idempotente et respect du scellement RECONCILED.';
