-- Contrôle technique Q3 sur les seules extractions météo sélectionnées en référence.
-- Ce script ne publie pas de KPI définitif : MDF-10 et la cohorte métier doivent être confirmés.
-- À exécuter après chargement autorisé et promotion de la météo.

DO $$
DECLARE
    v_forecasts BIGINT;
    v_rows BIGINT;
BEGIN
    SELECT COUNT(*) INTO v_forecasts
      FROM dw.v_prevision_danger_reference;

    IF v_forecasts = 0 THEN
        RAISE EXCEPTION
            'Aucune prévision météo autorisée n''est sélectionnée en référence ; Q3 ne peut pas être contrôlé';
    END IF;

    IF EXISTS (
        SELECT 1
          FROM dw.v_prevision_danger_reference
         GROUP BY extraction_sk, departement_sk, date_validite, echeance
        HAVING COUNT(*) <> 1
    ) THEN
        RAISE EXCEPTION
            'Grain météo ambigu : plusieurs prévisions pour extraction × département × date valide × échéance';
    END IF;

    SELECT COUNT(*) INTO v_rows
      FROM mart.v_q2_q3_j1_j2
     WHERE q3_jours_eligibles > 0;

    IF v_rows = 0 THEN
        RAISE EXCEPTION
            'Aucune paire J+1/J+2 éligible : vérifier le mapping, les références et la cohorte';
    END IF;

    IF EXISTS (
        SELECT 1
          FROM mart.v_q2_q3_j1_j2
         WHERE q3_jours_surveillance < 0
            OR q3_jours_surveillance > q3_jours_eligibles
            OR q3_mobilisation_pct < 0
            OR q3_mobilisation_pct > 100
    ) THEN
        RAISE EXCEPTION 'Invariant Q3 violé : compte ou pourcentage hors domaine';
    END IF;
END;
$$;

-- Résultat Q3 technique. Q2 reste séparé et sa calculabilité est exposée uniquement
-- pour rendre visible l'état de couverture BDIFF ; aucune valeur manquante n'est imputée.
SELECT
    annee,
    territoire,
    horizon,
    seuil,
    q3_jours_eligibles,
    q3_jours_surveillance,
    q3_mobilisation_pct,
    q2_statut_couverture_bdiff,
    q2_calculable
FROM mart.v_q2_q3_j1_j2
WHERE q3_jours_eligibles > 0
ORDER BY annee, territoire, horizon, seuil;
