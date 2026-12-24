# Fiches de vérification

Une fiche par note : la liste des affirmations factuelles importantes de la note (valeurs par
défaut, versions, comportements, limites), chacune adossée à une **citation exacte** de la
documentation officielle. `python3 _outils/check-sources.py` télécharge chaque source et
vérifie que la citation s'y trouve mot pour mot.

Nom du fichier : `<domaine>-<note>.md` (ex. `kubernetes-objets-api.md`).

```yaml
note: Kubernetes/objets-api.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "ce que dit la note, résumé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/...
    citation: "phrase copiée telle quelle depuis la source"
  - affirmation: "fait que la source ne permet pas de tester automatiquement"
    source: https://learn.microsoft.com/...
    manuel: "comment cela a été vérifié (recherche, lecture du code, date)"
```

Règles :

- Sources de préférence téléchargeables en texte brut : documentation Kubernetes sur
  `raw.githubusercontent.com/kubernetes/website/main/content/en/docs/…`, code source des
  projets (tags de version), documentation Helm, Argo CD, Prometheus… sur GitHub.
- Une affirmation qu'aucune source ne confirme est **retirée de la note** ou reformulée,
  jamais gardée « de mémoire ».
- Une citation devenue introuvable (documentation mise à jour) déclenche la relecture de la
  note concernée.
- Une source dont le dépôt n'est plus public (liste `INDISPONIBLES` de `check-sources.py`) laisse
  ses citations « en attente » : elles ont été vérifiées à la date `verifie_le` mais ne le sont
  plus depuis. La fiche est à adosser à une autre source officielle téléchargeable.
