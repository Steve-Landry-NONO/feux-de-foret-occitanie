\set ON_ERROR_STOP on
-- Requêtes de lecture sur la base jetable alimentée par les chargeurs de recette.
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;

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

SELECT 'stg_mdf' AS controle, source_year, count(*) AS lignes,
       count(DISTINCT (extraction_sk, source_row_number)) AS lignes_source
FROM stg.mdf_prevision GROUP BY source_year ORDER BY source_year;

SELECT 'horizons_incomplets' AS controle, count(*) AS anomalies
FROM (
    SELECT extraction_sk, source_row_number
    FROM stg.mdf_prevision
    GROUP BY extraction_sk, source_row_number
    HAVING count(*) <> 2 OR count(DISTINCT echeance) <> 2
) AS groupes;

SELECT 'dw_mdf_reference' AS controle, source_year, count(*) AS faits,
       count(DISTINCT (departement_sk, date_validite, echeance)) AS cles
FROM dw.v_prevision_danger_reference GROUP BY source_year ORDER BY source_year;

SELECT annee, territoire, horizon, seuil, q3_jours_eligibles, q3_jours_surveillance
FROM mart.v_q2_q3_j1_j2
ORDER BY annee, territoire, horizon, seuil;

SELECT 'cog_apres_echec' AS controle,
       (SELECT count(*) FROM infra.load_lot WHERE source_code = 'COG_INSEE_OCCITANIE') AS lots,
       (SELECT count(*) FROM infra.load_lot_artifact) AS artefacts,
       (SELECT count(*) FROM stg.cog_commune_snapshot) AS snapshots_stg,
       (SELECT count(*) FROM stg.cog_commune_movement) AS mouvements_stg,
       (SELECT count(*) FROM dw.dim_commune) AS communes,
       (SELECT count(*) FROM dw.ref_commune_movement) AS mouvements;

SELECT s.source_code, x.source_year, j.status, count(*)
FROM infra.load_journal j
JOIN dw.dim_extraction x USING (extraction_sk) JOIN dw.dim_source s USING (source_sk)
GROUP BY s.source_code, x.source_year, j.status ORDER BY s.source_code, x.source_year, j.status;

ROLLBACK;
