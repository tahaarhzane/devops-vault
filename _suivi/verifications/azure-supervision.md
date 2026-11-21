# Vérification — Azure/supervision.md

Double vérification de [supervision.md](../../Azure/supervision.md).

Note nouvelle (A5). Sources : MicrosoftDocs/azure-monitor-docs (branche main, lue le 2026-11-21).

Retiré ou reformulé pendant la vérification :
- « kube-audit-admin = requêtes qui modifient, sans les lectures » : description non trouvée dans les pages lues, retirée ;
- « kube-audit, de loin la catégorie la plus volumineuse » : reformulé d'après la doc (journaux d'audit volumineux, coûteux en Analytics) ;
- groupe d'actions : « runbook » retiré, liste alignée sur la doc ;
- Managed Grafana : critère aligné sur la doc (tableaux de bord sur plusieurs sources) ;
- schéma : nom d'agent `ama-metrics` non confirmé, remplacé par « agent de Prometheus managé » ; conseils de fin reformulés d'après la doc des plans de tables.

```yaml
note: Azure/supervision.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Log Analytics : logs et métriques de plusieurs ressources ; Azure Monitor : Prometheus et OTel'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/azure-monitor-workspace-overview.md
    citation: '> Log Analytics workspaces contain logs and metrics data from multiple Azure resources, whereas Azure Monitor workspaces currently contain Prometheus metrics and OpenTelemetry metrics.'
  - affirmation: 'Azure Monitor : 18 mois fixes'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/azure-monitor-workspace-overview.md
    citation: '| Data retention period | 18 months. Fixed and not configurable. |'
  - affirmation: 'Prometheus managé : --enable-azure-monitor-metrics'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-enable.md
    citation: az aks create/update --enable-azure-monitor-metrics --name <cluster-name> --resource-group <cluster-resource-group> --azure-monitor-workspace-resource-id <workspace-name-resource-id>
  - affirmation: métriques du plan de contrôle
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-enable.md
    citation: Enables collection of AKS control plane metrics through managed Prometheus.
  - affirmation: 'Container insights : --addon monitoring'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-enable.md
    citation: az aks enable-addons --addon monitoring --name <cluster-name> --resource-group <cluster-resource-group-name> --workspace-resource-id <workspace-resource-id>
  - affirmation: 'préréglage par défaut : ContainerLogV2, KubeEvents, KubePodInventory'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-enable.md
    citation: '| Logs and Events (Default) | 1m | None | Not enabled | ContainerLogV2<br>KubeEvents<br>KubePodInventory |'
  - affirmation: ContainerLogV2 par défaut (CLI 2.54.0)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-logs-schema.md
    citation: '*ContainerLogV2* is the default schema for CLI version 2.54.0 and greater.'
  - affirmation: ContainerLog retirée le 30 septembre 2026
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-logs-schema.md
    citation: '> Support for the ContainerLog table retires on September 30, 2026.'
  - affirmation: 'journaux du plan de contrôle : paramètre de diagnostic'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-overview.md
    citation: Control plane logs are implemented as [resource logs](../logs/resource-logs.md) in Azure Monitor.
  - affirmation: coût des journaux de ressource
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: There's a cost for sending resource logs to a workspace, so collect only those log categories that you intend to use.
  - affirmation: 'kube-apiserver : LA'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| kube-apiserver          | Enable | Log Analytics workspace |'
  - affirmation: 'kube-audit : stockage'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| kube-audit              | Enable | Azure storage. This keeps costs to a minimum yet retains the audit logs if they''re required by an auditor. |'
  - affirmation: 'kube-audit-admin : LA'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| kube-audit-admin        | Enable | Log Analytics workspace |'
  - affirmation: kube-controller-manager
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| kube-controller-manager | Enable | Log Analytics workspace |'
  - affirmation: 'kube-scheduler : non'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| kube-scheduler          | Disable | |'
  - affirmation: cluster-autoscaler
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| cluster-autoscaler      | Enable if autoscale is enabled | Log Analytics workspace |'
  - affirmation: guard
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/monitor-kubernetes.md
    citation: '| guard                   | Enable if Microsoft Entra ID is enabled | Log Analytics workspace |'
  - affirmation: 'DCR : collecte, forme, transformations, routage'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/data-collection/data-collection-rule-overview.md
    citation: '* **Processing:** Optional transformations that filter or modify data.'
  - affirmation: 'DCR : configuration, pas de flux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/data-collection/data-collection-rule-overview.md
    citation: Telemetry doesn't flow through the DCR resource.
  - affirmation: 'coûts : ingestion et rétention'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: Since you're charged for the ingestion and retention of this data, you want to configure your environment to optimize your costs.
  - affirmation: préréglages
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: The simplest way to filter data is using the logs presets in the Azure portal from **Monitor > Monitor Settings**.
  - affirmation: filtre par namespace
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: You can filter out data from resources in specific namespaces that you don't require.
  - affirmation: filtre stdout / stderr
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: you can configure the collection of stderr and stdout lo
  - affirmation: filtre par annotations
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: Annotation filtering allows you to filter out container logs based on annotations that you make to the pod.
  - affirmation: rapport d'usage par table, namespace, source
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/container-insights-cost.md
    citation: The report will let you view the data usage by different categories such as table, namespace, and log source.
  - affirmation: 'plans : Analytics'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/logs/logs-table-plans.md
    citation: '| **Analytics** | Continuous monitoring and latency-sensitive analysis |'
  - affirmation: 'plans : Basic'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/logs/logs-table-plans.md
    citation: '| **Basic** | Troubleshooting and incident response |'
  - affirmation: 'plans : Auxiliary'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/logs/logs-table-plans.md
    citation: '| **Auxiliary / Lake** | High-volume, verbose data for long-term, inexpensive storage and aggregated data trends |'
  - affirmation: 'Basic : requêtes facturées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/logs/logs-table-plans.md
    citation: '| **Analytics** | **Basic** if the table supports those plans | - Extra billing for queries'
  - affirmation: 'Auxiliary : alertes arrêtées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/logs/logs-table-plans.md
    citation: '| **Analytics** | **Auxiliary / Lake** if the table supports those plans | - **Alerts** stop working for that table.'
  - affirmation: 'alertes avancées : plan Analytics ; audit volumineux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/cost-effective-alerting.md
    citation: Advanced alerting requires [Analytics-tier logs](../logs/data-platform-logs.md#table-plans) in your Log Analytics workspace, but this can be cost-prohibitive for high-volume environments or certain types of logs such as audit logs.
  - affirmation: règles recommandées Prometheus et plateforme
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-metric-alerts.md
    citation: You can enable both Prometheus and platform metric alert rules for the same cluster.
  - affirmation: groupe de règles dans la région du cluster
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-metric-alerts.md
    citation: Using the Azure portal, the Prometheus rule group will be created in the same region as the cluster.
  - affirmation: KubePodCrashLooping
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-metric-alerts.md
    citation: KubePodCrashLooping
  - affirmation: KubeNodeUnreachable
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-metric-alerts.md
    citation: KubeNodeUnreachable
  - affirmation: KubeContainerAverageMemoryHigh
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-metric-alerts.md
    citation: KubeContainerAverageMemoryHigh
  - affirmation: 'groupe d''actions : notifications et actions'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/alerts/action-groups.md
    citation: Notification types include voice call, SMS, push notifications, and email. Automated actions can trigger a webhook, an [Azure Function](/azure/azure-functions/functions-overview), or a Logic Apps workflow that posts a message to **Microsoft Teams**.
  - affirmation: colonnes ContainerLogV2
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/reference/tables/containerlogv2.md
    citation: '| PodNamespace | string | Kubernetes Namespace for the container''s pod. |'
  - affirmation: LogLevel
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/reference/tables/containerlogv2.md
    citation: 'Possible values: CRITICAL, ERROR, WARNING, INFO, DEBUG, TRACE, UN'
  - affirmation: 'Grafana dans le portail : sans configuration ni coût'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-overview.md
    citation: Present Grafana dashboards in the Azure portal with no configuration requirements and no cost. Use this feature instead of Managed Grafana if you don't require dashboards across multiple data sources.
  - affirmation: filtre de namespace et ama-logs
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/containers/kubernetes-monitoring-enable.md
    citation: '> Namespace filtering doesn''t apply to ama-logs agent records.'
  - affirmation: az monitor account (espace Azure Monitor)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-monitor-docs/main/articles/azure-monitor/metrics/azure-monitor-workspace-manage.md
    citation: az monitor account create --name <azure-monitor-workspace-name> --resource-group <resource-group-name> --location <location>
```
