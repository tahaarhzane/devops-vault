#!/usr/bin/env python3
"""Vérifie que chaque lien relatif des notes Markdown (notes, schémas) pointe vers un fichier existant.

    python3 _outils/check-links.py
"""
import pathlib
import re
import sys
import urllib.parse

vault = pathlib.Path(__file__).resolve().parent.parent
broken = 0
for md in sorted(vault.rglob("*.md")):
    if ".git" in md.parts:
        continue
    text = md.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # blocs de code
    text = re.sub(r"`[^`\n]*`", "", text)             # code en ligne
    for m in re.finditer(r"\]\(([^)#\s]+)(#[^)]*)?\)", text):
        target = m.group(1)
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (md.parent / urllib.parse.unquote(target)).exists():
            print(f"✗ {md.relative_to(vault)} → {target}")
            broken += 1
print(f"\n{broken} lien(s) cassé(s)." if broken else "Tous les liens relatifs sont valides.")
sys.exit(1 if broken else 0)
