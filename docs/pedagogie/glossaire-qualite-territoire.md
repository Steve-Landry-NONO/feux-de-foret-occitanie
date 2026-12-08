# Complément au glossaire — qualité territoriale et KPI

Propositions de Chantal CAMARA pour la relecture du [glossaire initial](../glossaire.md). Les exemples décrivent les contrats de travail ou des constats du lot versionné. Les règles collectives restent soumises à validation.

| Terme | Définition de travail et exemple | Référence ou vérification |
| --- | --- | --- |
| Grain | Objet représenté par une ligne, avec ses dimensions et sa période. Un événement BDIFF, une version de commune, et un département × date valide × échéance MDF sont trois grains distincts. | Spécification v1 et contrats #41 |
| Clé métier | Attributs qui identifient un objet dans un périmètre défini. Dans les exports BDIFF examinés, année et numéro identifient un événement. Conserver les codes et zéros initiaux. | Qualification #31 |
| Clé technique | Identifiant stable de stockage ou de liaison à une version. Une clé de dimension doit désigner une version précise lors du rattachement d’un fait. | Proposition SCD2, revue #44 |
| SCD2 | Historisation des changements par ajout de versions. Un intervalle `[début, fin)` inclut son début et exclut sa fin. Le choix du jour d’effet dépend de la preuve disponible. | Proposition SCD2, revue #44 |
| COG | Code officiel géographique de l’INSEE. Le type et le code définissent ensemble le sens d’une identité dans un mouvement. | Fiche COG et #8 |
| Millésime | Édition de référence d’un jeu. L’instantané COG au 1er janvier permet un raccord annuel conventionnel. | Fiche COG et #8 |
| Date d’effet | Jour où un changement territorial prend effet dans la source. Pour Conques-en-Rouergue, le COG indique `12076 → 12218` au 4 mars 2024. | CSV des mouvements, #30 |
| Cardinalité | Nombre de correspondances pour une clé de jointure. Plusieurs correspondances peuvent multiplier des lignes et biaiser les comptes. | REF-01 et JNT-01 |
| Complétude | Part des observations attendues ou des valeurs requises présentes. Le dénominateur est un calendrier et un périmètre pour une population, un ensemble de lignes éligibles pour un champ. | Registre qualité |
| Idempotence | Exécuter de nouveau le même lot produit le même état, avec identités et effectifs stables. Un changement de contenu est traité explicitement. | Contrats #41 et recette #42 |
| Quarantaine | Mise à l’écart d’un lot ou d’une ligne pour traitement, avec code de motif, provenance, compte et possibilité de reprise. | Contrats #41 |
| Provenance | Producteur, ressource, filtre, date, trajet de collecte et transformations. Un SHA-256 vérifie les octets comparés. La vérification TLS et la licence apportent d’autres garanties. | Revues de provenance |
| Couverture | Ensemble documenté de territoires, dates, catégories et populations observables. Une lacune, une période hors saison et une absence de valeur doivent être tracées séparément. | Registre qualité et JNT-02 |
| Zéro et valeur inconnue | Zéro signifie quantité observée nulle dans une couverture qualifiée. Une valeur inconnue est représentée par `NULL` et comptée comme manquante. | Registre qualité et qualification #31 |
| Jour avec feu | Couple département × jour civil avec au moins un feu BDIFF type F recensé. La date utilisée est celle de première alerte. Plusieurs événements comptent pour un seul couple. | Q2, hypothèse de date et fuseau à confirmer |
| Échéance J+1/J+2 | Prévision dont la validité est le lendemain ou le surlendemain de la date de référence. Le champ `date` de l’archive est utilisé sous hypothèse d’équivalence avec `Reference_time`. | Documentation Météo-France et audit PR #3 |
| Simultanéité | Chevauchement d’événements ou d’intervalles d’engagement selon la décision. Deux départs le même jour ne prouvent aucun chevauchement. | Q6, accès SDIS requis |
| Exposition forestière | Surface classée comme forêt dans une ressource géographique qualifiée, agrégée sur le territoire et le millésime retenus. Un taux Q1 peut être exprimé par 1 000 ha de forêt. | Q1/#17, définition et ressource IGN à confirmer |
