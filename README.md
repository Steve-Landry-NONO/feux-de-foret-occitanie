# Feux de forêt en Occitanie
**Préparer la saison 2027 — aide à la décision pour le SDIS 31**

Projet pédagogique transversal HETIC · Mastère Data & IA MD5 · 2026–2027. Cas fictif de commande de la direction, sans mandat opérationnel.

[Réponse à la commande](docs/recommandations/reponse-sdis31.md) · [Soutenance 5+5](docs/soutenance/trame-5-minutes.md) · [Notre équipe](#notre-équipe)

## Tableau de bord interactif · Q3 et Q4

[Télécharger le dashboard HTML](dashboard/index.html?raw=true) · [Fichier dans le dépôt](dashboard/index.html)

Enregistrez le fichier HTML puis ouvrez-le dans votre navigateur, même hors ligne. Filtrez les deux saisons par territoire et horizon, comparez les seuils et exportez les six scénarios du territoire et de l’horizon choisis. Le [jeu météo figé](docs/sources/preuves/manifest-q3-meteo-2024-2025.json) permet de simuler la charge et ses variations. La couverture des jours avec feu reste inconnue.

## Votre commande

Où concentrer les moyens humains et financiers ? À partir de quel niveau de la Météo des forêts renforcer le dispositif ? Comment la Haute-Garonne se situe-t-elle en Occitanie et en France ?

## Notre démarche

![Démarche descendante : commande, questions, sources, modèle, KPI, décisions](docs/assets/restitution/demarche.svg)

Le mail signale deux difficultés : des niveaux de danger élevés sans feu constaté et des feux sur des jours de danger faible. Il ne précise pas le seuil actuel ni les coûts réellement engagés. Nous avons choisi de ne pas confondre danger météorologique, risque, gravité, départ de feu et intervention. Une surveillance sans feu n'est pas nécessairement inutile.

| Étape | Travail réalisé | Utilité pour la direction |
|---|---|---|
| 1. Cadrage | Cinq analyses individuelles, six questions collectives, spécification V1 | Transformer la commande en décisions mesurables |
| 2. Compréhension métier | Glossaire initial et journal ; enrichissement candidat #71 (70 notions, 22 arbitrages indexés annoncés) | Fixer les définitions et éviter les divergences |
| 3. Sources | Fiches, inventaire, matrice questions × sources, arbitrages de provenance et couverture | Savoir ce qui est exploitable et ce qui manque |
| 4. Qualité | Contrôles de grain, unicité, complétude, référentiel, licences et historisation | Produire des mesures comparables et traçables |
| 5. Modélisation | Constellation conceptuelle #51 ; entrepôt PostgreSQL et chargeurs candidats #68/#73 | Séparer les faits et dimensions, conserver la vérité à date |
| 6. Indicateurs | Fiches et attribution dans main ; dossier SMART/RACER/ROI #76 en revue | Évaluer les mesures, objectifs et garde-fous |
| 7. Restitution | Réponse argumentée, trame 5+5, visualisations descriptives | Éclairer les choix, expliciter les limites et préparer la suite |

### Six questions pour deux arbitrages

| Question | KPI principal | État au 11 décembre |
|---|---|---|
| Q1 — Où concentrer la prévention ? | Départs recensés pour 1 000 ha | Dénominateur IGN pilote ; numérateur non qualifié |
| Q2 — Quel seuil protège la couverture ? | Part des journées avec feu couvertes | Bloqué : provenance, droits, couverture BDIFF et MDF-10 |
| Q3 — Quelle charge de surveillance ? | Jours-département activés | Reproductible en simulation sous MDF-10 |
| Q4 — Quelle comparabilité ? | Écart interannuel des taux d'activation | Descriptif régional ; France à compléter |
| Q5 — Où améliorer les délais ? | Médiane alerte–première arrivée | Données SDIS absentes |
| Q6 — Quels renforts simultanés ? | Déficit maximal de ressources par catégorie | Données SDIS absentes |

### Des données structurées pour la décision

Météo-France apporte le danger départemental, IGN l'exposition forestière, INSEE les référentiels territoriaux ; BDIFF apporterait les observations incendie après qualification et les données internes SDIS les délais, coûts et disponibilités. Le [modèle conceptuel de Ludovic](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/51) sépare les grains (prévision, jour avec feu, commune-année, surface forestière, scénario, intervention, engagement). Les dimensions conformes permettent de comparer temps, territoires, horizons et scénarios sans multiplier artificiellement les événements. L'entrepôt candidat n'est pas encore intégré à main.

```mermaid
flowchart LR
 A[Sources] --> B[Brut versionné]
 B --> C[Contrôles et staging]
 C --> D[Entrepôt historisé]
 D --> E[Indicateurs et restitutions]
 C --> F[Rejets et réserves]
```

[Spécification](docs/specification/specification-v1-2026-11-17.md) · [Questions](docs/collectif/questions-retenues-proposition.md) · [Matrice sources](docs/sources/matrice.md)

## Notre réponse

![Surfaces du masque forestier par commune](docs/assets/restitution/exposition.svg)

![Comparaison des seuils de surveillance théorique](docs/assets/restitution/seuils.svg)

| Arbitrage | Résultat descriptif | Décision proposée |
|---|---|---|
| Où concentrer les moyens ? | 586 communes, environ 150 480 ha de masque forestier (IGN 2022 / COG 2025) | Approfondir les secteurs exposés ; ne pas réallouer sur la seule surface |
| Quel seuil ? | J+1 ≥2 : 51 jours ; ≥3 : 10 jours en 2025 sur 119 | Étudier le seuil 3 sans changer la doctrine avant qualification Q2 |
| Comparaison territoriale | J+1 ≥2 en 2025 : 42,86 % en Haute-Garonne, 42,08 % en Occitanie | Étendre la comparaison nationale à cohorte identique |

En 2024, les scénarios ≥2 et ≥3 donnent respectivement 16 et 1 jours. En 2025, la différence de 41 jours représente 80,39 % de charge théorique en moins, pas une économie constatée. Convention MDF-10 à confirmer. Aucun résultat de couverture incendie qualifié ne permet un changement opérationnel.

Source météo : Météo-France, [Archives MDF](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0, ressources mises à jour les 24 et 25 juin 2026 ; [oracle](docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) et [manifeste](docs/sources/preuves/manifest-q3-meteo-2024-2025.json). Source exposition : IGN, [CSV et manifeste](datasets/public/exposition_forestiere_31/manifest.json). Calculs du groupe.

## Des objectifs SMART et des indicateurs RACER

SMART qualifie l'objectif (spécifique, mesurable, atteignable, réaliste/pertinent, temporellement défini) ; RACER qualifie l'indicateur (Relevant, Accepted, Credible, Easy, Robust). Notre réflexion distingue référence, cible, seuil d'alerte, seuil d'action et garde-fou. Une mesure calculable n'est pas nécessairement acceptable ni robuste.

| Objectif candidat | Mesure | Verdict |
|---|---|---|
| O1 — Réduire la charge théorique | Sur la fenêtre 5 juin–1er octobre 2027, viser ≥50 % de réduction par rapport au scénario J+1 ≥2 recalculé sur les mêmes jours | Seul objectif candidat avec cible chiffrée ; proposition, pas engagement SDIS |
| O2 — Préserver la couverture | Non-dégradation par rapport à la référence, marge proposée de zéro point à faire valider | Garde-fou indispensable ; référence non qualifiée |
| O3 — Prioriser les territoires | Part des moyens orientés vers les secteurs prioritaires | Reporté : référence et classement non qualifiés |
| O4 — Améliorer la capacité de réponse | Délais et disponibilité | Reporté : données opérationnelles absentes |

La matrice RACER candidate évalue 6 KPI × 5 critères : 8 satisfaits, 12 partiels, 10 non satisfaits, sans score compensatoire. Aucun KPI n'est pleinement qualifié pour l'usage annoncé. Q3/Q4 sont utiles en simulation descriptive, pas pour prescrire une mobilisation. Les autres restent à qualifier. Le dossier économique teste trois scénarios et les conditions de rentabilité ; aucun gain réel n'est démontré. [Dossier consolidé SMART/RACER/ROI #76](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/76) · [Fiches intégrées](kpi/02_fiches_indicateurs.md) · [Attribution](kpi/03_attribution.md).

## Recommandations 2027

1. Préserver la couverture des journées avec feu avant tout changement de seuil.
2. Croiser exposition, fréquence, enjeux et capacité de réponse pour prioriser les territoires.
3. Préparer un pilote encadré avec les données et coûts opérationnels réels ; mesurer avant de généraliser.

[Lire la réponse détaillée](docs/recommandations/reponse-sdis31.md).

## Notre ambition : Vigie Feux AI

![Vision cible conceptuelle de Vigie Feux AI](docs/assets/restitution/vigie-vision.svg)

Nous souhaitons prolonger le projet pédagogique par un démonstrateur SIG décisionnel, BI et GeoAI : réunir l'exploration territoriale, les indicateurs expliqués, les scénarios de surveillance et une assistance à l'interprétation, avec provenance, limites et validation humaine. L'outil n'est pas destiné au guidage des secours ni à déclencher automatiquement une mobilisation.

Le **Geo Explorer** est le premier prototype candidat (#58). Les preuves documentées pour V0.1.4 au SHA 191a058 indiquent CI frontend réussie et recette navigateur rapportée 10/10 ; 586 codes communaux rapprochés dans une qualification structurelle. Des défauts d'affichage, les droits, la compatibilité des millésimes et la qualification géospatiale complète restent ouverts. Ces preuves ne qualifient pas automatiquement le HEAD actuel. Le Decision Center, le Scenario Lab et l'AI Copilot restent planifiés. [Vision et prototype #58](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/58) · [Ticket de qualification #57](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/57).

## Après la soutenance : feuille de route proposée

| Horizon proposé | Chantier | Condition de passage |
|---|---|---|
| Phase 1 — Consolider | Réconcilier README, glossaire, journal, KPI, modèle et entrepôt ; revues indépendantes et export maîtrisé | Preuves sur SHA exact, autorisation de diffusion distincte |
| Phase 2 — Qualifier | Clarifier BDIFF et MDF-10 ; étendre la comparaison nationale et historique ; obtenir données opérationnelles SDIS | Droits, couverture et comparabilité démontrés |
| Phase 3 — Visualiser | Achever GEO-V01 puis exposition GEO-V02 et relief GEO-V03 ; vues en lecture seule | Recette géospatiale, licences, performances et provenance |
| Phase 4 — Expérimenter | Decision Center, Scenario Lab puis AI Copilot explicable, évaluation hors exploitation | KPI qualifiés, garde-fous et contrôle humain |
| Phase 5 — Évaluer | Préparer un pilote avec un partenaire métier, si accord ; mesurer charge réelle, sécurité et coûts | Aucune mise en production avant validation métier |

Ce calendrier est une ambition de poursuite, pas un engagement du SDIS ni une promesse de mise en service.

## Explorer le dossier

| Livrable | Accès et état |
|---|---|
| Métier et décisions | [Glossaire initial](docs/glossaire.md), [journal](docs/decisions/journal.md), [enrichissement #71 en revue](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/71) |
| Sources et qualité | [Inventaire](docs/sources/inventaire.md), [arbitrage](docs/sources/arbitrage-2026-12-08.md), [contrats](docs/qualite/contrats-pipeline.md) |
| Modèle en étoile | [Constellation conceptuelle de Ludovic #51](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/51), [architecture](docs/pipeline/architecture-ingestion.md), [candidat technique #73](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/73) |
| KPI | [Fiches](kpi/02_fiches_indicateurs.md), [RACER](kpi/questions_analytiques_racer.md), [dossier consolidé #76](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/76) |
| Soutenance | [Trame orale et défense](docs/soutenance/trame-5-minutes.md), [préparation livraison](docs/pilotage/dossier-livraison-2026-12-09-11.md) |

Les données et agrégats BDIFF restent réservés ; le modèle conceptuel et l'entrepôt candidat ne sont pas assimilés à une livraison opérationnelle. Voir [conditions de diffusion](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/72). Le dépôt complet n'est pas un export autorisé.

## Notre équipe

| Membre | Contribution principale |
|---|---|
| **Steve Landry NONO** | Coordination, arbitrages, gouvernance et cohérence des livrables |
| **Maeva QUENUM** | Sources, provenance, licences, couverture et exposition forestière |
| **Chantal CAMARA** | Qualité, conformité, glossaire, recettes indépendantes et robustesse |
| **Stéphane DOMI** | Ingestion, transformations, chargeurs, automatisation et reproductibilité |
| **Ludovic TUEKAM** | Modélisation décisionnelle, entrepôt, historisation et indicateurs |

Les responsabilités sont complémentaires ; les analyses et les revues sont collectives. Chaque contribution reste attribuée à son auteur dans GitHub.

## Encadrement pédagogique

Nous remercions les enseignants qui nous accompagnent dans ce projet transversal, pour leurs enseignements, leurs retours et leurs exigences méthodologiques.

| Enseignant | Modules suivis |
|---|---|
| **Bilel Maïz** | Définition de KPIs ; présentation et communication technique |
| **Marine Prost** | Définition de KPIs ; modélisation et pipelines de données |
| **Michel Cadennes** | Modélisation et pipelines de données |
| **Paul Chesneau** | Datavisualisation décisionnelle |



## Jalons et suivi

État de référence vérifié le 11/12 : main `b4974b2`. Glossaire enrichi (#71), modèle conceptuel (#51), dossier KPI (#76) et entrepôt candidat (#68/#73) restent distincts des éléments intégrés. Consulter les revues en direct.

| Date | Jalon pédagogique |
|---|---|
| 17–18 novembre 2026 | Cadrage et spécification |
| 9 décembre 2026 | Entrepôt en étoile historisé et testé |
| 11 décembre 2026 | Livraison et soutenance |

[Issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) · [Pull requests](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) · [Trello](https://trello.com/b/TqnYAupj/hetic-ue01-feux-de-for%C3%AAt-pilotage-%C3%A9quipe) · [Guide de contribution](CONTRIBUTING.md) · [Consignes de collaboration IA](AGENTS.md)

---

*Projet étudiant HETIC MD5 — Occitanie, décembre 2026. La rigueur de nos décisions compte autant que la reproductibilité de nos résultats.*
