# Définition de KPI — unité d'enseignement

**Projet transversal HETIC MD5 (2026–2027)** · *Prévenir et détecter les feux de forêt en Occitanie* · Cas pédagogique : **direction du SDIS 31 (Haute-Garonne)**.

**Enseignant :** Bilel Maïz. **Groupe :** Steve Landry NONO, Maeva QUENUM, Chantal CAMARA, Stéphane DOMI et Ludovic TUEKAM.

Cet espace regroupe les **rendus de l'unité d'enseignement Définition de KPI**, séparément des livrables des autres modules du projet. Il sert de point d'entrée au professeur et aux membres du groupe.

## Accéder aux rendus

| Séance | Livrable à lire en premier | Calcul et contrôle | Statut |
|---|---|---|---|
| **Atelier 1 — 19 novembre 2026** : « De la décision au premier chiffre » | [PDF A–F](atelier-01/Atelier1_KPI_Equipe_Michel_Marine.pdf) · [Présentation de l'atelier](atelier-01/README.md) | [Notebook exécuté](atelier-01/Atelier1_calcul_Equipe_Michel_Marine.ipynb) · [Rapport de validation](atelier-01/rapport_validation_atelier1.md) | **Prêt pour retour pédagogique**, limites déclarées ; **envoi non confirmé** |

## Lecture rapide

La question étudiée est : **quel seuil de danger météorologique examiner pour une surveillance renforcée en Haute-Garonne, en conciliant couverture des jours avec feu et nombre de journées théoriques de mobilisation ?**

L'atelier comprend le cadrage de décision, dix indicateurs candidats, un arbre GQM, trois fiches KPI, des jointures vérifiées, des calculs et tests de sensibilité, ainsi qu'une analyse éthique.

**Limite principale :** l'énoncé demande cinq années ; les comparaisons BDIFF × Météo-France et le diagnostic complémentaire présentés ici couvrent **2024–2025 uniquement**. Les hypothèses sur la sémantique du champ météorologique `date` et la vérification indépendante TLS de BDIFF restent ouvertes. Les simulations ne sont pas des recommandations opérationnelles du SDIS.

## Reproductibilité et provenance

Les **copies consultables** du PDF, du notebook exécuté et du rapport sont déposées ici, sans fusionner les travaux techniques encore en revue.

L'exécution du notebook exige des jeux de données et des scripts **absents de `main` à ce stade** : ils sont conservés dans le [dossier technique de la PR n° 32](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/tree/atelier/kpi-finalisation-2026-11-19/livrables/atelier-01-kpi), fondée sur la [branche de la PR n° 3](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/3).

Pour relancer les calculs, se placer à la **révision technique validée pour le rendu** (`4f3a7c0`) et suivre le [rapport de validation de l'atelier](atelier-01/rapport_validation_atelier1.md). Ne pas tenter d'exécuter la copie du notebook directement sur `main` sans les sources et scripts correspondants.

Le [dossier de travail historique du 19 novembre](../../docs/kpi/atelier-01-2026-11-19.md) reste conservé. La revue par les membres et le traitement des écarts pour le dossier noté de décembre restent distincts de cette mise à disposition.

*Dossier de publication documentaire : 28 novembre 2026. Aucune transmission au professeur n'est attestée ici.*
