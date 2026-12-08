-- Recette BDIFF réelle : référence privée autorisée requise dans la même session psql.
-- La table temporaire bdiff_expected contient annee, evenements, jours_feu,
-- jours_j1, jours_j2, intersection. Ne pas utiliser de fixture pour une preuve réelle.
DO $$
DECLARE
    y SMALLINT;
    v_events INTEGER;
    v_fire_days INTEGER;
    v_j1 INTEGER;
    v_j2 INTEGER;
    v_both INTEGER;
    expected RECORD;
BEGIN
    IF to_regclass('pg_temp.bdiff_expected') IS NULL THEN
        RAISE EXCEPTION 'Référence privée autorisée bdiff_expected obligatoire';
    END IF;
    IF (SELECT count(*) FROM pg_temp.bdiff_expected) <> 2
       OR (SELECT count(DISTINCT annee) FROM pg_temp.bdiff_expected WHERE annee IN (2024,2025)) <> 2
       OR EXISTS (SELECT 1 FROM pg_temp.bdiff_expected WHERE evenements IS NULL OR jours_feu IS NULL OR jours_j1 IS NULL OR jours_j2 IS NULL OR intersection IS NULL OR least(evenements,jours_feu,jours_j1,jours_j2,intersection)<0) THEN
        RAISE EXCEPTION 'Référence privée incomplète ou invalide';
    END IF;
    FOR expected IN SELECT * FROM pg_temp.bdiff_expected ORDER BY annee
    LOOP
        y := expected.annee;

        SELECT COUNT(*) INTO v_events
          FROM dw.v_bdiff_event_reference
         WHERE source_year = y;

        SELECT COUNT(*) INTO v_fire_days
          FROM dw.v_jour_feu_reference
         WHERE EXTRACT(YEAR FROM date_feu)::SMALLINT = y;

        SELECT
            COUNT(*) FILTER (WHERE p1.prevision_sk IS NOT NULL),
            COUNT(*) FILTER (WHERE p2.prevision_sk IS NOT NULL),
            COUNT(*) FILTER (
                WHERE p1.prevision_sk IS NOT NULL AND p2.prevision_sk IS NOT NULL
            )
          INTO v_j1, v_j2, v_both
          FROM dw.v_jour_feu_reference f
          LEFT JOIN dw.v_prevision_danger_reference p1
            ON p1.departement_sk = f.departement_sk
           AND p1.date_validite = f.date_feu
           AND p1.echeance = 'J+1'
          LEFT JOIN dw.v_prevision_danger_reference p2
            ON p2.departement_sk = f.departement_sk
           AND p2.date_validite = f.date_feu
           AND p2.echeance = 'J+2'
         WHERE EXTRACT(YEAR FROM f.date_feu)::SMALLINT = y;

        RAISE NOTICE
            '%, événements=%, jours_feu=%, J1=%, J2=%, intersection=%',
            y, v_events, v_fire_days, v_j1, v_j2, v_both;

        IF v_events <> expected.evenements
           OR v_fire_days <> expected.jours_feu
           OR v_j1 <> expected.jours_j1
           OR v_j2 <> expected.jours_j2
           OR v_both <> expected.intersection THEN
            RAISE EXCEPTION
                'Écart de réconciliation pour % : events %/%, jours %/%, J1 %/%, J2 %/%, intersection %/%',
                y, v_events, expected.evenements,
                v_fire_days, expected.jours_feu,
                v_j1, expected.jours_j1,
                v_j2, expected.jours_j2,
                v_both, expected.intersection;
        END IF;
    END LOOP;
END;
$$;
