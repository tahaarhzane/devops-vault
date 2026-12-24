# Outils de vérification

Quatre contrôles à lancer avant chaque commit qui touche une note ou un schéma.

## Schémas SVG — `check-svg.js`

```bash
node _outils/check-svg.js                       # tous les **/assets/*.svg
node _outils/check-svg.js Kubernetes/assets/x.svg
node _outils/check-svg.js --png /tmp/rendus     # + un PNG par schéma, pour le contrôle à l'œil
```

Rend chaque SVG dans Chromium (Playwright) et mesure les vrais textes. Signale :

| Défaut | Exemple typique |
|---|---|
| texte hors du canevas | libellé coupé en bord d'image |
| textes qui se chevauchent | deux libellés de flèches trop proches |
| texte à cheval sur le bord d'un cadre | titre trop long pour sa boîte |
| texte collé au bord intérieur de sa boîte (marge < 4) | ligne de code qui touche le bord droit |
| icône qui touche un texte | icône en haut à gauche sur un titre centré |
| trait qui traverse un texte | libellé posé sur une flèche diagonale |
| trait ou texte masqué par une forme dessinée **après** | flèche qui passe sous un cadre et perd sa pointe |
| flèche qui s'enfonce dans la boîte visée | pointe cachée à l'intérieur de la boîte |
| référence cassée (`url(#id)`, `href="#id"`) | marqueur de flèche renommé |

Code de sortie 1 s'il reste un défaut. Le contrôle automatique ne remplace pas un coup d'œil
au rendu (`--png`) : il vérifie la géométrie, pas le sens du schéma.

Prérequis : Node.js et `playwright` avec Chromium (`npm i -g playwright && npx playwright install chromium`).

## Manifestes Kubernetes — `check-manifests.py`

```bash
python3 _outils/check-manifests.py                          # toutes les notes
python3 _outils/check-manifests.py Kubernetes/exemples/04-statefulset-postgres.md
```

Valide chaque bloc ` ```yaml ` qui contient un `kind`, ainsi que les workflows GitHub Actions
(blocs avec `on:` et `jobs:`, contre le schéma de SchemaStore). Chaque manifeste est validé
contre le schéma JSON strict de sa version d'API (Kubernetes 1.33, ceux qu'utilise
kubeconform ; CRD Gateway API, Prometheus Operator et autres via le catalogue datreeio). Les templates Helm sont ignorés. Un `?` signale un kind sans schéma
publié (CRD fictive d'un exemple) : avertissement, pas erreur.

Prérequis : Python 3 avec `PyYAML` et `jsonschema`. Les schémas sont mis en cache dans
`~/.cache/devops-vault-schemas`.

## Liens entre notes — `check-links.py`

```bash
python3 _outils/check-links.py
```

Vérifie que chaque lien relatif (`[texte](../autre-note.md)`, `![schéma](assets/x.svg)`)
pointe vers un fichier existant, espaces encodés (`%20`) compris. Les liens externes ne sont
pas testés.

## Faits et sources — `check-sources.py`

```bash
python3 _outils/check-sources.py                    # toutes les fiches de _suivi/verifications/
```

La double vérification des faits : chaque note a une fiche qui adosse ses affirmations à des
citations exactes de la documentation officielle ([format](../_suivi/verifications/README.md)).
Le script télécharge chaque source (cache : `~/.cache/devops-vault-sources`) et vérifie que la
citation y figure mot pour mot. Trois issues par entrée :

| Résultat | Sens | Suite |
|---|---|---|
| citation vérifiée | la phrase est toujours dans la source | rien |
| citation introuvable | la documentation a changé (ou la phrase a été mal recopiée) | relire la source et la note : corriger le fait s'il a changé, sinon remplacer la citation |
| en attente | la source vient d'un dépôt qui n'est plus public (liste `INDISPONIBLES` du script) | la citation n'est plus testée ; la fiche est à adosser à une autre source |

Seule une citation introuvable ou une source injoignable hors de cette liste fait échouer le
contrôle (code de sortie 1). Le nombre de citations en attente est rappelé en fin de rapport.

Prérequis : Python 3 avec `PyYAML`.
