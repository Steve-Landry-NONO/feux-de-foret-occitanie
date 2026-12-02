-- Le contrat Staging MDF publié par Stéphane déclare l'horodatage UTC obligatoire.
-- Il est conservé tel que livré, sans le convertir en date civile métier ici.
ALTER TABLE stg.mdf_prevision
    ALTER COLUMN source_reference_at SET NOT NULL;

ALTER TABLE dw.f_prevision_danger
    ALTER COLUMN source_reference_at SET NOT NULL;
