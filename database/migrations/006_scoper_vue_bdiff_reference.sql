-- Durcir la jointure à la photographie : source, année, périmètre et extraction.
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
JOIN dw.dim_source AS s
  ON s.source_sk = e.source_sk
JOIN dw.dim_extraction AS x
  ON x.extraction_sk = e.extraction_sk
 AND x.source_sk = e.source_sk
 AND x.source_year = e.source_year
JOIN dw.dim_extraction_reference AS r
  ON r.extraction_sk = x.extraction_sk
 AND r.source_sk = x.source_sk
 AND r.source_year = x.source_year
 AND r.scope_hash = x.scope_hash
JOIN dw.dim_departement AS d
  ON d.departement_sk = e.departement_sk
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND e.date_premiere_alerte >= d.valid_from
  AND (d.valid_to IS NULL OR e.date_premiere_alerte < d.valid_to);
