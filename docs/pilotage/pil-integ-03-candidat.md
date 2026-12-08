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

## PIL-DOC-01 / PIL-SRC-01 — actualisation du 8 décembre

Le relevé initial ci-dessus reste historique. Trois documents communs réconciliés avec #54 `7a842b9ad8cce5ebfd297ee286d765f0181dc6b7` et #62 `5fe135e6e77460f7df02c80802a86b642b25abfe` ; les passages historiques réservés sont neutralisés, les preuves et limites DW conservées. Deux documents MDF repris à l'identique de #46 `14b8bab54f2cd0d47006bd917a525ecd1a4451c8`, les quatre blobs d'archives/manifeste restent inchangés. Registre mis à jour. Aucun code, workflow ni migration modifié dans ce commit. Les revues #54 et #46 restent distinctes ; leur présence candidate ne vaut pas fusion. #61 et #60 restent hors assemblage. Les correctifs 019-05 et CI sont attendus. Revue indépendante et contrôle de diffusion nécessaires. Le parent du nouveau commit est le candidat précédent, lui-même à parent unique main ; aucun ancêtre des branches historiques ajouté.
