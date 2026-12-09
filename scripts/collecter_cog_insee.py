#!/usr/bin/env python3
"""Préparer les tables territoriales d’Occitanie depuis les CSV officiels INSEE."""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import tempfile
import urllib.request
import zipfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

DEFAULT_OUTPUT = Path("datasets/public/insee_cog_2025")
FAILURE_REPORT = Path("docs/resultats/diagnostic_insee_v0.md")
EXPECTED_NATIONAL = {"v_commune_2024.csv": 34935, "v_commune_2025.csv": 34875, "v_departement_2025.csv": 101}
SOURCES = ("v_commune_2024.csv", "v_commune_2025.csv", "v_departement_2025.csv")
DEPARTEMENTS = set("09 11 12 30 31 32 34 46 48 65 66 81 82".split())
CATALOGUE = "https://www.data.gouv.fr/datasets/code-officiel-geographique-1"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_archives(directory):
    metadata = []
    files = {}
    for year, page, name in (
        (2024, "7766585", "v_commune_2024.csv"),
        (2025, "8377162", "cog_ensemble_2025_csv.zip"),
    ):
        url = f"https://www.insee.fr/fr/statistiques/fichier/{page}/{name}"
        final_url = None
        if directory:
            raw = (directory / name).read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=120) as response:
                raw = response.read()
                final_url = response.url
        if year == 2025:
            with zipfile.ZipFile(io.BytesIO(raw)) as bundle:
                if bundle.testzip() is not None:
                    raise ValueError(f"Archive corrompue : {name}")
                for member in (*SOURCES[1:], "v_mvt_commune_2025.csv"):
                    files[member] = bundle.read(member)
        else:
            files[name] = raw
        metadata.append({"fichier": name, "url": url, "url_finale_observee": final_url,
                         "millesime": year, "octets": len(raw), "sha256": sha256(raw)})
    return files, metadata


def read_rows(name, raw, fields):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if (not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames))
            or not set(fields) <= set(reader.fieldnames)):
        raise ValueError(f"Colonnes attendues absentes dans {name}")
    rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Ligne CSV mal formée dans {name}")
    return rows, reader.fieldnames


def read_source(name, raw, key, fields):
    rows, columns = read_rows(name, raw, fields)
    is_commune = key == "COM"
    base = [row for row in rows if not is_commune or row["TYPECOM"] == "COM"]
    if len(base) != EXPECTED_NATIONAL[name] or len({row[key] for row in base}) != len(base):
        raise ValueError(f"Effectif national ou unicité inattendu dans {name}")
    subset = sorted((row for row in base if row["REG"] == "76"), key=lambda row: row[key])
    if {row["DEP"] for row in subset} != DEPARTEMENTS:
        raise ValueError(f"Couverture régionale incohérente dans {name}")
    pattern = r"\d{5}" if is_commune else r"\d{2}"
    if any(not re.fullmatch(pattern, row[key]) or not row[key].startswith(row["DEP"]) or not row["LIBELLE"] for row in subset):
        raise ValueError(f"Code ou libellé invalide dans {name}")
    meta = {
        "fichier": name,
        "millesime": int(name[-8:-4]), "sha256": sha256(raw), "octets": len(raw),
        "lignes_nationales": len(rows), "lignes_nationales_apres_filtre_type": len(base),
        "colonnes": columns, "lignes_occitanie": len(subset),
        "filtre": "REG=76 et TYPECOM=COM" if is_commune else "REG=76",
    }
    return subset, meta


def csv_output(fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrees", type=Path, help="Dossier des fichiers officiels déjà téléchargés")
    parser.add_argument("--sortie", type=Path, default=DEFAULT_OUTPUT,
                        help=f"Dossier des sorties (défaut : {DEFAULT_OUTPUT})")
    parser.add_argument("--date-collecte-utc", help="Date UTC constatée pour les fichiers locaux")
    args = parser.parse_args(argv)
    if args.entrees and not args.date_collecte_utc:
        parser.error("--entrees requiert --date-collecte-utc")
    try:
        collect(args.entrees, args.sortie, args.date_collecte_utc)
    except (OSError, ValueError, csv.Error, KeyError, zipfile.BadZipFile) as exc:
        if args.entrees is None and args.sortie == DEFAULT_OUTPUT:
            FAILURE_REPORT.parent.mkdir(parents=True, exist_ok=True)
            FAILURE_REPORT.write_text(
                "# Collecte INSEE COG 2024–2025 — échec\n\n"
                "Les sorties existantes ne constituent pas une preuve de cette collecte.\n\n"
                f"{type(exc).__name__} — {exc}\n", encoding="utf-8")
        parser.exit(1, f"Collecte INSEE interrompue : {exc}\n")


def select_movements(rows, old, new):
    selected = []
    seen = set()
    for row in rows:
        try:
            effective = date.fromisoformat(row["DATE_EFF"])
            if effective.isoformat() != row["DATE_EFF"]:
                raise ValueError("Format non canonique")
        except ValueError as exc:
            raise ValueError(f"Date de mouvement invalide : {row['DATE_EFF']!r}") from exc
        identity = tuple(row[field] for field in ("DATE_EFF", "MOD", "TYPECOM_AV", "COM_AV", "TYPECOM_AP", "COM_AP"))
        if identity in seen:
            raise ValueError(f"Mouvement en double : {identity}")
        seen.add(identity)
        if (date(2024, 1, 1) < effective <= date(2025, 1, 1)
                and (row["COM_AV"] in old or row["COM_AP"] in new)
                and (row["TYPECOM_AV"] == "COM" or row["TYPECOM_AP"] == "COM")):
            selected.append(row)
    return selected


def verify_outputs(directory, expected):
    for name, digest in expected.items():
        if sha256((directory / name).read_bytes()) != digest:
            raise ValueError(f"Empreinte de sortie incorrecte : {name}")


def publish_batch(output, files, manifest, *, digests=lambda document: document["sorties_sha256"]):
    output.parent.mkdir(parents=True, exist_ok=True)
    backup = output.with_name(f".{output.name}.previous")
    if backup.exists():
        if output.exists():
            published = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            if set(digests(published)) != set(files):
                raise ValueError("Lot en place incomplet ; sauvegarde conservée")
            verify_outputs(output, digests(published))
            shutil.rmtree(backup)
        else:
            backup.rename(output)

    expected_names = {*files, "manifest.json"}
    if output.exists() and any(path.name not in expected_names for path in output.iterdir()):
        raise ValueError("Le dossier de sortie contient des fichiers hors lot")

    with tempfile.TemporaryDirectory(prefix=f".{output.name}.", dir=output.parent) as temp:
        staging = Path(temp) / "lot"
        staging.mkdir()
        for name, data in files.items():
            (staging / name).write_bytes(data)
        (staging / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        staged_manifest = json.loads((staging / "manifest.json").read_text(encoding="utf-8"))
        if staged_manifest != manifest or set(digests(staged_manifest)) != set(files):
            raise ValueError("Manifeste du lot préparé incohérent")
        verify_outputs(staging, digests(staged_manifest))
        had_output = output.exists()
        if had_output:
            output.rename(backup)
        try:
            staging.rename(output)
        except OSError:
            if had_output:
                backup.rename(output)
            raise
        if had_output:
            shutil.rmtree(backup)


def collect(inputs, output, collected_at):
    commune_fields = ["COM", "DEP", "REG", "TYPECOM", "LIBELLE", "NCC"]
    dep_fields = ["DEP", "REG", "LIBELLE", "NCC"]
    archives, archive_metadata = load_archives(inputs)
    tables, metadata = {}, []
    for name in SOURCES:
        key, fields = ("COM", commune_fields) if name.startswith("v_commune") else ("DEP", dep_fields)
        tables[name], meta = read_source(name, archives[name], key, fields)
        metadata.append(meta)
    c24, c25, dep25 = tables.values()
    old = {row["COM"]: row for row in c24}
    new = {row["COM"]: row for row in c25}
    common = old.keys() & new.keys()
    changes = []
    for code in sorted(old.keys() | new.keys()):
        before, after = old.get(code), new.get(code)
        if before is None or after is None or (before["DEP"], before["LIBELLE"]) != (after["DEP"], after["LIBELLE"]):
            changes.append({
                "COM": code,
                "statut": "apparu" if before is None else "disparu" if after is None else "attribut_modifie",
                "libelle_2024": before["LIBELLE"] if before else "",
                "libelle_2025": after["LIBELLE"] if after else "",
                "dep_2024": before["DEP"] if before else "",
                "dep_2025": after["DEP"] if after else "",
            })
    movement_bytes = archives["v_mvt_commune_2025.csv"]
    movement_fields = ["DATE_EFF", "MOD", "TYPECOM_AV", "COM_AV", "LIBELLE_AV",
                       "TYPECOM_AP", "COM_AP", "LIBELLE_AP"]
    movement_rows, _ = read_rows("v_mvt_commune_2025.csv", movement_bytes, movement_fields)
    if not movement_rows:
        raise ValueError("Table des mouvements vide")
    movements = select_movements(movement_rows, old, new)
    outputs = {
        "occitanie_communes_2024.csv": csv_output(commune_fields, c24),
        "occitanie_communes_2025.csv": csv_output(commune_fields, c25),
        "occitanie_departements_2025.csv": csv_output(dep_fields, dep25),
        "mouvements_communes_2024_2025.csv": csv_output(movement_fields, movements),
        "ecarts_communes_2024_2025.csv": csv_output(
            ["COM", "statut", "libelle_2024", "libelle_2025", "dep_2024", "dep_2025"], changes),
    }
    manifest = {
        "producteur": "Insee", "catalogue": CATALOGUE,
        "licence_catalogue": "Licence Ouverte (fr-lo)",
        "date_collecte_utc": collected_at or datetime.now(timezone.utc).isoformat(),
        "mode": "Fichiers officiels locaux" if inputs else "HTTPS",
        "archives": archive_metadata,
        "mouvements": {"fichier": "v_mvt_commune_2025.csv", "sha256": sha256(movement_bytes),
                       "lignes_nationales": len(movement_rows), "lignes_retenues": len(movements)},
        "sources": metadata, "codes_communs": len(common),
        "ecarts": dict(Counter(row["statut"] for row in changes)),
        "communes_par_dep_2024": dict(sorted(Counter(row["DEP"] for row in c24).items())),
        "communes_par_dep_2025": dict(sorted(Counter(row["DEP"] for row in c25).items())),
        "sorties_sha256": {name: sha256(data) for name, data in outputs.items()},
    }
    publish_batch(output, outputs, manifest)


if __name__ == "__main__":
    main()
