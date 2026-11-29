"""Charger des fichiers dans la couche brute, avec journal et idempotence (ticket #15).

Usage :
    python scripts/ingerer_brut.py FICHIER [...] --source NOM [--manifeste manifest.json]

Le script ne télécharge rien et ne modifie pas les fichiers d'entrée. Il copie
chaque fichier à l'identique dans <zone>/<source>/<sha256>/ et ajoute une ligne
à <zone>/_journal/chargements.jsonl. Il ne contrôle pas le contenu métier.

Codes de sortie : 0 conforme ; 1 rejet ou échec ; 2 chargé sans contrôle
d'intégrité (aucun manifeste). Un seul chargement à la fois : pas de verrou.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ZONE_PAR_DEFAUT = Path("data/raw")
NOM_SOURCE = re.compile(r"[a-z0-9][a-z0-9_-]*")


def chemin_journal(zone):
    return Path(zone) / "_journal" / "chargements.jsonl"


def lire_journal(zone):
    """Lignes du journal. Une ligne illisible lève ValueError : rien n'est deviné."""
    chemin = chemin_journal(zone)
    if not chemin.exists():
        return []
    return [json.loads(ligne) for ligne in chemin.read_text(encoding="utf-8").splitlines()]


def ecrire_atomique(destination, contenu):
    """Le fichier final est complet ou absent."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    partiel = destination.with_name(destination.name + ".partiel")
    try:
        partiel.write_bytes(contenu)
        os.replace(partiel, destination)
    finally:
        partiel.unlink(missing_ok=True)


def ingerer(fichier, source, zone, attendu=None, motif_rejet=None):
    """Charge un fichier et renvoie la ligne ajoutée au journal."""
    if not NOM_SOURCE.fullmatch(source):
        raise ValueError(f"Nom de source invalide : {source!r}")
    fichier, zone = Path(fichier), Path(zone)
    historique = lire_journal(zone)
    # Seul le nom du fichier est conservé : aucun chemin personnel dans le journal.
    ligne = {"id_chargement": uuid.uuid4().hex,
             "horodatage_utc": datetime.now(timezone.utc).isoformat(),
             "source": source, "fichier": fichier.name,
             "sha256": None, "octets": None,
             "statut": None, "integrite": "NON_CONTROLEE",
             "motif": None, "chemin_brut": None}
    try:
        contenu = fichier.read_bytes()
        empreinte = hashlib.sha256(contenu).hexdigest()
        ligne.update(sha256=empreinte, octets=len(contenu))
        if attendu:
            ligne["integrite"] = "CONFORME" if attendu == empreinte else "ECHEC"
        if motif_rejet:
            ligne.update(statut="REJETE", motif=motif_rejet)
        elif not contenu:
            ligne.update(statut="REJETE", motif="fichier vide")
        elif ligne["integrite"] == "ECHEC":
            ligne.update(statut="REJETE", motif="empreinte différente de l'empreinte attendue")
        else:
            copier(ligne, contenu, zone, historique)
    except OSError as exc:
        ligne.update(statut="ECHEC", motif=f"{type(exc).__name__} : {exc.strerror or exc}")
    journal = chemin_journal(zone)
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8", newline="\n") as sortie:
        sortie.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return ligne


def copier(ligne, contenu, zone, historique):
    relatif = PurePosixPath(ligne["source"], ligne["sha256"], ligne["fichier"])
    destination = zone / relatif
    if destination.exists():
        if destination.read_bytes() != contenu:
            ligne.update(statut="ECHEC", motif="copie brute altérée ; non écrasée",
                         chemin_brut=str(relatif))
            return
        deja = any(h["statut"] == "CHARGE" and h["chemin_brut"] == str(relatif)
                   for h in historique)
        ligne["statut"] = "DEJA_PRESENT" if deja else "CHARGE"
        if not deja:
            ligne["motif"] = "reprise : copie présente sans ligne de journal"
    else:
        ecrire_atomique(destination, contenu)
        ligne["statut"] = "CHARGE"
    ligne["chemin_brut"] = str(relatif)


def lire_manifeste(chemin):
    """{nom de fichier: sha256 ou None}, au format des manifestes MDF et BDIFF."""
    entrees = json.loads(Path(chemin).read_text(encoding="utf-8"))["extractions"]
    return {PurePosixPath(e["fichier"].replace("\\", "/")).name: e.get("sha256")
            for e in entrees}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("fichiers", nargs="+", type=Path)
    p.add_argument("--source", required=True, help="ex. meteo_des_forets, bdiff")
    p.add_argument("--manifeste", type=Path, help="manifeste contenant les empreintes attendues")
    p.add_argument("--zone", type=Path, default=ZONE_PAR_DEFAUT)
    a = p.parse_args(argv)
    try:
        manifeste = None if a.manifeste is None else lire_manifeste(a.manifeste)
        resultats = []
        for fichier in a.fichiers:
            attendu = motif = None
            if manifeste is not None:
                attendu = manifeste.get(fichier.name)
                if not attendu:
                    motif = "aucune empreinte pour ce fichier dans le manifeste"
            resultats.append(ingerer(fichier, a.source, a.zone, attendu, motif))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Chargement interrompu : {type(exc).__name__} : {exc}", file=sys.stderr)
        return 1
    print(json.dumps(resultats, ensure_ascii=False, indent=2))
    if any(r["statut"] in ("REJETE", "ECHEC") for r in resultats):
        return 1
    return 2 if any(r["integrite"] == "NON_CONTROLEE" for r in resultats) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
