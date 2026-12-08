# Archives Météo des forêts 2024–2026 — données publiques

**Producteur :** Météo-France  
**Catalogue :** https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets  
**Licence affichée au catalogue :** Licence Ouverte / Open Licence 2.0  
**Collecte :** 19 novembre 2026, via GitHub Actions  
**Statut :** fichiers téléchargés, intégrité enregistrée, premiers champs observés ; analyse métier et jointures à confirmer.

> **Candidat à l'intégration (02/12/2026, ticket #37, lot L1).** Les archives et le manifeste sont repris **à l'identique** de la PR #3 (commit source `b18d7f2`, produit par `github-actions[bot]`) ; dans ce README, seuls cet encadré et la section « Attribution » ont été ajoutés.
>
> - **Non repris :** le script `scripts/collecter_archives_mdf_ci.py` et le workflow `collecte-mdf.yml` cités plus bas (audit de la PR #3, R1, R4 à R7). La section « Reproductibilité » décrit donc l'historique de la collecte, pas une commande disponible dans `main`. Pour charger ces fichiers, utiliser la couche brute (`scripts/ingerer_brut.py`, PR #35).
> - **Réserve sur la colonne `date` :** le producteur décrit `Reference_time` comme l'heure de production ; les en-têtes de ces fichiers contiennent `date`. Cette correspondance n'est pas confirmée (règle MDF-10) : aucune date de validité calculée à partir de `date` n'est un résultat définitif.
> - **Licence :** Licence Ouverte 2.0 affichée au catalogue ; empreintes retrouvées à l'identique par un nouveau téléchargement HTTPS (déclaré lors du point Sources du 02/12, non revérifié dans cette PR). Attribution : voir la section « Attribution » (le manifeste ne contient pas la date de mise à jour des ressources). Une empreinte prouve l'intégrité du fichier, pas la licence.
> - **Nombres de lignes :** les valeurs du tableau ci-dessous sont celles déclarées par le manifeste (lignes de données = lignes y compris l'en-tête moins une).

## Attribution

**Météo-France, « Archives de la Météo des forêts », [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)** — [page du jeu de données](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets). Usage pédagogique dans ce projet. La mention à reprendre avec les données ou leurs dérivés comprend le producteur et la date de mise à jour de la ressource utilisée.

| Année | Ressource | Mise à jour de la ressource | Collecte par le projet |
|---|---|---|---|
| 2024 | https://www.data.gouv.fr/api/1/datasets/r/59f2c103-f8d5-4216-9e46-de2327f4dc5a | 24/06/2026 | 19/11/2026 |
| 2025 | https://www.data.gouv.fr/api/1/datasets/r/c1f8f7c8-e8cc-4d70-9372-43da3c878c81 | 25/06/2026 | 19/11/2026 |
| 2026 | https://www.data.gouv.fr/api/1/datasets/r/14f5607c-68b1-4b91-be36-b1265f309c51 | 05/10/2026 | 19/11/2026 |

La date de mise à jour est celle de la ressource au catalogue ; elle est distincte de la date de collecte. Informations fournies par Maeva QUENUM, référente sources ([revue du 02/12](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/46#issuecomment-7358335100), [SRC-FINAL-02](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/46#issuecomment-7406048404)), non revérifiées lors de ce complément. La réserve MDF-10 reste ouverte : la documentation annuelle définit `Reference_time` sans nommer la colonne `date` des fichiers.

## Contenu versionné

| Fichier | Lignes de données | Séparateur | Colonnes observées |
|---|---:|---|---|
| `mdf_2024.csv.gz` | 11 520 | `,` | `date, num_dep, niveau_j1, niveau_j2, nom_dep` |
| `mdf_2025.csv.gz` | 11 520 | `,` | `date, num_dep, niveau_j1, niveau_j2, dep_nom` |
| `mdf_2026.csv.gz` | 12 576 | `;` | `date, num_dep, niveau_j1, niveau_j2, nom_dep` |

Les ressources ont été téléchargées depuis les **identifiants pérennes officiels** et conservées sous forme compressée **sans modification**. Le fichier [manifest.json](manifest.json) contient les URLs exactes, la date de collecte, les tailles, les identifiants et les empreintes SHA-256.

## Usage pour le projet SDIS 31

- **Q2 :** confronter les jours avec départ de feu au niveau météorologique prédit (sous réserve d'obtenir des dates BDIFF compatibles).
- **Q3 :** compter les jours pour lesquels un seuil de danger aurait déclenché un dispositif renforcé.
- **Q4 :** comparer les saisons et les départements sur des fenêtres et règles homogènes.

### Points encore à vérifier

1. La signification de la colonne `date` (émission ou date de référence) et les règles exactes de validité de `niveau_j1` et `niveau_j2`.
2. La couverture des 13 départements d'Occitanie, les jours absents, les codes et les éventuels doublons.
3. Les modalités de correspondance avec les événements BDIFF : **une date commune et un code département ne suffisent pas sans vérifier le grain et la cardinalité**.
4. La portée de la licence pour la ressource et les obligations d'attribution. La licence affichée est documentée, mais l'équipe doit finaliser la fiche d'identité.

**Important :** ces archives ne contiennent pas les incendies eux-mêmes et ne permettent donc pas de calculer seules le taux de couverture des journées avec feu. Les résultats des analyses ne doivent pas être inventés.

## Reproductibilité

Les fichiers ont été collectés par `scripts/collecter_archives_mdf_ci.py` et contrôlés avant commit par le workflow `.github/workflows/collecte-mdf.yml`. Une nouvelle extraction doit être publiée comme une **version révisée clairement datée**, après comparaison des empreintes, et non écraser silencieusement les archives présentes.

Les autres données volumineuses ou confidentielles restent exclues du dépôt par `.gitignore`.
