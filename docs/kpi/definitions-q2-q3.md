# KPI Q2 / Q3 — définitions, dénominateurs et limites

## Cohorte météo commune

La comparaison J+1/J+2 se fait au grain :

`année × extraction × département × date de validité`.

Une journée est admissible à la comparaison uniquement si les deux échéances existent pour la même extraction, le même département et la même date valide. La vue `mart.v_q2_q3_j1_j2` construit explicitement cette paire ; aucun `MAX(niveau_danger)` ne masque les doublons.

Chaque paire est ensuite déclinée en deux lignes d'analyse (J+1 et J+2), puis pour les seuils 2, 3 et 4.

## Q3 — surveillance météo

- **Dénominateur `q3_jours_eligibles`** : nombre de journées départementales de la cohorte commune pour l'horizon considéré.
- **Numérateur `q3_jours_surveillance`** : nombre de ces journées dont le niveau météo est supérieur ou égal au seuil.
- **Taux** : numérateur / dénominateur × 100.
- **Unité de coût affichée** : journée-département de surveillance, proxy non monétaire ; ce n'est ni un coût financier ni un engagement réel de moyens SDIS.

Q3 météo reste calculable même si aucune couverture BDIFF n'est déclarée, car le niveau de danger provient des prévisions MDF.

## Q2 — couverture des journées feu

- **Dénominateur `q2_jours_feu_denominateur`** : journées de la cohorte où au moins un feu BDIFF type F est recensé.
- **Numérateur `q2_jours_feu_couverts`** : parmi ces journées, celles dont le niveau météo atteint le seuil.
- **Taux** : numérateur / dénominateur × 100.

Ce calcul n'est autorisé que si la couverture BDIFF est complète pour toutes les journées de la cohorte de l'agrégat. Sinon, le numérateur et le dénominateur Q2 restent NULL, même si certaines lignes BDIFF existent. La couverture est affichée séparément :
- `q2_jours_bdiff_couverts` : journées de cohorte couvertes ;
- `q2_jours_bdiff_attendus` : journées météo admissibles ;
- `q2_couverture_bdiff_pct` : proportion couverte ;
- `q2_statut_couverture_bdiff` : ABSENTE, PARTIELLE ou COMPLETE.

## Zéro, inconnu et partiel

| Situation | Valeur correcte |
|---|---|
| Couverture BDIFF complète, aucun feu recensé | 0 feu |
| Couverture BDIFF absente | NULL / inconnu |
| Couverture BDIFF partielle | NULL pour les calculs Q2 complets |
| Feu recensé avec couverture complète | Compte positif |
| Prévision météo absente sur un horizon | Journée hors cohorte commune |

Les sous-comptes Q3 `q3_jours_avec_feu` et `q3_jours_sans_feu` sont eux aussi NULL si la couverture BDIFF n'est pas complète. Q3 météo peut rester calculable, mais la ventilation avec/sans feu ne l'est pas.

## Référence Q3 2024–2026

La recette indépendante rapporte :
- 168 clés historiques concordantes sur 2024–2025 (2 années × 14 territoires × 2 horizons × 3 seuils) ;
- 84 clés supplémentaires présentes en SQL pour 2026 (14 territoires × 2 horizons × 3 seuils) ;
- 252 lignes SQL au total, avec couverture BDIFF absente dans l'essai MDF : les dénominateurs Q2 et ventilations feu restent NULL.

Le comparateur `scripts/recette/comparer-q3-2024-2026.py` vérifie les 168 compteurs historiques contre le CSV historique et la présence/cohérence des 84 clés 2026. La comparaison historique 2026 n'est pas supposée.

## Limites à présenter

- MDF-10 (sémantique de `date` par rapport à `Reference_time`) reste une hypothèse métier.
- Les comparaisons historiques valident une concordance de compteurs, pas la validité opérationnelle ou causale des seuils.
- BDIFF représente les événements recensés, pas une preuve d'exhaustivité réelle.
- Sans droits de publication et couverture BDIFF qualifiée, aucun Q2 définitif n'est publié.

Le CSV historique de comparaison est archivé dans `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv`. Il sert uniquement à contrôler les deux compteurs météo Q3 des 168 clés 2024–2025. Les colonnes de feu/Q2 de ce fichier historique ne remplacent pas une couverture BDIFF qualifiée.
