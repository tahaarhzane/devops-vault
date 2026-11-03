#!/usr/bin/env python3
"""Double vérification des faits : chaque citation d'une fiche existe-t-elle mot pour mot dans sa source ?

    python3 _outils/check-sources.py                        # toutes les fiches de _suivi/verifications/
    python3 _outils/check-sources.py _suivi/verifications/kubernetes-objets-api.md

Une fiche de vérification accompagne chaque note. Elle contient un bloc ```yaml de la forme :

    note: Kubernetes/objets-api.md
    verifications:
      - affirmation: "ce que dit la note, résumé"
        source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/...
        citation: "phrase copiée telle quelle depuis la source"
      - affirmation: "fait vérifiable seulement à la main (page non téléchargeable)"
        source: https://learn.microsoft.com/...
        manuel: "comment et quand cela a été vérifié"

Le script télécharge chaque source (cache : ~/.cache/devops-vault-sources) et vérifie que la
citation y figure, espaces et retours à la ligne normalisés. Une citation introuvable est une
erreur : soit elle a été mal recopiée, soit la documentation a changé et la note doit être
revue. Les entrées « manuel » sont listées sans être testées.
"""
import hashlib
import pathlib
import re
import sys
import urllib.error
import urllib.request

import yaml

CACHE = pathlib.Path.home() / ".cache" / "devops-vault-sources"


def normalise(text: str) -> str:
    text = text.replace(" ", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip()


def fetch(url: str) -> str | None:
    CACHE.mkdir(parents=True, exist_ok=True)
    local = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".txt")
    if not local.exists():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "devops-vault-check-sources"})
            with urllib.request.urlopen(req, timeout=30) as r:
                local.write_bytes(r.read())
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"    ? source injoignable ({e}) : {url}")
            return None
    return local.read_text(encoding="utf-8", errors="replace")


def check(fiche: pathlib.Path, vault: pathlib.Path) -> int:
    text = fiche.read_text(encoding="utf-8")
    blocks = re.findall(r"```yaml\n(.*?)```", text, re.S)
    if not blocks:
        print(f"  ✗ aucun bloc yaml dans {fiche.name}")
        return 1
    data = yaml.safe_load(blocks[0])
    errors = 0
    note = vault / data.get("note", "")
    if not note.is_file():
        print(f"  ✗ note introuvable : {data.get('note')}")
        errors += 1
    tested = manual = 0
    for i, v in enumerate(data.get("verifications", []), 1):
        if "manuel" in v:
            manual += 1
            continue
        source = fetch(v["source"])
        if source is None:
            errors += 1
            continue
        tested += 1
        if normalise(v["citation"]) not in normalise(source):
            print(f"  ✗ #{i} citation introuvable dans la source")
            print(f"      affirmation : {v['affirmation']}")
            print(f"      citation    : {v['citation'][:150]}")
            print(f"      source      : {v['source']}")
            errors += 1
    status = "✓" if not errors else "✗"
    print(f"  {status} {tested} citation(s) vérifiée(s), {manual} vérification(s) manuelle(s)")
    return errors


def main() -> int:
    vault = pathlib.Path(__file__).resolve().parent.parent
    fiches = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((vault / "_suivi" / "verifications").glob("*.md"))
    total = 0
    for f in fiches:
        if f.name == "README.md":
            continue
        print(f.resolve().relative_to(vault) if f.resolve().is_relative_to(vault) else f)
        total += check(f, vault)
    print(f"\n{total} problème(s)." if total else "\nToutes les citations sont retrouvées dans leurs sources.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
