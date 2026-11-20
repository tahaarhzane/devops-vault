# Vérification — Kubernetes/exemples/09-observabilite-prometheus.md

Double vérification de [09-observabilite-prometheus.md](../../Kubernetes/exemples/09-observabilite-prometheus.md).

Re-vérification (note écrite avant la mise en place des fiches). Sources : chart kube-prometheus-stack 93.6.0, Prometheus Operator v0.95.2, kube-state-metrics, référence des métriques Kubernetes, doc Prometheus et Azure Monitor.

Corrections apportées pendant la vérification :
- `scrapeTimeout` : « doit rester inférieur à interval » remplacé par la règle de l'opérateur (ne peut pas dépasser l'intervalle, sinon l'objet est rejeté) ;
- découverte des cibles : l'opérateur passe par les `Endpoints` du Service par défaut, pas par les EndpointSlices (option `serviceDiscoveryRole`) ;
- `kubelet_volume_stats_*` : métriques **alpha**, mise en garde ajoutée pour l'alerte ⑤ ;
- sévérité Azure : « 0 (critique) à 4 (verbeux) » remplacé par ce que dit la doc (0 à 4, 3 informationnel par défaut).

À noter : le README du chart dit que Prometheus découvre les ServiceMonitor « dans son namespace » ; le gabarit pose pourtant `serviceMonitorNamespaceSelector: {}`, qui sélectionne tous les namespaces (doc de l'opérateur). La note suit le gabarit.

```yaml
note: Kubernetes/exemples/09-observabilite-prometheus.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'kube-prometheus-stack : Prometheus Operator, Prometheus'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/README.md
    citation: end-to-end Kubernetes cluster monitoring with [Prometheus](https://prometheus.io/) using the [Prometheus Operator](https://github.com/prometheus-operator/prometheus-operator).
  - affirmation: 'dépendances : kube-state-metrics, Grafana'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/Chart.yaml
    citation: '  - name: kube-state-metrics'
  - affirmation: Grafana
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/Chart.yaml
    citation: '  - name: grafana'
  - affirmation: 'Prometheus en pull : scrape des cibles'
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/configuration/alerting_rules.md
    manuel: 'modèle pull de Prometheus : connaissance générale, cohérente avec la configuration scrape générée par l''opérateur (promcfg.go)'
  - affirmation: 'ServiceMonitor : sélectionne des Services'
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/Documentation/developer/getting-started.md
    citation: Finally, we create a `ServiceMonitor` object that selects all Service objects
  - affirmation: endpoints[].port = nom du port du Service
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/types.go
    citation: // port defines the name of the Service port which this endpoint refers to
  - affirmation: path par défaut /metrics
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/types.go
    citation: // If empty, Prometheus uses the default value (e.g. `/metrics`).
  - affirmation: scrapeTimeout ne peut pas dépasser interval
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/types.go
    citation: // The value cannot be greater than the scrape interval otherwise the operator will reject the resource.
  - affirmation: job = nom du Service par défaut
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/servicemonitor_types.go
    citation: "// the given Service, the `job` label of the metrics defaults to the name\n\t// of the associated Kubernetes `Service`."
  - affirmation: 'découverte : Endpoints par défaut, EndpointSlice en option'
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/prometheus_types.go
    citation: "// If set, the value should be either \"Endpoints\" or \"EndpointSlice\".\n\t// If unset, the operator assumes the \"Endpoints\" role."
  - affirmation: nom de cible serviceMonitor/<ns>/<nom>/<index>
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/prometheus/promcfg.go
    citation: fmt.Sprintf("serviceMonitor/%s/%s/%d", m.Namespace, m.Name, i)
  - affirmation: 'chart : selector release=<Release> par défaut'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/templates/prometheus/prometheus.yaml
    citation: "  serviceMonitorSelector:\n    matchLabels:\n      release: {{ $.Release.Name | quote }}"
  - affirmation: serviceMonitorSelectorNilUsesHelmValues true par défaut
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/values.yaml
    citation: 'serviceMonitorSelectorNilUsesHelmValues: true'
  - affirmation: 'ruleSelector : même règle'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/values.yaml
    citation: 'ruleSelectorNilUsesHelmValues: true'
  - affirmation: 'namespaces : {} = tous'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/templates/prometheus/prometheus.yaml
    citation: '  serviceMonitorNamespaceSelector: {}'
  - affirmation: 'sélecteur de namespaces vide : tous les namespaces'
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/prometheus_types.go
    citation: "// serviceMonitorNamespaceSelector defines the namespaces to match for ServicedMonitors discovery. An empty label selector\n\t// matches all namespaces."
  - affirmation: 'Pods Prometheus : label app.kubernetes.io/name=prometheus'
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.95.2/pkg/apis/monitoring/v1/prometheus_types.go
    citation: // * "app.kubernetes.io/name" label, set to "prometheus".
  - affirmation: 'NetworkPolicy : port nommé du Pod'
    source: https://raw.githubusercontent.com/kubernetes/api/master/networking/v1/types.go
    citation: "This can either be a numerical or named\n\t// port on a pod."
  - affirmation: kube_deployment_status_replicas_available, label deployment
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/deployment-metrics.md
    citation: '| kube_deployment_status_replicas_available'
  - affirmation: kube_horizontalpodautoscaler_status_current_replicas
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/horizontalpodautoscaler-metrics.md
    citation: '| kube_horizontalpodautoscaler_status_current_replicas'
  - affirmation: kube_horizontalpodautoscaler_spec_max_replicas
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/horizontalpodautoscaler-metrics.md
    citation: '| kube_horizontalpodautoscaler_spec_max_replicas'
  - affirmation: label horizontalpodautoscaler
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/horizontalpodautoscaler-metrics.md
    citation: '`horizontalpodautoscaler`=&lt;hpa-name&gt;'
  - affirmation: kube_cronjob_status_last_successful_time, label cronjob
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/cronjob-metrics.md
    citation: '`cronjob`=&lt;cronjob-name&gt;'
  - affirmation: kubelet_volume_stats_available_bytes, labels namespace et persistentvolumeclaim
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/instrumentation/metrics.md
    citation: <div class="metric_name">kubelet_volume_stats_available_bytes</div>
  - affirmation: kubelet_volume_stats_capacity_bytes
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/instrumentation/metrics.md
    citation: <div class="metric_name">kubelet_volume_stats_capacity_bytes</div>
  - affirmation: métriques de volume au stade alpha
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/instrumentation/metrics.md
    citation: "<div class=\"metric_help\">Number of available bytes in the volume</div>\n\t<ul>\n\t<li><label class=\"metric_detail\">Stability Level:</label><span class=\"metric_stability_level\">ALPHA</span></li>"
  - affirmation: 'for : attente avant déclenchement (pending)'
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/configuration/alerting_rules.md
    citation: The optional `for` clause causes Prometheus to wait for a certain duration
  - affirmation: humanizePercentage
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/configuration/template_reference.md
    citation: '| humanizePercentage  | number or string | string  | Converts a ratio value to a fraction of 100. |'
  - affirmation: humanizeDuration
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/configuration/template_reference.md
    citation: '| humanizeDuration    | number or string | string  | Converts a duration in seconds to a more readable format. |'
  - affirmation: predict_linear
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/querying/functions.md
    citation: '`predict_linear(v range-vector, t scalar)` predicts the value of time series'
  - affirmation: absent()
    source: https://raw.githubusercontent.com/prometheus/prometheus/main/docs/querying/functions.md
    citation: '## `absent()`'
  - affirmation: 'Service Prometheus du chart : <fullname>-prometheus'
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/templates/prometheus/service.yaml
    citation: '  name: {{ template "kube-prometheus-stack.fullname" . }}-prometheus'
  - affirmation: fullname = nom de la Release s'il contient le nom du chart
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/templates/_helpers.tpl
    citation: '{{- if contains $name .Release.Name -}}

  {{- .Release.Name | trunc 26 | trimSuffix "-" -}}'
  - affirmation: alerte Watchdog fournie
    source: https://raw.githubusercontent.com/prometheus-community/helm-charts/kube-prometheus-stack-93.6.0/charts/kube-prometheus-stack/templates/prometheus/rules-1.14/general.rules.yaml
    citation: '    - alert: Watchdog'
  - affirmation: 'Azure : seul le groupe d''API change (azmonitoring.coreos.com/v1)'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/prometheus-metrics-scrape-crd.md
    citation: The only change required to the existing OSS CRs(Custom Resources) for being picked up by the Managed Prometheus is the API group - **azmonitoring.coreos.com/v1**.
  - affirmation: 'Azure : groupes de règles = ressources Azure'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: Managed Prometheus rule groups are managed as Azure resources
  - affirmation: type Bicep et version d'API
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: resource sampleRuleGroup 'Microsoft.AlertsManagement/prometheusRuleGroups@2023-03-01' = {
  - affirmation: 'scopes : espace de travail Azure Monitor'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `properties.scopes` | True | string[] | Must include the target Azure Monitor workspace ID.'
  - affirmation: clusterName
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `properties.clusterName` | False | string | Must match the `cluster` label that''s added to metrics scraped from your target cluster.'
  - affirmation: interval PT1M par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `properties.interval` | False | string | Group evaluation interval. Default = `PT1M`. |'
  - affirmation: for au format PT5M
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `for` | False | string | Alert firing timeout. Values = `PT1M`, `PT5M`, etc. |'
  - affirmation: severity de 0 à 4, 3 par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `rules.severity` | False | integer | Alert severity. 0-4, default is `3` (informational). |'
  - affirmation: 'actions : groupes d''actions'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/prometheus-rule-groups.md
    citation: '| `rules.actions[].actionGroupId` | False | string | One or more action group resource IDs. Each is activated when an alert is fired. |'
  - affirmation: 'Role de la CI : servicemonitors et prometheusrules à ajouter si le chart les livre'
    source: Kubernetes/exemples/07-rbac.md
    manuel: 'relu dans l''exemple 7 : le Role deployer ne contient pas le groupe monitoring.coreos.com'
  - affirmation: Service de l'exemple 1 sans labels
    source: Kubernetes/exemples/01-deployment-annote.md
    manuel: 'relu dans l''exemple 1 : metadata du Service sans labels'
```
