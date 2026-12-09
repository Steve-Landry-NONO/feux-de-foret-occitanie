-- Ticket #39 — contrat de staging et premiers faits physiques.
-- Les chargeurs Python restent sous responsabilité du référent pipeline.
-- Le staging est l'interface partagée ; aucun chargeur concurrent n'est créé ici.

ALTER TABLE dw.dim_extraction
    ADD CONSTRAINT uq_extraction_sk_year UNIQUE (extraction_sk, source_year),
    ADD CONSTRAINT uq_extraction_sk_source_year UNIQUE
        (extraction_sk, source_sk, source_year);

CREATE TABLE IF NOT EXISTS stg.bdiff_event (
    stg_bdiff_event_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    source_row_number BIGINT NOT NULL,
    numero_source TEXT NOT NULL,
    code_departement_source VARCHAR(3) NOT NULL,
    code_insee_source VARCHAR(5),
    date_premiere_alerte DATE NOT NULL,
    source_payload JSONB NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    staged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_stg_bdiff_extraction FOREIGN KEY (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_stg_bdiff_event UNIQUE (extraction_sk, source_year, numero_source),
    CONSTRAINT uq_stg_bdiff_row UNIQUE (extraction_sk, source_row_number),
    CONSTRAINT ck_stg_bdiff_hash CHECK (payload_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_stg_bdiff_dep CHECK (code_departement_source ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT ck_stg_bdiff_insee CHECK (
        code_insee_source IS NULL OR code_insee_source ~ '^[0-9A-Z]{5}$'
    )
);

CREATE TABLE IF NOT EXISTS stg.mdf_prevision (
    stg_mdf_prevision_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    source_row_number BIGINT NOT NULL,
    code_departement_source VARCHAR(3) NOT NULL,
    date_reference DATE NOT NULL,
    date_validite DATE NOT NULL,
    echeance VARCHAR(3) NOT NULL,
    niveau_danger SMALLINT NOT NULL,
    source_reference_at TIMESTAMPTZ,
    source_payload JSONB NOT NULL,
    staged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_stg_mdf_extraction FOREIGN KEY (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_stg_mdf_key UNIQUE
        (extraction_sk, code_departement_source, date_validite, echeance),
    CONSTRAINT uq_stg_mdf_row UNIQUE (extraction_sk, source_row_number),
    CONSTRAINT ck_stg_mdf_dep CHECK (code_departement_source ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT ck_stg_mdf_horizon CHECK (echeance IN ('J+1', 'J+2')),
    CONSTRAINT ck_stg_mdf_level CHECK (niveau_danger BETWEEN 1 AND 4),
    -- Hypothèse des archives : date = date de référence ; à confirmer formellement
    -- contre Reference_time du producteur avant validation métier définitive.
    CONSTRAINT ck_stg_mdf_validity CHECK (
        date_validite = date_reference
            + CASE echeance WHEN 'J+1' THEN 1 ELSE 2 END
    )
);

CREATE TABLE IF NOT EXISTS dw.f_bdiff_event_version (
    event_version_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_sk BIGINT NOT NULL REFERENCES dw.dim_source(source_sk),
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    departement_sk BIGINT NOT NULL REFERENCES dw.dim_departement(departement_sk),
    numero_source TEXT NOT NULL,
    code_departement_source VARCHAR(3) NOT NULL,
    code_insee_source VARCHAR(5),
    date_premiere_alerte DATE NOT NULL REFERENCES dw.dim_date(date_key),
    source_payload JSONB NOT NULL,
    event_payload_sha256 CHAR(64) NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_bdiff_extraction_source_year FOREIGN KEY
        (extraction_sk, source_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_sk, source_year),
    CONSTRAINT uq_bdiff_event_version UNIQUE
        (source_sk, source_year, numero_source, extraction_sk),
    CONSTRAINT ck_bdiff_event_hash CHECK
        (event_payload_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_bdiff_event_dep CHECK
        (code_departement_source ~ '^[0-9A-Z]{2,3}$'),
    CONSTRAINT ck_bdiff_event_insee CHECK (
        code_insee_source IS NULL OR code_insee_source ~ '^[0-9A-Z]{5}$'
    )
);

CREATE INDEX IF NOT EXISTS ix_bdiff_event_date
    ON dw.f_bdiff_event_version (date_premiere_alerte, departement_sk);
CREATE INDEX IF NOT EXISTS ix_bdiff_event_extraction
    ON dw.f_bdiff_event_version (extraction_sk);

CREATE TABLE IF NOT EXISTS dw.f_prevision_danger (
    prevision_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_sk BIGINT NOT NULL,
    source_year SMALLINT NOT NULL,
    departement_sk BIGINT NOT NULL REFERENCES dw.dim_departement(departement_sk),
    date_validite DATE NOT NULL REFERENCES dw.dim_date(date_key),
    date_reference DATE NOT NULL REFERENCES dw.dim_date(date_key),
    echeance VARCHAR(3) NOT NULL,
    niveau_danger SMALLINT NOT NULL,
    source_reference_at TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_prevision_extraction_year FOREIGN KEY
        (extraction_sk, source_year)
        REFERENCES dw.dim_extraction (extraction_sk, source_year),
    CONSTRAINT uq_prevision_key UNIQUE
        (departement_sk, date_validite, echeance, extraction_sk),
    CONSTRAINT ck_prevision_horizon CHECK (echeance IN ('J+1', 'J+2')),
    CONSTRAINT ck_prevision_level CHECK (niveau_danger BETWEEN 1 AND 4),
    CONSTRAINT ck_prevision_validity CHECK (
        date_validite = date_reference
            + CASE echeance WHEN 'J+1' THEN 1 ELSE 2 END
    )
);

CREATE INDEX IF NOT EXISTS ix_prevision_date
    ON dw.f_prevision_danger (date_validite, departement_sk, echeance);
CREATE INDEX IF NOT EXISTS ix_prevision_extraction
    ON dw.f_prevision_danger (extraction_sk);
