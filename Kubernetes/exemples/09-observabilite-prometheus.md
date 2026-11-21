---
titre: Exemple 9 — Métriques et alertes avec Prometheus
domaine: Kubernetes
tags: [kubernetes, exemple, observabilite, prometheus, servicemonitor, prometheusrule, alerting]
derniere_revision: 2026-11-20
---

# Exemple 9 — Métriques et alertes avec Prometheus

## Contexte

Neuvième exemple du [fil rouge](README.md). Tout ce qui a été construit jusqu'ici peut
tomber en panne **en silence** : l'API qui renvoie des erreurs, l'HPA bloqué à son
maximum, le disque de la base qui se remplit, la sauvegarde nocturne qui échoue depuis une
semaine. Cet exemple branche l'application sur **Prometheus** et ajoute cinq alertes, une
par risque identifié dans les exemples précédents.

On suppose installée la stack **kube-prometheus-stack** (chart Helm communautaire :
Prometheus Operator, Prometheus, Alertmanager, Grafana, kube-state-metrics) dans le
namespace `monitoring`, sous le nom de Release `kube-prometheus-stack`. L'équivalent avec
le Prometheus managé d'Azure est en fin de page. La théorie est dans
[observabilite-probes.md](../observabilite-probes.md) et [crd-operators.md](../crd-operators.md)
(ServiceMonitor et PrometheusRule sont des CRD de Prometheus Operator).

## Notes

### 🗺️ Vue d'ensemble

![Métriques et alertes de catalogue-api avec Prometheus](../assets/exemple-observabilite.svg)

Trois sources de métriques, trois questions différentes :

| Source | Répond à | Exemples de séries |
|---|---|---|
| l'**application** (`/metrics`) | que fait le code ? | `http_requests_total{code="500"}`, latences |
| **kube-state-metrics** | dans quel état sont les **objets** Kubernetes ? | `kube_deployment_status_replicas_available`, `kube_cronjob_status_last_successful_time` |
| **kubelet** (chaque nœud) | que consomment les conteneurs et les volumes ? | `container_cpu_usage_seconds_total`, `kubelet_volume_stats_available_bytes` |

Prometheus fonctionne en **pull** : c'est lui qui vient lire (`scrape`) chaque cible à
intervalle régulier. Le **ServiceMonitor** lui dit quelles cibles lire, la
**PrometheusRule** quelles conditions surveiller ; Prometheus Operator traduit ces deux
objets en configuration Prometheus.

### 🔧 Ce qui change dans l'application

L'API expose ses métriques (bibliothèque cliente Prometheus) sur un **port séparé**, 9090,
pour que `/metrics` ne soit jamais joignable depuis Internet par l'Ingress de
[l'exemple 5](05-exposition-networkpolicy.md), qui ne route que le port `http`.

Dans le Deployment de [l'exemple 1](01-deployment-annote.md), un second port nommé :

```diff
           ports:
             - name: http
               containerPort: 8080
               protocol: TCP
+            - name: metrics
+              containerPort: 9090
+              protocol: TCP
```

Dans le Service, le même port, **et des labels** : le ServiceMonitor sélectionne des
**Services** par leurs labels, et le Service de l'exemple 1 n'en avait aucun.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: catalogue-api
  namespace: boutique
  labels:                            # nouveaux : c'est sur eux que porte le selector du ServiceMonitor
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: boutique
spec:
  type: ClusterIP
  selector:
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
  ports:
    - name: http
      port: 80
      targetPort: http
    - name: metrics                  # référencé PAR SON NOM dans le ServiceMonitor
      port: 9090
      targetPort: metrics
```

> [!WARNING]
> Ne pas confondre les deux sélecteurs : `spec.selector` du **Service** choisit des
> **Pods** ; `spec.selector` du **ServiceMonitor** choisit des **Services**. Un
> ServiceMonitor dont le selector reprend les labels des Pods ne trouve rien si le Service ne
> porte pas ces labels lui-même.

### 📡 Le ServiceMonitor

Fichier `catalogue-api-servicemonitor.yaml` :

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: catalogue-api
  namespace: boutique                # à côté de l'application : livré avec elle
  labels:
    app.kubernetes.io/name: catalogue-api
    release: kube-prometheus-stack   # SANS ce label, Prometheus l'ignore (voir l'encadré)
spec:
  selector:                          # quels Services (par leurs labels)
    matchLabels:
      app.kubernetes.io/name: catalogue-api
      app.kubernetes.io/component: api
  endpoints:
    - port: metrics                  # NOM du port du Service, pas un numéro
      path: /metrics                 # défaut
      interval: 30s                  # fréquence de lecture
      scrapeTimeout: 10s             # ne peut pas dépasser interval (sinon l'opérateur rejette l'objet)
```

Prometheus lit alors **chaque Pod** derrière le Service (découverte par les `Endpoints` du
Service par défaut, ou par ses EndpointSlices avec `serviceDiscoveryRole: EndpointSlice`
sur l'objet Prometheus), pas l'IP du Service : 3 à 10 cibles selon l'HPA, chacune avec ses labels `pod`, `namespace`
et `job="catalogue-api"` (par défaut, le nom du Service).

> [!IMPORTANT]
> **Le label `release`.** Par défaut, le chart kube-prometheus-stack configure Prometheus
> pour ne prendre que les ServiceMonitor et PrometheusRule portant le label
> `release: <nom de la Release>`. Un objet sans ce label est valide, accepté par
> l'apiserver… et ignoré, sans aucune erreur. Pour vérifier ce qu'attend son Prometheus :
> `kubectl get prometheus -n monitoring -o yaml` (champs `serviceMonitorSelector` et
> `ruleSelector`). Une équipe plateforme peut aussi choisir un label stable à elle
> (`monitoring: platform`) plutôt que le nom de la Release.

### 🔒 Laisser passer Prometheus

Depuis [l'exemple 5](05-exposition-networkpolicy.md), l'API n'accepte que le namespace
`edge`, sur le port `http`. Une policy de plus, qui s'ajoute aux autres :

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: catalogue-api-from-prometheus
  namespace: boutique
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: catalogue-api
      app.kubernetes.io/component: api
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:         # ET : les Pods Prometheus du namespace monitoring
            matchLabels:
              kubernetes.io/metadata.name: monitoring
          podSelector:
            matchLabels:
              app.kubernetes.io/name: prometheus   # label posé par Prometheus Operator
      ports:
        - protocol: TCP
          port: metrics
```

kube-state-metrics et les kubelets n'ont besoin de rien dans `boutique` : le premier lit
l'apiserver, les seconds tournent sur les nœuds.

### 🚨 Les alertes

Fichier `boutique-prometheusrule.yaml` : une alerte par risque identifié dans le fil rouge.

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: boutique
  namespace: boutique
  labels:
    release: kube-prometheus-stack   # même règle que pour le ServiceMonitor
spec:
  groups:
    - name: catalogue-api
      rules:
        # ① Exemple 1 : l'API répond, mais mal
        - alert: CatalogueApiErreurs5xx
          expr: |
            sum(rate(http_requests_total{namespace="boutique", job="catalogue-api", code=~"5.."}[5m]))
              /
            sum(rate(http_requests_total{namespace="boutique", job="catalogue-api"}[5m]))
              > 0.05
          for: 10m                   # la condition doit tenir 10 min avant de déclencher
          labels:
            severity: critical
          annotations:
            summary: "catalogue-api : plus de 5 % de réponses 5xx"
            description: "{{ $value | humanizePercentage }} des requêtes en erreur sur 5 minutes."

        # ② Exemple 6 : moins de 2 Pods disponibles (minReplicas 3, PDB maxUnavailable 1)
        - alert: CatalogueApiCapaciteReduite
          expr: kube_deployment_status_replicas_available{namespace="boutique", deployment="catalogue-api"} < 2
          for: 5m
          labels:
            severity: critical
          annotations:
            summary: "catalogue-api : {{ $value }} Pod(s) disponible(s)"

        # ③ Exemple 6 : l'HPA est à son plafond, la charge peut dépasser la capacité
        - alert: CatalogueApiHpaAuPlafond
          expr: |
            kube_horizontalpodautoscaler_status_current_replicas{namespace="boutique", horizontalpodautoscaler="catalogue-api"}
              >=
            kube_horizontalpodautoscaler_spec_max_replicas{namespace="boutique", horizontalpodautoscaler="catalogue-api"}
          for: 15m
          labels:
            severity: warning
          annotations:
            summary: "catalogue-api tourne à maxReplicas depuis 15 min"

    - name: postgres
      rules:
        # ④ Exemple 8 : pas de sauvegarde réussie depuis plus de 26 h
        - alert: PostgresSauvegardeTropAncienne
          expr: time() - kube_cronjob_status_last_successful_time{namespace="boutique", cronjob="postgres-backup"} > 26 * 3600
          for: 30m
          labels:
            severity: critical
          annotations:
            summary: "Dernière sauvegarde PostgreSQL réussie il y a {{ $value | humanizeDuration }}"

        # ⑤ Exemple 4 : le volume de la base est rempli à plus de 85 %
        - alert: PostgresDisqueBientotPlein
          expr: |
            kubelet_volume_stats_available_bytes{namespace="boutique", persistentvolumeclaim="data-postgres-0"}
              /
            kubelet_volume_stats_capacity_bytes{namespace="boutique", persistentvolumeclaim="data-postgres-0"}
              < 0.15
          for: 15m
          labels:
            severity: warning
          annotations:
            summary: "data-postgres-0 : moins de 15 % d'espace libre"
```

| Alerte | Pourquoi ce seuil |
|---|---|
| ① 5xx > 5 % pendant 10 min | un pic de quelques secondes (rollout, redémarrage) ne réveille personne |
| ② < 2 Pods disponibles | l'HPA garantit 3 Pods et le PDB n'en évince qu'un : à 1, c'est une vraie panne qui commence |
| ③ HPA au plafond 15 min | au-delà de 10 Pods, plus rien n'absorbe la charge (et la base sature, voir l'exemple 6) |
| ④ sauvegarde > 26 h | 24 h entre deux sauvegardes + la durée du dump + une marge : une seule nuit manquée suffit |
| ⑤ < 15 % libre | laisse le temps d'agrandir le PVC (`allowVolumeExpansion`) avant l'arrêt de PostgreSQL |

> [!NOTE]
> Les métriques `kubelet_volume_stats_*` sont au stade **alpha** dans la référence des
> métriques Kubernetes : nom et labels peuvent changer d'une version à l'autre. Revoir
> l'alerte ⑤ à chaque montée de version ([cycle-de-vie-cluster.md](../cycle-de-vie-cluster.md)).

> [!TIP]
> - **Prévoir plutôt que constater** : `predict_linear(kubelet_volume_stats_available_bytes{…}[6h], 4 * 24 * 3600) < 0`
>   alerte si, au rythme des 6 dernières heures, le disque sera plein dans 4 jours.
> - **La sauvegarde qui n'a jamais réussi** : tant qu'aucun Job n'a réussi,
>   `kube_cronjob_status_last_successful_time` n'existe pas et l'alerte ④ ne peut pas se
>   déclencher. Une alerte sur `absent(kube_cronjob_status_last_successful_time{…})` avec
>   `for: 26h` couvre ce cas.
> - Les alertes partent vers **Alertmanager**, qui les regroupe, les route selon `severity`
>   (critical → téléphone d'astreinte, warning → canal Teams) et gère les silences pendant
>   une maintenance.

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f catalogue-api-servicemonitor.yaml \
              -f catalogue-api-from-prometheus.yaml \
              -f boutique-prometheusrule.yaml

# Prometheus a-t-il pris les objets ? (interface sur http://localhost:9090)
kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 9090
```

Dans l'interface de Prometheus :

| Page | On doit voir |
|---|---|
| **Status › Targets** | `serviceMonitor/boutique/catalogue-api/0` avec 3 cibles `UP` (une par Pod) |
| **Alerts** | les 5 règles des groupes `catalogue-api` et `postgres`, à l'état `inactive` |
| **Graph** | `up{job="catalogue-api"}` vaut 1 pour chaque Pod |

Diagnostic quand la cible n'apparaît pas, dans l'ordre :

1. labels du ServiceMonitor ≠ `serviceMonitorSelector` du Prometheus (le label `release`) ;
2. `spec.selector` du ServiceMonitor ≠ labels **du Service** ;
3. `endpoints[].port` ≠ **nom** du port du Service ;
4. cible présente mais `DOWN` : NetworkPolicy, mauvais `path`, ou application qui n'écoute
   pas sur 9090.

### ☁️ La même chose avec le Prometheus managé d'Azure

Avec *Azure Monitor managed service for Prometheus* (module de métriques d'AKS), Prometheus
n'est pas dans le cluster : les métriques partent dans un *Azure Monitor workspace*. Deux
différences pour cet exemple :

| | kube-prometheus-stack | Prometheus managé d'Azure |
|---|---|---|
| Quoi lire | `ServiceMonitor` en `monitoring.coreos.com/v1` | **même objet**, mais en `azmonitoring.coreos.com/v1` : seul le groupe d'API change |
| Alertes | `PrometheusRule` (objet Kubernetes) | **ressource Azure** `Microsoft.AlertsManagement/prometheusRuleGroups`, déployée en Bicep / Terraform / CLI |
| Notification | Alertmanager | *action groups* Azure Monitor |
| Tableaux de bord | Grafana dans le cluster | Azure Managed Grafana |

Le module managé **ignore** les ServiceMonitor du groupe `monitoring.coreos.com` : un chart
qui en contient ne sera pas lu tant que le groupe n'est pas adapté. Les expressions PromQL,
elles, se reprennent telles quelles. Extrait Bicep pour l'alerte ④ :

```bicep
resource regles 'Microsoft.AlertsManagement/prometheusRuleGroups@2023-03-01' = {
  name: 'boutique-postgres'
  location: location
  properties: {
    scopes: [ azureMonitorWorkspaceId ]
    clusterName: aksClusterName
    interval: 'PT1M'
    rules: [
      {
        alert: 'PostgresSauvegardeTropAncienne'
        expression: 'time() - kube_cronjob_status_last_successful_time{namespace="boutique", cronjob="postgres-backup"} > 26 * 3600'
        for: 'PT30M'                 // durées au format ISO 8601
        severity: 1                  // de 0 à 4 ; 3 (informationnel) par défaut
        actions: [ { actionGroupId: actionGroupAstreinteId } ]
      }
    ]
  }
}
```

### ⚠️ Points de vigilance

> [!WARNING]
> - **`/metrics` exposé par erreur** : si les métriques étaient sur le port `http`, l'Ingress
>   les publierait sur `https://catalogue.example.com/metrics` (noms internes, volumes de
>   trafic, parfois des identifiants dans les labels). D'où le port séparé.
> - **Cardinalité** : chaque combinaison de labels est une série. Un label contenant un
>   identifiant client ou une URL complète (`/products/123`) crée des millions de séries et
>   fait tomber Prometheus. Les labels doivent avoir peu de valeurs possibles (méthode,
>   code, route « modèle » `/products/{id}`).
> - **Le droit de créer ces objets** : si la CI de [l'exemple 7](07-rbac.md) livre le
>   ServiceMonitor et la PrometheusRule avec le chart, son Role doit inclure
>   `servicemonitors` et `prometheusrules` du groupe `monitoring.coreos.com`.
> - **Une alerte sans action n'est que du bruit** : chaque alerte devrait pointer vers une
>   procédure (`runbook_url` dans les annotations) qui dit quoi vérifier et quoi faire.
> - **Surveiller le surveillant** : si Prometheus tombe, plus aucune alerte ne part. Une
>   alerte « toujours active » (`vector(1)`, souvent appelée *Watchdog*) envoyée à un service
>   externe qui s'inquiète de ne **plus** la recevoir couvre ce cas ; kube-prometheus-stack
>   la fournit.

Pour les traces de l'API et la topologie du cluster, [l'exemple 13](13-dynatrace-boutique.md)
ajoute Dynatrace sans retirer ces alertes.

## Références

- [Prometheus Operator : ServiceMonitor et PrometheusRule (API)](https://prometheus-operator.dev/docs/api-reference/api/)
- [kube-prometheus-stack (chart Helm)](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack)
- [kube-state-metrics : métriques exposées](https://github.com/kubernetes/kube-state-metrics/tree/main/docs/metrics)
- [Prometheus : règles d'alerte](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Azure Monitor : scrape par CRD (ServiceMonitor, PodMonitor)](https://learn.microsoft.com/azure/azure-monitor/containers/prometheus-metrics-scrape-crd)
- [Azure Monitor : groupes de règles Prometheus](https://learn.microsoft.com/azure/azure-monitor/essentials/prometheus-rule-groups)
