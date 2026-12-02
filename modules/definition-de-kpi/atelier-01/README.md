# Atelier 1 — De la décision au premier chiffre

**UE :** Définition de KPI · **Enseignant :** Bilel Maïz · **Séance :** 19 novembre 2026 · **Groupe :** Michel & Marine (5 membres).

## Rendu à consulter

**Commencer par le [PDF de restitution](Atelier1_KPI_Equipe_Michel_Marine.pdf)** : il reprend les parties **A à F** demandées par l'enseignant (question décisionnelle, sélection RACER, GQM/arbre, fiches, données et calculs, éthique).

| Pièce | Utilité |
|---|---|
| [Atelier1_KPI_Equipe_Michel_Marine.pdf](Atelier1_KPI_Equipe_Michel_Marine.pdf) | Lecture directe du rendu, des indicateurs, des résultats et des limites |
| [Atelier1_calcul_Equipe_Michel_Marine.ipynb](Atelier1_calcul_Equipe_Michel_Marine.ipynb) | Notebook Jupyter avec les calculs et sorties enregistrés |
| [rapport_validation_atelier1.md](rapport_validation_atelier1.md) | Sources, hypothèses, vérifications, consignes d'exécution et écarts à l'énoncé |

**Résultat illustratif (Haute-Garonne, 2025, J+1) :** les seuils ≥2 et ≥3 couvrent chacun **2 jours avec feu recensé sur 4** dans la cohorte, pour **51** et **10** journées de surveillance théorique respectivement. Les effectifs sont insuffisants pour fixer une règle opérationnelle pour 2027.

**Statut :** GO pour un **retour pédagogique avec réserves**, et **non** conformité totale. La partie E reste partielle : deux années comparables (2024–2025) au lieu des cinq demandées. Le champ `date` des archives météo est interprété comme date de référence, sous réserve de confirmation ; la provenance indépendante des exports BDIFF par TLS est également à corroborer. La revue collective n'est pas terminée et l'envoi au professeur n'est pas confirmé.

## Comment exécuter le notebook

**Important :** cette copie sur `main` est destinée à la **consultation et à l'archivage pédagogique**. Les scripts `scripts/calculer_scenarios_q2_q3.py`, les données `datasets/public` et le CSV de référence requis sont présents dans le **commit technique `4f3a7c0`** de la [PR n° 32](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/32), qui dépend de la [PR n° 3](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/3). Ils ne sont pas encore intégrés à `main`.

Depuis un clone du dépôt :

```bash
git fetch origin atelier/kpi-finalisation-2026-11-19
git switch --detach 4f3a7c0
python3 -m venv .venv-atelier
source .venv-atelier/bin/activate
python -m pip install pandas==2.3.3 matplotlib==3.10.9 ipykernel==7.3.0 nbconvert==7.17.2 nbformat==5.11.1 nbclient==0.11.0
python -m unittest discover -s tests -v
python -m jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.kernel_name=python3 \
  --ExecutePreprocessor.timeout=120 --output-dir=/tmp \
  --output=Atelier1_calcul_reexecute.ipynb \
  livrables/atelier-01-kpi/Atelier1_calcul_Equipe_Michel_Marine.ipynb
```

Le notebook requiert l'accès au référentiel communal `Surface - commune` sur data.gouv.fr ou sa **copie locale avec SHA-256 vérifié**, conformément au [rapport de validation](rapport_validation_atelier1.md). Il n'est pas autonome hors de cet environnement technique.

**Pour la remise** : transmettre le PDF et le notebook, accompagnés éventuellement du rapport, avec mention explicite de la limite des cinq années. Vérifier si l'enseignant impose le préfixe du numéro de groupe (par exemple `G07` est un exemple, pas un numéro confirmé).
