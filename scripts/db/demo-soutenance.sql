\pset pager off
\pset null 'NULL'
\echo '=== DEMONSTRATION SOUTENANCE — ETAT DU SOCLE ==='
BEGIN TRANSACTION READ ONLY;

\echo '--- 1. Version PostgreSQL et migrations appliquées'
SELECT version();
SELECT COUNT(*) AS migrations_appliquees,
       MIN(version) AS premiere_migration,
       MAX(version) AS derniere_migration
FROM infra.schema_migrations;

\echo '--- 2. Références sélectionnées et qualité des extractions'
SELECT s.source_code, x.source_year, x.scope_hash,
       x.completeness_status, r.extraction_sk, r.selected_at
FROM dw.dim_extraction_reference r
JOIN dw.dim_source s ON s.source_sk = r.source_sk
JOIN dw.dim_extraction x ON x.extraction_sk = r.extraction_sk
ORDER BY s.source_code, x.source_year, x.scope_hash;

\echo '--- 3. Journal : statut et cardinalités réellement réconciliées'
SELECT s.source_code, x.source_year, j.target_table, j.status,
       j.expected_rows, j.staged_rows, j.inserted_rows,
       j.identical_rows, j.conflict_rows, j.reconciled_at
FROM infra.load_journal j
JOIN dw.dim_extraction x ON x.extraction_sk = j.extraction_sk
JOIN dw.dim_source s ON s.source_sk = x.source_sk
ORDER BY s.source_code, x.source_year, j.target_table;

\echo '--- 4. Grain météo : doublons interdits (résultat attendu : 0 ligne)'
SELECT source_year, departement_sk, date_validite, echeance, COUNT(*) AS doublons
FROM dw.v_prevision_danger_reference
GROUP BY source_year, departement_sk, date_validite, echeance
HAVING COUNT(*) > 1;

\echo '--- 5. KPI Q3/Q2 : exemple de lignes sélectionnées en référence'
SELECT annee, territoire, horizon, seuil,
       q3_jours_eligibles, q3_jours_surveillance, q3_mobilisation_pct,
       q2_jours_bdiff_couverts, q2_jours_bdiff_attendus,
       q2_statut_couverture_bdiff, q2_calculable,
       q2_jours_feu_denominateur, q2_jours_feu_couverts
FROM mart.v_q2_q3_j1_j2
ORDER BY annee DESC, territoire, horizon, seuil
LIMIT 24;

\echo '--- 6. Couverture BDIFF : seuls les jours complets autorisent le zéro feu'
SELECT s.source_code, c.source_year, d.code_departement,
       c.coverage_period, c.coverage_status, c.evidence
FROM dw.f_source_coverage c
JOIN dw.dim_source s ON s.source_sk = c.source_sk
JOIN dw.dim_departement d ON d.departement_sk = c.departement_sk
JOIN dw.dim_extraction_reference r
  ON r.extraction_sk = c.extraction_sk
 AND r.source_sk = c.source_sk
 AND r.source_year = c.source_year
ORDER BY s.source_code, c.source_year, d.code_departement, c.coverage_period;

\echo '--- 7. SCD2 : observation annuelle distincte de validité métier'
SELECT code_insee, libelle, code_departement, millesime_cog,
       observed_from, observed_to, is_latest_observed,
       business_valid_from, business_valid_to, validity_evidence
FROM dw.dim_commune
ORDER BY code_insee, millesime_cog
LIMIT 30;

\echo '--- 8. Mouvements INSEE conservés sans jointure 1:1 implicite'
SELECT date_effect, mod, typecom_av, code_insee_av,
       typecom_ap, code_insee_ap, libelle_av, libelle_ap
FROM dw.ref_commune_movement
ORDER BY date_effect, code_insee_av
LIMIT 30;

COMMIT;
\echo '=== FIN DEMONSTRATION — requêtes en lecture seule ==='
