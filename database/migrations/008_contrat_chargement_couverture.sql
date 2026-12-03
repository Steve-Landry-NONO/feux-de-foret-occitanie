-- Convergence avec le contrat Staging #38/#43 et les arbitrages du ticket #39.
-- Le journal décrit un lot de chargement DW ; il est validé dans la transaction
-- de chargement et un échec est enregistré après rollback par record_load_failure.

ALTER TABLE stg.mdf_prevision
    DROP CONSTRAINT uq_stg_mdf_row,
    ADD CONSTRAINT uq_stg_mdf_row
        UNIQUE (extraction_sk, source_row_number, echeance),
    ADD COLUMN payload_sha256 CHAR(64);

ALTER TABLE stg.mdf_prevision
    ADD CONSTRAINT ck_stg_mdf_payload_hash
        CHECK (payload_sha256 IS NULL OR payload_sha256 ~ '^[0-9a-f]{64}$');

ALTER TABLE dw.f_prevision_danger
    ADD COLUMN source_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    ADD COLUMN payload_sha256 CHAR(64);

ALTER TABLE dw.f_prevision_danger
    ADD CONSTRAINT ck_prevision_payload_hash
        CHECK (payload_sha256 IS NULL OR payload_sha256 ~ '^[0-9a-f]{64}$');

CREATE TABLE IF NOT EXISTS infra.load_journal (
    load_journal_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL REFERENCES dw.dim_extraction(extraction_sk),
    target_table TEXT NOT NULL,
    output_sha256 CHAR(64) NOT NULL,
    parser_version TEXT NOT NULL,
    expected_rows BIGINT NOT NULL,
    staged_rows BIGINT NOT NULL DEFAULT 0,
    inserted_rows BIGINT NOT NULL DEFAULT 0,
    identical_rows BIGINT NOT NULL DEFAULT 0,
    conflict_rows BIGINT NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'LOADING',
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reconciled_at TIMESTAMPTZ,
    failed_at TIMESTAMPTZ,
    error_code TEXT,
    error_detail TEXT,
    CONSTRAINT uq_load_journal_identity UNIQUE (extraction_sk, target_table),
    CONSTRAINT ck_load_journal_hash CHECK (output_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_load_journal_target CHECK (
        target_table IN (
            'dw.f_bdiff_event_version',
            'dw.f_prevision_danger',
            'dw.dim_commune'
        )
    ),
    CONSTRAINT ck_load_journal_counts CHECK (
        expected_rows >= 0 AND staged_rows >= 0 AND inserted_rows >= 0
        AND identical_rows >= 0 AND conflict_rows >= 0
    ),
    CONSTRAINT ck_load_journal_status CHECK (
        status IN ('LOADING', 'RECONCILED', 'FAILED')
    ),
    CONSTRAINT ck_load_journal_reconciled CHECK (
        (status = 'RECONCILED' AND reconciled_at IS NOT NULL AND failed_at IS NULL
            AND conflict_rows = 0 AND staged_rows = expected_rows
            AND inserted_rows + identical_rows = staged_rows)
        OR status <> 'RECONCILED'
    )
);

CREATE INDEX IF NOT EXISTS ix_load_journal_status
    ON infra.load_journal (status, started_at);

CREATE OR REPLACE FUNCTION infra.begin_load(
    p_extraction_sk BIGINT,
    p_target_table TEXT,
    p_output_sha256 CHAR(64),
    p_parser_version TEXT,
    p_expected_rows BIGINT
) RETURNS BIGINT
LANGUAGE plpgsql AS $$
DECLARE
    v_id BIGINT;
    v_sha CHAR(64);
    v_status TEXT;
BEGIN
    IF p_output_sha256 !~ '^[0-9a-f]{64}$' OR p_expected_rows < 0 THEN
        RAISE EXCEPTION 'Identité ou cardinalité de lot invalide'
            USING ERRCODE = 'check_violation';
    END IF;

    PERFORM pg_advisory_xact_lock(
        hashtextextended(p_extraction_sk::TEXT || ':' || p_target_table, 0)
    );

    SELECT load_journal_sk, output_sha256, status
      INTO v_id, v_sha, v_status
      FROM infra.load_journal
     WHERE extraction_sk = p_extraction_sk
       AND target_table = p_target_table
     FOR UPDATE;

    IF FOUND THEN
        IF rtrim(v_sha) <> p_output_sha256 THEN
            RAISE EXCEPTION
                'Conflit de contenu pour extraction %, cible % : SHA déjà enregistré %, SHA reçu %',
                p_extraction_sk, p_target_table, rtrim(v_sha), p_output_sha256
                USING ERRCODE = 'unique_violation';
        END IF;

        IF v_status = 'RECONCILED' THEN
            RETURN v_id;
        END IF;

        UPDATE infra.load_journal
           SET parser_version = p_parser_version,
               expected_rows = p_expected_rows,
               staged_rows = 0,
               inserted_rows = 0,
               identical_rows = 0,
               conflict_rows = 0,
               status = 'LOADING',
               started_at = now(),
               reconciled_at = NULL,
               failed_at = NULL,
               error_code = NULL,
               error_detail = NULL
         WHERE load_journal_sk = v_id;
        RETURN v_id;
    END IF;

    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'LOADING'
    )
    RETURNING load_journal_sk INTO v_id;

    RETURN v_id;
END;
$$;

CREATE OR REPLACE FUNCTION infra.finish_load(
    p_load_journal_sk BIGINT,
    p_staged_rows BIGINT,
    p_inserted_rows BIGINT,
    p_identical_rows BIGINT,
    p_conflict_rows BIGINT
) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE
    v_expected BIGINT;
BEGIN
    SELECT expected_rows INTO v_expected
      FROM infra.load_journal
     WHERE load_journal_sk = p_load_journal_sk
       AND status = 'LOADING'
     FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Lot absent ou non chargeable : %', p_load_journal_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF p_staged_rows <> v_expected
       OR p_staged_rows <> p_inserted_rows + p_identical_rows
       OR p_conflict_rows <> 0 THEN
        RAISE EXCEPTION
            'Réconciliation refusée : attendues %, staging %, insérées %, identiques %, conflits %',
            v_expected, p_staged_rows, p_inserted_rows, p_identical_rows, p_conflict_rows
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE infra.load_journal
       SET staged_rows = p_staged_rows,
           inserted_rows = p_inserted_rows,
           identical_rows = p_identical_rows,
           conflict_rows = p_conflict_rows,
           status = 'RECONCILED',
           reconciled_at = now(),
           failed_at = NULL
     WHERE load_journal_sk = p_load_journal_sk;
END;
$$;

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
BEGIN
    INSERT INTO infra.load_journal (
        extraction_sk, target_table, output_sha256, parser_version,
        expected_rows, status, failed_at, error_code, error_detail
    ) VALUES (
        p_extraction_sk, p_target_table, p_output_sha256, p_parser_version,
        p_expected_rows, 'FAILED', now(), p_error_code, p_error_detail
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

CREATE TABLE IF NOT EXISTS dw.f_source_coverage (
    source_coverage_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    departement_sk BIGINT NOT NULL REFERENCES dw.dim_departement(departement_sk),
    coverage_period DATERANGE NOT NULL,
    coverage_status TEXT NOT NULL,
    evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_source_coverage_extraction FOREIGN KEY
        (extraction_sk, source_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_sk, source_year),
    CONSTRAINT ck_source_coverage_period CHECK (
        NOT isempty(coverage_period)
        AND NOT lower_inf(coverage_period)
        AND lower_inc(coverage_period)
        AND NOT upper_inc(coverage_period)
    ),
    CONSTRAINT ck_source_coverage_status CHECK (
        coverage_status IN ('complete', 'partial', 'unknown')
    ),
    CONSTRAINT uq_source_coverage_period UNIQUE
        (extraction_sk, departement_sk, coverage_period),
    CONSTRAINT ex_source_coverage_no_overlap EXCLUDE USING gist (
        extraction_sk WITH =,
        departement_sk WITH =,
        coverage_period WITH &&
    )
);

CREATE INDEX IF NOT EXISTS ix_source_coverage_lookup
    ON dw.f_source_coverage (source_sk, source_year, departement_sk);

CREATE OR REPLACE FUNCTION dw.check_reference_loaded_and_reconciled()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_status TEXT;
    v_source_code TEXT;
    v_target TEXT;
BEGIN
    SELECT x.completeness_status, s.source_code
      INTO v_status, v_source_code
      FROM dw.dim_extraction x
      JOIN dw.dim_source s ON s.source_sk = x.source_sk
     WHERE x.extraction_sk = NEW.extraction_sk
       AND x.source_sk = NEW.source_sk
       AND x.source_year = NEW.source_year
       AND x.scope_hash = NEW.scope_hash;

    IF v_status IS DISTINCT FROM 'complete' THEN
        RAISE EXCEPTION 'Extraction % non complète : promotion interdite', NEW.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    v_target := CASE v_source_code
        WHEN 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F' THEN 'dw.f_bdiff_event_version'
        WHEN 'MDF_ARCHIVES_OCCITANIE' THEN 'dw.f_prevision_danger'
        ELSE NULL
    END;

    IF v_target IS NULL OR NOT EXISTS (
        SELECT 1
          FROM infra.load_journal j
         WHERE j.extraction_sk = NEW.extraction_sk
           AND j.target_table = v_target
           AND j.status = 'RECONCILED'
           AND j.reconciled_at IS NOT NULL
    ) THEN
        RAISE EXCEPTION
            'Extraction % non chargée et réconciliée dans la cible attendue (%)',
            NEW.extraction_sk, v_target
            USING ERRCODE = 'check_violation';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM dw.f_source_coverage c
         WHERE c.extraction_sk = NEW.extraction_sk
           AND c.source_sk = NEW.source_sk
           AND c.source_year = NEW.source_year
    ) THEN
        RAISE EXCEPTION
            'Extraction % sans déclaration explicite de couverture territoriale',
            NEW.extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF EXISTS (
        SELECT 1
          FROM dw.dim_extraction_reference r
          JOIN dw.f_source_coverage old_c
            ON old_c.extraction_sk = r.extraction_sk
          JOIN dw.f_source_coverage new_c
            ON new_c.extraction_sk = NEW.extraction_sk
           AND new_c.departement_sk = old_c.departement_sk
           AND new_c.coverage_period && old_c.coverage_period
         WHERE r.source_sk = NEW.source_sk
           AND r.source_year = NEW.source_year
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Le périmètre de l''extraction % chevauche une photographie déjà référencée pour %/%',
            NEW.extraction_sk, NEW.source_sk, NEW.source_year
            USING ERRCODE = 'exclusion_violation';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_reference_extraction_complete
    ON dw.dim_extraction_reference;
CREATE TRIGGER trg_reference_extraction_complete
BEFORE INSERT OR UPDATE ON dw.dim_extraction_reference
FOR EACH ROW EXECUTE FUNCTION dw.check_reference_loaded_and_reconciled();

CREATE OR REPLACE FUNCTION dw.prevent_coverage_change_after_reference()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_extraction_sk BIGINT;
BEGIN
    v_extraction_sk := COALESCE(NEW.extraction_sk, OLD.extraction_sk);

    IF EXISTS (
        SELECT 1 FROM dw.dim_extraction_reference r
         WHERE r.extraction_sk = v_extraction_sk
    ) THEN
        RAISE EXCEPTION
            'La couverture d''une extraction référencée est immuable (extraction_sk=%)',
            v_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    RETURN COALESCE(NEW, OLD);
END;
$$;

DROP TRIGGER IF EXISTS trg_coverage_immutable ON dw.f_source_coverage;
CREATE TRIGGER trg_coverage_immutable
BEFORE UPDATE OR DELETE ON dw.f_source_coverage
FOR EACH ROW EXECUTE FUNCTION dw.prevent_coverage_change_after_reference();

CREATE OR REPLACE FUNCTION dw.prevent_reference_scope_overlap_on_coverage()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_source_sk BIGINT;
    v_source_year SMALLINT;
BEGIN
    SELECT source_sk, source_year
      INTO v_source_sk, v_source_year
      FROM dw.dim_extraction
     WHERE extraction_sk = NEW.extraction_sk;

    IF EXISTS (
        SELECT 1
          FROM dw.dim_extraction_reference r
          JOIN dw.f_source_coverage c
            ON c.extraction_sk = r.extraction_sk
           AND c.departement_sk = NEW.departement_sk
           AND c.coverage_period && NEW.coverage_period
         WHERE r.source_sk = v_source_sk
           AND r.source_year = v_source_year
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Couverture chevauchante avec une extraction déjà référencée'
            USING ERRCODE = 'exclusion_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_coverage_no_reference_overlap ON dw.f_source_coverage;
CREATE TRIGGER trg_coverage_no_reference_overlap
BEFORE INSERT ON dw.f_source_coverage
FOR EACH ROW EXECUTE FUNCTION dw.prevent_reference_scope_overlap_on_coverage();
