# Vérification — Kubernetes/helm.md

Double vérification de [helm.md](../../Kubernetes/helm.md).

Re-vérification R4 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- exemple de dépôt Bitnami remplacé par prometheus-community (dépôt HTTP) et un chart OCI (Dynatrace, exemple 13) ;
- ordre de priorité des valeurs : ajout du `values.yaml` du chart parent pour un sous-chart.

```yaml
note: Kubernetes/helm.md
verifie_le: 2026-11-03
verifications:
  - affirmation: fichiers _*.tpl jamais rendus seuls
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/named_templates.md
    citation: '* But files whose name begins with an underscore (`_`) are assumed to _not_ have'
  - affirmation: CRD du dossier crds/ non templatées
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: CRD files _cannot be templated_. They must be plain YAML documents.
  - affirmation: CRD jamais supprimées par Helm
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    citation: '- CRDs are never deleted. Deleting a CRD automatically deletes all of the CRD''s'
  - affirmation: 'resource-policy keep : ressource conservée, orpheline'
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/howto/charts_tips_and_tricks.md
    citation: 'The annotation `helm.sh/resource-policy: keep` instructs Helm to skip deleting'
  - affirmation: 'priorité des valeurs : values.yaml, parent, -f, --set'
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/values_files.mdx
    citation: can be overridden by a parent chart's `values.yaml`, which can in turn be overridden by a user-supplied values file, which can in turn be overridden by `--set` parameters.
  - affirmation: dépôt prometheus-community
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/main/README.md
    citation: helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
  - affirmation: installation OCI
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/README.md
    citation: helm install dynatrace-operator oci://public.ecr.aws/dynatrace/dynatrace-operator  -n dynatrace --create-namespace --atomic
  - affirmation: 'Helm 4 : --rollback-on-failure, --atomic déprécié'
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/install.go
    citation: f.MarkDeprecated("atomic", "use --rollback-on-failure instead")
  - affirmation: 'Helm 4 : --force-replace, --force déprécié'
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/install.go
    citation: f.MarkDeprecated("force", "use --force-replace instead")
  - affirmation: Bitnami retiré de l'exemple
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/charts.mdx
    manuel: 'exemple de dépôt remplacé : le catalogue public de Bitnami a changé en 2025 ; prometheus-community et un registre OCI sont vérifiables dans leurs sources'
```
