# État du projet — instantané du 04/12/2026

Base auditée : `3bf1a7e5cdded0be0d9e97790f753fe5701caafb`. 27 PR avant publication de ce lot : 15 fusionnées (14 vers main, #29 vers la branche historique), 12 ouvertes ; 26 tickets métier, 23 ouverts et 3 fermés. Les SHA et statuts sont un instantané, pas une promesse de résultat. Consulter les [PR](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) et [tickets](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) en direct.

## Socle intégré à main

| PR | Apport | Limite |
|---|---|---|
| #1, #2 | Cadrage Q1–Q6, spécification | Validation pédagogique / métier distincte |
| #26 | Gouvernance et contexte IA | Relectures humaines obligatoires |
| #27, #28 | Sources et qualité MDF | MDF-10 ouvert |
| #30 | COG 2024–2025 | Validité juridique à date non démontrée |
| #33 | Atelier KPI PDF/notebook/rapport | Remise enseignant non confirmée, deux années sur cinq |
| #34, #35, #36 | Audit PR #3, couche brute, CI | Staging et DW pas encore intégrés |
| #48 | Audit pédagogique et faisabilité | Pas de KPI définitif |
| #41 | Contrats qualité | Critères, pas preuve de recette |
| #52 | Référentiel départemental | Base neuve testée selon #42 ; extension existante à qualifier |
| #42 | Matrice et preuves de recette | Combinaison candidate, non recette finale |

## PR ouvertes au relevé

| PR | SHA court | Porte suivante |
|---|---|---|
| #3 | 5180426 | Réconciliation des lots, conservation historique |
| #31 | d08cff6 | Droits des preuves BDIFF ; code repris dans #53 |
| #32 | 4f3a7c0 | Comparaison des livrables avec #33, dépendances |
| #43 | 9fdfb03 | Rejeu DW et CI conjointe |
| #44 | d38dede | Migration 018, tests upgrade/concurrence ; CI PostgreSQL 2 échecs, unitaires 2 succès |
| #45 | 264bf1f | Vérificateur exhaustif et allowlist |
| #46 | 43ddf50 | Attribution des archives et sortie brouillon |
| #47 | 0e198e6 | Droits des preuves BDIFF ; code repris dans #53 |
| #49 | 69a5363 | Staging COG, convergence |
| #50 | ac743ce | Contrat cinq artefacts, attestations et rejeu DW |
| #51 | 0986356 | V1 conceptuelle fidèle, sortie brouillon et revue |
| #53 | 00ad608 | CI 2/2 verte, revue indépendante Chantal/Maeva attendue |

## Preuves et qualification

- [Recette MDF du 04/12](../qualite/recette-mdf-referentiel-52.md) : chargeur #50 ac743ce (scripts MDF identiques à #43 9fdfb03), DW #44 5409c55 (001–017), référentiel #52 ff34e91. 3 120 / 3 120 / 3 406 faits, total 9 646, rejeu zéro insertion, 168 compteurs Q3 historiques concordants ; 84 combinaisons supplémentaires 2026 sans référence historique. 252 combinaisons avec Q2/ventilation feu inconnus hors couverture BDIFF.
- [Recette du 03/12](../qualite/matrice-recette-qua-final-01.md) : 237 tests rapportés, 229 réussis, 6 échecs et 2 erreurs COG. Le refus des artefacts sans cible est reproduit ; rollback sans lot partiel, trois journaux FAILED. COG non qualifié sur cette combinaison.
- Le dernier candidat #44 ajoute 018, tests multi-connexion/upgrade et livrables étoile/SQL. Les jobs PostgreSQL du SHA d38dede échouent ; ne pas reporter les PASS de 001–017 à 018. Causes à analyser par Ludovic ; aucune nouvelle recette réelle affirmée ici.
- Les rapports sont des preuves déclarées par leurs auteurs, pas une réexécution PostgreSQL par la coordination. CI et empreintes de certains fichiers vérifiées séparément.

## Faisabilité et chemin critique

Q1 : effectifs historiques conditionnels, ratio forestier non qualifié. Q2 : bloqué par BDIFF et MDF-10. Q3 : mécanisme SQL et compteurs météo qualifiés sur candidat sous hypothèse, pas doctrine SDIS. Q4 : descriptif sur périodes comparables, pas cinq ans/national qualifiés. Q5/Q6 : données SDIS manquantes, pas de délais, simultanéité ni dimensionnement inventés.

Priorité : corriger #44/#50, qualifier #46, exécuter recette commune sur SHA figés (MDF + COG), vérifier rollback/rejeu, publier preuves, intégrer les lots, tester dashboard et préparer soutenance. BDIFF hors main tant que les droits et la provenance ne sont pas établis. Le 9 décembre : étoile historisée et testée ; le 11 : entrepôt et soutenance. Pas de GO livraison au relevé.

## Missions et responsabilités

| Responsable | Mission active | Attendu |
|---|---|---|
| Stéphane | ETL-FINAL-02 | Chargeurs cinq artefacts, CI commune, attribution MDF |
| Ludovic | DW-FINAL-02 | CI 018, modèle physique, concurrence, upgrade, KPI et démonstration |
| Chantal | QUA-FINAL-02 | Recette ciblée sur nouveaux SHA, preuves et revue #53 |
| Maeva | SRC-FINAL-02 | MDF-10, droits BDIFF, pilote IGN 31, revue #53 |
| Steve | PIL-FINAL-01 | Arbitrages #31/#47 et #46/#51 publiés ; consolidation, réconciliation #3/#32, Trello/tickets, soutenance |

Missions transmises par la coordination ; aucune attestation de fin de mission ni mise à jour Trello implicite. Onboarding #19/#20/#23/#24 encore ouverts ; #21/#22/#25 fermés. Contributions identifiables pour les cinq membres ; #11 reste ouvert.

## Historique conservé

<details>
<summary>Instantané du 27 novembre 2026 (supplanté par le relevé ci-dessus)</summary>

# État du projet — instantané du 27/11/2026
Base auditée : main df65c0bc2b4ff7d808009cbfcaff8cd8ef83774b. Actualiser via une PR après changement matériel ; vérifier les tickets et PR en direct avant chaque session.
| Domaine | État / preuve |
|---|---|
| Cadrage, rôles, Q1–Q6 | Documentés sur main, PR #1 fusionnée |
| Spécification V1 | PR #2 fusionnée, contrôles A1–A4 ouverts |
| Sources, KPI et dashboard | PR #3 ouverte, 65 fichiers lors de l'audit, non fusionnable ; résultats annoncés non réexécutés dans cet audit |
| Réserves | Provenance BDIFF/TLS, alias date/Reference_time, référentiel INSEE disponible sur PR #30, intégration à qualifier, faibles effectifs SDIS 31, sources IGN/SDIS, revue humaine |
| Contributions | Maeva PR #27 et Chantal PR #28 fusionnées dans main ; preuves documentaires et tests publiés, limites scientifiques maintenues. Maeva PR #30 COG INSEE 2024–2025 ouverte, Ludovic PR #29 (intersection des cohortes à démontrer ; cible branche PR #3). Stéphane : première contribution de démarrage attendue. |
| Onboarding | #21 fermé avec réserves ; #22 fermé ; #19, #20, #23, #24 ouverts au dernier relevé. Accès individuels à confirmer selon preuves. |
| Gouvernance IA | #25, PR #26 ouverte ; revue indépendante de Maeva reçue et corrections apportées |
| Entrepôt historisé | Non démontré dans main |
## Reprise
Lire les [issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) et [PR](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls), puis vérifier les preuves. Ne pas interpréter le statut d'un ticket comme validation scientifique.

</details>
