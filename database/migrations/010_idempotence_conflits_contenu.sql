-- Idempotence forte : même clé + même hash = rejeu identique ;
-- même clé + contenu différent = conflit explicite, jamais un UPDATE silencieux.

ALTER TABLE stg.mdf_prevision
    ALTER COLUMN payload_sha256 SET NOT NULL;

ALTER TABLE dw.f_prevision_danger
    ALTER COLUMN payload_sha256 SET NOT NULL;

CREATE OR REPLACE FUNCTION infra.assert_same_payload(
    p_existing_hash CHAR(64),
    p_incoming_hash CHAR(64),
    p_context TEXT
) RETURNS VOID
LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
    IF p_existing_hash IS DISTINCT FROM p_incoming_hash THEN
        RAISE EXCEPTION
            'Conflit de contenu sur % : clé déjà présente avec un payload différent',
            p_context
            USING ERRCODE = 'unique_violation';
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION stg.check_mdf_prevision_content()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_hash CHAR(64);
BEGIN
    SELECT payload_sha256 INTO v_hash
      FROM stg.mdf_prevision
     WHERE extraction_sk = NEW.extraction_sk
       AND code_departement_source = NEW.code_departement_source
       AND date_validite = NEW.date_validite
       AND echeance = NEW.echeance;

    IF FOUND THEN
        PERFORM infra.assert_same_payload(
            v_hash, NEW.payload_sha256,
            format('stg.mdf_prevision extraction=%s département=%s date=%s échéance=%s',
                NEW.extraction_sk, NEW.code_departement_source,
                NEW.date_validite, NEW.echeance)
        );
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_stg_mdf_content ON stg.mdf_prevision;
CREATE TRIGGER trg_stg_mdf_content
BEFORE INSERT ON stg.mdf_prevision
FOR EACH ROW EXECUTE FUNCTION stg.check_mdf_prevision_content();

CREATE OR REPLACE FUNCTION dw.check_prevision_content()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_hash CHAR(64);
BEGIN
    SELECT payload_sha256 INTO v_hash
      FROM dw.f_prevision_danger
     WHERE departement_sk = NEW.departement_sk
       AND date_validite = NEW.date_validite
       AND echeance = NEW.echeance
       AND extraction_sk = NEW.extraction_sk;

    IF FOUND THEN
        PERFORM infra.assert_same_payload(
            v_hash, NEW.payload_sha256,
            format('dw.f_prevision_danger extraction=%s département_sk=%s date=%s échéance=%s',
                NEW.extraction_sk, NEW.departement_sk, NEW.date_validite, NEW.echeance)
        );
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_prevision_content ON dw.f_prevision_danger;
CREATE TRIGGER trg_prevision_content
BEFORE INSERT ON dw.f_prevision_danger
FOR EACH ROW EXECUTE FUNCTION dw.check_prevision_content();

CREATE OR REPLACE FUNCTION dw.check_bdiff_event_content()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_hash CHAR(64);
BEGIN
    SELECT event_payload_sha256 INTO v_hash
      FROM dw.f_bdiff_event_version
     WHERE source_sk = NEW.source_sk
       AND source_year = NEW.source_year
       AND numero_source = NEW.numero_source
       AND extraction_sk = NEW.extraction_sk;

    IF FOUND THEN
        PERFORM infra.assert_same_payload(
            v_hash, NEW.event_payload_sha256,
            format('dw.f_bdiff_event_version extraction=%s année=%s numéro=%s',
                NEW.extraction_sk, NEW.source_year, NEW.numero_source)
        );
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_bdiff_event_content ON dw.f_bdiff_event_version;
CREATE TRIGGER trg_bdiff_event_content
BEFORE INSERT ON dw.f_bdiff_event_version
FOR EACH ROW EXECUTE FUNCTION dw.check_bdiff_event_content();

CREATE OR REPLACE FUNCTION stg.check_bdiff_event_content()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_hash CHAR(64);
BEGIN
    SELECT payload_sha256 INTO v_hash
      FROM stg.bdiff_event
     WHERE extraction_sk = NEW.extraction_sk
       AND source_year = NEW.source_year
       AND numero_source = NEW.numero_source;

    IF FOUND THEN
        PERFORM infra.assert_same_payload(
            v_hash, NEW.payload_sha256,
            format('stg.bdiff_event extraction=%s année=%s numéro=%s',
                NEW.extraction_sk, NEW.source_year, NEW.numero_source)
        );
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_stg_bdiff_content ON stg.bdiff_event;
CREATE TRIGGER trg_stg_bdiff_content
BEFORE INSERT ON stg.bdiff_event
FOR EACH ROW EXECUTE FUNCTION stg.check_bdiff_event_content();
