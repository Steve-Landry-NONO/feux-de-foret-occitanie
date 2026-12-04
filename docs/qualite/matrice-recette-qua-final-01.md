# QUA-FINAL-01 — Recette indépendante du 3 décembre 2026

Refs #14, #18 et #40. Chantal CAMARA, avec assistance de Codex. Ce relevé prolonge la [matrice du 2 décembre](matrice-recette.md). **PASS** signifie que le critère annoncé a été observé pour la preuve indiquée. **FAIL** indique un écart reproduit. **BLOCKED** indique un prérequis manquant. **NOT_RUN** indique une procédure non exécutée. Une fixture ne qualifie pas les données réelles.

## Versions et périmètre

| Composant | Révision exécutée ou consultée |
| --- | --- |
| Chargeurs et staging | [#50](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/50) `ac743cea924a8b72a5a7568f616248b1415129b9`, branche empilée contenant le chargeur MDF. [#43](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/43) `9fdfb03` consultée. |
| Entrepôt | [#44](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44) `5409c55f45710aeb1d399e3f1cbff7369fb0b914`, migrations 001–017, PostgreSQL 16.16 en conteneur local jetable. |
| Entrées réelles et historique | COG versionné par #30. MDF et preuve de comparaison du commit `479e5d91296a5994eaed304678504cdc05fb3a17`. |
| Éléments de revue | BDIFF #31 `d08cff6`, preuve agrégée antérieure. Oracles #47 `0e198e6`, 23 tests ciblés et 104 complets réussis localement. #48 intégré sur main, utilisé pour Q1–Q6. |

Les PR d’intégration étaient encore en brouillon. Les résultats portent sur ces révisions candidates. Aucun chargement en base partagée.

## Matrice actualisée

| ID | Nature et scénario | Statut | Observé et limite |
| --- | --- | --- | --- |
| R01a | Migrations PostgreSQL sur base neuve | PASS | 001–017 appliquées. Les deux scripts SQL de tests en transaction réussissent, fixtures uniquement. |
| R01b | Chargement réel complet | FAIL | Parcours COG arrêté dans PostgreSQL malgré un staging sans rejet. MDF chargé pour 2025 seulement, avec référentiel d’essai borné à 2025. |
| R02a | Rejeu réel MDF 2025 | PASS | `DEJA_CHARGE`, zéro insertion. 3 120 faits et un journal réconcilié après rejeu. |
| R02b | Rejeu après corruption DW forcée | NOT_RUN | Le test SQL empêche une modification des faits déjà réconciliés. Le scénario de rejeu après corruption forcée reste à exécuter avec un protocole jetable. |
| R02c | Rejeu d’un lot COG réel appliqué | BLOCKED | Aucun lot COG appliqué sur la combinaison testée. |
| R03a | Conflit de contenu MDF | PASS | Fixtures du chargeur : même clé et contenu modifié rejetés, y compris si une ligne différente existe en staging sans journal. |
| R03b | Scope chevauchant, compte déclaré divergent et intégrité des faits | PASS | Fixtures SQL : scopes concurrents en portée rejetés, compte cible vide refusé, contenu réconcilié protégé. Le test de concurrence simultanée de promotion en conditions réelles reste NOT_RUN. |
| R04a | Validité observée du COG et protection rétroactive | PASS | Fixtures #44 et oracles #47 : périodes d’observation distinctes des dates juridiques. Refus du rétrécissement d’un intervalle et du retrait de preuve si un fait existe. |
| R04b | Validité juridique des faits à la date d’alerte | BLOCKED | Deux instantanés et les mouvements disponibles ne prouvent pas à eux seuls les intervalles utiles pour tous les faits. |
| R05a | Empreintes réelles | PASS | Les cinq sorties COG passent Raw. Les trois SHA MDF concordent avec le manifeste et passent Raw. Le SHA du script #31 concorde avec le JSON existant, les ZIP avec le manifeste d’origine et la preuve. Le contrôleur BDIFF n’a pas été relancé. |
| R05b | Rejet d’un SHA ou payload divergent | PASS | Fixtures du chargeur et du staging, sans attribution de ce succès à un essai d’altération sur une source réelle. |
| R06a | Double horizon et absence de multiplication météo | PASS | Réel MDF 2025 : 1 560 lignes source donnent 3 120 lignes en staging et 3 120 faits de référence. Aucun groupe incomplet et 3 120 clés distinctes. |
| R06b | Non-multiplication d’une jointure BDIFF–COG chargée | BLOCKED | La preuve annuelle #47 couvre les fichiers et leurs cardinalités, le lot COG SQL échoue et aucun BDIFF n’est promu. |
| R07 | Code historique et mouvement communal | PASS | Oracle #47 pour Conques : changement de code à la borne du 4 mars 2024. Bornes externes et clés techniques synthétiques. Le rattachement BDIFF en DW reste BLOCKED. |
| R08 | Réconciliation 413/472 en SQL | BLOCKED | Les valeurs historiques proviennent de #31 et #47. Aucun chargement BDIFF réel en attente de décision sur la provenance et les droits. |
| R09 | Intersections SQL sur les données réelles | BLOCKED | `reconcile-j1-j2.sql` sort avec code psql 3 : aucun jour BDIFF type F en référence. 159/208 restent des références historiques sous hypothèse MDF-10. |
| R10a | SQL Q3 météo 2025 contre l’historique | PASS | 84/84 clés année × territoire × horizon × seuil concordent sur jours éligibles et surveillés. Exemple Occitanie seuil ≥2 : 651 J+1 et 613 J+2 sur 1 547 couples. |
| R10b | Q2, ventilation feu et comparaison dashboard | BLOCKED | Q2 exige les feux et la couverture. Vérification du dashboard complet NOT_RUN. |
| R11a | Couverture absente, zéro et NULL | PASS | Réel MDF 2025 sans couverture BDIFF : les 84 dénominateurs Q2 et ventilations feu Q3 sont NULL. Le nombre de jours BDIFF couverts vaut 0. La fixture SQL démontre séparément le calcul sous couverture complète. |
| R11b | Surface mesurée à zéro et somme inconnue | NOT_RUN | Cas déjà qualifié par #31, consultation de la preuve existante seulement. |
| R12a | Conservation et rollback MDF | PASS | Fixtures du staging : seconde écriture en échec, conservation du dernier lot. Fixtures du chargeur : panne avant promotion, référence conservée, effet SQL non publié et journal d’échec. |
| R12b | Rollback COG sur refus SQL précoce | PASS | Sur lot réel : 0 lot, 0 artefact, 0 ligne dans les deux tables COG de staging et les deux cibles DW. Trois journaux FAILED conservés. Le test d’injection après snapshot 2024 échoue avant son point d’injection sur cette combinaison. |
| R12c | Lot COG incomplet ou sans mapping | PASS | Fixture du chargeur : fichier absent refusé. Fixture SQL : artefact sans cible refusé. |
| R12d | Application et réconciliation du lot COG complet | FAIL | Les cinq CSV valides donnent 8 899 lignes communales, 13 départementales et 26 mouvements en staging fichier. Le chargeur #50 n’associe pas de cible/extraction au CSV départemental, que le trigger de la migration 015 refuse. Reprendre le contrat des cinq artefacts, y compris écarts, avant rejeu. |
| R13 | Validation métier des KPI et droits | BLOCKED | MDF-10, droits de publication BDIFF et données IGN/SDIS nécessaires restent à qualifier. |
| R14 | Revue dashboard et accord de soutenance | NOT_RUN | Limites préparées ci-dessous. Revue collective à tenir. |

## Commandes et résultats reproductibles

Dans des copies issues de `git archive` des commits indiqués, utiliser un PostgreSQL jetable et une URL locale injectée par variable d’environnement. Python 3.12 et psycopg2-binary 2.9.11. Image `postgres:16-alpine`, digest `sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d`.

1. Appliquer les migrations en ordre avec `psql -v ON_ERROR_STOP=1 -f` et exécuter `tests/sql/test_warehouse.sql` puis `tests/sql/test_dw_final.sql` depuis la racine #44. Les fichiers utilisent les chemins relatifs du dépôt.
2. Sur #50, définir `FEUX_TEST_DATABASE_URL` vers la base jetable et `FEUX_MIGRATIONS_DIR` vers les migrations #44, puis `python -m unittest discover -s tests -v`. **237 tests exécutés : 229 réussis, 6 échecs et 2 erreurs, aucun ignoré.** Les huit écarts sont dans les tests d’intégration COG. Le refus des artefacts en amont explique les échecs d’application et de rejeu ainsi que l’absence de lignes requises par les cas à erreur.
3. Dans #50, lancer `scripts/ingerer_brut.py` sur les CSV COG et les trois gzip MDF avec leurs manifestes, puis `scripts/consolider_cog.py` et `scripts/consolider_meteo.py` selon le contrat du chargeur. Le staging MDF produit 71 232 lignes, 0 rejet. Avec `DATABASE_URL` vers la base jetable, lancer `scripts/charger_cog_postgresql.py` sur le lot COG : sortie 1, code `ERREUR_SQL`, motif « Artefact COG occitanie_departements_2025.csv sans extraction ou cible explicite ».
4. Appeler deux fois `scripts/charger_postgresql.py LOT_MDF --referentiel-departements REF_ESSAI --promouvoir`. Construire REF_ESSAI depuis les codes, libellés et région du CSV départemental 2025 de #30, avec `valid_from=2025-01-01`, `valid_to=2026-01-01`, `validity_evidence=official_reference` et une mention du snapshot comme preuve d’essai. En dehors de cet intervalle, 2024 et 2026 sont mises en quarantaine à chaque exécution. Le code CLI global vaut 1 aux deux passages et 2025 seule passe de `CHARGE` à `DEJA_CHARGE`. Cette borne de recette ne constitue pas un référentiel juridique.
5. Exécuter `psql -At -F '|' -v ON_ERROR_STOP=1 -f scripts/recette/qua-final-observations.sql > observations.txt` puis `python scripts/recette/comparer-q3-2025.py observations.txt HISTORIQUE/docs/resultats/kpi_scenarios_q2_q3.csv`. Le comparateur confirme 84 lignes concordantes. Lancer `scripts/db/reconcile-j1-j2.sql` de #44 séparément pour reproduire le blocage en l’absence de référence BDIFF.

## Limites à présenter en soutenance

- **Population observée.** BDIFF compte les feux type F recensés en Occitanie. L’alerte est une date de signalement. Les filtres déclarés et l’intégrité des fichiers n’établissent ni l’exhaustivité ni la provenance TLS indépendante. La licence affichée au catalogue ne tranche pas la permission de redistribuer cette preuve dérivée. L’autorisation et l’attribution doivent être confirmées.
- **Preuves et périodes.** L’extension du registre #31 évoque le 27 novembre, date de la qualification initiale. La preuve courante observée est celle du 2 décembre. L’empreinte du script vaut `40bd838e290be627f03acb54f7f75212ace8d40d8ac52e2d10f481723ff534a8`. Celle du JSON vaut `af5652c93c13d043fbdb4a58c9e6e2af533c06507570f269be7f8d13ea44fb89`, celle du manifeste BDIFF `0a8f865d5d41cb1923de419371eb7976a214d76b49c0e93f79e311401581d679`. Les ZIP concordent avec les SHA consignés dans #31. Aucun ZIP ni événement individuel publié dans ce complément.
- **MDF et cohorte.** Expliquer l’hypothèse entre `date` et `Reference_time`, le passage au jour civil, J+1 et J+2 et l’intersection sur département × date valide. Séparer jours inobservables, couverture partielle et zéros recensés. Les 84 comparaisons Q3 de 2025 ne portent que sur la météo. Deux saisons historiques et de faibles effectifs dans le 31 limitent l’interprétation et la comparaison de seuils.
- **Territoires.** Un raccord d’instantané n’établit pas le périmètre juridique à date. Documenter les mouvements, les anti-jointures et la stabilité des géographies. Le Masque Forêt V1 IGN est déclaré en Licence Ouverte 2.0. Maeva a documenté un échantillon WFS pour le 31, orthophoto 2022, EPSG:2154. Aucun total forestier n’a été qualifié. Pour Q1/Q4, intersecter et dédupliquer avec la couche COMMUNE d’ADMIN EXPRESS COG au millésime retenu. [Preuve source #13](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/13)
- **Décision SDIS.** Des jours avec plusieurs alertes ne prouvent pas des engagements simultanés. Les données de délais, moyens et coûts ne sont pas disponibles ici. Les journées de surveillance sont une mesure de mobilisation simulée, aucune doctrine opérationnelle ne découle des scénarios.

La coordination garde la qualification des intégrations. Les reprises prioritaires sont le mapping COG #50/#44, la validité territoriale hors 2025 dans le test météo, les droits BDIFF, MDF-10 et la recette conjointe de l’intersection et du dashboard.
