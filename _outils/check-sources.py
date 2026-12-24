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

Une source injoignable est une erreur, sauf si elle vient d'un dépôt listé dans INDISPONIBLES
(dépôts de documentation retirés de GitHub) : ses citations sont alors comptées « en attente »,
sans faire échouer le contrôle, jusqu'à ce que la fiche soit adossée à une autre source.
"""
import hashlib
import http.client
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

import yaml

CACHE = pathlib.Path.home() / ".cache" / "devops-vault-sources"

# Dépôts de documentation qui ne sont plus publics sur GitHub (constaté le 2026-12-24) : leurs
# pages ne se téléchargent plus. Tant que la source reste injoignable, les citations qui en
# viennent sont comptées « en attente » au lieu d'échouer ; si le dépôt redevient public, elles
# sont de nouveau testées normalement. Suivi : _suivi/feuille-de-route.md.
INDISPONIBLES = (
    "https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/",
    "https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/",
    "https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/",
)
PASSAGERES = {408, 429, 500, 502, 503, 504}  # erreurs HTTP qui valent un nouvel essai

echecs: dict[str, str] = {}  # URL → raison : chaque source injoignable n'est tentée qu'une fois


def normalise(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip()


def fetch(url: str) -> str | None:
    """Texte de la source (depuis le cache si possible), ou None si elle est injoignable."""
    CACHE.mkdir(parents=True, exist_ok=True)
    local = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".txt")
    if not local.exists():
        if url in echecs:
            return None
        req = urllib.request.Request(url, headers={"User-Agent": "devops-vault-check-sources"})
        for essai in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
            except urllib.error.HTTPError as e:
                echecs[url] = str(e)
                if e.code not in PASSAGERES:  # 404, 403… : réessayer ne changera rien
                    return None
            except (urllib.error.URLError, http.client.HTTPException, OSError) as e:  # coupure réseau
                echecs[url] = str(e)
            else:
                # écriture atomique : plusieurs contrôles peuvent tourner en même temps
                tmp = local.with_name(f"{local.name}.{os.getpid()}.tmp")
                tmp.write_bytes(data)
                os.replace(tmp, local)
                echecs.pop(url, None)
                break
            if essai < 2:
                time.sleep(2 * (essai + 1))
        else:
            return None
    return local.read_text(encoding="utf-8", errors="replace")


def check(fiche: pathlib.Path, vault: pathlib.Path) -> tuple[int, int]:
    """Renvoie (erreurs, citations en attente d'une source indisponible)."""
    text = fiche.read_text(encoding="utf-8")
    blocks = re.findall(r"```yaml\n(.*?)```", text, re.S)
    if not blocks:
        print(f"  ✗ aucun bloc yaml dans {fiche.name}")
        return 1, 0
    data = yaml.safe_load(blocks[0])
    errors = 0
    note = vault / data.get("note", "")
    if not note.is_file():
        print(f"  ✗ note introuvable : {data.get('note')}")
        errors += 1
    tested = manual = pending = 0
    unreachable: dict[str, list[int]] = {}
    for i, v in enumerate(data.get("verifications", []), 1):
        if "manuel" in v:
            manual += 1
            continue
        source = fetch(v["source"])
        if source is None:
            if v["source"].startswith(INDISPONIBLES):
                pending += 1
            else:
                unreachable.setdefault(v["source"], []).append(i)
                errors += 1
            continue
        tested += 1
        if normalise(v["citation"]) not in normalise(source):
            print(f"  ✗ #{i} citation introuvable dans la source")
            print(f"      affirmation : {v['affirmation']}")
            print(f"      citation    : {v['citation'][:150]}")
            print(f"      source      : {v['source']}")
            errors += 1
    for url, nums in unreachable.items():
        print(f"  ✗ source injoignable ({echecs.get(url)}), entrées {', '.join(f'#{n}' for n in nums)} : {url}")
    status = "✓" if not errors else "✗"
    attente = f", {pending} en attente (source indisponible)" if pending else ""
    print(f"  {status} {tested} citation(s) vérifiée(s), {manual} vérification(s) manuelle(s){attente}")
    return errors, pending


def main() -> int:
    vault = pathlib.Path(__file__).resolve().parent.parent
    fiches = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((vault / "_suivi" / "verifications").glob("*.md"))
    total = pending = 0
    for f in fiches:
        if f.name == "README.md":
            continue
        print(f.resolve().relative_to(vault) if f.resolve().is_relative_to(vault) else f)
        errors, waiting = check(f, vault)
        total += errors
        pending += waiting
    print(f"\n{total} problème(s)." if total else "\nToutes les citations testées sont retrouvées dans leurs sources.")
    if pending:
        print(f"{pending} citation(s) en attente : leur source n'est plus téléchargeable (voir INDISPONIBLES).")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
