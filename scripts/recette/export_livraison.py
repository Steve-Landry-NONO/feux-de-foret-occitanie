"""Export contrôlé d'un arbre Git, sans historique. Aucun fichier autorisé par défaut."""
import argparse
import json
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

DENIED = (
    "scripts/db/reconcile-real-data.sql",
    "scripts/db/reconcile-j1-j2.sql",
)
def git(*args):
    return subprocess.check_output(["git", *args])

def inventory(commit):
    resolved = git("rev-parse", "--verify", commit + "^{commit}").decode().strip()
    if resolved != commit:
        raise ValueError("SHA complet exact obligatoire")
    files = {}
    for raw in git("ls-tree", "-r", "-z", commit).split(b"\0"):
        if not raw:
            continue
        meta, name = raw.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = name.decode("utf-8")
        files[path] = (mode, kind, oid)
    return files

def denied(path):
    p = PurePosixPath(path)
    return (
        path in DENIED or p.is_absolute() or "\\" in path
        or any(part in (".git", "..", "") for part in path.split("/"))
        or path.lower().endswith((".pdf", ".ipynb", ".zip"))
        or path.startswith(("data/", "datasets/public/bdiff", "datasets/private/"))
           and path != "data/.gitignore"
    )

def export(commit, manifest, output):
    if manifest.get("commit") != commit or manifest.get("status") != "REVUE_DIFFUSION_VALIDEE":
        raise ValueError("Manifeste de diffusion validé pour le SHA exact obligatoire")
    if not manifest.get("reviewer") or not manifest.get("evidence"):
        raise ValueError("Référence de revue indépendante obligatoire")
    actual = inventory(commit)
    decisions = {}
    for row in manifest["entries"]:
        path = row["path"]
        if path in decisions or path not in actual:
            raise ValueError("Chemin inconnu ou dupliqué")
        if row["blob"] != actual[path][2] or row["disposition"] not in ("INCLURE", "EXCLURE"):
            raise ValueError("Empreinte ou décision invalide")
        decisions[path] = row["disposition"]
    if set(decisions) != set(actual):
        raise ValueError("Inventaire incomplet : aucune diffusion")
    selected = sorted(p for p, action in decisions.items() if action == "INCLURE")
    if not selected:
        raise ValueError("Aucun fichier autorisé")
    for p in selected:
        if denied(p) or actual[p][0] not in ("100644", "100755") or actual[p][1] != "blob":
            raise ValueError("Chemin interdit ou type non régulier")
    output = Path(output)
    # Mode exclusif : ne jamais écraser une archive existante ; supprimer un export partiel.
    with output.open("xb") as handle:
        try:
            with zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for p in selected:
                    archive.writestr(p, git("cat-file", "blob", actual[p][2]))
        except BaseException:
            handle.close()
            output.unlink()
            raise
    return len(selected)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    count = export(args.commit, json.loads(args.manifest.read_text(encoding="utf-8")), args.output)
    print(f"Export de {count} chemins explicitement autorisés ; aucun historique Git.")

if __name__ == "__main__":
    main()
