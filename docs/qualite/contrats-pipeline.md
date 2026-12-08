# Contrats qualité Raw → Staging → PostgreSQL — #38
Proposition Chantal CAMARA, assistance ChatGPT, 02/12/2026. À valider avec Stéphane, Ludovic et Steve. Références : #30, #31, #35, registre qualité. Aucun pipeline ni DDL concurrent.

| Porte | Critère bloquant | Action |
|---|---|---|
| Raw | Manifeste unique, schéma valide, SHA-256 recalculé conforme, journal valide, promotion via controler_promotion | Refus des états NON_CONTROLEE, ECHEC ; conserver brut et motif |
| Staging MDF | Clé département × référence × échéance unique, dates parsées, niveaux 1–4, codes texte | Quarantaine, lot non publié |
| Staging BDIFF | Clé année × numéro unique, date dans année, code commune syntaxiquement valide et cohérent avec département, surfaces numériques non négatives | Quarantaine, lot non publié |
| Staging COG | Clé millésime × code unique, dates de mouvement parsées, manifeste sorties_sha256 complet | Publication groupée atomique ou restauration |
| Jointures | Cardinalité N:1 vérifiée avant jointure ; effectifs et clés conservés après jointure gauche | Bloquer multiplication et publier anti-jointures |
| PostgreSQL | FK valides, unicité des clés métier, SCD2 sans chevauchement ni plusieurs versions courantes | Transaction annulée, dernier lot valide conservé |

Le raccord COG annuel est exploratoire ; le raccord à date exige mouvements et intervalles de validité. Ne jamais écraser le code historique. Non-raccordés conservés dans audit/quarantaine, pas de suppression silencieuse. Les faits non raccordés ne participent pas aux KPI territoriaux tant que le traitement n'est pas validé.
MDF : date de validité = référence + échéance sous hypothèse MDF-10, pas de KPI définitif avant validation. Agréger les feux au département × jour avant jointure, isoler chaque échéance. Zéro événement recensé uniquement si couverture démontrée ; ne prouve pas absence réelle de feu. Hors publication ou couverture inconnue = null avec motif. Surface nulle mesurée distincte de surface inconnue ; somme null si aucune valeur valide. Composante > total : avertissement à arbitrer, pas de blocage métier inventé.

Contrat d'audit par lot : identifiant, source, SHA des entrées/sorties, commit, date extraction UTC, version des règles, effectifs avant/après, clés distinctes, rejets par règle, non-raccordés des deux côtés, statut, motif sans chemin personnel. SHA ne résout pas TLS ni licence. Promotion uniquement après toutes les portes bloquantes ; verrou local Raw et transaction PostgreSQL avec sérialisation des publications. Relance même identité de lot sans duplication ; échec simulé avant bascule doit préserver le dernier lot. Aucun seuil métier approuvé ici.

Tests à exécuter : manifeste invalide, SHA divergent, doublon, date invalide, code inconnu, jointure 1:N inattendue, panne avant commit, relance identique, deux chargements concurrents, catégorie entièrement inconnue. Preuves à fournir par pipeline et modèle. Statut : proposition non exécutée, revue humaine requise.
