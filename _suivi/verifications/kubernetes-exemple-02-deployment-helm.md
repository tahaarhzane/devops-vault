# Vérification — Kubernetes/exemples/02-deployment-helm.md

Re-vérification (ligne E2 de la feuille de route) de
[02-deployment-helm.md](../../Kubernetes/exemples/02-deployment-helm.md).

Corrections apportées :
- **`helm upgrade` sans valeurs** : l'exemple disait que les surcharges précédentes sont
  perdues sans `-f`/`--set`. Le code de Helm montre l'inverse : sans aucune valeur, il
  reprend celles de la dernière révision ; c'est dès qu'on passe une valeur que les
  surcharges non répétées disparaissent. Point de vigilance réécrit ;
- **reprise d'un objet existant** : Helm vérifie le label `app.kubernetes.io/managed-by:
  Helm` en plus des annotations `meta.helm.sh/*` ; ajouté ;
- label `helm.sh/chart` : forme recommandée par Helm, avec `replace "+" "_"` (sans effet
  sur le rendu, la version du chart n'ayant pas de `+`).

Le schéma `exemple-helm-correspondance.svg` a été rendu et relu : sans défaut.

Plusieurs comportements ne sont décrits que dans le code de Helm (fusion des valeurs,
reprise des valeurs à l'upgrade, contrôle de propriété) : la fiche cite donc le dépôt
`helm/helm` à côté de la documentation.

```yaml
note: Kubernetes/exemples/02-deployment-helm.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "apiVersion v2 : charts Helm 3"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: "The `apiVersion` field should be `v2` for Helm charts that require at least Helm"
  - affirmation: "version : version du chart, obligatoire"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: "version: The version of the chart (required)"
  - affirmation: "appVersion : version de l'application, guillemets recommandés"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: "appVersion: The version of the app that this contains (optional). Needn't be SemVer. Quotes recommended."
  - affirmation: "appVersion indépendante de version"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: "Note that the `appVersion` field is not related to the `version` field."
  - affirmation: "type du chart"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: "type: The type of the chart (optional)"
  - affirmation: "Releases stockées dans des Secrets du namespace"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/advanced.mdx
    citation: "By default, release information is stored in Secrets in the namespace of the release."
  - affirmation: "les Releases contiennent chart et valeurs, données sensibles possibles"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/advanced.mdx
    citation: "The release information includes the contents of charts and values files, and therefore might contain sensitive data"
  - affirmation: "noms limités à 63 caractères"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/names.md
    citation: "contain at most 63 characters"
  - affirmation: "trunc"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/function_list.mdx
    citation: "Truncate a string"
  - affirmation: "label instance = nom de Release, distingue les instances"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_best_practices/labels.md
    citation: "This should be the `{{ .Release.Name }}`. It aids in differentiating between different instances of the same application."
  - affirmation: "label managed-by = Release.Service"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_best_practices/labels.md
    citation: "This should always be set to `{{ .Release.Service }}`."
  - affirmation: "label helm.sh/chart : nom et version, + remplacé"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_best_practices/labels.md
    citation: 'This should be the chart name and version: `{{ .Chart.Name }}-{{ .Chart.Version \| replace "+" "_" }}`.'
  - affirmation: "Release.Service vaut Helm"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/builtin_objects.md
    citation: "Helm, this is always `Helm`."
  - affirmation: "Template.BasePath"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/builtin_objects.md
    citation: "`Template.BasePath`: The namespaced path to the templates directory of the current"
  - affirmation: "rollout seulement si le template de Pod change"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "A Deployment's rollout is triggered if and only if the Deployment's Pod template (that is, `.spec.template`)"
  - affirmation: "checksum/config : redéploiement quand la config change"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/howto/charts_tips_and_tricks.md
    citation: "The `sha256sum` function can be used to ensure a deployment's annotation section is updated if another file changes:"
  - affirmation: "sans checksum, l'application garde l'ancienne config"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/howto/charts_tips_and_tricks.md
    citation: "didn't change the application keeps running with the old configuration resulting in an inconsistent deployment."
  - affirmation: "expression checksum/config"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/howto/charts_tips_and_tricks.md
    citation: "checksum/config: {{ include (print $.Template.BasePath \"/configmap.yaml\") . | sha256sum }}"
  - affirmation: "nindent : indent avec un saut de ligne en tête"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/function_list.mdx
    citation: "The `nindent` function is the same as the indent function, but prepends a new line to the beginning of the string."
  - affirmation: "range sur une map : clés dans l'ordre trié"
    source: https://raw.githubusercontent.com/golang/go/master/src/text/template/doc.go
    citation: "visited in sorted key order."
  - affirmation: "toYaml de Helm : sigs.k8s.io/yaml"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/engine/funcs.go
    citation: "\"sigs.k8s.io/yaml\""
  - affirmation: "sigs.k8s.io/yaml passe par json.Marshal"
    source: https://raw.githubusercontent.com/kubernetes-sigs/yaml/master/README.md
    citation: "uses `json.Marshal` and `json.Unmarshal` to convert to or from the struct."
  - affirmation: "json.Marshal trie les clés des maps"
    source: https://raw.githubusercontent.com/golang/go/master/src/encoding/json/encode.go
    citation: "// are sorted and used as JSON object keys by applying the following rules,"
  - affirmation: "helm template --show-only"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_template.md
    citation: "only show manifests rendered from the given templates"
  - affirmation: "annotations meta.helm.sh"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/validate.go
    citation: "helmReleaseNameAnnotation      = \"meta.helm.sh/release-name\""
  - affirmation: "annotations ajoutées à l'envoi"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/validate.go
    citation: "// setMetadataVisitor adds release tracking metadata to all resources."
  - affirmation: "objet existant sans métadonnées Helm : refusé"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/validate.go
    citation: "exists and cannot be imported into the current release"
  - affirmation: "contrôle du label managed-by et des annotations"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/validate.go
    citation: "if err := requireValue(lbls, appManagedByLabel, appManagedByHelm); err != nil {"
  - affirmation: "helm history"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_history.md
    citation: "History prints historical revisions for a given release."
  - affirmation: "helm lint"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_lint.md
    citation: "examine a chart for possible issues"
  - affirmation: "upgrade --install"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_upgrade.md
    citation: "if a release by this name doesn't already exist, run an install"
  - affirmation: "plusieurs -f : le dernier l'emporte"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_upgrade.md
    citation: "last (right-most) file specified."
  - affirmation: "maps fusionnées, listes remplacées"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/chart/common/util/coalesce.go
    citation: "//   - Scalar values and arrays are replaced, maps are merged"
  - affirmation: "fusion en profondeur (exemple de la doc)"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/values_files.mdx
    citation: "Helm will coalesce the default and overridden keys together"
  - affirmation: "upgrade sans valeurs : reprise de la dernière révision"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/upgrade.go
    citation: "// reuseValues copies values from the current release to a new release if the"
  - affirmation: "condition : aucune nouvelle valeur"
    source: https://raw.githubusercontent.com/helm/helm/main/pkg/action/upgrade.go
    citation: "if len(newVals) == 0 && len(current.Config) > 0 {"
  - affirmation: "--reuse-values"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_upgrade.md
    citation: "when upgrading, reuse the last release's values and merge in any overrides from the command line via --set and -f."
  - affirmation: "selector immuable"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "If you must change the selector, you have to delete the Deployment and recreate it."
```
