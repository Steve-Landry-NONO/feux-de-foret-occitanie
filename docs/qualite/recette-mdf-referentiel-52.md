# QUA-FINAL-01 — Reprise MDF du 4 décembre 2026

Ce relevé complète la [matrice du 3 décembre](matrice-recette-qua-final-01.md). Chantal CAMARA, avec assistance de Codex. Refs #14, #18 et #40.

## Résultats sur données réelles

| Année | Lignes source dans le périmètre | Faits SQL J+1 et J+2 | Insertion au rejeu |
| --- | ---: | ---: | ---: |
| 2024 | 1 560 | 3 120 | 0 |
| 2025 | 1 560 | 3 120 | 0 |
| 2026 | 1 703 | 3 406 | 0 |
| **Total** | **4 823** | **9 646** | **0** |

- **R01b, périmètre MDF uniquement — PASS.** Les trois archives ont été chargées et sélectionnées en référence dans une base PostgreSQL 16.16 jetable, avec le référentiel départemental candidat de la PR #52. Le chargement global incluant COG reste **FAIL** sur la combinaison documentée le 3 décembre.
- **R02a — PASS.** Le second passage retourne `DEJA_CHARGE` pour les trois extractions. Aucun fait ajouté. Les deux sorties de lecture SQL sont identiques octet pour octet, avec un journal RECONCILED par millésime.
- **R06a — PASS.** Deux échéances distinctes par ligne source, aucun groupe incomplet et autant de clés de référence distinctes que de faits pour chacun des trois millésimes.
- **R10a — PASS pour 2024–2025.** Les 168 clés historiques année × territoire × horizon × seuil concordent sur les jours éligibles et surveillés. Les 84 combinaisons météo de 2026 sont présentes en SQL. La preuve historique consultée ne couvre pas 2026.
- **R11a — PASS pour le cas sans couverture.** Sur les 252 combinaisons SQL, aucun jour BDIFF couvert. Dénominateurs Q2 et ventilations de présence de feu Q3 à `NULL`.
- **R08/R09 — BLOCKED.** Aucun BDIFF chargé dans cet essai. Les droits BDIFF et l’hypothèse MDF-10 restent ouverts. Les 159/208 intersections demeurent des valeurs historiques à rapprocher en SQL lors de la recette conjointe.

## Périmètre et reproduction

- Chargeur MDF `ac743cea924a8b72a5a7568f616248b1415129b9` de #50, identique sur les scripts MDF au SHA `9fdfb03` de #43. Entrepôt `5409c55f45710aeb1d399e3f1cbff7369fb0b914` de #44, migrations 001–017.
- Fichier `departements_mdf_2024_2026.json` de #52, au SHA Git `ff34e9176e005d51363b5a2ee5b9fb5207e0a266`. Les deux sorties de #52 ont 13 entrées et leurs SHA-256 concordent avec `preuves.json`. Le fichier utilisé vaut `d9652dd01d5a3ec4c2abae978358d4a33cd489dfc23cd16702f7f14205305e33`. Le complément 2024 pour une base existante n’a pas été chargé.
- Staging issu des trois archives MDF du commit historique `479e5d91296a5994eaed304678504cdc05fb3a17`. SHA-256 du CSV consolidé `a3a3dce6f37bb8b0d92c799c324ee6458349143dc651282aa9fca6272f7e4819`, conforme au manifeste.
- Sur une base neuve migrée, lancer deux fois `python scripts/charger_postgresql.py LOT_MDF --referentiel-departements REF_2024_2026 --promouvoir` avec `DATABASE_URL` locale. Après chaque passage, exécuter `psql -At -F '|' -v ON_ERROR_STOP=1 -f scripts/recette/qua-final-observations.sql`. Pour comparer au CSV historique, apparier les lignes par année, territoire, horizon et seuil. Vérifier l’égalité des ensembles de clés et des deux compteurs Q3 sur 2024–2025.

Cette exécution sur révisions candidates montre la compatibilité du référentiel avec le chargeur météo sur une base neuve. Elle laisse ouvertes l’intégration sur une base existante, la validation de la référence météo et la qualification métier des résultats croisés. Les révisions COG #44/#50 sont inchangées depuis le refus documenté le 3 décembre.
