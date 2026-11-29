# Audit des scripts et workflows de la PR #3

**Ticket :** #12 (contribue aussi à #15) · **Date :** 29/11/2026 · **Référent pipeline :** Stéphane DOMI · **Statut :** proposition à relire.

**Assistance :** audit préparé avec Claude Code (Anthropic) à la demande du référent. Il doit être relu et repris à son compte avant d'être présenté comme validé.

**Base examinée :** PR #3 au commit `5180426`, `main` au commit `d133cb2`. Les PR #30 (`61a6156`) et #32 (`4f3a7c0`) sont examinées pour leurs chevauchements.

## 1. L'essentiel

- La PR #3 **fusionne sans conflit textuel** avec `main`. Le point « non fusionnable » du statut du 27/11 est dépassé depuis la réconciliation `7d55bb2`.
- Il reste **un conflit** entre les PR #3 et #30, sur `scripts/collecter_cog_insee.py`.
- Les 21 tests de la PR #3 réussissent, et le calcul des KPI redonne des CSV identiques (fins de ligne mises à part).
- La **collecte et la publication automatique ne sont pas fiables** : un script peut remplacer des résultats réels par des zéros, et une collecte interrompue ne peut pas être relancée.
- Une fois fusionnée dans `main`, la PR #3 n'y apporterait **aucune intégration continue**.

## 2. Périmètre et méthode

| Examiné | Non examiné |
|---|---|
| 12 scripts ajoutés par la PR #3, 10 workflows, 4 fichiers de tests, manifestes | Notebooks, documents de modélisation, tableau de bord dans un navigateur |
| Chevauchements Git avec les PR #30, #31, #32 | Justesse métier des KPI, sémantique J+1/J+2, licences |

Niveaux de preuve : **Reproduit** (exécuté le 29/11, Windows 11, Python 3.14.7) ou **Lecture** (constaté dans le code, non exécuté). Aucune collecte réseau réelle n'a été relancée et aucun workflow n'a été déclenché.

## 3. Conflits et chevauchements

| Comparaison | Résultat de `git merge-tree` | Suite proposée |
|---|---|---|
| `main` × PR #3 | Aucun conflit | Découper (§ 6) |
| `main` × PR #30, #31, #32 | Aucun conflit | — |
| PR #3 × PR #30 | **Conflit add/add** sur `scripts/collecter_cog_insee.py` | Garder la version de la PR #30 : sources officielles collectées, tests, manifeste |
| PR #3 × PR #31, #32 | Aucun conflit | — |
| PR #32 × `main` | Pas de conflit, mais **doublon** : les trois fichiers de `livrables/atelier-01-kpi/` sont identiques (mêmes blobs) à ceux de `modules/definition-de-kpi/atelier-01/` | Retirer `livrables/` de la PR #32 |

Une absence de conflit textuel ne prouve pas que les contenus sont cohérents entre eux.

## 4. Défauts de reproductibilité et de fiabilité

### Bloquants avant industrialisation

| ID | Défaut | Preuve |
|---|---|---|
| **R1** | `profiler_et_joindre_donnees.py` dépend de `data/raw/`, absent d'un clone propre. Il se termine avec le code 0 et **écrase le rapport versionné** : les 289 journées avec feu de 2024 deviennent `0`. Une absence de donnée est publiée comme un zéro. Le workflow `profilage-feux.yml` tolère l'échec de collecte (`continue-on-error`) puis committe ce rapport. | Reproduit (écrasement) ; Lecture (workflow) |
| **R2** | `collecter_archives_mdf_ci.py` : si la 2ᵉ ressource échoue, le fichier 2024 reste sur disque sans manifeste ; **toute relance s'arrête** sur « fichier déjà présent ». Reprise manuelle obligatoire. | Reproduit (réseau simulé) |
| **R3** | PR #30 : le manifeste contient l'empreinte SHA-256 des CSV tels que stockés dans Git. Avec `core.autocrlf=true` (réglage courant sous Windows) et sans `.gitattributes`, les **5 CSV extraits ont une autre empreinte** : le contrôle d'intégrité échouerait à tort. | Reproduit |
| **R4** | `telecharger_bdiff_original.py` désactive la vérification TLS, capture toutes les exceptions et sort avec le code 0 même en échec. | Lecture |
| **R5** | Même script : chaque ZIP est écrit avant le manifeste, écrit à la fin. Un échec sur 2025 laisse un nouveau ZIP 2024 avec l'ancien manifeste, et le workflow committerait les deux. | Lecture |

### Majeurs

| ID | Défaut | Preuve |
|---|---|---|
| **R6** | 8 workflows sur 10 ont `contents: write` sur tout le job et committent des données ou rapports automatiquement (`calculer-kpi` limite l'écriture à son job de publication ; `controle-dashboard` est en lecture seule). | Lecture |
| **R7** | Les workflows ne se déclenchent que sur des branches de travail nommées en dur, jamais sur `pull_request` ni sur `main`. Après fusion et suppression de la branche, aucun test ne tournerait. | Lecture |
| **R8** | Horodatages d'exécution écrits dans les sorties versionnées : chaque relance produit un diff, donc un commit, sans changement de données. | Reproduit |
| **R9** | `valider_echeances_mdf.py` : l'ordre des clés de `niveaux_sur_jours_raccordes` varie d'une exécution à l'autre (itération sur un `set`). | Reproduit (4 exécutions, 2 ordres) |
| **R10** | `profiler_bdiff_original.py` et `profiler_et_joindre_donnees.py` utilisent des chemins relatifs au dossier courant : échec hors de la racine du dépôt. | Reproduit |
| **R11** | Seuls `calculer_scenarios_q2_q3.py` et, à travers lui, `auditer_intersection_j1_j2.py` vérifient les SHA-256. `valider_echeances_mdf.py` et les deux profilages lisent les archives sans contrôle. | Lecture |
| **R12** | `collecter_feux_arcgis.py` : après un rafraîchissement en échec, l'ancien CSV reste utilisé alors que son entrée de manifeste est remplacée par l'erreur (remarque Codex P2 sur la PR). | Lecture |

### Mineurs

| ID | Défaut | Preuve |
|---|---|---|
| **R13** | Les collecteurs enregistrent des chemins avec le séparateur du système : un manifeste produit sous Windows contiendrait des `\`. | Lecture, confirmé par le message de R2 |
| **R14** | Ni version de Python ni dépendances déclarées ; actions GitHub épinglées par étiquette (`@v4`). | Lecture |
| **R15** | Règles communes (13 départements, parsing des dates, lecture BDIFF) recopiées dans plusieurs scripts : elles peuvent diverger. | Lecture |
| **R16** | `inspecter_export_bdiff.py` désactive aussi la vérification TLS (diagnostic, signalé dans son rapport). | Lecture |

## 5. Dépendances

```text
Archives MDF + manifeste (#4) ─┬─> profiler_et_joindre ─> profiler_bdiff_original
ZIP BDIFF + manifeste (#5) ────┤
                               ├─> valider_echeances_mdf
                               └─> calculer_scenarios_q2_q3 ─┬─> auditer_intersection
                                                             ├─> valider_resultats_kpi
                                                             └─> dashboard/index.html (#10)
COG INSEE (PR #30, #8) ──> jointures territoriales (#13, #17)
```

- #15 dépend de #4, #5 et #8, encore ouverts.
- La PR #32 cible la branche de la PR #3 : elle ne peut pas rejoindre `main` avant les lots qu'elle utilise.
- La PR #31 (contrôles BDIFF) est autonome et fusionnable en premier.

## 6. Proposition de découpage de la PR #3

La branche `docs/notebooks-exploration-v0-2026-11-19` est **conservée intacte** comme archive des 114 commits, dont 16 de Ludovic. Chaque lot part de `main`, reprend des fichiers précis, cite le commit source et mentionne les auteurs d'origine en `Co-authored-by`.

| Lot | Contenu | Ticket | Condition d'entrée | Relecteur proposé |
|---|---|---|---|---|
| L0 | `.gitattributes` (fins de ligne stables), CI de tests sur `pull_request` en lecture seule | #15 | — | Steve |
| L1 | Archives MDF, manifeste, fiche source | #4 | L0 ; contrôles MDF déjà sur `main` | Maeva |
| L2 | ZIP BDIFF, manifeste, fiche source | #5 | Provenance TLS corroborée ; PR #31 | Chantal |
| L3 | COG INSEE : **PR #30**, sans le collecteur de la PR #3 | #8 | L0 (R3) | Stéphane |
| L4 | Transformations J+1/J+2, KPI, tests, résultats | #9 | L1, L2 ; sémantique `date` confirmée ou limite écrite | Ludovic |
| L5 | Notebooks et modélisation | #6 | L4 | Ludovic |
| L6 | Tableau de bord | #10 | L4 | Ludovic |
| — | Workflows de collecte et d'auto-publication | #15 | **Ne pas reprendre en l'état** (R1, R4 à R7) | Steve |

Alternative : fusionner la PR #3 en bloc puis corriger. Elle préserve l'historique sans effort, mais fait entrer R1 à R7 dans `main` avec 71 fichiers difficiles à relire. Elle n'est pas recommandée.

**Décisions à prendre par la coordination :** accepter le découpage ; confirmer la version du collecteur INSEE ; décider si les ZIP BDIFF peuvent entrer dans `main` avant la levée de la réserve TLS.

## 7. Reproduire

```sh
git fetch origin '+refs/pull/*/head:refs/remotes/pr/*'
git merge-tree --write-tree --name-only origin/main pr/3     # aucun conflit
git merge-tree --write-tree --name-only pr/3 pr/30           # conflit add/add

# Dans une copie jetable, jamais dans le dépôt de travail :
mkdir ../copie-pr3 && git archive 5180426 | tar -x -C ../copie-pr3 && cd ../copie-pr3
python -m unittest discover -s tests -v                     # 21 tests
python scripts/calculer_scenarios_q2_q3.py
python scripts/profiler_et_joindre_donnees.py               # R1 : comparer le rapport produit

# R3, depuis le dépôt :
f=datasets/public/insee_cog_2025/occitanie_communes_2025.csv
git cat-file blob pr/30:$f | sha256sum
git -c core.autocrlf=true cat-file --filters pr/30:$f | sha256sum
```
