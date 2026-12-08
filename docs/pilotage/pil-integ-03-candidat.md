# PIL-INTEG-03 — Assemblage technique provisoire du 8 décembre

Coordination Steve Landry NONO, assistance ChatGPT. **Candidat de recette, pas de GO fusion.** Parent unique main a384f678f38d1487f19fa9b10ce5e8ceca82865b. Les lots d'origine restent intacts ; aucun merge de leur ascendance. Les contributions de Ludovic (DW), Stéphane (ETL/MDF), Maeva (oracle déjà intégré) sont attribuées par le registre des blobs. Les preuves de Chantal #61 portent sur 001–018, pas ce candidat 019.

## Décisions de construction

- Import des blobs de #44+#62, #50 et #46, sauf README, PROJECT_STATUS et journal de #44 (réconciliation avec #54 différée). Les trois archives MDF sont candidates sous conditions de #59 ; libellé documentaire #46 à finaliser avant promotion.
- Deux documents DW expurgés des quatre effectifs historiques BDIFF réservés ; le reste de ces documents est conservé. Faire relire par les auteurs et Maeva/Chantal. L'oracle CSV de #62 est identique au blob de #59 ; manifeste limité à MDF. Aucun ZIP BDIFF ni ancien oracle mixte importé intentionnellement. Le contrôle final de diffusion inclut les textes, données, manifests et objets atteignables ; le registre n'est pas une preuve juridique exhaustive.
- Les workflows sont repris tels quels ; le workflow chargeurs préfère les migrations et archives présentes dans l'arbre testé. Les références de repli historiques restent à actualiser avec Stéphane. Ne pas considérer la CI candidate comme recette indépendante.
- #54, #60, #61 non repris dans ce lot ; #61 réserve de diffusion, #54 réconciliation de trois documents, #60 répétition à confirmer. #56/#58 hors chemin critique.

## Portes avant promotion

1. Vérifier la liste de fichiers et leurs empreintes, les migrations 001–018 inchangées et 019 ; vérifier l'absence des blobs réservés dans l'arbre et les nouveaux objets atteignables depuis le parent unique.
2. Rejouer CI Windows/Linux, PostgreSQL, upgrade, concurrence, chargeurs, MDF+COG, rollback/reprise, Q3 et contrôle du registre de démo sur le SHA assemblé. Aucun test ignoré dans la recette complète.
3. Vérifier les droits et l'attribution avec Maeva, les protections 019 avec Ludovic, la compatibilité avec Stéphane et la recette indépendante avec Chantal. Aucun GO sur seule CI.
4. Actualiser les SHA candidats dès publication de correctifs, réconcilier les documents sans perdre les apports et contrôler à nouveau le diff. Ne pas fusionner #44/#62 par merge de leur historique ; la promotion du candidat propre doit conserver un parentage sans nouveaux ancêtres réservés.

Registre machine : [manifest-pil-integ-03.json](manifest-pil-integ-03.json).
