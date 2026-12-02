# Journal des décisions

| Date | Objet | Décision | Justification | Statut |
|---|---|---|---|---|
| 2026-11-17 | Région et commanditaire | Occitanie, commande pédagogique SDIS 31 (Haute-Garonne) | Sujet attribué au groupe | **Validé** |
| 2026-11-17 | Répartition des responsabilités | Steve : coordination ; Maeva : sources ; Chantal : qualité et conformité ; Stéphane : pipelines ; Ludovic : modélisation | Répartition explicitement confirmée par le responsable de coordination | **Validé** |
| 2026-11-17 | Questions du cadrage | Q1 à Q6 retenues, incluant délais d'intervention, effectifs et moyens matériels | Couvrir les deux arbitrages de la commande et leur faisabilité opérationnelle | **Validé pour le cadrage** |
| 2026-11-17 | Revue de pertinence | Chaque question est reliée à une décision opérationnelle | Vérification méthodologique du caractère décisionnel | **Effectuée** |
| 2026-11-17 | Sources, définitions, indicateurs et coûts | Conserver le statut « à vérifier » tant qu'aucune donnée n'a été contrôlée | Éviter toute validation fictive | **En cours** |
| 2026-11-17 | Contributions personnelles | Chaque étudiant doit relire et commiter son analyse sous son compte | Exigence de l'exercice 1 ; fichiers initialement préparés par la coordination | **À réaliser / vérifier** |

**Portée :** la validation du cadrage et des rôles est consignée à la demande du responsable de coordination ; elle ne constitue ni une preuve de vote formel des cinq membres ni une validation de données non examinées.

## Contribution documentaire du 17 novembre 2026 — à relire

La contribution transmise par Chantal CAMARA et restructurée avec l'assistance de ChatGPT (Codex) ajoute la [spécification v1](../specification/specification-v1-2026-11-17.md), issue du document de rendu transmis. L'inventaire, la matrice Q1–Q6 et le README sont alignés sur cette proposition.

- **Constat documentaire :** les fiches BDIFF et archives météo ont été consultées ; les données brutes ne sont pas vérifiées.
- **Réserve :** le chevauchement temporel des sources reste à démontrer.
- **Propositions méthodologiques :** séparer les grains communal et départemental, documenter l'échéance météo, distinguer zéro et absence de données, distinguer multiplicité journalière et simultanéité.
- **Statut :** soumis à relecture via pull request ; aucune validation collective, personnelle des cinq analyses ou opérationnelle n'est ajoutée par cette contribution.

Les responsabilités existantes sont conservées. Les arbitrages sur les périodes, les ressources retenues et la faisabilité de Q5–Q6 restent à consigner après revue.

## Retour de revue du coordinateur — 17 novembre 2026

Revue transmise par Chantal : avis favorable sous réserve des corrections documentaires C1–C3 ; nouvelle revue du diff attendue avant fusion. Cet avis n'est pas enregistré comme une approbation GitHub ni comme une validation des données.

**Provenance et responsabilité :** Chantal CAMARA, référente qualité et conformité, a transmis le document de rendu et demandé son adaptation au dépôt. Le document transmis déclare une assistance de Claude à la rédaction ; la restructuration en spécification v1, la revue des pages publiques et les corrections documentaires ont été réalisées avec l'assistance de ChatGPT (Codex). Cette contribution est soumise à la relecture de Chantal et du groupe ; elle ne constitue ni une rédaction personnelle sans assistance ni une validation des données ou des analyses individuelles.

| Point | Modification documentaire | Statut |
|---|---|---|
| C1 | Provenance et nature de l'assistance explicitées dans la spécification et le journal | Correction proposée ; à relire |
| C2 | Répertoires specification et suivi ajoutés à l'arborescence du README | Correction proposée ; à relire |
| C3 | Licences affichées distinguées des licences des fichiers ; aucune donnée ou calcul déclaré validé | Revue documentaire effectuée ; vérifications métier à faire |
| A1–A4 | [Plan distinct de suivi](../suivi/actions-faisabilite.md), avec résultats attendus et rôles proposés | Planifiées dans le dépôt, non réalisées |

Les commits de correction décrivent l'assistance à la rédaction ; ils ne certifient pas l'appropriation personnelle du texte par un membre. La fusion et la revue finale restent distinctes de cette mise à jour.

## 19 novembre 2026 — Module MD5 KPI et atelier 1

- **Cours examiné :** Bilel Maïz, *Définition de KPIs : mesurer pour décider*, sections 1 à 9 ; atelier « De la décision au premier chiffre » du 19/11/2026, parties A à F.
- **Exigences :** question de décision complète, dix indicateurs candidats triés avec RACER, GQM et arbre à trois niveaux, trois fiches KPI, deux sources consolidées, cinq années de calcul réel, normalisation, sensibilité, effets pervers.
- **Proposition à valider collectivement :** arbitrer le seuil d'activation de surveillance renforcée en Haute-Garonne pour 2027 en comparant couverture des jours avec feu et charge d'activation. La question n'est **pas encore figée** ; elle servira aussi à l'oral de décembre.
- **Document créé :** [atelier 1 — dossier de travail](../kpi/atelier-01-2026-11-19.md).
- **Non réalisé / non prouvé :** aucun export BDIFF ou météo inspecté ni jointure exécutée dans cette contribution ; aucun résultat chiffré ou test de sensibilité validé ; aucun envoi au professeur effectué.
- **Échéance :** envoi le 19/11, même inachevé ; noms demandés `Atelier1_KPI_Equipe_Michel_Marine.pdf` et `Atelier1_calcul_Equipe_Michel_Marine.ipynb` ou .xlsx (adapter le numéro de groupe par les noms des cinq membres).
- **Répartition proposée :** Steve (coordination), Maeva (sources), Chantal (qualité), Stéphane (calcul), Ludovic (arbre et modèle) ; relecture collective.

## 19 novembre 2026 — Mise en œuvre et blocage du calcul réel

**Responsable de la tenue du journal : Steve Landry NONO (coordination).** Cette entrée décrit les actions documentées ; elle ne constitue pas une validation collective.

| Élément | Observation vérifiable | Décision / suite | Responsable proposé | Statut |
|---|---|---|---|---|
| Drive de l'atelier | Quatre fichiers déposés : polycopié, énoncé, PDF de travail et notebook ; [dossier](https://drive.google.com/drive/folders/1iMk2890zeldg9ekIcnssBmdgeEZ9YF-J) | Conserver les versions, ne pas confondre brouillon et remise | Steve | Fait |
| Traçabilité | [Document d'analyse A–F](../kpi/atelier-01-2026-11-19.md), [README](../../README.md) et carte [PIL-08](https://trello.com/c/feST7dYr/) reliés | Relecture par chaque référent | Tous | Fait pour les liens, revue à faire |
| Données incendies | La BDIFF diffuse les incendies à partir de 2006 ; export CSV/ZIP disponible via filtres de localisation et dates, mais **aucun export Haute-Garonne inspecté dans le projet** | Télécharger le CSV filtré sur département 31 et cinq années complètes ; relever schéma, doublons et exhaustivité | Maeva + Stéphane | Bloqué par l'export |
| Dénominateur | Jeu de données public « Surface », diffuseur Ecolab, attribution INSEE/IGN, ressource CSV « Surface - commune » (28/01/2026) ; **CSV non téléchargé ni vérifié** | Inspecter code commune, unité, millésime et correspondances ; superficie du territoire ≠ surface forestière | Maeva + Stéphane | À faire |
| Cinq ans / météo | L'option de comparaison BDIFF + météo n'a pas cinq années communes prouvées | Calcul territorial BDIFF + superficie proposé comme solution de repli pour la partie E ; ne pas le présenter comme preuve du seuil météo | Ludovic + Chantal | Arbitrage collectif requis |
| Livrables | PDF et notebook de **travail** présents sur Drive ; chiffres réels, contrôle des jointures et exécution non produits | Compléter avec résultats réels ou déclarer explicitement les limites dans la remise du jour | Stéphane + Steve | Incomplet |
| Envoi professeur | Aucune preuve d'envoi | Confirmer destinataire, numéro du groupe et heure limite ; envoyer même incomplet selon l'énoncé | Steve | Non confirmé |

**Méthode pour les entrées futures :** consigner date, auteur, fait ou preuve, décision, responsable, échéance, statut et lien vers livrable. Ne jamais inscrire « terminé » pour une tâche dont la preuve manque. Les propositions de la coordination restent « à valider » jusqu'à confirmation de l'équipe.

**Références vérifiées :** [aide à l'export BDIFF](https://bdiff.agriculture.gouv.fr/aide/recherche) ; [BDIFF, précautions sur l'exhaustivité](https://bdiff.agriculture.gouv.fr/aide/generalites) ; [jeu « Surface »](https://www.data.gouv.fr/datasets/surface).


## 2 décembre 2026 — arbitrage du socle physique (#39 / #16)

- **Moteur :** PostgreSQL 16, exécuté localement via Docker Compose ; aucun cloud payant.
- **Orchestration :** pas d'Airflow à ce stade. Les chargements Python et la collecte restent pilotés par Stéphane.
- **Architecture :** séparation des fichiers bruts immuables et manifestes, du staging SQL (`stg`), de l'entrepôt (`dw`) et des vues de restitution (`mart`). Le schéma `raw` est réservé ; les octets source ne sont pas altérés.
- **Versionnement :** migrations SQL numérotées avec journal et empreinte SHA-256 ; une migration publiée ne doit pas être modifiée après application.
- **Photographie BDIFF :** les versions événement × extraction sont conservées ; les KPI lisent une extraction complète sélectionnée par source, année et périmètre. Une extraction partielle/inconnue ne peut pas devenir référence.
- **Périmètre du premier incrément :** DIM_SOURCE, DIM_EXTRACTION, DIM_DATE, DIM_DEPARTEMENT, F_BDIFF_EVENT_VERSION, F_PREVISION_DANGER et vues Q2–Q3.
- **Dépendances :** DIM_COMMUNE SCD2 et les faits communaux attendent la revue/intégration de la PR #30 ; IGN et SDIS restent hors du modèle physique tant que les sources ne sont pas identifiées, accessibles et autorisées.
- **Contrat de collaboration :** Stéphane est responsable des chargeurs et de l'ingestion ; Ludovic du modèle, des faits, des contraintes et des règles analytiques. Le contrat `docs/entrepot/contrat-staging.md` est une proposition à confirmer ensemble ; aucun deuxième chargeur n'est développé.
- **Livrable :** [PR #44](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44), en brouillon, liée à #39, #16 et #6. Branche créée depuis main au commit `325385da92b15e3db3c82c67c31b30c20052c2a7`.
- **Traçabilité :** éléments ciblés de la V1 issus de la PR #29, commit `4eb95bf470031aabfdac76cf389acdc771e0878d`, sections 10.1–10.8 ; aucun import global du socle exploratoire de la PR #3.
- **Tests et limites :** fixtures SQL isolées et workflow PostgreSQL 16 préparés. L'exécution réelle n'est pas encore prouvée : Docker/psql sont absents de l'environnement de contribution et aucun run CI PostgreSQL n'est confirmé. La réconciliation réelle 413/472 et 159/208 attend le chargement.
- **Jalons :** premier chargement réel reproductible visé le 04/12 ; entrepôt historisé et testé visé le 09/12.
