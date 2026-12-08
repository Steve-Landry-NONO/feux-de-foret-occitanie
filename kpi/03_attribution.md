# Attribution du scénario de surveillance renforcée en Haute-Garonne

Chantal CAMARA, avec assistance de Codex · 8 décembre 2026 · [Ticket #9 et coordination de la revue](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/9#issuecomment-7519667789)

**Protocole proposé à valider avant observation des résultats 2027.** L’action prioritaire à évaluer est un pilote de surveillance renforcée sur prévision J+1 à partir du niveau 3. Le scénario de référence active à partir du niveau 2. Ces seuils sont des options pédagogiques. Avant le pilote, le SDIS doit confirmer la règle réellement en vigueur, l’unité d’activation et les moyens mobilisables. Si la règle en vigueur diffère, redéfinir la référence avant le gel du protocole. [Cadrage de l’atelier 1](../docs/kpi/atelier-01-2026-11-19.md)

## 1. Référence saisonnière, tendance et décision

Le grain est **département × date valide**, avec les deux horizons disponibles pour chaque date et une seule valeur par horizon. La fenêtre du **5 juin au 1er octobre inclus** recouvre la cohorte historique 2024–2025. Elle est appliquée à 2026 pour neutraliser la différence de durée de fenêtre. La Haute-Garonne présente les 119 paires attendues dans chacun des trois millésimes. La date de validité reste conditionnelle à MDF-10, l’assimilation du champ source `date` à la référence de prévision. J+2 sert à la sensibilité. Les cellules indiquent les jours d’activation **simulée**. [Oracle météo et manifeste 2024–2025](../docs/sources/preuves/manifest-q3-meteo-2024-2025.json)

| Saison | J+1 ≥2 | J+1 ≥3 | J+1 ≥4 | J+2 ≥2 | J+2 ≥3 | J+2 ≥4 | Écart ≥3 − ≥2 en J+1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 | 16 | 1 | 0 | 12 | 1 | 0 | −15 j (−12,61 points) |
| 2025 | 51 | 10 | 0 | 47 | 10 | 0 | −41 j (−34,45 points) |
| 2026 | 99 | 35 | 4 | 91 | 23 | 1 | −64 j (−53,78 points) |

Pour J+1 ≥3, les deux écarts interannuels observés sont **+9 jours (+7,56 points)** puis **+25 jours (+21,01 points)**. La hausse se retrouve en J+2 (+9 puis +13 jours). Trois points annuels permettent de décrire cette évolution, avec une rupture de niveau possible liée aux saisons, à la mesure ou à la production des prévisions. Ils ne permettent pas d’établir une tendance stable puis d’estimer une dispersion résiduelle. Les jours successifs d’une même période chaude peuvent être dépendants.

- **Variation habituelle et seuil d’alerte statistique** — **non estimables** avec cet historique. Le plus grand écart observé ou l’écart entre les deux premiers millésimes ne constitue pas un seuil. Collecter plusieurs saisons comparables avec les mêmes conventions. Modéliser l’évolution et la saisonnalité avant d’estimer les résidus, avec une validation par saison tenue hors calibration. Évaluer les alertes sur des blocs suffisamment longs pour tenir compte de la dépendance temporelle. Documenter l’incertitude avant tout usage d’une borne.
- **Alerte liée à une décision** — si la charge dépasse la capacité de surveillance fixée avant saison ou si un incident critique survient un jour hors surveillance, transmettre le cas pour revue de charge ou de sécurité. Le SDIS doit définir la capacité, l’événement critique et l’escalade avant le pilote. Ce sont des garde-fous de décision. Leur déclenchement ne mesure ni une anomalie statistique ni un effet du pilote.
- **Cibles SMART** — aucune cible chiffrée du lot de fiches n’a pu être vérifiée. Le dépassement du bruit est **non estimable**, même si une cible est proposée. Pour la revue future, exprimer le gain minimal de charge et la marge maximale de dégradation de la couverture dans des unités distinctes. Comparer le premier à la variation résiduelle estimée et vérifier la précision de la seconde face à la rareté des jours avec feu. Faire approuver les cibles et les marges avant lecture des résultats.

Recalcul effectué sur le CSV de staging MDF de la recette #63 `043a61cd3955f5bc93684b56ea640cc312411452`, après validation de son SHA-256 `a3a3dce6f37bb8b0d92c799c324ee6458349143dc651282aa9fca6272f7e4819` contre le manifeste du staging. Filtre `departement = 31` et dates valides du 5 juin au 1er octobre pour chaque millésime. Les paires et l’unicité sont vérifiées avant comptage par horizon et seuil. Tous les compteurs 2024–2025 concordent avec l’oracle sur ce périmètre. 2026 est un calcul à fenêtre commune, sans oracle externe. [Recette indépendante et traçabilité](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/63#issuecomment-7516656263)

## 2. Robustesse des indicateurs de l’atelier

Revue préparatoire à partir des définitions d’atelier disponibles. Les fiches de Ludovic et les supports S1, S2 et S3 de Marine restent à relire sur leurs versions exactes. Relevant et Accepted portent sur l’arbitrage et son acceptation par le métier. Credible, Easy et Robust dépendent des sources et de la stabilité des mesures. [Fiches d’atelier disponibles et rapport de validation](../modules/definition-de-kpi/atelier-01/rapport_validation_atelier1.md)

| Mesure | Verdict provisoire | Garde-fou et risque résiduel |
| --- | --- | --- |
| Q3, jours de surveillance simulée `S` et `S/N` | Pertinent et calculable pour le scénario météo. Acceptation SDIS à confirmer. `N` est le nombre de jours éligibles de la cohorte commune. | Afficher `S`, `N`, les jours exclus et la sensibilité J+2. Figer les dates avant calcul. Supprimer des jours incomplets peut embellir artificiellement le taux. MDF-10 et la dépendance météo restent ouvertes. |
| Q2, jours avec feu couverts `C/F` et part manquée `(F−C)/F` | Pertinent comme garde-fou. Calcul réel bloqué par la couverture et les droits BDIFF. `F` compte les jours avec au moins un feu sur la même cohorte couverte. | Faire apparaître les jours hors couverture et les jours avec feu hors activation. Publier `NULL` si la couverture est insuffisante ou si `F=0`. La rareté et la sous-déclaration fragilisent les comparaisons. |
| Part des jours activés avec feu `C/S` | Indicateur complémentaire, conditionnel à la même couverture de l’observation des feux. Résultat indéfini si `S=0`. | Afficher `C`, `S`, `F` et `N` ensemble. Augmenter le seuil peut améliorer le ratio tout en manquant davantage de jours avec feu. Une surveillance sans feu recensé peut rester justifiée. |
| Heures de surveillance réellement engagées par jour éligible | Indicateur principal pour l’évaluation prospective de charge. Faisabilité et acceptation à établir avec le SDIS. | Figer le périmètre des équipes et des activités. Contrôler les heures non tracées, les changements de codage et les transferts de charge à d’autres unités. |

**Pré-mortem.** Une saison atypique peut faire paraître le pilote meilleur à elle seule. Une modification de saisie peut faire augmenter ou diminuer les feux recensés. Un transfert d’équipes peut déplacer la charge hors périmètre. Avant le pilote, figer les conventions, auditer les valeurs manquantes et l’adhésion à la règle, suivre toute modification de collecte et tracer les renforts reçus ou prêtés. Une défaillance non corrigée de ces contrôles rend l’attribution indéterminée.

## 3. Plan d’attribution prospective

| Élément | Proposition à geler avant le pilote |
| --- | --- |
| Action et population | Appliquer la règle J+1 ≥3 pendant le pilote au département 31, avec journal des activations, dérogations, indisponibilités et horodatages. Figer la règle de référence et vérifier qu’elle est réellement utilisée là où elle sert de comparaison. |
| Mesure principale et garde-fou | Heures effectives de surveillance par jour éligible. Garde-fou sur les jours avec feu sans surveillance effective sur une couverture prouvée, avec dénominateur et dérogations explicites. Suivre Q3 comme mécanisme attendu et la charge totale comme contrôle de report. |
| Référence et variation attendue | Référence météo simulée ci-dessus. L’hypothèse opérationnelle est une baisse de charge réelle sans dégradation au-delà d’une marge de garde-fou approuvée. Le gain observé sur `S` dans le rejeu historique reste un écart de déclenchement théorique. Référence opérationnelle à établir à partir des journaux SDIS des saisons antérieures. |
| Période | Avant l’intervention, réunir plusieurs saisons sur la même fenêtre de 119 jours et la même définition d’éligibilité. Proposer le 5 juin–1er octobre 2027 pour le pilote, puis clôturer à une date fixée avec un délai de déclaration uniforme des feux. |
| Groupe de comparaison | Avec Maeva, présélectionner des départements occitans gardant la règle de référence. Fixer la sélection avant consultation des résultats 2027. Examiner couverture météo et feu, exposition forestière, niveaux de danger, historiques de surveillance et de moyens, pratiques de saisie, disponibilité d’archives SDIS et absence de report d’activité. Aucun département n’est retenu au présent relevé. |
| Hypothèses concurrentes | Sévérité météo, sécheresse, changement de modèle ou de calendrier MDF, évolution de l’exposition ou du signalement, renforts, changements de doctrine, disponibilité des équipes, événements exceptionnels et transferts vers d’autres unités. Documenter ces facteurs par période. |
| Méthode de vérification | Si les mesures et tendances pré-pilote sont comparables, estimer l’écart avant/après dans le 31 moins l’écart avant/après du groupe de comparaison. Vérifier les tendances préalables, analyser les écarts de mise en œuvre et tester la sensibilité au choix des comparateurs et à la météo. Avec un territoire traité, rendre explicite l’incertitude à l’échelle territoriale. Si la comparabilité, la couverture ou le volume de données échoue, rendre une comparaison descriptive. |
| Règle de lecture | Fixer avant saison le gain minimal d’heures, la marge maximale sur le garde-fou et les règles de données manquantes. Conclure à un résultat favorable seulement si l’intervalle d’incertitude soutient le gain minimal et exclut une dégradation supérieure à la marge. Une couverture insuffisante, des comparateurs non valides ou une précision trop faible conduisent à un résultat indéterminé. |

Comparer les seuils sur les mêmes prévisions est un exercice contrefactuel de déclenchement. Ce calcul ne mesure aucun changement réel des moyens, des interventions ni des incendies. Le pilote doit séparer effet de la règle, adhésion à la règle et événements observés. [Coordination du groupe de comparaison et revue des fiches](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/issues/9#issuecomment-7519667789)

## 4. Conditions pour confirmer le ROI prévisionnel

Chiffrer avant le pilote les coûts incrémentaux du dispositif, dont l’installation, la formation, le suivi, les heures et les moyens redéployés. Mesurer ensuite les heures et moyens effectivement libérés par rapport à la référence, avec barèmes SDIS datés et contrôle des doubles comptes. Une heure libérée peut être réaffectée sans économie budgétaire. Séparer ces deux effets.

Calculer le ROI comme `(bénéfices attribuables − coûts incrémentaux) / coûts incrémentaux` sur une période convenue. Vérifier l’attribution et la couverture au préalable, publier les hypothèses, les fourchettes et les analyses de sensibilité. Valoriser des dommages évités uniquement si des observations permettent de les attribuer au pilote. **ROI non estimable à ce stade.** La simulation MDF établit seulement des jours de déclenchement possibles.
