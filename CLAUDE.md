# Project context

Personal DevOps knowledge base (Obsidian vault), written **in French**. Talk to the user in French.
Domains: `Kubernetes/` (most complete), `Concepts transverses/`, `Réseau & sécurité/`, `Azure/`,
`OpenShift/`, `Git & CI-CD/`. Each folder has a `README.md` that is its table of contents.

## Note format

- Front matter `titre`, `domaine`, `tags`, `derniere_revision` (YYYY-MM-DD), then
  `## Contexte` / `## Notes` / `## Références` (template: `_templates/template-note.md`).
- `###` section titles start with a thematic emoji; callouts `> [!NOTE]`, `[!TIP]`,
  `[!WARNING]`, `[!IMPORTANT]`, `[!CAUTION]`; comparison tables; YAML commented line by line.
- Diagrams are hand-written SVG in `<domain>/assets/` (palette: blue #2563EB/#1E3A8A for
  stateless, green #059669/#065F46 for stateful, amber #D97706/#92400E for configuration,
  red #DC2626 for refused flows, dashed gray frames for namespaces; Helvetica; inline icon `<g>`
  in `<defs>` reused with `<use>`).
- Every new note is added to its folder's `README.md`, with cross-links to related notes.
- `Kubernetes/exemples/` follows a single running example (`catalogue-api` + PostgreSQL in the
  `boutique` namespace, on AKS): each example reuses the objects of the previous ones.
- Facts are checked against the official docs (kubernetes.io sources are readable on GitHub:
  `raw.githubusercontent.com/kubernetes/website/main/content/en/docs/...`).

## Work loop (one subject at a time)

The backlog is `_suivi/feuille-de-route.md`. Each iteration:

1. Take the first 🔜 (or 🔍 to re-verify) line of the roadmap, mark it ⏳.
2. Read the official sources first (Kubernetes docs from GitHub raw, project source code at a
   release tag, release notes); note exact quotes as you go.
3. Write or enrich the note in the house format, with its SVG diagram if a picture helps,
   cross-links, and the folder `README.md` entry.
4. Automated checks (below), then look at the rendered PNGs.
5. **Double check**: write `_suivi/verifications/<domain>-<note>.md` (format in its README):
   every important factual claim of the note backed by an exact quote, verified by
   `check-sources.py`. A claim no source confirms is removed or rewritten. Then re-read the
   whole note diff once more against the fiche.
6. Mark the line ✅, commit (one commit per subject), push.

## Checks before every commit (see `_outils/README.md`)

1. `node _outils/check-svg.js --png <tmp dir>`: 0 defect, then look at the PNGs of new or
   modified diagrams.
2. `python3 _outils/check-manifests.py`: every manifest valid.
3. `python3 _outils/check-links.py`: no broken relative link.
4. `python3 _outils/check-sources.py`: every quote of every verification sheet found in its source.

## Commits

French imperative-style subject (`Ajoute…`, `Corrige…`, `Enrichit…`), bullet-point body,
authored by the user (Arhzane Mohammed Taha <tahaarhzane1@gmail.com>).
