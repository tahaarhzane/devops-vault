#!/usr/bin/env python3
"""Valide les manifestes Kubernetes des notes Markdown contre les schémas JSON officiels.

    python3 _outils/check-manifests.py                 # toutes les notes du vault
    python3 _outils/check-manifests.py note.md ...     # notes précises

Chaque bloc ```yaml contenant un `kind` est validé contre le schéma "standalone-strict"
de sa version d'API (ceux qu'utilise kubeconform) : champ inconnu, type faux ou champ
obligatoire manquant = erreur. Les blocs de templates Helm (`{{ .Values… }}`, `{{- include … }}`)
sont ignorés ; les modèles d'alerte Prometheus (`{{ $value }}`) ne le sont pas.

Les workflows GitHub Actions (blocs avec `on:` et `jobs:`) sont validés contre le schéma de
SchemaStore.

Schémas téléchargés à la demande dans ~/.cache/devops-vault-schemas :
  - kinds natifs : github.com/yannh/kubernetes-json-schema (version K8S_VERSION) ;
  - CRD (Gateway API, cert-manager...) : github.com/datreeio/CRDs-catalog.
Dépendances : PyYAML et jsonschema.
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

import jsonschema
import yaml

K8S_VERSION = "v1.33.0"
CACHE = pathlib.Path.home() / ".cache" / "devops-vault-schemas"
NATIVE_URL = f"https://raw.githubusercontent.com/yannh/kubernetes-json-schema/master/{K8S_VERSION}-standalone-strict/{{name}}.json"
WORKFLOW_URL = "https://raw.githubusercontent.com/SchemaStore/schemastore/master/src/schemas/json/github-workflow.json"
CRD_URL = "https://raw.githubusercontent.com/datreeio/CRDs-catalog/main/{group}/{kind}_{version}.json"
# Groupes natifs dont le nom contient un point (les autres groupes à point sont des CRD)
NATIVE_DOTTED = {
    "networking.k8s.io", "rbac.authorization.k8s.io", "storage.k8s.io", "scheduling.k8s.io",
    "admissionregistration.k8s.io", "apiextensions.k8s.io", "coordination.k8s.io",
    "node.k8s.io", "discovery.k8s.io", "certificates.k8s.io", "events.k8s.io",
}


# Template Helm ({{ .Values… }}, {{- include … }}) ; les modèles d'alerte Prometheus ({{ $value }}) restent validés
HELM_TEMPLATE = re.compile(r"\{\{-?\s*(\.|include|if|else|end|range|with|toYaml|template|define|tpl|required|default|quote)\b")


def schema_for(api_version: str, kind: str):
    group, _, version = api_version.rpartition("/")
    if group and "." in group and group not in NATIVE_DOTTED:
        url = CRD_URL.format(group=group, kind=kind.lower(), version=version)
        local = CACHE / "crd" / group / f"{kind.lower()}_{version}.json"
    else:
        name = kind.lower() + (f"-{group.split('.')[0]}" if group else "") + f"-{version}"
        url = NATIVE_URL.format(name=name)
        local = CACHE / K8S_VERSION / f"{name}.json"
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                local.write_bytes(r.read())
        except urllib.error.HTTPError:
            return None
    return json.loads(local.read_text())


def check_workflow(doc: dict) -> int:
    """Workflow GitHub Actions, validé contre le schéma de SchemaStore."""
    # YAML 1.1 lit la clé « on » comme le booléen True
    doc = {("on" if k is True else k): v for k, v in doc.items()}
    local = CACHE / "github-workflow.json"
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(WORKFLOW_URL, timeout=30) as r:
            local.write_bytes(r.read())
    errs = list(jsonschema.Draft7Validator(json.loads(local.read_text())).iter_errors(doc))
    name = f"workflow « {doc.get('name', '?')} »"
    for e in errs:
        print(f"  ✗ {name} : {'.'.join(map(str, e.path)) or '(racine)'} : {e.message[:160]}")
    if not errs:
        print(f"  ✓ {name}")
    return len(errs)


def check(md_path: pathlib.Path) -> int:
    errors = 0
    text = md_path.read_text(encoding="utf-8")
    for block in re.findall(r"```yaml\n(.*?)```", text, re.S):
        if HELM_TEMPLATE.search(block):
            continue
        try:
            docs = list(yaml.safe_load_all(block))
        except yaml.YAMLError as e:
            print(f"  ✗ YAML invalide : {e}")
            errors += 1
            continue
        for doc in docs:
            if isinstance(doc, dict) and "jobs" in doc and (True in doc or "on" in doc):
                errors += check_workflow(doc)
                continue
            if not isinstance(doc, dict) or "kind" not in doc or "apiVersion" not in doc:
                continue
            name = f"{doc['kind']} {doc.get('metadata', {}).get('name', '?')}"
            schema = schema_for(doc["apiVersion"], doc["kind"])
            if schema is None:
                print(f"  ? {name} : pas de schéma pour {doc['apiVersion']}")
                continue
            errs = list(jsonschema.Draft7Validator(schema).iter_errors(doc))
            for e in errs:
                print(f"  ✗ {name} : {'.'.join(map(str, e.path)) or '(racine)'} : {e.message[:160]}")
            errors += len(errs)
            if not errs:
                print(f"  ✓ {name}")
    return errors


def main() -> int:
    vault = pathlib.Path(__file__).resolve().parent.parent
    files = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(
        p for p in vault.rglob("*.md") if not any(part.startswith((".", "_")) for part in p.relative_to(vault).parts)
    )
    total = 0
    for f in files:
        if "```yaml" not in f.read_text(encoding="utf-8"):
            continue
        print(f.resolve().relative_to(vault) if f.resolve().is_relative_to(vault) else f)
        total += check(f)
    print(f"\n{total} erreur(s)." if total else "\nTous les manifestes sont valides.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
