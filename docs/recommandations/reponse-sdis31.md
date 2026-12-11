# Réponse à la direction du SDIS 31 — saison feux 2027

10 décembre 2026 · cas pédagogique HETIC MD5 · synthèse proposée par la coordination avec assistance ChatGPT, à relire collectivement. Ne constitue pas une doctrine opérationnelle.

## Votre commande

Le courrier pédagogique initial demande où concentrer les moyens humains et financiers, à quel niveau de la Météo des forêts renforcer la surveillance et comment la Haute-Garonne se compare à l'Occitanie et à la France. La contrainte budgétaire interdit une mobilisation uniforme tout l'été.

## Arbitrage 1 — Où concentrer les moyens ?

Le pilote IGN Masque Forêt (orthophotos 2022, limites communales COG 2025) restitue 586 communes et environ 150 480 ha de masque forestier. Les cinq surfaces absolues les plus élevées sont :

| Commune | Surface du masque (ha, arrondie) |
|---|---:|
| Boutx | 3 706 |
| Melles | 2 799 |
| Bagnères-de-Luchon | 2 722 |
| Sauveterre-de-Comminges | 2 074 |
| Montesquieu-Volvestre | 2 048 |

Calcul : somme des surfaces en m² divisée par 10 000, classement décroissant de la colonne surface_masque_foret_m2. [CSV](../../datasets/public/exposition_forestiere_31/surfaces_forestieres_haute_garonne.csv) et [manifeste](../../datasets/public/exposition_forestiere_31/manifest.json). Producteur IGN, données Masque Forêt et ADMIN EXPRESS, millésimes précités ; calculs du groupe.

**Réponse :** ces communes constituent des exemples de secteurs à approfondir pour l'étude d'exposition, pas un classement des risques ou une prescription de moyens. Un classement opérationnel doit intégrer fréquence des départs rapportée à la surface, enjeux, accessibilité et capacité de réponse. Q1/Q5/Q6 restent non conclusives sans observations qualifiées et données SDIS.

## Arbitrage 2 — Quel seuil ?

| Saison | J+1 ≥2 | J+1 ≥3 | J+1 ≥4 | Jours éligibles |
|---|---:|---:|---:|---:|
| 2024 | 16 | 1 | 0 | 119 |
| 2025 | 51 | 10 | 0 | 119 |

En 2025, passer du scénario ≥2 à ≥3 réduit les journées d'activation théorique de 41, soit 80,39 % (41/51). Ce n'est ni une économie constatée, ni une réduction du nombre de feux, ni une preuve que le seuil 3 est sûr. Le seuil 2 est une référence de simulation, pas une doctrine actuelle confirmée.

**Réponse :** étudier le seuil 3 en simulation, ne pas modifier la doctrine en vigueur sur cette seule preuve. Exiger une mesure comparable de la couverture des journées avec feu (Q2), puis un accord du décideur métier. La Météo des forêts grand public n'est pas le produit professionnel de décision opérationnelle.

## Comparaison territoriale

| Saison | Haute-Garonne ≥2 | Occitanie ≥2 | Haute-Garonne ≥3 | Occitanie ≥3 |
|---|---:|---:|---:|---:|
| 2024 | 16/119 = 13,45 % | 403/1547 = 26,05 % | 1/119 = 0,84 % | 77/1547 = 4,98 % |
| 2025 | 51/119 = 42,86 % | 651/1547 = 42,08 % | 10/119 = 8,40 % | 177/1547 = 11,44 % |

En 2025 la Haute-Garonne est 5e sur 13 départements pour le nombre de jours J+1 ≥2 (classement décroissant, sans égalité à sa position). La moyenne régionale inclut le 31 et utilise les journées-départements, non le nombre de jours de la région. Deux saisons ne démontrent pas une tendance durable. La comparaison nationale n'est pas établie sur cet oracle régional ; reproduire la même cohorte et les mêmes règles à l'échelle nationale avant conclusion.

Source : Météo-France, [Archives de la Météo des forêts](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0 ; ressources 2024 et 2025 mises à jour les 24 et 25 juin 2026. [Oracle météo](../sources/preuves/oracle-q3-meteo-2024-2025.csv), [manifeste](../sources/preuves/manifest-q3-meteo-2024-2025.json). Cohorte commune J+1/J+2, convention date/Reference_time MDF-10 à confirmer. Calculs descriptifs du groupe.

## Recommandations et calendrier proposé

| Priorité | Action | Condition de décision |
|---|---|---|
| R1 | Avant saison : sécuriser le seuil, tester les scénarios hors exploitation | Q2 qualifiée, non-dégradation de couverture, accord métier |
| R2 | Avant saison : approfondir la cartographie de prévention | Croiser exposition, fréquence, enjeux et capacités ; ne pas confondre surface et risque |
| R3 | Avant puis pendant la saison : préparer un pilote encadré | Accès aux données SDIS (délais, disponibilité, engagements, coûts), produits professionnels et garde-fous |
| R4 | Bilan de saison : mesurer et réviser | Charge réelle, couverture, délais, coûts marginaux ; comparer aux références et documenter les écarts |

La simulation économique du [dossier KPI #76](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/76) reste hypothétique : aucun ROI réel ni feu évité démontré. Les données BDIFF et leurs agrégats réservés ne sont pas repris. [Arbitrage Sources](../sources/arbitrage-2026-12-08.md). Ne pas assimiler ce dossier à une autorisation de diffusion du dépôt.

## Demande à la direction

Autoriser la préparation d'une étude complémentaire, non une modification opérationnelle : obtenir les règles et données nécessaires, fixer les critères de sécurité et les coûts acceptables, puis décider sur preuve. 
