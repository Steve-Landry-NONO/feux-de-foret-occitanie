# Qualification des sources et pilote d’exposition forestière

Point SRC-FINAL-02 du 4 décembre 2026. Refs #4, #5, #8, #13 et #17. Contrôles et restitution avec l’assistance de Codex.

| Source | Producteur, grain et clé | Attribution, preuve et usage |
|---|---|---|
| COG 2024–2025 | INSEE, une commune COM par (millésime, code INSEE), un département par (millésime, code) | [Fiche COG et contrat](cog_insee_occitanie.md), Licence Ouverte au catalogue. Conserver les codes texte et les mouvements datés. L’observation au 1er janvier ne suffit pas à dater une validité métier. |
| Validité départementale pour MDF | Décret 2016-1689 art. 1 et CSV départementaux INSEE 2024–2026, 13 codes REG=76 avec périodes bornées | [Référentiel et manifeste](../../../datasets/public/validite_departements_mdf/). Distinguer complément 2024 et fichier base neuve. [Recette indépendante #42](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/42). |
| MDF | Météo-France, une ligne brute par département et horodatage avec deux niveaux d’échéance | [Catalogue](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets), Licence Ouverte 2.0. Mise à jour et lien stable par ressource : [2024](https://www.data.gouv.fr/api/1/datasets/r/59f2c103-f8d5-4216-9e46-de2327f4dc5a) 24/06/2026, [2025](https://www.data.gouv.fr/api/1/datasets/r/c1f8f7c8-e8cc-4d70-9372-43da3c878c81) 25/06/2026, [2026](https://www.data.gouv.fr/api/1/datasets/r/14f5607c-68b1-4b91-be36-b1265f309c51) 05/10/2026. Collecte et SHA dans [PR #46](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/46). Concordance HTTPS des trois archives vérifiée le 02/12. |
| BDIFF | Portail du ministère de l’Agriculture et IGN, événement dans les CSV filtrés étudiés ; conserver identifiant, code et date bruts | [Fiche catalogue](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff) et [revue de provenance](../revue-provenance-bdiff.md). Le catalogue affiche Licence Ouverte 2.0 et ne référence que le portail. Les droits des ZIP filtrés restent ouverts. |
| Masque Forêt V1 et ADMIN EXPRESS COG 2025 | IGN, entité forestière (id) et commune (code INSEE) ; pilote département 31 | [Masque Forêt](https://www.data.gouv.fr/datasets/masque-foret) et [ADMIN EXPRESS](https://geoservices.ign.fr/adminexpress), Licence Ouverte 2.0. [Manifeste WFS](../../../datasets/public/exposition_forestiere_31/manifest.json) avec URLs, horodatage UTC, effectifs et SHA-256 des réponses et de la table. |

## MDF-10 et droits BDIFF

Le [descriptif annuel Météo-France](https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/1492025345/) décrit Reference_time comme date et heure de production et sépare J+1/J+2. Les CSV téléchargés exposent date. Le descriptif ne confirme pas explicitement cet alias. Conserver les dates calculées comme conditionnelles et la [preuve documentaire MDF](../revue-meteo-haute-garonne.md). L’attribution a été transmise à Stéphane pour insertion dans #46, sans modifier le manifeste historique.

Pour BDIFF, les [mentions légales officielles indexées](https://bdiff.agriculture.gouv.fr/mentions-legales) concordent sur les restrictions avec la notice du ZIP 2025, §7. Contrôles directs du 02–03/12 : portail, mentions et recherches d’export, HTTP 503 avec vérification HTTPS active ; pas de tentative identique répétée le 04/12. Aucun nouvel export indépendant obtenu.

- **CSV filtrés.** L’articulation entre Licence Ouverte du catalogue et conditions de reproduction du portail reste à confirmer pour les deux exports exacts.
- **PDF joints.** Aucune licence propre établie pour leur republication. Partager les liens ou références.
- **Agrégats dérivés.** Aucun accord de l’éditeur retrouvé pour republier des agrégats dérivés de ces exports. Un agrégat explicitement licencié par un diffuseur tiers reste une ressource distincte, avec son propre grain et sa propre provenance. Garder hors de main les ZIP et éviter la diffusion des données dérivées comme couvertes par Licence Ouverte tant que la portée n’est pas clarifiée. Les contrôles techniques, métadonnées et empreintes permettent de documenter la preuve sans reproduire les fichiers.

## Pilote IGN Haute-Garonne

Deux couches WFS 2.0, en Lambert-93 EPSG:2154, filtrées sur le département 31. Masque Forêt V1 : **18 310 entités sur 18 310 annoncées**, identifiants uniques et ordonnés sur 19 pages. Orthophoto 2022 pour toutes les entités reçues. ADMIN EXPRESS COG 2025 : **586 communes sur 586**, exactitude de la liste des codes vérifiée par correspondance avec le COG 2025 déjà intégré. Les réponses et le COG d’entrée sont tracés par SHA-256. Les réponses brutes WFS ne sont pas incluses au dépôt et les empreintes des réponses peuvent évoluer au redéchargement, notamment avec le contenu ou des métadonnées du service.

L’indicateur retient toutes les entités de nature Forêt, y compris les usages agricole déclaré et urbain probable. Intersections avec les communes puis union locale pour neutraliser les chevauchements. Contrôle séparé par intersection de l’union forestière et de l’union des limites communales. Écart absolu inférieur à 0,00001 m² avant arrondi. Aucune géométrie invalide n’a nécessité de réparation. Environ **43 358 m²** de géométrie de forêt du filtre 31 restent hors de l’union des communes et ne sont pas alloués. Aucun chevauchement surfacique entre communes détecté.

La [table pilote](../../../datasets/public/exposition_forestiere_31/surfaces_forestieres_haute_garonne.csv) fournit une ligne par code commune avec géométrie COG 2025, orthophoto 2022 et surfaces planaires en m², arrondies à 0,01 m² côté CSV. Total avant arrondi : **1 504 795 828,35 m²**. Les deux décimales sont une convention de stockage, sans indication de précision terrain. Diviser par 10 000 pour les hectares. Emprise strictement départementale : le Masque Forêt est découpé par département à la livraison, et les limites forestières et administratives peuvent différer. Les surfaces sont une mesure du produit cartographique, elles ne sont ni une observation annuelle de 2024/2025 ni un résultat Q1. Les droits et la provenance BDIFF restent requis avant publication d’un ratio d’incendies.

Reproduction avec Python 3.12 et Shapely 2.2.0 (GEOS 3.14.1 pour la preuve publiée), depuis la racine :

```bash
python scripts/extraire_ign_foret_31.py /tmp/wfs-ign31
python scripts/calculer_exposition_forestiere_31.py /tmp/wfs-ign31 \
  datasets/public/insee_cog_2025/occitanie_communes_2025.csv /tmp/surfaces-ign31
```

Un changement des effectifs attendus, du périmètre, du millésime forestier, de projection ou des codes bloque le calcul : traiter cet écart comme une nouvelle qualification.

Pour reproduire le calcul, utiliser Python 3.12 et installer les dépendances avec
`python -m pip install -r requirements-ign.txt`. Contrôler la version de GEOS avec
`python -c "import shapely; print(shapely.geos_version_string)"`.
Exécuter `python -m unittest discover -s tests -p test_exposition_ign.py -v`
pour vérifier les pages simulées, la géométrie, le lot publié et la reprise.
La somme des valeurs arrondies du CSV est de **1 504 795 828,24 m²**.

Conserver le dossier des réponses WFS avec son `pages.json` pour rejouer le calcul
sur les mêmes octets. Employer un dossier vide pour une nouvelle collecte et
un dossier de sortie dédié avec un seul processus de publication à la fois.
Le CSV et son manifeste sont préparés et vérifiés ensemble dans un dossier
temporaire voisin. En cas d’échec de promotion, le lot précédent est restauré.
Après une interruption brutale entre les renommages, relancer la publication
pour reprendre depuis la sauvegarde. Un lecteur peut devoir réessayer pendant
le bref intervalle de bascule.
