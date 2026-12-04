"""Normaliser les archives Météo des forêts en table Staging de prévisions (tickets #38, #15).

Usage :
    python scripts/consolider_meteo.py FICHIER.csv.gz [...] [--zone-brute data/raw]
                                       [--manifeste MANIFESTE_COLLECTE.json]
                                       [--sortie data/processed/meteo]

Entrée : copies de la couche brute (voir ingerer_brut.py). Chacune doit être
promouvable : dans <zone-brute>/<source>/<sha256>/, d'empreinte conforme à son
dossier, et chargée avec une intégrité CONFORME. Une entrée NON_CONTROLEE est refusée.

Sortie, au grain historique (une ligne par département × horodatage de référence UTC
× échéance ; plusieurs versions de prévision d'un même jour de validité coexistent) :
    prevision_meteo.csv            table normalisée, date d'origine et extraction conservées
    prevision_meteo.manifest.json  lignage (empreintes), clé, métriques et lacunes du lot
    _rejets/dernier_rejet.json     rejets du dernier lot refusé (supprimé après un lot valide)

Portes, toutes bloquantes : promotion ; structure (en-tête, lignes complètes, lot non
vide) ; contrôles MDF ; validité de chaque ligne (date avec fuseau, code département
métropolitain, niveau présent de 1 à 4) ; couverture (au sein d'un fichier, chaque
département a les mêmes dates) ; unicité de l'identité de prévision. Une lacune
calendaire entre deux dates n'est pas bloquante (la saison est discontinue) : elle est
listée dans le manifeste et jamais comblée. Une valeur absente n'est jamais convertie en
zéro : elle est rejetée.

Publication groupée : table et manifeste sont préparés (.nouveau), vérifiés, la version
en place est sauvegardée (.precedent), puis les deux fichiers sont remplacés ; au
moindre échec la version précédente est restaurée. Un arrêt brutal est réparé au
lancement suivant. Un verrou <sortie>/.verrou couvre toute l'exécution.

Dates : date_reference est la date UTC de l'horodatage ; l'horodatage UTC est conservé.
Codes de sortie : 0 écrit ou inchangé ; 1 refus ou échec.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import sys
import zlib
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/consolider_meteo.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.controler_qualite_mdf import controler, statut  # noqa: E402
from scripts.ingerer_brut import (ZONE_PAR_DEFAUT, VerrouPris, controler_promotion,  # noqa: E402
                                  decrire_erreur, ecrire_atomique, lire_json, verrou_dossier)

SORTIE_PAR_DEFAUT = Path("data/processed/meteo")
RAPPORT_REJETS = Path("_rejets") / "dernier_rejet.json"
TABLE = "prevision_meteo.csv"
MANIFESTE = "prevision_meteo.manifest.json"
COLONNES = ["departement", "num_dep_source", "source_row_number", "date_source", "date_reference",
            "horodatage_reference_utc", "echeance", "date_validite_calculee", "niveau", "source_year",
            "fichier_source", "sha256_source", "source_payload", "payload_sha256"]
COLONNES_REQUISES = ("date", "num_dep", "niveau_j1", "niveau_j2")
CLE = ["departement", "horodatage_reference_utc", "echeance"]
HYPOTHESES = [
    "num_dep_source : code département tel que lu dans l'archive (zéros initiaux éventuellement absents) ; "
    "departement : code normalisé sur 2 caractères",
    "source_row_number : numéro de ligne dans l'archive décompressée (en-tête = ligne 1), stable pour une "
    "archive donnée et identique pour les deux échéances J+1/J+2 d'une même ligne source",
    "source_year : millésime de l'archive, lu dans le manifeste de collecte (annee_archive), jamais deviné ; "
    "vide si aucun manifeste n'est fourni",
    "source_payload : JSON canonique (clés triées, séparateurs compacts, UTF-8) des colonnes d'origine de la "
    "ligne source, plus fichier_source et sha256_source ; payload_sha256 en est le SHA-256",
    "Périmètre : le Staging reste national ; le premier chargement SQL est filtré explicitement sur les 13 "
    "départements d'Occitanie (perimetre_sql du manifeste)",
    "date_source : valeur d'origine de la colonne date, conservée telle quelle",
    "horodatage_reference_utc : horodatage de la colonne date converti en UTC, conservé",
    "date_reference : date UTC de cet horodatage, supposée être la date de référence "
    "Météo-France (MDF-10 non confirmé)",
    "Convention de date civile : la date civile métier est celle d'Europe/Paris (UTC+1 ou UTC+2) ; "
    "elle peut différer de la date UTC pour un horodatage à partir de 22 h UTC, compté dans "
    "metriques.horodatages_apres_22h_utc ; aucune conversion n'est appliquée",
    "date_validite_calculee = date_reference + 1 jour pour J+1, + 2 jours pour J+2",
    "Grain historique : plusieurs versions de prévision d'un même jour de validité sont conservées ; "
    "la règle de sélection de la version utilisée par les KPI n'est pas définie ici",
    "Départements hors Occitanie conservés au grain natif ; les contrôles MDF portent sur l'Occitanie",
    "Un niveau absent ou hors domaine 1 à 4 est rejeté, jamais converti en zéro",
    "Une lacune calendaire est une période non couverte par les archives, jamais un zéro",
]
ERREURS_LECTURE = (OSError, EOFError, ValueError, KeyError, IndexError, TypeError, zlib.error, csv.Error)
NIVEAUX = ("1", "2", "3", "4")
DEPARTEMENTS = {f"{n:02d}" for n in range(1, 96) if n != 20} | {"2A", "2B"}  # 96 départements métropolitains
OCCITANIE = "09 11 12 30 31 32 34 46 48 65 66 81 82".split()  # périmètre du premier chargement SQL
ANNEE = re.compile(r"[0-9]{4}")
EMPREINTE_HEX = re.compile(r"[0-9a-f]{64}")


def motifs_bloquants(r):
    """Règles MDF bloquantes en échec, d'après le rapport de controler_qualite_mdf."""
    regles = [
        (r["MDF-01_colonnes_manquantes"], "MDF-01 colonnes manquantes"),
        (r["lignes_occitanie"] == 0, "MDF-06 aucune ligne pour l'Occitanie"),
        (r["MDF-03_dates_invalides"], "MDF-03 dates invalides"),
        (r["MDF-04_doublons_dep_jour"], "MDF-04 doublons département × jour"),
        (r["MDF-05_niveau_j1_vides"] or r["MDF-05_niveau_j2_vides"], "MDF-05 niveau vide"),
        (r["MDF-05_niveau_j1_hors_domaine"] or r["MDF-05_niveau_j2_hors_domaine"],
         "MDF-05 niveau hors domaine 1 à 4"),
    ]
    return [texte for condition, texte in regles if condition]


def payload_canonique(valeurs):
    """JSON canonique d'un objet de texte : clés triées, séparateurs compacts, UTF-8 non échappé.

    Fonction unique de l'identité de contenu : le chargeur la réutilise pour vérifier le CSV.
    """
    return json.dumps(valeurs, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def empreinte_payload(payload):
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def lire_manifeste_collecte(chemin):
    """{sha256: informations de collecte} d'après un manifeste MDF (format « extractions »).

    Une année absente ou qui n'est pas de 4 chiffres, une empreinte invalide ou répétée, un JSON
    illisible ou à clé répétée lèvent ValueError (rien n'est deviné).
    """
    try:
        racine = lire_json(Path(chemin).read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise ValueError("manifeste illisible : JSON invalide") from None
    if not isinstance(racine, dict) or not isinstance(racine.get("extractions"), list):
        raise ValueError("manifeste : liste « extractions » attendue")
    resultat = {}
    for entree in racine["extractions"]:
        if not isinstance(entree, dict):
            raise ValueError("manifeste : chaque extraction doit être un objet")
        empreinte = entree.get("sha256")
        annee = entree.get("annee_archive")
        if not isinstance(empreinte, str) or not EMPREINTE_HEX.fullmatch(empreinte):
            raise ValueError("manifeste : empreinte sha256 invalide")
        if empreinte in resultat:
            raise ValueError(f"manifeste ambigu : empreinte répétée {empreinte[:12]}")
        if not isinstance(annee, str) or not ANNEE.fullmatch(annee):
            raise ValueError(f"manifeste : annee_archive invalide ({annee!r}) pour {empreinte[:12]}")
        resultat[empreinte] = {
            "source_year": int(annee),
            "date_collecte_utc": entree.get("date_collecte_utc"),
            "source_uri": entree.get("url_ressource_stable"),
            "identifiant_ressource": entree.get("identifiant_ressource"),
            "licence": entree.get("licence_catalogue"),
        }
    return resultat


def lire_archive(chemin):
    """(empreinte, lignes de prévision, rejets, lignes source) d'une archive brute.

    Une erreur de structure (archive vide, en-tête invalide, CSV illisible, aucune ligne
    de données) lève ValueError. Chaque ligne source invalide est listée dans les rejets,
    sans arrêter la lecture, pour que le rapport soit complet.
    """
    contenu = Path(chemin).read_bytes()
    empreinte = hashlib.sha256(contenu).hexdigest()
    nom = Path(chemin).name
    texte = gzip.decompress(contenu).decode("utf-8-sig")
    if not texte.strip():
        raise ValueError("archive vide")
    entete = texte.splitlines()[0]
    sep = ";" if entete.count(";") > entete.count(",") else ","
    lecteur = csv.DictReader(io.StringIO(texte, newline=""), delimiter=sep, strict=True)
    colonnes = lecteur.fieldnames or []
    if len(colonnes) != len(set(colonnes)):
        raise ValueError("en-tête invalide : colonnes dupliquées")
    manquantes = [c for c in COLONNES_REQUISES if c not in colonnes]
    if manquantes:
        raise ValueError("en-tête invalide : colonnes manquantes " + ", ".join(manquantes))
    lignes, rejets, nb_source = [], [], 0
    for ligne in lecteur:
        nb_source += 1
        numero = lecteur.line_num
        if None in ligne or None in ligne.values():
            rejets.append({"fichier": nom, "sha256": empreinte, "ligne": numero, "departement": "",
                           "champ": "ligne", "valeur": "",
                           "motif": "nombre de colonnes différent de l'en-tête"})
            continue
        departement = ligne["num_dep"].strip()
        departement = departement.zfill(2) if departement.isdigit() else departement.upper()
        brut = ligne["date"]

        def rejeter(champ, valeur, motif, numero=numero, departement=departement):
            rejets.append({"fichier": nom, "sha256": empreinte, "ligne": numero,
                           "departement": departement, "champ": champ, "valeur": valeur,
                           "motif": motif})
        if departement not in DEPARTEMENTS:
            rejeter("num_dep", ligne["num_dep"], "code département invalide")
        try:
            instant = datetime.fromisoformat(brut.strip().replace("Z", "+00:00"))
            if instant.tzinfo is None:
                raise ValueError("fuseau absent")
            instant = instant.astimezone(timezone.utc)
        except (ValueError, AttributeError):
            rejeter("date", brut, "date absente, illisible ou sans fuseau")
            instant = None
        niveaux = {}
        for echeance in (1, 2):
            champ = f"niveau_j{echeance}"
            valeur = ligne[champ].strip()
            if valeur == "":
                rejeter(champ, "", "niveau absent : jamais converti en zéro")
            elif valeur not in NIVEAUX:
                rejeter(champ, valeur, "niveau hors domaine 1 à 4")
            niveaux[echeance] = valeur
        if (instant is None or departement not in DEPARTEMENTS
                or any(v not in NIVEAUX for v in niveaux.values())):
            continue
        payload = payload_canonique({**ligne, "fichier_source": nom, "sha256_source": empreinte})
        for echeance in (1, 2):
            lignes.append({
                "departement": departement,
                "num_dep_source": ligne["num_dep"],
                "source_row_number": str(numero),
                "date_source": brut,
                "date_reference": instant.date().isoformat(),
                "horodatage_reference_utc": instant.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "echeance": f"J+{echeance}",
                "date_validite_calculee": (instant.date() + timedelta(days=echeance)).isoformat(),
                "niveau": niveaux[echeance],
                "source_year": "",
                "fichier_source": nom,
                "sha256_source": empreinte,
                "source_payload": payload,
                "payload_sha256": empreinte_payload(payload),
            })
    if nb_source == 0:
        raise ValueError("aucune ligne de données")
    return empreinte, lignes, rejets, nb_source


def couverture_incomplete(lignes):
    """{département: nombre de dates manquantes} : au sein d'un fichier, chaque département
    doit avoir les mêmes dates de référence que l'ensemble des départements."""
    par_departement = defaultdict(set)
    for x in lignes:
        if x["echeance"] == "J+1":
            par_departement[x["departement"]].add(x["date_reference"])
    toutes = set().union(*par_departement.values()) if par_departement else set()
    return {d: len(toutes - dates) for d, dates in sorted(par_departement.items()) if toutes - dates}


def periodes_et_lacunes(dates):
    """Périodes continues de dates et lacunes (jours absents entre deux périodes)."""
    jours = sorted({date.fromisoformat(d) for d in dates})
    periodes, lacunes = [], []
    for jour in jours:
        if periodes and (jour - periodes[-1][1]).days == 1:
            periodes[-1][1] = jour
        else:
            if periodes:
                lacunes.append({"du": (periodes[-1][1] + timedelta(days=1)).isoformat(),
                                "au": (jour - timedelta(days=1)).isoformat(),
                                "jours": (jour - periodes[-1][1]).days - 1})
            periodes.append([jour, jour])
    return ([{"du": a.isoformat(), "au": b.isoformat()} for a, b in periodes], lacunes)


def metriques(lignes, lignes_source):
    periodes, lacunes = periodes_et_lacunes({x["date_reference"] for x in lignes})
    sources = [x for x in lignes if x["echeance"] == "J+1"]
    heures = Counter(int(x["horodatage_reference_utc"][11:13]) for x in sources)
    versions = Counter((x["departement"], x["date_validite_calculee"], x["echeance"]) for x in lignes)
    dates = [p["du"] for p in periodes] + [p["au"] for p in periodes]
    return {
        "lignes_source": lignes_source,
        "lignes_sortie": len(lignes),
        "departements": len({x["departement"] for x in lignes}),
        "date_reference_min": min(dates) if dates else None,
        "date_reference_max": max(dates) if dates else None,
        "periodes_couvertes": periodes,
        "lacunes_calendaires": lacunes,
        "heures_utc": {str(h): n for h, n in sorted(heures.items())},
        "horodatages_apres_22h_utc": sum(n for h, n in heures.items() if h >= 22),
        "jours_de_validite_a_versions_multiples": sum(1 for n in versions.values() if n > 1),
        "niveaux": {e: {n: sum(1 for x in lignes if x["echeance"] == e and x["niveau"] == n)
                        for n in NIVEAUX} for e in ("J+1", "J+2")},
    }


def json_stable(objet):
    return json.dumps(objet, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


def ecrire_si_different(cible, contenu):
    if cible.exists() and cible.read_bytes() == contenu:
        return False
    ecrire_atomique(cible, contenu)
    return True


def lot_coherent(sortie):
    """Vrai si la table et le manifeste en place se correspondent (empreinte de la table)."""
    try:
        table = (sortie / TABLE).read_bytes()
        manifeste = json.loads((sortie / MANIFESTE).read_text(encoding="utf-8"))
        return manifeste.get("sha256_sortie") == hashlib.sha256(table).hexdigest()
    except (OSError, ValueError, AttributeError):
        return False


def recuperer_lot(sortie):
    """Répare l'état laissé par un arrêt brutal pendant une publication.

    Lot en place cohérent : les sauvegardes sont périmées et supprimées. Lot en place
    incohérent : les deux sauvegardes sont restaurées. Lot incohérent avec une sauvegarde
    incomplète : rien n'est deviné (ValueError, intervention manuelle).
    """
    if not sortie.exists():
        return
    for reste in sortie.glob("*.nouveau"):
        reste.unlink()
    sauvegardes = {nom: sortie / (nom + ".precedent") for nom in (TABLE, MANIFESTE)}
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


def publier_lot(sortie, contenus):
    """Publie table et manifeste ensemble ; renvoie False si le lot en place est identique.

    Préparer (.nouveau) et vérifier, sauvegarder (.precedent), remplacer, puis nettoyer.
    Au moindre échec, la version précédente est restaurée et l'erreur remonte.
    """
    if all((sortie / nom).exists() and (sortie / nom).read_bytes() == contenu
           for nom, contenu in contenus.items()):
        return False
    sortie.mkdir(parents=True, exist_ok=True)
    nouveaux = {nom: sortie / (nom + ".nouveau") for nom in contenus}
    sauvegardes = {nom: sortie / (nom + ".precedent") for nom in contenus}
    existants = [nom for nom in contenus if (sortie / nom).exists()]
    try:
        for nom, contenu in contenus.items():
            nouveaux[nom].write_bytes(contenu)
        if any(nouveaux[nom].read_bytes() != contenu for nom, contenu in contenus.items()):
            raise ValueError("lot préparé incohérent")
        for nom in existants:
            shutil.copy2(sortie / nom, sauvegardes[nom])
        try:
            for nom in contenus:  # la table d'abord, puis le manifeste
                os.replace(nouveaux[nom], sortie / nom)
        except BaseException:
            for nom in contenus:
                if sauvegardes[nom].exists():
                    os.replace(sauvegardes[nom], sortie / nom)
                else:
                    (sortie / nom).unlink(missing_ok=True)
            raise
        for nom in existants:
            sauvegardes[nom].unlink(missing_ok=True)
    finally:
        for chemin in nouveaux.values():
            chemin.unlink(missing_ok=True)
    return True


def consolider(fichiers, sortie, zone_brute=ZONE_PAR_DEFAUT, manifeste=None):
    """Normalise les archives ; renvoie {statut, motifs, rejets, lignes_sortie}.

    Le verrou <sortie>/.verrou est tenu de la lecture à la publication complète
    (table, manifeste, rapport de rejets) : deux exécutions ne se mélangent pas.
    Verrou déjà pris : VerrouPris, rien n'est écrit.
    """
    with verrou_dossier(sortie):
        return _consolider(fichiers, Path(sortie), zone_brute, manifeste)


def _consolider(fichiers, sortie, zone_brute, manifeste=None):
    recuperer_lot(sortie)
    motifs, entrees, controles, toutes, rejets, lignes_source = [], [], [], [], [], 0
    collecte = None
    if manifeste is not None:
        try:
            collecte = lire_manifeste_collecte(manifeste)
        except (OSError, ValueError, UnicodeDecodeError) as exc:
            motifs.append(f"manifeste de collecte invalide ({decrire_erreur(exc)})")
    if not fichiers:
        motifs.append("aucun fichier à consolider : un lot vide n'est pas publié")
    for chemin in fichiers:
        nom = Path(chemin).name
        try:
            controler_promotion(chemin, zone_brute)
            empreinte, lignes, rejets_fichier, nb_source = lire_archive(chemin)
            rapport = controler(chemin, None)
            motifs += [f"{nom} : {m}" for m in motifs_bloquants(rapport)]
        except ERREURS_LECTURE as exc:
            motifs.append(f"{nom} : refus ou lecture impossible ({decrire_erreur(exc)})")
            continue
        if not rejets_fichier:
            manquants = couverture_incomplete(lignes)
            if manquants:
                detail = ", ".join(f"{d} ({n} date(s))" for d, n in list(manquants.items())[:10])
                motifs.append(f"{nom} : couverture incomplète, départements sans toutes les dates "
                              f"du fichier : {detail}")
        rejets += rejets_fichier
        lignes_source += nb_source
        controles.append({"fichier": nom, "statut": statut(rapport)})
        entree = {"fichier": nom, "sha256": empreinte, "lignes": nb_source}
        if manifeste is not None and collecte is not None:
            info = collecte.get(empreinte)
            if info is None:
                motifs.append(f"{nom} : archive absente du manifeste de collecte")
            else:
                entree.update(info)
                for x in lignes:
                    x["source_year"] = str(info["source_year"])
        entrees.append(entree)
        toutes += lignes
    if rejets:
        motifs.append(f"{len(rejets)} ligne(s) source rejetée(s), voir {RAPPORT_REJETS.as_posix()}")
    identites = [tuple(x[c] for c in CLE) for x in toutes]
    if len(identites) != len(set(identites)):
        motifs.append(f"doublon d'identité de prévision {tuple(CLE)} : "
                      f"{len(identites) - len(set(identites))}")
    rapport_rejets = sortie / RAPPORT_REJETS
    if motifs:
        # Seul le rapport de rejets est écrit : le dernier lot valide n'est pas touché.
        ecrire_si_different(rapport_rejets, json_stable({
            "statut": "ECHEC",
            "motifs": sorted(motifs),
            "entrees": sorted(entrees, key=lambda e: (e["fichier"], e["sha256"])),
            "rejets": sorted(rejets, key=lambda r: (r["fichier"], r["ligne"], r["champ"])),
        }))
        return {"statut": "ECHEC", "motifs": motifs, "rejets": len(rejets), "lignes_sortie": None}

    toutes.sort(key=lambda x: (x["departement"], x["date_validite_calculee"], x["echeance"],
                               x["horodatage_reference_utc"]))
    flux = io.StringIO(newline="")
    ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
    ecrivain.writeheader()
    ecrivain.writerows(toutes)
    table = flux.getvalue().encode("utf-8")
    manifeste = json_stable({
        "table": "prevision_meteo",
        "grain": "département × horodatage de référence UTC × échéance (date de validité calculée)",
        "cle": CLE,
        "colonnes": COLONNES,
        "entrees": sorted(entrees, key=lambda e: (e["fichier"], e["sha256"])),
        "controles": sorted(controles, key=lambda c: c["fichier"]),
        "lignes_sortie": len(toutes),
        "sha256_sortie": hashlib.sha256(table).hexdigest(),
        "perimetre_sql": {
            "departements": OCCITANIE,
            "regle": "premier chargement SQL : filtre explicite sur ces départements ; "
                     "le Staging reste national",
            "lignes_dans_le_perimetre": sum(1 for x in toutes if x["departement"] in OCCITANIE),
            "lignes_hors_perimetre": sum(1 for x in toutes if x["departement"] not in OCCITANIE),
        },
        "metriques": metriques(toutes, lignes_source),
        "hypotheses": HYPOTHESES,
    })
    ecrit = publier_lot(sortie, {TABLE: table, MANIFESTE: manifeste})
    rapport_rejets.unlink(missing_ok=True)
    return {"statut": "ECRIT" if ecrit else "INCHANGE", "motifs": [], "rejets": 0,
            "lignes_sortie": len(toutes)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("fichiers", nargs="+", type=Path)
    p.add_argument("--zone-brute", type=Path, default=ZONE_PAR_DEFAUT,
                   help="couche brute dont les entrées doivent être promouvables")
    p.add_argument("--sortie", type=Path, default=SORTIE_PAR_DEFAUT)
    p.add_argument("--manifeste", type=Path,
                   help="manifeste de collecte MDF (source_year, date de collecte, URI) ; "
                        "sans lui, source_year reste vide et le chargement SQL est refusé")
    a = p.parse_args(argv)
    try:
        resultat = consolider(a.fichiers, a.sortie, a.zone_brute, a.manifeste)
    except (OSError, ValueError, VerrouPris) as exc:
        print(f"Consolidation interrompue : {decrire_erreur(exc)}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    return 1 if resultat["statut"] == "ECHEC" else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
