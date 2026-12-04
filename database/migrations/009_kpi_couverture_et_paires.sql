-- Corriger les vues analytiques : absence BDIFF != zéro, Q3 indépendant,
-- paire J+1/J+2 explicite, sans agrégation MAX(niveau_danger).

CREATE OR REPLACE FUNCTION dw.prevent_coverage_change_after_reference()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_extraction_sk BIGINT;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_extraction_sk := OLD.extraction_sk;
    ELSE
        v_extraction_sk := NEW.extraction_sk;
    END IF;

    IF EXISTS (
        SELECT 1 FROM dw.dim_extraction_reference r
         WHERE r.extraction_sk = v_extraction_sk
    ) THEN
        RAISE EXCEPTION
            'La couverture d''une extraction référencée est immuable (extraction_sk=%)',
            v_extraction_sk
            USING ERRCODE = 'check_violation';
    END IF;

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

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

    -- Contrôle global sur la période couverte, y compris entre millésimes :
    -- aucune observation ne doit être multipliée par deux scopes sélectionnés.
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
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Le périmètre de l''extraction % chevauche une photographie déjà référencée',
            NEW.extraction_sk
            USING ERRCODE = 'exclusion_violation';
    END IF;

    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION dw.prevent_reference_scope_overlap_on_coverage()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_source_sk BIGINT;
BEGIN
    SELECT source_sk INTO v_source_sk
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
           AND r.extraction_sk <> NEW.extraction_sk
    ) THEN
        RAISE EXCEPTION
            'Couverture chevauchante avec une extraction déjà référencée'
            USING ERRCODE = 'exclusion_violation';
    END IF;
    RETURN NEW;
END;
$$;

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

CREATE OR REPLACE VIEW dw.v_jour_feu_reference AS
SELECT
    departement_sk,
    code_departement,
    date_premiere_alerte AS date_feu,
    COUNT(DISTINCT (source_sk, source_year, numero_source))::INTEGER AS nb_feux_type_f
FROM dw.v_bdiff_event_reference
GROUP BY departement_sk, code_departement, date_premiere_alerte;

CREATE OR REPLACE VIEW dw.v_bdiff_coverage_reference AS
SELECT
    c.source_coverage_sk,
    c.extraction_sk,
    c.source_sk,
    c.source_year,
    c.departement_sk,
    d.code_departement,
    c.coverage_period,
    c.coverage_status,
    c.evidence
FROM dw.f_source_coverage c
JOIN dw.dim_source s ON s.source_sk = c.source_sk
JOIN dw.dim_extraction_reference r
  ON r.extraction_sk = c.extraction_sk
 AND r.source_sk = c.source_sk
 AND r.source_year = c.source_year
JOIN dw.dim_departement d ON d.departement_sk = c.departement_sk
WHERE s.source_code = 'BDIFF_OFFICIEL_OCCITANIE_TYPE_F';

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
    p.niveau_danger,
    p.source_reference_at,
    p.payload_sha256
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

DROP VIEW IF EXISTS mart.v_q2_q3_j1_j2;
CREATE VIEW mart.v_q2_q3_j1_j2 AS
WITH paires AS (
    SELECT
        p1.source_year,
        p1.extraction_sk,
        p1.departement_sk,
        p1.code_departement,
        p1.date_validite,
        p1.niveau_danger AS niveau_j1,
        p2.niveau_danger AS niveau_j2
    FROM dw.v_prevision_danger_reference p1
    JOIN dw.v_prevision_danger_reference p2
      ON p2.extraction_sk = p1.extraction_sk
     AND p2.departement_sk = p1.departement_sk
     AND p2.date_validite = p1.date_validite
     AND p2.echeance = 'J+2'
    WHERE p1.echeance = 'J+1'
),
cohorte AS (
    SELECT
        EXTRACT(YEAR FROM p.date_validite)::SMALLINT AS annee,
        p.departement_sk,
        p.code_departement,
        p.date_validite,
        p.niveau_j1,
        p.niveau_j2,
        (c.coverage_status = 'complete') AS bdiff_jour_couvert,
        CASE WHEN c.coverage_status = 'complete'
             THEN COALESCE(f.nb_feux_type_f, 0)
             ELSE NULL
        END AS nb_feux_type_f
    FROM paires p
    LEFT JOIN dw.v_bdiff_coverage_reference c
      ON c.departement_sk = p.departement_sk
     AND c.coverage_period @> p.date_validite
    LEFT JOIN dw.v_jour_feu_reference f
      ON f.departement_sk = p.departement_sk
     AND f.date_feu = p.date_validite
),
echeances AS (
    SELECT
        c.annee,
        c.code_departement,
        c.date_validite,
        c.bdiff_jour_couvert,
        c.nb_feux_type_f,
        v.horizon,
        v.niveau_danger
    FROM cohorte c
    CROSS JOIN LATERAL (
        VALUES ('J+1'::VARCHAR(3), c.niveau_j1),
               ('J+2'::VARCHAR(3), c.niveau_j2)
    ) v(horizon, niveau_danger)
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
        COUNT(*)::INTEGER AS q3_jours_eligibles,
        COUNT(*) FILTER (WHERE e.niveau_danger >= s.seuil)::INTEGER
            AS q3_jours_surveillance,
        COUNT(*) FILTER (WHERE e.bdiff_jour_couvert)::INTEGER
            AS q2_jours_bdiff_couverts,
        COUNT(*)::INTEGER AS q2_jours_bdiff_attendus,
        BOOL_AND(COALESCE(e.bdiff_jour_couvert, FALSE)) AS q2_couverture_complete,
        CASE WHEN BOOL_AND(COALESCE(e.bdiff_jour_couvert, FALSE))
             THEN COUNT(*) FILTER (WHERE e.nb_feux_type_f > 0)::INTEGER
             ELSE NULL
        END AS q2_jours_feu_denominateur,
        CASE WHEN BOOL_AND(COALESCE(e.bdiff_jour_couvert, FALSE))
             THEN COUNT(*) FILTER (
                 WHERE e.nb_feux_type_f > 0 AND e.niveau_danger >= s.seuil
             )::INTEGER
             ELSE NULL
        END AS q2_jours_feu_couverts,
        CASE WHEN BOOL_AND(COALESCE(e.bdiff_jour_couvert, FALSE))
             THEN COUNT(*) FILTER (WHERE e.nb_feux_type_f > 0)::INTEGER
             ELSE NULL
        END AS q3_jours_avec_feu,
        CASE WHEN BOOL_AND(COALESCE(e.bdiff_jour_couvert, FALSE))
             THEN COUNT(*) FILTER (WHERE e.nb_feux_type_f = 0)::INTEGER
             ELSE NULL
        END AS q3_jours_sans_feu
    FROM echeances e
    CROSS JOIN seuils s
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
    q3_jours_eligibles,
    q3_jours_surveillance,
    ROUND(100.0 * q3_jours_surveillance / NULLIF(q3_jours_eligibles, 0), 2)
        AS q3_mobilisation_pct,
    q2_jours_bdiff_couverts,
    q2_jours_bdiff_attendus,
    ROUND(100.0 * q2_jours_bdiff_couverts
          / NULLIF(q2_jours_bdiff_attendus, 0), 2) AS q2_couverture_bdiff_pct,
    CASE
        WHEN q2_jours_bdiff_couverts = 0 THEN 'ABSENTE'
        WHEN q2_couverture_complete THEN 'COMPLETE'
        ELSE 'PARTIELLE'
    END AS q2_statut_couverture_bdiff,
    q2_couverture_complete AS q2_calculable,
    q2_jours_feu_denominateur,
    q2_jours_feu_couverts,
    ROUND(100.0 * q2_jours_feu_couverts
          / NULLIF(q2_jours_feu_denominateur, 0), 2) AS q2_couverture_feu_pct,
    q3_jours_avec_feu,
    q3_jours_sans_feu,
    'journee-departement de surveillance (proxy non monetaire)'::TEXT AS unite_cout
FROM mesures;
