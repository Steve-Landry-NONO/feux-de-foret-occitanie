# État du projet — reprise du 02/12/2026

**Base vérifiée :** `main` au commit `325385da92b15e3db3c82c67c31b30c20052c2a7`.  
**Branche de travail physique :** `feat/39-entrepot-postgresql`.  
**PR physique :** [#44 — socle PostgreSQL 16 et premiers faits](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44), ouverte en brouillon.  
Les tickets et PR GitHub en direct priment sur cet instantané.

| Domaine | État / preuve au 02/12 |
|---|---|
| Cadrage, rôles, Q1–Q6 | Documentés sur main ; rôles confirmés dans README |
| Modèle décisionnel V1 | PR #29 fusionnée dans la branche exploratoire cible de la PR #3, pas dans main. Commit source de la V1 : `4eb95bf470031aabfdac76cf389acdc771e0878d`. Sections 10.1–10.8 reprises de manière ciblée dans la PR #44 |
| PR #3 — sources, pipeline, KPI, dashboard | Toujours ouverte et non fusionnée dans main ; ses données et livrables exploratoires ne sont pas automatiquement acquis par main |
| PR #30 — COG INSEE 2024–2025 | Ouverte ; dépendance pour DIM_COMMUNE SCD2, mouvements et rattachement communal |
| PR #34 | Fusionnée dans main ; audit documentaire de la PR #3, sans chargeur métier |
| PR #36 | Fusionnée dans main ; règles de fins de ligne et workflow de tests Python, sans chargeur métier |
| Entrepôt PostgreSQL | PR #44 en brouillon : Compose PostgreSQL 16, migrations, dimensions, staging contract, faits BDIFF/météo, vues Q2–Q3 et fixtures SQL ajoutés |
| Tests PostgreSQL | Non exécutés localement (Docker et psql absents de l'environnement de contribution). Aucun run CI PostgreSQL confirmé à cette date ; ne pas déclarer les migrations ou tests réussis |
| Chargements réels | Non réalisés dans cette PR. Les sources BDIFF/météo du lot exploratoire ne sont pas présentes sur main ; disponibilité à coordonner avec Stéphane |
| Réconciliation historique | Recette SQL préparée pour 413/472 événements, 289/340 jours feu, marges J+1/J+2 et intersections 159/208 ; exécution après premier chargement réel |
| IGN / SDIS | Sources IGN et données opérationnelles SDIS non intégrées ; aucun fait ou dimension fictif ne doit masquer cette indisponibilité |
| Tickets | #6, #16 et #39 ouverts ; ne pas clôturer avant preuves et revue |

## Responsabilités et interfaces

- **Ludovic — modèle décisionnel :** dimensions, faits, clés, contraintes, sélection des photographies de référence, vues et définitions analytiques.
- **Stéphane — pipeline :** collecte, parsing, manifestes, chargeurs Python, staging, quarantaines et rejeu.
- **Contrat commun :** `docs/entrepot/contrat-staging.md`, à valider avant le premier chargement. Aucun chargeur concurrent n'est ajouté dans la PR #44.
- **Steve — coordination :** arbitrages, revue de cohérence et jalons.
- **Chantal — qualité/conformité :** revue des contrôles, provenance, licences et limites.

## Décisions du 02/12

- PostgreSQL 16, Docker Compose local, sans cloud payant.
- Migrations SQL versionnées ; séparation brut / staging / entrepôt / restitution.
- Chargements Python pilotés par Stéphane ; aucun Airflow à ce stade.
- Les sources indisponibles ne bloquent pas les tables indépendantes ; aucune donnée IGN ou SDIS inventée.
- Aucune modification directe de main, aucun force push, aucune fusion par cette contribution.

## Jalons

| Date | Attendu | État |
|---|---|---|
| 04/12 | Premier chargement réel reproductible | À réaliser ; dépend du contrat staging et de la disponibilité des fichiers |
| 09/12 | Entrepôt historisé et testé | À réaliser ; dépend notamment de la PR #30 et de la recette intégrée |
| 11/12 | Entrepôt final et soutenance | Échéance pédagogique |

## Reprise

1. Faire relire le contrat staging par Stéphane et la coordination.
2. Obtenir une preuve d'exécution des migrations et tests sur PostgreSQL 16 (CI ou environnement local).
3. Raccorder les fichiers BDIFF/météo au staging sans recopier le socle exploratoire de la PR #3.
4. Exécuter la réconciliation réelle ; conserver les résultats, exclusions et empreintes.
5. Intégrer le COG/mouvements après revue de la PR #30, puis développer DIM_COMMUNE SCD2 et les faits territoriaux.
