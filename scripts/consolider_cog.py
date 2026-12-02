"""Normaliser le lot COG INSEE (Occitanie) en tables Staging (ticket #38).

Usage :
    python scripts/consolider_cog.py MANIFESTE.json [--zone-brute data/raw] [--source insee_cog]
                                     [--sortie data/processed/insee_cog]

Entrée : le manifeste du lot produit par scripts/collecter_cog_insee.py (clé
« sorties_sha256 »). Le lot est COMPLET ou refusé : le manifeste désigne chacun de ses
fichiers par nom et par empreinte, et chaque fichier doit être promouvable depuis
<zone-brute>/<source>/<sha256>/<fichier> (copie conforme à son empreinte, chargement
CONFORME). Un fichier absent, altéré ou NON_CONTROLEE refuse tout le lot. Le manifeste
lui-même n'est pas promu : son empreinte est seulement déclarée dans le manifeste Staging.

Sortie (data/processed/insee_cog) :
    commune_cog.csv         une ligne par (millésime, code commune) ; codes conservés en texte
    departement_cog.csv     une ligne par (millésime, code département)
    mouvement_commune.csv   une ligne par mouvement (date d'effet, type et code avant/après)
    cog.manifest.json       lignage (empreintes source et sortie), clés, métriques, hypothèses
    _rejets/dernier_rejet.json   rejets du dernier lot refusé (supprimé après un lot valide)

Portes, toutes bloquantes : lot complet et sans fichier inattendu ; promotion ; en-têtes
exacts ; lignes complètes ; codes (commune, département, région 76, type COM, date d'effet
ISO) ; tables non vides ; unicité des clés ; couverture des 13 départements d'Occitanie
dans chaque millésime ; effectifs par département égaux à ceux du manifeste ; fichier des
écarts égal à son recalcul depuis les deux millésimes. Aucun code n'est converti en nombre
(« 09001 » reste « 09001 ») ; une commune disparue reste présente dans son millésime
d'origine ; rien n'est comblé ni déduit.

Publication groupée, verrou et récupération : mêmes mécanismes que consolider_meteo.py.
Codes de sortie : 0 écrit ou inchangé ; 1 refus ou échec.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/consolider_cog.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.consolider_meteo import (ecrire_si_different, empreinte_payload, json_stable,  # noqa: E402
                                      payload_canonique, publier_lot)
from scripts.ingerer_brut import (ZONE_PAR_DEFAUT, VerrouPris, controler_promotion,  # noqa: E402
                                  decrire_erreur, lire_json, lire_manifeste, verrou_dossier)

SOURCE_PAR_DEFAUT = "insee_cog"
SORTIE_PAR_DEFAUT = Path("data/processed/insee_cog")
RAPPORT_REJETS = Path("_rejets") / "dernier_rejet.json"
TABLES = ("commune_cog.csv", "departement_cog.csv", "mouvement_commune.csv")
MANIFESTE = "cog.manifest.json"
OCCITANIE = frozenset("09 11 12 30 31 32 34 46 48 65 66 81 82".split())
REGION = "76"
TYPES_MOUVEMENT = {"COM", "COMD", "COMA", "ARM"}
CODE_COMMUNE = re.compile(r"(?:\d{2}|2[AB])\d{3}")
CODE_DEPARTEMENT = re.compile(r"(?:\d{2}|2[AB])")

NOMS = {
    "communes": re.compile(r"occitanie_communes_(\d{4})\.csv"),
    "departements": re.compile(r"occitanie_departements_(\d{4})\.csv"),
    "mouvements": re.compile(r"mouvements_communes_(\d{4})_(\d{4})\.csv"),
    "ecarts": re.compile(r"ecarts_communes_(\d{4})_(\d{4})\.csv"),
}
ENTETES = {
    "communes": ["COM", "DEP", "REG", "TYPECOM", "LIBELLE", "NCC"],
    "departements": ["DEP", "REG", "LIBELLE", "NCC"],
    "mouvements": ["DATE_EFF", "MOD", "TYPECOM_AV", "COM_AV", "LIBELLE_AV",
                   "TYPECOM_AP", "COM_AP", "LIBELLE_AP"],
    "ecarts": ["COM", "statut", "libelle_2024", "libelle_2025", "dep_2024", "dep_2025"],
}
COLONNES = {
    "commune_cog.csv": ["millesime", "code_commune", "code_departement", "code_region", "type_commune",
                        "libelle", "nom_majuscule", "source_row_number", "fichier_source", "sha256_source",
                        "source_payload", "payload_sha256"],
    "departement_cog.csv": ["millesime", "code_departement", "code_region", "libelle", "nom_majuscule",
                            "source_row_number", "fichier_source", "sha256_source", "source_payload", "payload_sha256"],
    "mouvement_commune.csv": ["date_effet", "code_mouvement", "type_avant", "code_avant", "libelle_avant",
                              "type_apres", "code_apres", "libelle_apres", "millesime_avant",
                              "millesime_apres", "source_row_number", "fichier_source", "sha256_source", "source_payload",
                              "payload_sha256"],
}
CLES = {
    "commune_cog.csv": ["millesime", "code_commune"],
    "departement_cog.csv": ["millesime", "code_departement"],
    "mouvement_commune.csv": ["date_effet", "code_mouvement", "type_avant", "code_avant",
                              "type_apres", "code_apres"],
}
HYPOTHESES = [
    "Les codes (commune, département, région, mouvement) sont conservés en texte : aucun zéro initial n'est perdu",
    "Un millésime est celui du fichier source (nom de fichier) ; une commune disparue reste dans son millésime d'origine",
    "Un mouvement relie le millésime « avant » au millésime « après » indiqués par le nom du fichier source",
    "date_effet : date ISO telle que fournie par l'INSEE ; aucune date n'est déduite",
    "Le manifeste source (collecte Maeva) n'est pas promu dans la couche brute : son empreinte est déclarée, "
    "non contrôlée par la couche brute (non promu)",
    "Les écarts sont recalculés depuis les deux millésimes et comparés au fichier fourni ; "
    "la cohérence des mouvements avec les écarts n'est pas vérifiée (limite)",
    "Périmètre : régions 76, communes de type COM uniquement ; les communes déléguées et associées "
    "n'apparaissent que comme extrémités de mouvements",
]
ERREURS_LECTURE = (OSError, ValueError, KeyError, csv.Error, UnicodeDecodeError)


def classer(noms):
    """({nom: (genre, millésimes)}, motifs) pour les noms du manifeste."""
    classes, motifs = {}, []
    for nom in sorted(noms):
        for genre, motif in NOMS.items():
            trouve = motif.fullmatch(nom)
            if trouve:
                classes[nom] = (genre, tuple(int(m) for m in trouve.groups()))
                break
        else:
            motifs.append(f"fichier inattendu dans le manifeste : {nom}")
    mouvements = [(n, m) for n, (g, m) in classes.items() if g == "mouvements"]
    ecarts = [(n, m) for n, (g, m) in classes.items() if g == "ecarts"]
    if len(mouvements) != 1 or len(ecarts) != 1:
        motifs.append("lot incomplet : un fichier de mouvements et un fichier d'écarts sont attendus")
    elif mouvements[0][1] != ecarts[0][1]:
        motifs.append("lot incomplet : mouvements et écarts ne portent pas sur les mêmes millésimes")
    else:
        avant, apres = mouvements[0][1]
        communes = {m[0] for g, m in classes.values() if g == "communes"}
        departements = {m[0] for g, m in classes.values() if g == "departements"}
        if avant >= apres:
            motifs.append("lot incomplet : les millésimes des mouvements doivent être croissants")
        if not {avant, apres} <= communes:
            motifs.append("lot incomplet : tables de communes des deux millésimes attendues")
        if apres not in departements:
            motifs.append("lot incomplet : table des départements du millésime récent attendue")
    return classes, motifs


def lire_csv(nom, contenu, genre, autoriser_vide=False):
    """[(numéro de ligne, ligne)] ; ValueError si la structure est invalide."""
    texte = contenu.decode("utf-8-sig")
    lecteur = csv.DictReader(io.StringIO(texte, newline=""), strict=True)
    if lecteur.fieldnames != ENTETES[genre]:
        raise ValueError(f"en-tête invalide : {lecteur.fieldnames!r} au lieu de {ENTETES[genre]!r}")
    lignes = [(lecteur.line_num, ligne) for ligne in lecteur]
    if not lignes and not autoriser_vide:
        raise ValueError("aucune ligne de données")
    return lignes


def date_iso(valeur):
    try:
        return date.fromisoformat(valeur).isoformat() == valeur
    except ValueError:
        return False


def verifier_ligne(genre, ligne):
    """[(champ, motif)] des champs invalides d'une ligne."""
    erreurs = []

    def exiger(champ, ok, motif):
        if not ok:
            erreurs.append((champ, motif))
    if None in ligne or None in ligne.values():
        return [("ligne", "nombre de colonnes différent de l'en-tête")]
    if genre == "communes":
        exiger("COM", CODE_COMMUNE.fullmatch(ligne["COM"]) is not None, "code commune invalide")
        if CODE_COMMUNE.fullmatch(ligne["COM"]):
            exiger("COM", ligne["COM"].startswith(ligne["DEP"]), "code commune incohérent avec le département")
        exiger("DEP", ligne["DEP"] in OCCITANIE, "département hors Occitanie")
        exiger("REG", ligne["REG"] == REGION, "région différente de 76")
        exiger("TYPECOM", ligne["TYPECOM"] == "COM", "type de commune différent de COM")
        exiger("LIBELLE", ligne["LIBELLE"] != "", "libellé vide")
    elif genre == "departements":
        exiger("DEP", ligne["DEP"] in OCCITANIE, "département hors Occitanie")
        exiger("REG", ligne["REG"] == REGION, "région différente de 76")
        exiger("LIBELLE", ligne["LIBELLE"] != "", "libellé vide")
    elif genre == "mouvements":
        exiger("DATE_EFF", date_iso(ligne["DATE_EFF"]), "date d'effet invalide ou non ISO")
        exiger("MOD", ligne["MOD"].isdigit(), "code de mouvement invalide")
        for cote in ("AV", "AP"):
            exiger(f"TYPECOM_{cote}", ligne[f"TYPECOM_{cote}"] in TYPES_MOUVEMENT, "type de commune inconnu")
            exiger(f"COM_{cote}", CODE_COMMUNE.fullmatch(ligne[f"COM_{cote}"]) is not None,
                   "code commune invalide")
    return erreurs


def ecarts_attendus(avant, apres, millesimes):
    """Recalcul des écarts entre deux millésimes (même règle que la collecte)."""
    ancien = {x["COM"]: x for x in avant}
    nouveau = {x["COM"]: x for x in apres}
    resultat = set()
    for code in ancien.keys() | nouveau.keys():
        a, b = ancien.get(code), nouveau.get(code)
        if a is not None and b is not None and (a["DEP"], a["LIBELLE"]) == (b["DEP"], b["LIBELLE"]):
            continue
        statut = "apparu" if a is None else "disparu" if b is None else "attribut_modifie"
        resultat.add((code, statut, a["LIBELLE"] if a else "", b["LIBELLE"] if b else "",
                      a["DEP"] if a else "", b["DEP"] if b else ""))
    return resultat


def _provenance(ligne, nom, empreinte):
    """source_payload (JSON canonique des colonnes d'origine) et son SHA-256 pour une ligne source."""
    payload = payload_canonique({**ligne, "fichier_source": nom, "sha256_source": empreinte})
    return {"source_payload": payload, "payload_sha256": empreinte_payload(payload)}


def date_de_collecte(racine):
    """Date de collecte du manifeste (ISO avec fuseau) ; ValueError si absente ou invalide."""
    valeur = racine.get("date_collecte_utc")
    try:
        if not isinstance(valeur, str) or datetime.fromisoformat(valeur.replace("Z", "+00:00")).tzinfo is None:
            raise ValueError
    except ValueError:
        raise ValueError("manifeste : date_collecte_utc absente ou invalide (extracted_at requis, "
                         "ISO avec fuseau)") from None
    return valeur


def lot_coherent(sortie):
    """Vrai si les trois tables en place correspondent aux empreintes du manifeste en place."""
    try:
        manifeste = json.loads((sortie / MANIFESTE).read_text(encoding="utf-8"))
        attendues = manifeste["sha256_sorties"]
        return (set(attendues) == set(TABLES)
                and all(hashlib.sha256((sortie / nom).read_bytes()).hexdigest() == attendues[nom]
                        for nom in TABLES))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def recuperer_lot(sortie):
    """Répare l'état laissé par un arrêt brutal pendant une publication (même règle que la météo)."""
    if not sortie.exists():
        return
    for reste in sortie.glob("*.nouveau"):
        reste.unlink()
    noms = (*TABLES, MANIFESTE)
    sauvegardes = {nom: sortie / (nom + ".precedent") for nom in noms}
    presentes = [nom for nom, chemin in sauvegardes.items() if chemin.exists()]
    if not presentes:
        return
    if lot_coherent(sortie):
        for nom in presentes:
            sauvegardes[nom].unlink()
        return
    if len(presentes) != len(sauvegardes):
        raise ValueError("lot en place incohérent et sauvegarde incomplète : intervention manuelle "
                         "requise (fichiers .precedent conservés)")
    for nom, chemin in sauvegardes.items():
        os.replace(chemin, sortie / nom)


def consolider(manifeste, sortie, zone_brute=ZONE_PAR_DEFAUT, source=SOURCE_PAR_DEFAUT):
    """Normalise le lot ; renvoie {statut, motifs, rejets, lignes}. Verrou VerrouPris si pris."""
    with verrou_dossier(sortie):
        return _consolider(Path(manifeste), Path(sortie), Path(zone_brute), source)


def _refuser(sortie, motifs, entrees, rejets):
    ecrire_si_different(sortie / RAPPORT_REJETS, json_stable({
        "statut": "ECHEC",
        "motifs": sorted(motifs),
        "entrees": sorted(entrees, key=lambda e: e["fichier"]),
        "rejets": sorted(rejets, key=lambda r: (r["fichier"], r["ligne"], r["champ"])),
    }))
    return {"statut": "ECHEC", "motifs": motifs, "rejets": len(rejets), "lignes": None}


def _consolider(manifeste, sortie, zone, source):
    recuperer_lot(sortie)
    motifs, rejets, entrees = [], [], []
    try:
        attendus = lire_manifeste(manifeste)
        octets_manifeste = manifeste.read_bytes()
        racine = lire_json(octets_manifeste.decode("utf-8"))
        if "sorties_sha256" not in racine:
            raise ValueError("manifeste : le format « sorties_sha256 » est requis pour le COG")
        collecte = date_de_collecte(racine)
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return _refuser(sortie, [f"manifeste illisible ou invalide : {decrire_erreur(exc)}"], [], [])
    classes, motifs_lot = classer(attendus)
    if motifs_lot:
        return _refuser(sortie, motifs_lot, [], [])

    lignes_par_nom, sources = {}, {}
    for nom, (genre, millesimes) in classes.items():
        chemin = zone / source / attendus[nom] / nom
        try:
            controler_promotion(chemin, zone)
            contenu = chemin.read_bytes()
            lignes = lire_csv(nom, contenu, genre, autoriser_vide=(genre == "ecarts"))
        except ERREURS_LECTURE as exc:
            motifs.append(f"{nom} : refus ou lecture impossible ({decrire_erreur(exc)})")
            continue
        empreinte = hashlib.sha256(contenu).hexdigest()
        sources[nom] = empreinte
        entrees.append({"fichier": nom, "sha256": empreinte, "lignes": len(lignes)})
        valides = []
        for numero, ligne in lignes:
            erreurs = verifier_ligne(genre, ligne)
            for champ, motif in erreurs:
                rejets.append({"fichier": nom, "sha256": empreinte, "ligne": numero, "champ": champ,
                               "valeur": "" if champ == "ligne" else ligne[champ], "motif": motif})
            if not erreurs:
                valides.append((numero, ligne))
        lignes_par_nom[nom] = valides
    if rejets:
        motifs.append(f"{len(rejets)} ligne rejetée(s), voir {RAPPORT_REJETS.as_posix()}")
    if motifs:
        return _refuser(sortie, motifs, entrees, rejets)

    sorties = {nom: [] for nom in TABLES}
    par_millesime = {}
    pairs = next(m for g, m in classes.values() if g == "mouvements")
    avant, apres = pairs
    for nom, (genre, millesimes) in sorted(classes.items()):
        if genre == "communes":
            millesime = millesimes[0]
            for numero, x in lignes_par_nom[nom]:
                sorties["commune_cog.csv"].append({
                    "millesime": str(millesime), "code_commune": x["COM"], "code_departement": x["DEP"],
                    "code_region": x["REG"], "type_commune": x["TYPECOM"], "libelle": x["LIBELLE"],
                    "nom_majuscule": x["NCC"], "source_row_number": str(numero), "fichier_source": nom,
                    "sha256_source": sources[nom], **_provenance(x, nom, sources[nom])})
            par_millesime[millesime] = [x for _, x in lignes_par_nom[nom]]
        elif genre == "departements":
            for numero, x in lignes_par_nom[nom]:
                sorties["departement_cog.csv"].append({
                    "millesime": str(millesimes[0]), "code_departement": x["DEP"],
                    "code_region": x["REG"], "libelle": x["LIBELLE"], "nom_majuscule": x["NCC"],
                    "source_row_number": str(numero), "fichier_source": nom, "sha256_source": sources[nom],
                    **_provenance(x, nom, sources[nom])})
        elif genre == "mouvements":
            for numero, x in lignes_par_nom[nom]:
                sorties["mouvement_commune.csv"].append({
                    "date_effet": x["DATE_EFF"], "code_mouvement": x["MOD"],
                    "type_avant": x["TYPECOM_AV"], "code_avant": x["COM_AV"],
                    "libelle_avant": x["LIBELLE_AV"], "type_apres": x["TYPECOM_AP"],
                    "code_apres": x["COM_AP"], "libelle_apres": x["LIBELLE_AP"],
                    "millesime_avant": str(avant), "millesime_apres": str(apres),
                    "source_row_number": str(numero), "fichier_source": nom, "sha256_source": sources[nom],
                    **_provenance(x, nom, sources[nom])})

    for table, lignes in sorties.items():
        identites = [tuple(x[c] for c in CLES[table]) for x in lignes]
        if len(identites) != len(set(identites)):
            motifs.append(f"{table} : doublon de clé {tuple(CLES[table])} : "
                          f"{len(identites) - len(set(identites))}")
    for x in sorties["departement_cog.csv"]:
        pass
    deps_par_millesime = {}
    for x in sorties["departement_cog.csv"]:
        deps_par_millesime.setdefault(x["millesime"], set()).add(x["code_departement"])
    for millesime, deps in deps_par_millesime.items():
        if deps != OCCITANIE:
            motifs.append(f"couverture départements {millesime} incomplète ou excédentaire : "
                          f"manquants {sorted(OCCITANIE - deps)}, en trop {sorted(deps - OCCITANIE)}")
    effectifs = {}
    for millesime, lignes in sorted(par_millesime.items()):
        comptes = Counter(x["DEP"] for x in lignes)
        effectifs[str(millesime)] = dict(sorted(comptes.items()))
        manquants = OCCITANIE - set(comptes)
        if manquants:
            motifs.append(f"couverture communes {millesime} incomplète : départements sans commune "
                          f"{sorted(manquants)}")
        declare = racine.get(f"communes_par_dep_{millesime}")
        if declare is None:
            motifs.append(f"effectif : communes_par_dep_{millesime} absent du manifeste")
        elif declare != dict(comptes):
            motifs.append(f"effectif par département du millésime {millesime} différent du manifeste")

    nom_ecarts = next(n for n, (g, _) in classes.items() if g == "ecarts")
    attendus_ecarts = ecarts_attendus(par_millesime[avant], par_millesime[apres], (avant, apres))
    trouves = [tuple(x[c] for c in ENTETES["ecarts"]) for _, x in lignes_par_nom[nom_ecarts]]
    if len(trouves) != len(set(trouves)) or set(trouves) != attendus_ecarts:
        motifs.append(f"écarts non conformes au recalcul : {len(attendus_ecarts)} attendus, "
                      f"{len(trouves)} trouvés")
    if attendus_ecarts and not sorties["mouvement_commune.csv"]:
        motifs.append("aucune ligne de mouvement alors que des écarts existent")
    if motifs:
        return _refuser(sortie, motifs, entrees, rejets)

    contenus = {}
    for table in TABLES:
        sorties[table].sort(key=lambda x: tuple(x[c] for c in CLES[table]) + (int(x["source_row_number"]),))
        flux = io.StringIO(newline="")
        ecrivain = csv.DictWriter(flux, fieldnames=COLONNES[table], lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(sorties[table])
        contenus[table] = flux.getvalue().encode("utf-8")
    ecarts = Counter(statut for _, statut, *_ in attendus_ecarts)
    contenus[MANIFESTE] = json_stable({
        "lot": "insee_cog",
        "tables": list(TABLES),
        "cles": CLES,
        "colonnes": COLONNES,
        "collecte": {"date_collecte_utc": collecte, "producteur": racine.get("producteur"),
                     "catalogue": racine.get("catalogue"), "licence": racine.get("licence_catalogue"),
                     "mode": racine.get("mode")},
        "entrees": sorted(entrees, key=lambda e: e["fichier"]),
        "sources": dict(sorted(sources.items())),
        "sha256_manifeste_source": hashlib.sha256(octets_manifeste).hexdigest(),
        "sha256_sorties": {t: hashlib.sha256(contenus[t]).hexdigest() for t in TABLES},
        "lignes": {t: len(sorties[t]) for t in TABLES},
        "metriques": {
            "communes": {str(m): len(v) for m, v in sorted(par_millesime.items())},
            "communes_par_departement": effectifs,
            "departements": {m: len(d) for m, d in sorted(deps_par_millesime.items())},
            "mouvements": len(sorties["mouvement_commune.csv"]),
            "mouvements_par_code": dict(sorted(Counter(
                x["code_mouvement"] for x in sorties["mouvement_commune.csv"]).items())),
            "ecarts": dict(sorted(ecarts.items())),
        },
        "hypotheses": HYPOTHESES,
    })
    ecrit = publier_lot(sortie, contenus)
    (sortie / RAPPORT_REJETS).unlink(missing_ok=True)
    return {"statut": "ECRIT" if ecrit else "INCHANGE", "motifs": [], "rejets": 0,
            "lignes": {t: len(sorties[t]) for t in TABLES}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("manifeste", type=Path, help="manifeste du lot COG (clé sorties_sha256)")
    p.add_argument("--zone-brute", type=Path, default=ZONE_PAR_DEFAUT)
    p.add_argument("--source", default=SOURCE_PAR_DEFAUT, help="nom de la source dans la couche brute")
    p.add_argument("--sortie", type=Path, default=SORTIE_PAR_DEFAUT)
    a = p.parse_args(argv)
    try:
        resultat = consolider(a.manifeste, a.sortie, a.zone_brute, a.source)
    except (OSError, ValueError, VerrouPris) as exc:
        print(f"Consolidation interrompue : {decrire_erreur(exc)}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    return 1 if resultat["statut"] == "ECHEC" else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
