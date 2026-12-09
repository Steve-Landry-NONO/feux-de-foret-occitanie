# Feux de forêt en Occitanie

**Anticiper les risques. Prioriser les moyens. Éclairer les décisions.**

Projet transversal HETIC · Mastère Data & IA (MD5) · 2026–2027  
Cas pédagogique : SDIS 31, Haute-Garonne · préparation de la saison 2027

[Notre démarche](#notre-démarche) · [Résultats](#ce-que-montrent-les-données) · [Livrables](#explorer-le-projet) · [Équipe](#notre-équipe) · [Encadrement](#encadrement-pédagogique)

---

## Le défi

Comment mieux préparer la surveillance des espaces forestiers en Haute-Garonne sans mobiliser inutilement des ressources limitées, tout en préservant la capacité de réponse des secours ?

Le projet part de la commande d'un décideur fictif représentant la direction du SDIS 31. Notre objectif est de transformer ce besoin en questions mesurables, sources traçables, indicateurs interprétables et recommandations argumentées. Il ne s'agit ni d'un mandat du SDIS ni d'un système de prévision opérationnelle des incendies.

## Notre démarche

```mermaid
flowchart LR
    A["Comprendre le métier"] --> B["Qualifier les sources"]
    B --> C["Construire les indicateurs"]
    C --> D["Comparer les scénarios"]
    D --> E["Éclairer les décisions"]
    F["Qualité et traçabilité"] -.-> B
    F -.-> C
    F -.-> D
```

Un danger météorologique élevé ne signifie pas qu'un feu surviendra. La criticité d'un incendie dépend notamment de sa propagation, des enjeux exposés, de l'accessibilité et des moyens disponibles ; la surface seule ne suffit pas. Une journée de surveillance sans feu peut rester utile.

| Question | Décision étudiée | État de la mesure |
|---|---|---|
| Q1 · Exposition forestière | Où prioriser la prévention ? | Taux de départs par 1 000 ha : numérateur incendie non qualifié ; pilote IGN intégré (#56), masque 2022 / COG 2025 |
| Q2 · Couverture des jours avec feu | Quel seuil couvrirait les journées avec feu ? | Non calculable sur le périmètre actuellement diffusable |
| Q3 · Charge théorique de surveillance | Combien de jours déclencheraient un scénario ? | Comparaison météo reproductible, sous hypothèse MDF-10 |
| Q4 · Comparabilité | Le scénario est-il stable entre années et territoires ? | Comparaison descriptive météo ; pas de tendance robuste établie |
| Q5 · Première intervention | Où étudier le positionnement des moyens ? | Journaux opérationnels SDIS absents |
| Q6 · Moyens simultanés | Quels renforts étudier ? | Besoins et disponibilités horodatés absents |

La compréhension des métiers, le [glossaire](docs/glossaire.md) et le [journal des décisions](docs/decisions/journal.md) structurent ce travail. Leur enrichissement est proposé dans la [PR #71](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/71).

## Ce que montrent les données

![Comparaison Q3 : jours de surveillance théorique en Haute-Garonne, 2024 et 2025](docs/assets/q3-haute-garonne.svg)

Sur 119 journées communes à J+1 et J+2 par saison, le scénario J+1 au seuil ≥ 2 déclencherait 51 journées en 2025 contre 10 au seuil ≥ 3. La différence est de **41 journées théoriques (−80,39 %)**. En 2024, les mêmes seuils donnent 16 et 1 journées.

Ce résultat est un scénario de charge, pas un nombre de patrouilles réalisées, un gain financier constaté ni une preuve de sécurité. Sans mesure fiable de Q2, il ne permet pas de recommander un relèvement du seuil. La Météo des forêts est un produit grand public ; la doctrine de mobilisation doit être définie avec les professionnels concernés.

**Source :** Météo-France, [Archives de la Météo des forêts](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0. Calcul du groupe, [oracle météo 2024–2025](docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) et [manifeste](docs/sources/preuves/manifest-q3-meteo-2024-2025.json). Convention de date et horizons MDF-10 à confirmer.

## Données et architecture

| Producteur / source | Apport | Limite principale |
|---|---|---|
| Météo-France · Archives MDF | Niveaux de danger départementaux J+1/J+2 | Convention de validité MDF-10 à confirmer |
| INSEE · COG | Territoires et mouvements communaux | Millésime distinct de la validité juridique |
| IGN · Masque Forêt / ADMIN EXPRESS | Dénominateur forestier potentiel | Pilote Haute-Garonne, masque 2022 / COG 2025 |
| BDIFF · Ministère / IGN | Événements incendie | Provenance, droits et couverture non qualifiés |
| SDIS 31 · données internes | Délais, ressources, engagement | Non disponibles pour ce projet |

La chaîne cible sépare données brutes, staging contrôlé, entrepôt PostgreSQL historisé et restitution des indicateurs. Elle préserve les grains, la provenance, la distinction entre zéro et absence et les preuves de chargement.

Le candidat intégré 001–020 a obtenu trois workflows verts au SHA b50c941 ; une recette indépendante sur le candidat précédent 001–019 rapporte 296 tests et 9 646 faits MDF ; ces preuves ne qualifient pas automatiquement 020. Les revues ont toutefois identifié des réserves de diffusion et de sécurité SQL. Ces preuves portent sur la branche candidate, **pas sur un entrepôt déjà livré sur main**.

Voir [arbitrage Sources](docs/sources/arbitrage-2026-12-08.md), [architecture d'ingestion](docs/pipeline/architecture-ingestion.md), [recette indépendante historique 001–018](docs/qualite/qua-accel-01-convergence.md) et [chantier de diffusion #72](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/72). Le dépôt complet et son historique ne constituent pas encore un export diffusable.

## Explorer le projet

| Domaine | Point d'entrée |
|---|---|
| Cadrage et besoins | [Spécification](docs/specification/specification-v1-2026-11-17.md) · [Questions Q1–Q6](docs/collectif/questions-retenues-proposition.md) |
| Métier et décisions | [Glossaire initial](docs/glossaire.md) · [Journal](docs/decisions/journal.md) · [Enrichissement en revue #71](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/71) |
| Sources et qualité | [Inventaire](docs/sources/inventaire.md) · [Arbitrage du 8 décembre](docs/sources/arbitrage-2026-12-08.md) · [Contrats qualité](docs/qualite/contrats-pipeline.md) |
| Modélisation et pipelines | [Architecture](docs/pipeline/architecture-ingestion.md) · [Candidat #68](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/68) |
| Définition des KPI | [Fiches KPI](kpi/02_fiches_indicateurs.md) · [Attribution](kpi/03_attribution.md) · [Questions et RACER](kpi/questions_analytiques_racer.md) · [Dossier consolidé en revue #76](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/76) · [Oracle météo](docs/sources/preuves/oracle-q3-meteo-2024-2025.csv) |
| Livraison et soutenance | [Dossier de préparation](docs/pilotage/dossier-livraison-2026-12-09-11.md) · [Suivi GitHub](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) |

Pour approfondir le métier après intégration de #71, consulter sa [fiche compréhension métier](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/71). Le [pilote IGN et son manifeste](datasets/public/exposition_forestiere_31/manifest.json) sont intégrés. Les anciens documents restent des traces datées. Les pièces historiques BDIFF et leurs dérivés ne doivent pas être redistribués tant que leurs conditions ne sont pas clarifiées. Les liens ci-dessus facilitent le travail dans le dépôt ; ils ne valent pas une autorisation de réutilisation de son contenu complet.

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

Point du 9 décembre : #56, #67, #66 et #77 intégrées dans main. Les cinq auteurs originaux sont représentés dans l'historique Git. #71 (glossaire métier) et #76 (dossier KPI complet) restent en revue ; l'entrepôt candidat n'est pas livré.

| Date | Jalon pédagogique |
|---|---|
| 17–18 novembre 2026 | Cadrage et spécification |
| 9 décembre 2026 | Entrepôt en étoile historisé et testé |
| 11 décembre 2026 | Livraison et soutenance |

[Issues](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues) · [Pull requests](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pulls) · [Trello](https://trello.com/b/TqnYAupj/hetic-ue01-feux-de-for%C3%AAt-pilotage-%C3%A9quipe) · [Guide de contribution](CONTRIBUTING.md) · [Consignes de collaboration IA](AGENTS.md)

---

*Projet étudiant HETIC MD5 — Occitanie, décembre 2026. La rigueur de nos décisions compte autant que la reproductibilité de nos résultats.*
