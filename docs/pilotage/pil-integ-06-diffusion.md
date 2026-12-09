# PIL-INTEG-06 — tranche A : diffusion et preuve

Refs #72 #68 #5 #18 #40. Coordination Steve, assistance ChatGPT déclarée. Base figée `b50c941cc79aafd10c57df34efe8891e58b4adf6`, arbre `6a2ca4e1642f55e0142d7b5dcd12a235dd190fae`. Correctif empilé sur #68, pas une promotion vers main. Main au relevé : 39afe323 ; le dossier #60 devra être repris dans le futur candidat à parent unique main.

## Décisions
- D06-01 : aucune valeur BDIFF réelle/attendue dans NOTICE ou exception de réconciliation ; référence privée obligatoire, pas d'exécution sur CI publique. La recette détaillée J1/J2 reste strictement privée avec opt-in explicite ; l'export la refuse.
- D06-02 : démonstration et observations finales refusent une base mixte avant restitution ; Q3 seul, aucune colonne de feu ni preuve libre de couverture BDIFF. Cette garde n'est pas une politique d'accès.
- D06-03 : inventaire exhaustif du tree de référence, exclusion par défaut. Le script d'export n'accepte qu'un manifeste de revue externe pour le SHA final exact, couvrant chaque chemin et son blob, avec décision explicite et preuve de revue. Il ne valide pas l'authenticité de la revue ni le contenu juridique ; ces responsabilités restent humaines. Pas de .git, de git bundle, de PDF/notebook historique ni de script détaillé dans l'export. Le zip ne contient que les blobs autorisés. Ne pas réutiliser l'inventaire initial comme manifeste approuvé.
- D06-04 : aucun changement aux migrations 001–020. Garde INSERT, TRUNCATE et rôle runtime à qualifier par Ludovic/Stéphane ; éventuel correctif additif après revue. Aucun GO sur une base partagée.

## Registre et portes
Inventaire [pil-integ-06-inventaire.json](pil-integ-06-inventaire.json) : 163 chemins du SHA initial, aucun autorisé. Les chemins signalés P0 sont un minimum issu des revues #68 ; vérifier aussi les README, autres rapports, scripts, historiques, sorties et pièces d'atelier. Toute exclusion doit conserver les originaux dans leur espace habilité et une attribution vérifiable. Aucun nouvel export produit. La visibilité du dépôt et l'accès aux objets historiques doivent être vérifiés avant toute diffusion ; retirer un chemin du dernier arbre ne supprime pas l'historique.

| Porte | Critère | Etat |
|---|---|---|
| D06-A | Revue statique des messages et test SQL synthétique succès/échec sans valeurs | Code candidat ; recette indépendante à faire |
| D06-B | Base météo/COG dédiée : démo OK, base mixte refusée avant affichage | Code candidat ; test PostgreSQL attendu |
| D06-C | Manifeste exact revu, test export refus par défaut, zéro historique | Outil et tests candidats ; revue et exécution attendues |
| D06-D | Rôle runtime réduit et impossibilité de faux INSERT/TRUNCATE | Non traité dans cette tranche |
| D06-E | Fusion documentaire #54/#71, dossier #60, SHA final et recette commune | Non traité |

Les preuves historiques #68 restent attachées à leur SHA ; aucune extrapolation de PASS. MDF-10 et droits BDIFF toujours ouverts. Q2 non qualifié. Aucun accès BDIFF réel demandé.
