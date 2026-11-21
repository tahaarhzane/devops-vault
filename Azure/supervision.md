---
titre: Supervision Azure (Azure Monitor, Container insights, Prometheus et Grafana managés)
domaine: Azure
tags: [azure, azure-monitor, log-analytics, prometheus, grafana, container-insights, alertes, dcr, aks, couts]
derniere_revision: 2026-11-21
---

# Supervision Azure

## Contexte

[observabilite-cluster.md](../Kubernetes/observabilite-cluster.md) explique ce que
Kubernetes fournit (logs, métriques, événements, traces) et, en fin de note, quelles
briques Azure les collectent sur AKS. Cette note se place côté **Azure Monitor** : où vont
les données, comment on choisit ce qu'on collecte, ce que ça coûte, et comment une alerte
arrive à l'astreinte de `boutique`. Les notions générales (signaux, SLO) sont dans
[observabilite.md](../Concepts%20transverses/observabilite.md) ; une alternative SaaS dans
[dynatrace.md](../Kubernetes/dynatrace.md).

## Notes

### 🗺️ Vue d'ensemble

![Supervision Azure d'aks-boutique](assets/supervision-azure.svg)

### 🗄️ Deux espaces de stockage

| | Espace **Log Analytics** | Espace **Azure Monitor** |
|---|---|---|
| Contient | logs (et métriques) de nombreuses ressources Azure | métriques **Prometheus** et OpenTelemetry |
| Pour AKS | logs des conteneurs (`ContainerLogV2`), événements (`KubeEvents`), inventaire, journaux du plan de contrôle | métriques des nœuds, Pods, kube-state-metrics, plan de contrôle |
| Requêtes | KQL | PromQL |
| Rétention | réglable par table | **18 mois**, fixe |
| Alimenté par | Container insights, paramètres de diagnostic | Prometheus managé |

### 🧰 Ce qu'on active sur `aks-boutique`

| Brique | Activation | Données |
|---|---|---|
| **Prometheus managé** | `az aks update --enable-azure-monitor-metrics --azure-monitor-workspace-resource-id …` | métriques Prometheus ; avec `--enable-control-plane-metrics`, celles du plan de contrôle |
| **Container insights** | `az aks enable-addons --addon monitoring --workspace-resource-id …` | `ContainerLogV2`, `KubeEvents`, `KubePodInventory` (préréglage par défaut) |
| **journaux du plan de contrôle** | un **paramètre de diagnostic** sur la ressource AKS | catégories choisies (ci-dessous) |

```bash
# Identifiants de l'espace Azure Monitor (amw-boutique) et de l'espace Log Analytics (law-boutique)
AMW=$(az monitor account show -g rg-boutique -n amw-boutique --query id -o tsv)
LAW=$(az monitor log-analytics workspace show -g rg-boutique -n law-boutique --query id -o tsv)

az aks update -g rg-boutique -n aks-boutique \
  --enable-azure-monitor-metrics --azure-monitor-workspace-resource-id "$AMW"
az aks enable-addons -g rg-boutique -n aks-boutique \
  --addon monitoring --workspace-resource-id "$LAW"
```

`ContainerLogV2` est la table par défaut (CLI 2.54.0 et plus, authentification par
identité managée). L'ancienne table `ContainerLog` n'est **plus prise en charge après le
30 septembre 2026** : migrer les requêtes et les alertes qui la lisent.

### 📜 Les journaux du plan de contrôle

Ce sont des **journaux de ressource** : rien n'est collecté sans paramètre de diagnostic,
et chaque catégorie envoyée coûte. Le point de départ conseillé par Microsoft :

| Catégorie | Activer ? | Destination |
|---|---|---|
| `kube-apiserver` | oui | Log Analytics |
| `kube-audit` | oui | **compte de stockage** : coût minimal, mais disponible pour un audit |
| `kube-audit-admin` | oui | Log Analytics |
| `kube-controller-manager` | oui | Log Analytics |
| `kube-scheduler` | non | — |
| `cluster-autoscaler` | si l'autoscaler est activé | Log Analytics |
| `guard` | si Entra ID est activé (c'est le cas d'`aks-boutique`) | Log Analytics |

### 🎛️ Les règles de collecte (DCR) et les coûts

Une **règle de collecte de données** (DCR) dit **quoi** collecter, sous quelle **forme**,
avec quelles **transformations** (filtrer, modifier) et **où** l'envoyer. C'est de la
configuration : les données ne la traversent pas.

| Levier | Effet |
|---|---|
| **préréglages** (*logs presets*) | choisir un ensemble de tables selon le profil d'usage et de coût |
| **namespaces** | exclure des namespaces (par exemple `kube-system`) |
| **stdout / stderr** | ne garder que l'un des deux flux, par namespace |
| **annotations de Pod** | exclure les logs de certains Pods |
| **plan de la table** | Analytics, Basic ou Auxiliary (ci-dessous) |

| Plan d'une table Log Analytics | Pour | Contrepartie |
|---|---|---|
| **Analytics** | supervision continue, analyses rapides, alertes | le plus cher |
| **Basic** | dépannage, réponse à incident | requêtes facturées |
| **Auxiliary / Lake** | gros volumes verbeux, rétention longue et peu chère | les **alertes** sur la table **cessent** de fonctionner |

> [!TIP]
> Commencer par le rapport d'usage de Container insights (volume par table, par
> namespace, par source) pour voir ce qui coûte, **puis** filtrer. Les logs d'une
> application bavarde en `DEBUG` coûtent souvent plus que tout le reste.

### 🔔 Alertes et groupe d'actions

| Type | Source | Exemple |
|---|---|---|
| **règles recommandées** (Prometheus) | espace Azure Monitor | `KubePodCrashLooping`, `KubeNodeUnreachable`, `KubeContainerAverageMemoryHigh`… : activables d'un coup, dans un **groupe de règles** de la région du cluster |
| règles de métriques de plateforme | métriques Azure de la ressource AKS | recommandées aussi |
| **alertes de recherche dans les journaux** | Log Analytics (KQL) | « des lignes `ERROR` de `catalogue-api` sur 5 minutes » ; les alertes avancées demandent le plan Analytics |

Une alerte déclenche un **groupe d'actions** : qui prévenir (e-mail, SMS, appel vocal,
notification push) et quoi lancer (webhook, fonction Azure, flux Logic Apps qui poste
dans Microsoft Teams…). Le fil rouge : un groupe
`ag-astreinte-boutique`, partagé par toutes les règles du cluster.

```kusto
// Erreurs de catalogue-api sur 15 minutes (ContainerLogV2)
ContainerLogV2
| where TimeGenerated > ago(15m)
| where PodNamespace == "boutique" and ContainerName == "catalogue-api"
| where LogLevel in ("ERROR", "CRITICAL") or LogMessage has "ERROR"
| summarize erreurs = count() by bin(TimeGenerated, 5m), PodName
```

### 📊 Tableaux de bord

| Option | Pour |
|---|---|
| **Tableaux de bord Grafana dans le portail Azure** | Grafana dans le portail, **sans configuration ni coût** ; tableaux prêts pour Kubernetes |
| **Azure Managed Grafana** | instance Grafana gérée, quand un tableau de bord doit croiser **plusieurs sources de données** |

Les tableaux Kubernetes lisent l'espace Azure Monitor (PromQL) et l'espace Log Analytics
(KQL) ; l'[exemple 9](../Kubernetes/exemples/09-observabilite-prometheus.md) montre les
règles et alertes Prometheus du fil rouge.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Tout ce qui est collecté est facturé** (ingestion et rétention) : partir du minimum,
>   mesurer, puis ajouter.
> - **L'audit complet dans Log Analytics** : les journaux d'audit sont volumineux, et les
>   garder en plan Analytics coûte cher ; `kube-audit-admin` dans le workspace, `kube-audit`
>   en stockage.
> - **`ContainerLog` retirée** (30 septembre 2026) : requêtes, classeurs et alertes qui la
>   lisent tombent à vide.
> - **Changer le plan d'une table** n'est pas anodin : en Auxiliary, les alertes de la
>   table s'arrêtent ; en Basic, chaque requête est facturée.
> - **Le filtre de namespace** ne s'applique pas aux enregistrements de l'agent `ama-logs`
>   lui-même : exclure `kube-system` laisse passer ses propres logs.
> - **Une alerte sans destinataire** : chaque règle doit pointer vers un groupe d'actions
>   tenu à jour (rotation d'astreinte).

## Références

- [Azure Monitor : superviser Kubernetes](https://learn.microsoft.com/azure/azure-monitor/containers/kubernetes-monitoring-overview)
- [Azure Monitor : activer la supervision d'AKS](https://learn.microsoft.com/azure/azure-monitor/containers/kubernetes-monitoring-enable)
- [Azure Monitor : bonnes pratiques Kubernetes (journaux du plan de contrôle)](https://learn.microsoft.com/azure/azure-monitor/containers/monitor-kubernetes)
- [Azure Monitor : espace de travail Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/metrics/azure-monitor-workspace-overview)
- [Azure Monitor : table ContainerLogV2](https://learn.microsoft.com/azure/azure-monitor/containers/container-insights-logs-schema)
- [Azure Monitor : règles de collecte de données](https://learn.microsoft.com/azure/azure-monitor/data-collection/data-collection-rule-overview)
- [Azure Monitor : réduire les coûts de Container insights](https://learn.microsoft.com/azure/azure-monitor/containers/container-insights-cost)
- [Azure Monitor : plans des tables](https://learn.microsoft.com/azure/azure-monitor/logs/logs-table-plans)
- [Azure Monitor : alertes recommandées pour Kubernetes](https://learn.microsoft.com/azure/azure-monitor/containers/kubernetes-metric-alerts)
- [Azure Monitor : alertes économiques pour AKS](https://learn.microsoft.com/azure/azure-monitor/containers/cost-effective-alerting)
- [Azure Monitor : groupes d'actions](https://learn.microsoft.com/azure/azure-monitor/alerts/action-groups)
- [Azure Monitor : tableaux de bord Grafana](https://learn.microsoft.com/azure/azure-monitor/visualize/visualize-grafana-overview)
