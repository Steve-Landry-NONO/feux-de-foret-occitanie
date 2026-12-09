# Soutenance — argumentaire métier et répétition

8 décembre 2026 · proposition de coordination assistée par ChatGPT. À utiliser avec le [glossaire](../glossaire.md), la [fiche métier](comprehension-metier-sdis.md) et le [journal](../decisions/journal.md). Pas un support validé par le professeur ; durée de passage non confirmée. 

## Trame modulable (exemple 10 minutes)

| Temps | Membre proposé | Message / preuve |
|---|---|---|
| 0–2 min | Steve | Commande, arbitrage territorial et seuil, distinguer aide à la planification et commandement opérationnel. |
| 2–4 min | Chantal | Feu dangereux : dynamique, enjeux, capacité, conséquences ; règles de comparaison et données inconnues. |
| 4–6 min | Maeva | BDIFF, MDF, IGN, SDACR/RO : différences de couverture et sources ; pourquoi les chiffres sont bornés. |
| 6–8 min | Ludovic | Q3 démontrable sous hypothèse MDF-10, Q2 garde-fou indispensable ; Q1/Q5/Q6 non concluants. |
| 8–9 min | Stéphane | Montrer la chaîne de preuve, granularité et reproductibilité ; le code sert le besoin. |
| 9–10 min | Steve | Décisions justifiées, limites, demandes de données et prochaine étape métier. |

## Exemple de démonstration vérifiable

Sur 119 jours communs 2025 en Haute-Garonne, J+1 ≥2 active 51 jours théoriques, ≥3 en active 10 : différence 41 jours, diminution de 80,39 % relativement au scénario ≥2. Les données MDF sont celles de Météo-France, Licence Ouverte 2.0 ; [oracle et manifeste](../sources/preuves/manifest-q3-meteo-2024-2025.json), [CSV](../sources/preuves/oracle-q3-meteo-2024-2025.csv), [recette #61](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/61). Convention MDF-10 non confirmée ; ni jours réels mobilisés ni économies ni couverture des feux démontrées. Le résultat illustre un arbitrage théorique, pas une recommandation de relever le seuil. O2 reste bloquant.

## Questions probables et réponses à maîtriser

| Question du jury | Réponse attendue |
|---|---|
| Qu'est-ce qu'un feu dangereux ? | Évaluation dynamique des menaces et capacités de réponse ; une surface brûlée seule ne suffit pas. Pas de score officiel local connu. |
| Danger et risque, quelle différence ? | Le danger météo favorise éclosion/propagation ; le risque intègre enjeux et vulnérabilité. |
| Pourquoi ne pas utiliser la météo publique comme règle de départ ? | Elle informe le public ; les secours utilisent des produits professionnels. Nos scénarios sont pédagogiques. |
| Qu'est-ce qu'un départ de feu BDIFF ? | L'événement recensé ; l'heure d'alerte est réception au CODIS, non éclosion certaine. |
| Pourquoi pas compter toutes les surfaces pareil ? | BDIFF a des conventions territoriales et une rupture en 2023 ; forêt de référence ≠ surface brûlée. |
| Pourquoi un feu le même jour ne prouve pas simultanéité ? | Il faut les intervalles réels de feu ou d'engagement. |
| Quel délai le SDIS vise-t-il ? | À confirmer sur règlement en vigueur et données locales ; Q5 nécessite alerte, arrivée, population éligible. |
| Pourquoi des jours activés sans feu ? | La prévention vise un risque potentiel ; absence de feu recensé ne prouve ni inutilité ni absence réelle. |
| Quel résultat pouvez-vous défendre ? | Q3 : compteurs météo reproductibles sur périmètre qualifié sous MDF-10. Aucun seuil optimal ni gain financier réel. |
| Pourquoi ne pas recommander ≥3 ? | Le garde-fou couverture des jours feu Q2 n'est pas calculable de façon qualifiée ; sécurité avant charge. |
| Quelle différence entre inventaire et disponibilité ? | Un engin présent peut être indisponible faute de personnel qualifié ou déjà engagé. |
| Comment justifier vos décisions ? | Journal : date de preuve, source, options, justification, statut ; distinguer convention, candidat et validation. |
| Quel ROI ? | Simulation de coûts et économies potentielles uniquement, hypothèses locales non établies, O2 bloquant. |
| Que demander au SDIS ? | Règles opérationnelles, observations d'alerte/arrivée, moyens et disponibilités, engagement, coûts et critères de criticité. |

## Critères de répétition

Chaque membre répond sans lire, donne un exemple et une limite, cite une preuve et sait indiquer un point inconnu. Ne pas montrer de données BDIFF réservées, d'oracle mixte ou de résultats non qualifiés. Le statut technique de #68 est distinct du résultat de #61. La durée réelle et le format du jury restent à confirmer. 
