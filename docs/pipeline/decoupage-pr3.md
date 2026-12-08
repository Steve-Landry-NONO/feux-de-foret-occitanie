# Découpage de la PR #3 : inventaire, décisions et vérification

**Tickets :** #37, #12 · **Date :** 02/12/2026 · **Référent pipeline :** Stéphane DOMI · **Statut :** proposition à relire ; aucune validation collective.

**Assistance :** préparé avec Claude Code (Anthropic) à la demande du référent, qui doit relire et s'approprier le contenu.

Suite de l'audit (`audit-pr3.md`, PR #34), qui proposait les lots L0 à L6. Ce document applique ce découpage fichier par fichier. **La branche de la PR #3 reste intacte** comme archive des 114 commits ; rien n'y est modifié.

## 1. Ce qui est vérifié, déclaré, non vérifié

| Statut | Élément |
|---|---|
| **Vérifié ici** | Inventaire des 71 fichiers (67 ajoutés, 4 modifiés) avec blob, taille, dernier commit et auteurs ; chaque fichier est classé par une et une seule règle (outil testé) |
| **Vérifié ici** | Les 21 tests de la PR #3 réussissent avec et sans les ZIP BDIFF (données synthétiques) |
| **Vérifié ici** | Le manifeste BDIFF déclare `tls_certificat_verifie = false` pour les deux ZIP ; le manifeste MDF donne identifiants de ressource, licence du catalogue et SHA-256 |
| **Vérifié ici** | La PR #29 (modèle V1 de Ludovic) a été fusionnée dans la **branche de la PR #3**, pas dans `main` : ce modèle n'est pas dans `main` |
| **Déclaré** (point Sources du 02/12, Maeva, vérifications assistées par Codex) | Les 3 archives MDF retéléchargées par HTTPS ont les mêmes empreintes ; Licence Ouverte 2.0 au catalogue ; export BDIFF en HTTP 503 avec contrôle TLS ; mentions de droits du portail BDIFF restrictives |
| **Non vérifié** | Licence **au niveau de chaque ressource** (non revérifiée ici) ; correspondance de la colonne `date` avec `Reference_time` (MDF-10) ; droits de redistribution des ZIP BDIFF |

## 2. Décisions proposées

Le détail est dans `plan-decoupage-pr3.json` (règles) et `inventaire-pr3.csv` (71 lignes). Synthèse :

| Lot | Décision | Fichiers | Condition ou raison |
|---|---|---|---|
| L0 | Fait | `.gitattributes`, CI | Intégré (PR #36) |
| **L1** MDF | **Reprendre** | 3 archives, manifeste ; README et fiche **adaptés** | Licence au catalogue, empreintes confirmées par nouveau téléchargement (déclaré) ; réserve explicite sur `date` / `Reference_time` |
| L2 BDIFF | **Exclure** les 2 ZIP ; reporter manifeste, fiche, outils | ZIP hors `main` | Droits de redistribution non établis ; téléchargement sans vérification TLS ; à reprendre après confirmation de l'éditeur et collecte HTTPS vérifiée |
| L3 COG | Collecteur de la **PR #30** | `collecter_cog_insee.py` de la PR #3 exclu | Décision du ticket #37 ; les deux versions diffèrent |
| L4 | **Reporter** | 27 fichiers : 5 scripts, 17 résultats, 1 note de revue, 4 tests | Dépend des ZIP exclus et de MDF-10 ; relecture contre l'audit R1 à R16 requise |
| **L5a** | **Reprendre** | `modele-decisionnel-v1-ludovic.md` | Référence du DDL du ticket #39, absente de `main` ; statut d'origine conservé (proposition non approuvée) |
| L5, L6 | Reporter | Notebooks, tableau de bord | Dépendent de L4 |
| — | **Exclure** | 10 workflows, 4 collecteurs, téléchargeur BDIFF | Audit R1, R4 à R7 ; ticket #37 : ne pas les activer |
| — | Reporter | `.gitignore`, `README.md`, journal, suivi | Fichiers partagés : blobs non repris (conflits) |

Totaux de l'inventaire : 13 fichiers exclus hors lot, 3 exclus de L2, 1 de L3 ; 4 repris et 2 adaptés pour L1 ; 1 repris pour L5a ; le reste reporté.

**Les données ne sont pas fictives et aucune n'est inventée** : les lots L1 et L5a reprennent des blobs identiques à ceux de la PR #3, vérifiés par l'outil.

## 3. Points de vigilance

- **PR #32 (Atelier KPI 1)** est empilée sur la branche de la PR #3 (base `docs/notebooks-exploration-v0-2026-11-19`, 2 commits propres, dont des livrables qui reposent sur les archives et le calculateur de L4). Elle ne doit pas être fusionnée avant le découpage ; sa base devra être changée.
- **Auteurs et historique.** La branche d'archive conserve les 114 commits (Steve 75, github-actions[bot] 23, Ludovic 16). Chaque lot cite le **commit source** de chaque fichier (colonne `commit_source`) et nomme les auteurs d'origine en `Co-authored-by`. Les archives MDF ont été committées par `github-actions[bot]` : le lot L1 cite ce commit sans lui attribuer d'auteur humain.
- **Redistribution.** La Licence Ouverte 2.0 du catalogue autorise la réutilisation avec attribution du producteur ; les fiches conservent producteur, URL de ressource, date de mise à jour et SHA-256. Elle ne couvre pas, à elle seule, les ZIP du portail BDIFF.
- **Les SHA-256 prouvent l'intégrité, pas la licence ni l'authenticité de la source.**
- **Sémantique de `date`.** Le producteur décrit `Reference_time` comme l'heure de production ; les en-têtes téléchargés contiennent `date`. Tant que MDF-10 n'est pas confirmé, aucun KPI définitif ne s'appuie sur la date de validité calculée.

## 4. Vérifier un lot (outil corrigé le 08/12 après les revues de la PR #45)

```sh
git fetch origin pull/3/head:refs/remotes/pr/3   # la source figée doit être présente
python scripts/inventorier_decoupage.py --plan docs/pipeline/plan-decoupage-pr3.json \
  --verifier-branche BRANCHE_DU_LOT --lot L1 --integration origin/main
```

La base (`325385d`) et la source (`5180426`, PR #3) de l'inventaire sont **figées dans le plan** : les fusions dans `main` ne changent pas le classement. Les changer demande une nouvelle revue de l'inventaire.

La commande échoue (code 1) si :

- le lot n'est pas indiqué, est inconnu ou n'a aucun fichier à reprendre ;
- un fichier `REPRENDRE` ou `ADAPTER` **de ce lot** manque, ou un blob `REPRENDRE` diffère de la source ;
- la branche apporte à `main` un fichier qui n'est ni attendu pour ce lot ni listé dans `lots.<lot>.autorises` (y compris un fichier d'un autre lot, exclu ou reporté) ;
- la branche supprime un fichier, ou la source en supprime un.

## 5. Ordre des PR atomiques proposé

1. **Cette PR** : outil, plan, inventaire, document (aucune donnée).
2. **L1** : archives MDF et leurs fiches, avec la réserve MDF-10 ; relecteur Maeva.
3. **L5a** : modèle décisionnel V1 de Ludovic ; relecteur Chantal.
4. Collecteur COG de la PR #30 (déjà ouverte), puis contrôles BDIFF de la PR #31.
5. **L4** réduit : scripts hors ligne relus contre l'audit, avec leurs tests.
6. Lots L2 (ZIP), L5, L6 : après confirmation des droits et des résultats L4.

## 6. Décisions attendues de la coordination

1. Confirmer la reprise de L1 (MDF) avec la réserve MDF-10 (demandé par Maeva le 02/12).
2. Confirmer l'exclusion des ZIP BDIFF de `main` jusqu'à confirmation de l'éditeur.
3. Confirmer que `docs/modelisation/modele-decisionnel-v1-ludovic.md` entre via L5a, avec son statut « non approuvé ».
4. Choisir : changer la base de la PR #32 vers `main` après L1 et L4, ou la republier en lot.

## 7. Journal (proposition, non faite)

> 02/12/2026 — Découpage de la PR #3 proposé : inventaire de 71 fichiers, ZIP BDIFF et workflows de collecte hors `main`, reprise d'abord de MDF et du modèle V1. Préparé avec assistance IA ; aucune validation collective.

## 8. Limites

L'outil classe et compare des blobs ; il ne juge ni la licence, ni la qualité, ni le contenu métier. Les raisons du plan sont des propositions à relire. Le 08/12, l'outil a été exécuté sur les branches des lots L1 (PR #46) et L5a (PR #51). La vérification porte sur l'état de la branche : elle ne remplace pas la revue humaine.
