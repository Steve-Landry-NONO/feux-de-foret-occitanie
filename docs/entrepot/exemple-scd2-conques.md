# Illustration SCD2 — Conques-en-Rouergue

**Cas source :** mouvement COG observé `12076 → 12218`, date d'effet `2024-03-04`, libellé Conques-en-Rouergue.  
**Réserve :** les clés techniques et bornes de la fixture indépendante sont synthétiques. Cette illustration explique la règle SCD2 ; elle ne prétend pas que l'entrepôt courant matérialise déjà cette validité juridique infra-annuelle.

## 1. Événement de référence

| Élément | Valeur |
|---|---|
| Code avant | `12076` |
| Code après | `12218` |
| Date d'effet portée par le mouvement | 4 mars 2024 |
| Type de mouvement | `COM → COM` |
| Source | COG INSEE, relation avant/après |

Le code historique est conservé. On ne remplace jamais `12076` par `12218` dans les faits bruts.

## 2. Illustration d'une dimension à validité datée

<text>Exemple pédagogique de périodes semi-ouvertes, sous réserve de la preuve de date d'effet :</text>

| Version | Code INSEE | Début inclus | Fin exclue | Courante |
|---|---|---|---|---|
| V1 | `12076` | 2024-01-01 | 2024-03-04 | Non |
| V2 | `12218` | 2024-03-04 | NULL | Oui |

<box></box>

- Un fait daté du 3 mars 2024 et codé `12076` rejoint V1.
- Un fait daté du 4 mars 2024 et codé `12218` rejoint V2.
- Une ligne avec `12076` après la date d'effet ne doit pas être réécrite automatiquement : elle part en diagnostic/quarantaine.

## 3. Ce que stocke réellement le modèle PostgreSQL actuel

La migration 011 stocke les snapshots COG 2024 et 2025. Dans `dw.dim_commune` :

- `observed_from / observed_to` décrivent la succession des observations annuelles ;
- `business_valid_from / business_valid_to` restent NULL avec `validity_evidence='snapshot_only'` tant que la validité métier à date n'est pas prouvée ;
- `dw.ref_commune_movement` conserve le mouvement `DATE_EFF`, les codes et types avant/après.

La migration 018 restreint la seule mutation permise après scellement à la fermeture de l'observation 2024 au 1er janvier 2025. Elle n'autorise pas une fermeture juridique au 4 mars 2024. La fixture de Conques est donc un oracle de qualification, pas une instruction d'écrire ces bornes dans `business_valid_from/to`.

## 4. Schéma temporel

```mermaid
flowchart LR
  A["Observation COG 2024<br/>code 12076"] -->|mouvement officiel<br/>04/03/2024| B["Observation COG 2025<br/>code 12218"]
  A -. "validité métier à prouver" .-> V1["Version métier V1<br/>[01/01, 04/03)"]
  B -. "validité métier à prouver" .-> V2["Version métier V2<br/>[04/03, ∞)"]
```

## 5. Règle de soutenance

Un snapshot prouve qu'un code/attribut a été observé à un millésime. Un mouvement daté peut documenter une relation et une date d'effet. Une dimension juridiquement historisée exige une preuve suffisante, un intervalle sans chevauchement, une résolution unique des faits et une procédure de correction rétroactive traçable.
