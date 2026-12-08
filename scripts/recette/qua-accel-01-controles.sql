BEGIN READ ONLY;
SELECT 'lot',status,count(*) FROM infra.load_lot GROUP BY status ORDER BY status;

SELECT 'artefact',a.artifact_name,s.source_code,x.source_year,a.target_table,
       a.row_count,a.output_sha256,j.status,j.expected_rows,j.conflict_rows,
       a.output_sha256::text = (l.expected_artifacts ->> a.artifact_name),
       a.output_sha256 = x.file_sha256 AND a.output_sha256 = j.output_sha256,
       a.target_table = c.target_table AND s.source_code = c.source_code AND x.source_year = c.source_year
FROM infra.load_lot_artifact a
JOIN infra.load_lot l USING (load_lot_sk)
JOIN infra.cog_artifact_contract c USING (artifact_name)
JOIN dw.dim_extraction x USING (extraction_sk)
JOIN dw.dim_source s USING (source_sk)
JOIN infra.load_journal j ON j.extraction_sk = a.extraction_sk AND j.target_table = a.target_table
ORDER BY a.artifact_name;

SELECT 'attestation',v.artifact_name,v.source_row_count,v.output_sha256 = a.output_sha256,
       v.manifest_sha256 = l.manifest_sha256,v.validation_evidence <> '{}'::jsonb
FROM infra.cog_artifact_validation v
JOIN infra.load_lot_artifact a ON a.extraction_sk = v.extraction_sk AND a.artifact_name = v.artifact_name
JOIN infra.load_lot l USING (load_lot_sk)
ORDER BY v.artifact_name;

SELECT 'communes',millesime_cog,count(*),count(DISTINCT code_insee),
       count(*) FILTER (WHERE business_valid_from IS NOT NULL OR business_valid_to IS NOT NULL),
       count(*) FILTER (WHERE (millesime_cog = 2024 AND observed_to = DATE '2025-01-01' AND NOT is_latest_observed)
                          OR (millesime_cog = 2025 AND observed_to IS NULL AND is_latest_observed))
FROM dw.dim_commune GROUP BY millesime_cog ORDER BY millesime_cog;

SELECT 'chevauchement_commune', count(*)
FROM dw.dim_commune a JOIN dw.dim_commune b
  ON a.code_insee=b.code_insee AND a.observed_from < b.observed_from
 AND daterange(a.observed_from,a.observed_to,'[)') && daterange(b.observed_from,b.observed_to,'[)');

SELECT 'mouvements',count(*),count(DISTINCT (extraction_sk, source_row_number))
FROM dw.ref_commune_movement;

SELECT 'mdf',source_year,count(*),count(DISTINCT (departement_sk,date_validite,echeance))
FROM dw.v_prevision_danger_reference GROUP BY source_year ORDER BY source_year;

SELECT 'horizons_anormaux',count(*) FROM (
  SELECT extraction_sk,source_row_number FROM stg.mdf_prevision
  GROUP BY extraction_sk,source_row_number HAVING count(*)<>2 OR count(DISTINCT echeance)<>2
) t;
SELECT 'references_bdiff',count(*) FROM dw.dim_extraction_reference r
JOIN dw.dim_source s USING (source_sk) WHERE s.source_code LIKE '%BDIFF%';
ROLLBACK;
