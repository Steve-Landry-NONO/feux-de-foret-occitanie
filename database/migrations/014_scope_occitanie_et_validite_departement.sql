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
