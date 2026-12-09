\set ON_ERROR_STOP on
\pset pager off
\pset null 'NULL'
\echo '=== DEMONSTRATION SOUTENANCE — ETAT DU SOCLE ==='
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;

-- Garde de diffusion : refuser toute base mixte avant le premier SELECT de restitution.
DO $diffusion$
BEGIN
    IF EXISTS (SELECT 1 FROM stg.bdiff_event)
       OR EXISTS (SELECT 1 FROM dw.f_bdiff_event_version)
       OR EXISTS (
           SELECT 1 FROM dw.dim_extraction x
           JOIN dw.dim_source s USING (source_sk)
           WHERE upper(s.source_code) LIKE '%BDIFF%'
       ) THEN
        RAISE EXCEPTION 'Base mixte interdite pour la démonstration diffusable MDF/COG';
    END IF;
END;
$diffusion$;

-- Contrôle distinct avant restitution : aucune valeur feu dans la sortie ou l'erreur.
DO $couverture$
BEGIN
    IF EXISTS (SELECT 1 FROM mart.v_q2_q3_j1_j2
               WHERE q2_jours_bdiff_couverts IS DISTINCT FROM 0
                  OR q2_jours_feu_denominateur IS NOT NULL
                  OR q2_jours_feu_couverts IS NOT NULL
                  OR q2_couverture_feu_pct IS NOT NULL
                  OR q3_jours_avec_feu IS NOT NULL
                  OR q3_jours_sans_feu IS NOT NULL) THEN
        RAISE EXCEPTION 'Couverture incendie inattendue : restitution interdite';
    END IF;
END;
$couverture$;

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

\echo '--- 5. KPI Q3 météo uniquement (Q2 non qualifié)'
SELECT annee, territoire, horizon, seuil,
       q3_jours_eligibles, q3_jours_surveillance, q3_mobilisation_pct
FROM mart.v_q2_q3_j1_j2
ORDER BY annee DESC, territoire, horizon, seuil
LIMIT 24;

\echo '--- 6. Q2 non qualifié : aucune donnée incendie diffusée'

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
