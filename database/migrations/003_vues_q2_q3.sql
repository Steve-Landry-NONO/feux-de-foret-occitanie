-- Ticket #39 — vues de référence et premières mesures Q2–Q3.
-- Une photographie complète est sélectionnée par source/année/périmètre dans
-- dw.dim_extraction_reference ; aucune sélection MAX(extraction_sk) par événement.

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
JOIN dw.dim_extraction_reference AS r
  ON r.extraction_sk = e.extraction_sk
 AND r.source_sk = e.source_sk
 AND r.source_year = e.source_year
JOIN dw.dim_departement AS d
  ON d.departement_sk = e.departement_sk
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F'
  AND e.date_premiere_alerte >= d.valid_from
  AND (d.valid_to IS NULL OR e.date_premiere_alerte < d.valid_to);

CREATE OR REPLACE VIEW dw.v_jour_feu_reference AS
SELECT
    departement_sk,
    code_departement,
    date_premiere_alerte AS date_feu,
    COUNT(DISTINCT (source_sk, source_year, numero_source))::INTEGER AS nb_feux_type_f
FROM dw.v_bdiff_event_reference
GROUP BY departement_sk, code_departement, date_premiere_alerte;

CREATE OR REPLACE VIEW dw.v_prevision_danger_reference AS
SELECT
    p.prevision_sk,
    p.extraction_sk,
    p.source_year,
    p.departement_sk,
    d.code_departement,
    p.date_validite,
    p.date_reference,
    p.echeance,
    p.niveau_danger
FROM dw.f_prevision_danger AS p
JOIN dw.dim_extraction AS x
  ON x.extraction_sk = p.extraction_sk
 AND x.source_year = p.source_year
JOIN dw.dim_source AS s
  ON s.source_sk = x.source_sk
JOIN dw.dim_extraction_reference AS r
  ON r.extraction_sk = x.extraction_sk
 AND r.source_sk = x.source_sk
 AND r.source_year = x.source_year
 AND r.scope_hash = x.scope_hash
JOIN dw.dim_departement AS d
  ON d.departement_sk = p.departement_sk
WHERE s.source_code = 'MDF_ARCHIVES_OCCITANIE'
  AND p.date_validite >= d.valid_from
  AND (d.valid_to IS NULL OR p.date_validite < d.valid_to);

-- Cohorte identique pour J+1/J+2 : uniquement les couples département × jour
-- pour lesquels les deux échéances de la photographie météo de référence existent.
-- Q2 : couverture des journées avec feu ; Q3 : journées activées au seuil.
CREATE OR REPLACE VIEW mart.v_q2_q3_j1_j2 AS
WITH prevision_pivot AS (
    SELECT
        p.departement_sk,
        p.code_departement,
        p.date_validite,
        MAX(p.niveau_danger) FILTER (WHERE p.echeance = 'J+1') AS niveau_j1,
        MAX(p.niveau_danger) FILTER (WHERE p.echeance = 'J+2') AS niveau_j2
    FROM dw.v_prevision_danger_reference AS p
    GROUP BY p.departement_sk, p.code_departement, p.date_validite
),
cohorte AS (
    SELECT
        EXTRACT(YEAR FROM p.date_validite)::SMALLINT AS annee,
        p.departement_sk,
        p.code_departement,
        p.date_validite,
        p.niveau_j1,
        p.niveau_j2,
        COALESCE(f.nb_feux_type_f, 0) AS nb_feux_type_f,
        COALESCE(f.nb_feux_type_f, 0) > 0 AS jour_avec_feu
    FROM prevision_pivot AS p
    LEFT JOIN dw.v_jour_feu_reference AS f
      ON f.departement_sk = p.departement_sk
     AND f.date_feu = p.date_validite
    WHERE p.niveau_j1 IS NOT NULL
      AND p.niveau_j2 IS NOT NULL
),
echeances AS (
    SELECT
        c.annee,
        c.departement_sk,
        c.code_departement,
        c.date_validite,
        c.nb_feux_type_f,
        c.jour_avec_feu,
        v.horizon,
        v.niveau_danger
    FROM cohorte AS c
    CROSS JOIN LATERAL (
        VALUES ('J+1'::VARCHAR(3), c.niveau_j1),
               ('J+2'::VARCHAR(3), c.niveau_j2)
    ) AS v(horizon, niveau_danger)
),
seuils AS (
    SELECT unnest(ARRAY[2, 3, 4]::SMALLINT[]) AS seuil
),
mesures AS (
    SELECT
        e.annee,
        e.code_departement,
        e.horizon,
        s.seuil,
        COUNT(*)::INTEGER AS jours_eligibles,
        COUNT(*) FILTER (WHERE e.jour_avec_feu)::INTEGER AS jours_avec_feu_observe,
        COUNT(*) FILTER (WHERE e.niveau_danger >= s.seuil)::INTEGER AS jours_surveillance,
        COUNT(*) FILTER (
            WHERE e.jour_avec_feu AND e.niveau_danger >= s.seuil
        )::INTEGER AS jours_feu_couverts,
        SUM(e.nb_feux_type_f)::INTEGER AS feux_observes_type_f
    FROM echeances AS e
    CROSS JOIN seuils AS s
    GROUP BY GROUPING SETS (
        (e.annee, e.code_departement, e.horizon, s.seuil),
        (e.annee, e.horizon, s.seuil)
    )
)
SELECT
    annee,
    COALESCE(code_departement, 'Occitanie') AS territoire,
    horizon,
    seuil,
    jours_eligibles,
    jours_avec_feu_observe,
    jours_surveillance,
    jours_feu_couverts,
    (jours_avec_feu_observe - jours_feu_couverts) AS jours_feu_non_couverts,
    (jours_surveillance - jours_feu_couverts) AS jours_surveillance_sans_feu_observe,
    ROUND(
        100.0 * jours_feu_couverts / NULLIF(jours_avec_feu_observe, 0), 2
    ) AS couverture_feu_pct,
    ROUND(100.0 * jours_surveillance / NULLIF(jours_eligibles, 0), 2)
        AS mobilisation_pct,
    feux_observes_type_f,
    'journee-departement de surveillance (proxy non monetaire)'::TEXT AS unite_cout
FROM mesures;
