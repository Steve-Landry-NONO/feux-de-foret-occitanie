# État produit — 04/12/2026
PR #58 draft, ticket #57. Assistance ChatGPT; revue humaine indépendante obligatoire.
## GEO-V01
- V0.1.4, candidat testé au SHA 191a0581e89e20be41b10d8fbe839491f073b032.
- CI PR frontend run 47394521471 : succès (npm ci, npm test, npm run build). Workflow historique Tests 47394521627 : succès.
- Recette Playwright Ubuntu rapport browser-2026-12-04T18-09-47.387Z fourni par le porteur : 10/10 PASS (contre 4/10 V0.1.3). Correction explicite URL Worker MapLibre 6/Vite. Polygone synthétique interrogeable, 586 entités API reçues, sélection commune et réactivation réussies. 595 objets rendus interrogés ne représentent pas 595 communes distinctes.
- Preuves visuelles non examinées; assertions DOM/requêtes MapLibre seulement. 404 isolée à identifier; requêtes annulées pendant navigation; scénario 10 provoque volontairement une erreur API. Pas de preuve de rendu IGN exhaustif.
- Ubuntu Python 3.11.18 via uv, Shapely 2.2.0, PyProj 3.7.2, NumPy 2.4.6 installés; Windows Python 3.11.9 et mêmes bibliothèques via truststore.
- API Géo acquise sous Ubuntu le 04/12 à 18h43 locale, 586 features, SHA256 eb08afda2dcad607e2af7d612e48e270c634484a6949c0119c9d2c13f0a86d07. Script qualify_geo.py : PASS_STRUCTURE_ONLY 586 communes selon sortie locale. Rapport détaillé non reçu. Dépréciation shapely.ops.transform à traiter.
- PR #56 candidate SHA 6442c4376f5d7d6de84a8ec40d321e5aac137b00 : 586 codes uniques vérifiés, agrégats masque 2022 × COG 2025; pas de contours forestiers dans CSV. Correspondance de codes ne prouve pas l'identité des millésimes. Écarts surfaces, chevauchements, droits et preuve visuelle restent à qualifier.
## Décision
GO préparation GEO-V02 candidat; GEO-V01 qualification complète non prononcée. Aucun KPI incendie, aucune modification entrepôt, aucune fusion. Pas de guidage opérationnel. Relief réel à traiter après stabilisation.

## Complément de qualification — preuves reçues le 04/12/2026
Captures V0.1.4 examinées : contours OSM et IGN visibles, sélection Longages (31303) avec surbrillance ambre. Défauts résiduels : badge Chargement malgré rendu visible, emprise départementale tronquée, compteur brut 595, bouton Recentrer non stylé. Rapport géomatique fourni par le porteur, 586 comparaisons recalculées : 586 codes uniques, aucun manquant/supplémentaire, aucune erreur, 586 projetées. SHA256 CSV déclaré 6c7773c04b40fbb271f644857c55d9ee19192c60dd2bebc6f3bdf2bc582a0f00. Surfaces API Géo 636519.551655 ha, IGN 636519.554463 ha; écart signé -28.077819 m2; écart relatif global -0.000000441115 %, moyenne absolue 0.002116877 %, maximum 0.015984898 % (31353), chevauchement 7.62939453125e-06 m2. Seuils de triage provisoires respectés. Pas de preuve d'identité des contours, d'absence de lacunes ni d'équivalence de millésimes; droits à vérifier. GO développement GEO-V02 candidat; pas de fusion ni qualification définitive. Les fichiers sources et captures restent locaux, non archivés dans le dépôt.
