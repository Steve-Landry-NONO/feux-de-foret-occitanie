\set ON_ERROR_STOP on
-- SCRIPT STRICTEMENT PRIVE : sorties détaillées BDIFF, jamais en CI publique ni dans un export de soutenance.
\if :{?bdiff_private}
  \if :bdiff_private
  \else
    DO $$ BEGIN RAISE EXCEPTION 'Exécution privée BDIFF non autorisée'; END $$;
  \endif
\else
  DO $$ BEGIN RAISE EXCEPTION 'Exécution privée BDIFF non autorisée'; END $$;
\endif
-- Intersection réelle BDIFF × prévisions J+1/J+2, sur les références sélectionnées.
-- Le résultat est une recette de cohorte ; il ne publie pas un KPI définitif.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM dw.v_jour_feu_reference) THEN
        RAISE EXCEPTION 'Aucun jour BDIFF type F sélectionné en référence';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM dw.v_prevision_danger_reference) THEN
        RAISE EXCEPTION 'Aucune prévision météo autorisée sélectionnée en référence';
    END IF;
    IF EXISTS (
        SELECT 1
          FROM dw.v_prevision_danger_reference
         WHERE echeance IN ('J+1', 'J+2')
         GROUP BY source_year, departement_sk, date_validite, echeance
        HAVING COUNT(*) > 1
    ) THEN
        RAISE EXCEPTION
            'Grain météo ambigu : doublons source_year × département × date valide × échéance';
    END IF;
END;
$$;

CREATE TEMP TABLE tmp_j1_j2_intersection ON COMMIT PRESERVE ROWS AS
WITH jours_feu AS (
    SELECT
        EXTRACT(YEAR FROM date_feu)::SMALLINT AS source_year,
        departement_sk,
        code_departement,
        date_feu,
        nb_feux_type_f
    FROM dw.v_jour_feu_reference
),
presence_horizons AS (
    SELECT
        f.source_year,
        f.departement_sk,
        f.code_departement,
        f.date_feu,
        f.nb_feux_type_f,
        COALESCE(BOOL_OR(p.echeance = 'J+1'), FALSE) AS has_j1,
        COALESCE(BOOL_OR(p.echeance = 'J+2'), FALSE) AS has_j2
    FROM jours_feu f
    LEFT JOIN dw.v_prevision_danger_reference p
      ON p.source_year = f.source_year
     AND EXTRACT(YEAR FROM p.date_validite)::SMALLINT = f.source_year
     AND p.departement_sk = f.departement_sk
     AND p.date_validite = f.date_feu
     AND p.echeance IN ('J+1', 'J+2')
    GROUP BY
        f.source_year, f.departement_sk, f.code_departement,
        f.date_feu, f.nb_feux_type_f
)
SELECT * FROM presence_horizons;

-- Cohorte E, disponibilité marginale A/B, intersection A∩B et différences.
SELECT
    source_year,
    CASE WHEN GROUPING(code_departement) = 1 THEN 'Occitanie'
         ELSE code_departement END AS territoire,
    COUNT(*)::INTEGER AS e_jours_feu,
    COUNT(*) FILTER (WHERE has_j1)::INTEGER AS a_j1,
    COUNT(*) FILTER (WHERE has_j2)::INTEGER AS b_j2,
    COUNT(*) FILTER (WHERE has_j1 AND has_j2)::INTEGER AS intersection_j1_j2,
    COUNT(*) FILTER (WHERE has_j1 AND NOT has_j2)::INTEGER AS j1_seul,
    COUNT(*) FILTER (WHERE has_j2 AND NOT has_j1)::INTEGER AS j2_seul,
    COUNT(*) FILTER (WHERE NOT has_j1 AND NOT has_j2)::INTEGER AS aucun_horizon,
    SUM(nb_feux_type_f)::BIGINT AS nb_evenements_bdiff
FROM tmp_j1_j2_intersection
GROUP BY GROUPING SETS ((source_year, code_departement), (source_year))
ORDER BY source_year, territoire;

-- Détail des journées BDIFF non présentes dans l'intersection commune.
SELECT
    source_year,
    code_departement,
    date_feu,
    nb_feux_type_f,
    has_j1,
    has_j2,
    CASE
        WHEN has_j1 AND NOT has_j2 THEN 'J+1 seul'
        WHEN has_j2 AND NOT has_j1 THEN 'J+2 seul'
        ELSE 'Aucun horizon'
    END AS statut_cohorte
FROM tmp_j1_j2_intersection
WHERE NOT (has_j1 AND has_j2)
ORDER BY source_year, code_departement, date_feu;

