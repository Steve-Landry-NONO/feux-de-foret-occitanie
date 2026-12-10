# Feux de forêt en Occitanie
**Préparer la saison 2027 — aide à la décision pour le SDIS 31**

Projet pédagogique transversal HETIC · Mastère Data & IA MD5 · 2026–2027. Cas fictif de commande de la direction, sans mandat opérationnel.

[Réponse à la commande](docs/recommandations/reponse-sdis31.md) · [Soutenance 5+5](docs/soutenance/trame-5-minutes.md) · [Notre équipe](#notre-équipe)

## Votre commande

Où concentrer les moyens humains et financiers ? À partir de quel niveau de la Météo des forêts renforcer le dispositif ? Comment la Haute-Garonne se situe-t-elle en Occitanie et en France ?

## Notre démarche

```mermaid
flowchart LR
 A[Commande] --> B[Questions Q1–Q6]
 B --> C[Définitions et sources]
 C --> D[Analyses et preuves]
 D --> E[Recommandations]
```

[Spécification](docs/specification/specification-v1-2026-11-17.md) · [Questions](docs/collectif/questions-retenues-proposition.md) · [Matrice sources](docs/sources/matrice.md)

## Notre réponse

| Arbitrage | Résultat descriptif | Décision proposée |
|---|---|---|
| Où concentrer les moyens ? | 586 communes, environ 150 480 ha de masque forestier (IGN 2022 / COG 2025) | Approfondir les secteurs exposés ; ne pas réallouer sur la seule surface |
| Quel seuil ? | J+1 ≥2 : 51 jours ; ≥3 : 10 jours en 2025 sur 119 | Étudier le seuil 3 sans changer la doctrine avant qualification Q2 |
| Comparaison territoriale | J+1 ≥2 en 2025 : 42,86 % en Haute-Garonne, 42,08 % en Occitanie | Étendre la comparaison nationale à cohorte identique |

En 2024, les scénarios ≥2 et ≥3 donnent respectivement 16 et 1 jours. En 2025, la différence de 41 jours représente 80,39 % de charge théorique en moins, pas une économie constatée. Convention MDF-10 à confirmer. Aucun résultat de couverture incendie qualifié ne permet un changement opérationnel.

Source météo : Météo-France, [Archives MDF](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0, ressources mises à jour les 24 et 25 juin 2026 ; [oracle](docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) et [manifeste](docs/sources/preuves/manifest-q3-meteo-2024-2025.json). Source exposition : IGN, [CSV et manifeste](datasets/public/exposition_forestiere_31/manifest.json). Calculs du groupe.

## Recommandations 2027

1. Préserver la couverture des journées avec feu avant tout changement de seuil.
2. Croiser exposition, fréquence, enjeux et capacité de réponse pour prioriser les territoires.
3. Préparer un pilote encadré avec les données et coûts opérationnels réels ; mesurer avant de généraliser.

[Lire la réponse détaillée](docs/recommandations/reponse-sdis31.md).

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

État de référence : main du 10/12, `b4974b2`. Glossaire enrichi (#71), modèle conceptuel (#51), dossier KPI (#76) et entrepôt candidat (#68/#73) restent distincts des éléments intégrés. Consulter les revues en direct.

| Date | Jalon pédagogique |
|---|---|
| 17–18 novembre 2026 | Cadrage et spécification |
| 9 décembre 2026 | Entrepôt en étoile historisé et testé |
| 11 décembre 2026 | Livraison et soutenance |

[Issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) · [Pull requests](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) · [Trello](https://trello.com/b/TqnYAupj/hetic-ue01-feux-de-for%C3%AAt-pilotage-%C3%A9quipe) · [Guide de contribution](CONTRIBUTING.md) · [Consignes de collaboration IA](AGENTS.md)

---

*Projet étudiant HETIC MD5 — Occitanie, décembre 2026. La rigueur de nos décisions compte autant que la reproductibilité de nos résultats.*
