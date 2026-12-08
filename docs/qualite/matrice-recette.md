# Matrice de recette — #40
02/12/2026 — Chantal CAMARA, assistance ChatGPT. Proposition à relire par l'équipe. Tous les cas ci-dessous sont NON EXECUTES. Aucun résultat attendu n'est une preuve.

| ID | Type | Scénario / procédure | Critère attendu | Responsable proposé |
|---|---|---|---|---|
| R01 | Réel | Clone propre, relever commit et versions, démarrer PostgreSQL, appliquer migrations, ingérer sources autorisées | Chargement complet, journaux et SHA conservés | Stéphane/Ludovic |
| R02 | Réel | Relancer exactement le même lot | Mêmes clés, effectifs, sommes et versions SCD2 ; aucun doublon | Stéphane |
| R03 | Synthétique | Injecter doublon de clé et FK orpheline | Rejet tracé, transaction annulée | Ludovic/Chantal |
| R04 | Synthétique | Modifier attribut dimension à date T, relancer | Ancienne version close à T, nouvelle ouverte, intervalles [début,fin) sans chevauchement, une courante | Ludovic |
| R05 | Synthétique | Injecter SHA divergent, manifeste invalide, date impossible, surface négative | Code non nul, rejet identifié, dernier lot valide inchangé | Chantal/Stéphane |
| R06 | Synthétique | Commune inconnue et jointure 1:N | Anti-jointure auditée, pas de multiplication, KPI territorial bloqué si nécessaire | Chantal |
| R07 | Synthétique | Mouvement communal avec code historique | Code source conservé, raccord daté ou statut inconnu, pas de réécriture silencieuse | Maeva/Ludovic |
| R08 | Réel | Réconcilier BDIFF 2024/2025 avec sources autorisées | 413/472 événements attendus selon #40, expliquer tout écart | Chantal |
| R09 | Réel | Recalculer intersections météo/feux depuis entrepôt au grain et échéance documentés | 159/208 attendues selon #40 sous hypothèse temporelle ; vérifier définition exacte et cohorte avant comparaison | Ludovic |
| R10 | Réel | Recalculer KPI SQL indépendamment du dashboard | Numérateurs, dénominateurs, filtres et résultats identiques ; dénominateur nul → null | Ludovic/Chantal |
| R11 | Synthétique | Surface zéro, surface inconnue, jour hors couverture | Trois états distincts ; somme null si aucune valeur valide | Chantal |
| R12 | Synthétique | Échec après staging, avant commit puis relance | Dernier lot valide conservé, reprise sans doublon | Stéphane/Ludovic |
| R13 | Métier | Vérifier Q1/Q5/Q6 et sémantique MDF-10 | Non calculables si sources absentes ; aucune recommandation opérationnelle fictive | Steve/équipe |
| R14 | Métier | Revue dashboard et limites de couverture, seuils et attribution | Accord explicite au journal, réserves visibles | Équipe |

Preuve par cas : commit, commande exacte, versions, SHA entrées, lot, résultat attendu/observé, code sortie, lien journal/rapport, date UTC, exécutant, statut PASS/FAIL/BLOQUE/NON EXECUTE. Ne pas publier de secrets ni données synthétiques dans la production. Recette interne 08/12, répétition 10/12. Dépendances #30/#31/#35/#38/#16 ; ne pas fermer #40 avant validation collective.
