---
titre: Observabilité du cluster (logs, événements, pipelines de métriques, traces OpenTelemetry, AKS)
domaine: Kubernetes
tags: [kubernetes, observabilite, logs, metriques, metrics-server, kube-state-metrics, prometheus, opentelemetry, traces, azure-monitor]
derniere_revision: 2026-11-03
---

# Observabilité du cluster

## Contexte

[observabilite-probes.md](observabilite-probes.md) dit si **un Pod** est vivant et prêt.
Cette note répond à la question d'après : **que se passe-t-il dans le cluster**, et où en
garder la trace ? Trois signaux, trois chaînes différentes :

| Signal | Question | Ce que Kubernetes fournit | Ce qu'il faut ajouter |
|---|---|---|---|
| **logs** | que s'est-il passé, ligne par ligne ? | `kubectl logs`, fichiers sur le nœud, rotation | un agent de collecte et un stockage |
| **métriques** | combien, à quelle vitesse, depuis quand ? | points `/metrics` des composants, API `metrics.k8s.io` (avec metrics-server) | Prometheus (ou équivalent), kube-state-metrics |
| **traces** | par où est passée **une** requête, et où a-t-elle perdu du temps ? | traces de l'apiserver et du kubelet, au format OTLP | l'instrumentation des applications, un Collector, un stockage |

[L'exemple 9](exemples/09-observabilite-prometheus.md) branche `catalogue-api` sur
Prometheus ; cette note donne l'architecture générale. L'autre voie, une plateforme SaaS
qui instrumente les Pods à leur création, est dans [dynatrace.md](dynatrace.md) ; les
concepts communs (signaux, OpenTelemetry, SLO) dans
[observabilité](../Concepts%20transverses/observabilite.md).

## Notes

### 🗺️ Vue d'ensemble

![Logs, métriques et traces dans un cluster Kubernetes](assets/observabilite-pipelines.svg)

### 📜 Logs des conteneurs

Le runtime de conteneurs capte ce que chaque conteneur écrit sur **stdout** et **stderr**
et l'écrit dans des fichiers du nœud (sous `/var/log/pods` sous Linux), dans un format
commun à tous les runtimes (*CRI logging format*). `kubectl logs` passe par le kubelet, qui
lit directement ces fichiers.

| Comportement | Conséquence |
|---|---|
| le kubelet **fait tourner** les fichiers : `containerLogMaxSize` (10Mi par défaut), `containerLogMaxFiles` (5 par défaut) | `kubectl logs` ne lit que le **dernier** fichier : au plus 10 Mi, même si le Pod en a écrit 40 |
| après un redémarrage, le kubelet garde **un** conteneur terminé avec ses logs | `kubectl logs --previous` montre la vie précédente, pas les plus anciennes |
| un Pod évincé du nœud part **avec ses logs** | sans collecte, les logs d'un Pod évincé ou d'un nœud perdu sont perdus |

Kubernetes ne fournit **aucun stockage** de logs : il faut une architecture de collecte
« au niveau du cluster », dont le cycle de vie ne dépend ni des Pods ni des nœuds.

| Architecture | Principe | À retenir |
|---|---|---|
| **agent sur chaque nœud** | un DaemonSet lit les fichiers de logs de tous les conteneurs du nœud et les envoie au stockage | un seul agent par nœud, **aucun changement** dans les applications : la solution par défaut |
| **sidecar de relais** | un sidecar lit un fichier de l'application et le recopie sur **son** stdout | pour une application qui n'écrit que dans des fichiers ; double l'espace disque utilisé |
| **sidecar avec agent** | un agent de logs complet dans chaque Pod | coûteux en ressources ; ces logs ne passent plus par `kubectl logs` |
| **envoi direct** | l'application envoie elle-même ses logs au stockage | hors du périmètre de Kubernetes |

> [!TIP]
> Une application qui écrit dans **un seul** fichier : lui donner `/dev/stdout` comme
> destination plutôt que d'ajouter un sidecar de relais.

**Composants du système** : le kubelet et le runtime ne tournent pas dans des conteneurs ;
sur un nœud Linux avec systemd, ils écrivent dans **journald** (`journalctl -u kubelet`).
L'apiserver, le scheduler et le controller-manager tournent en Pods (souvent statiques) et
se lisent comme les autres. Leurs messages migrent vers un format **structuré**
(`"message" clé="valeur"`), et `--logging-format=json` les sort en JSON ; une partie des
lignes reste non structurée, l'outil d'analyse doit les accepter.

### 📣 Événements

Les **Events** (`kubectl events -n boutique`, ou la fin de `kubectl describe`) racontent ce
que les contrôleurs ont fait : planification, téléchargement d'image, sonde en échec,
éviction. Ce sont des objets de l'API, et l'apiserver ne les garde **qu'une heure** par
défaut (`--event-ttl`). Pour les conserver, il faut les collecter (le *receiver*
`k8sobjects` du Collector OpenTelemetry, ou Container insights sur AKS, ci-dessous).

### 📊 Deux pipelines de métriques

**Le pipeline de ressources** donne le **minimum** : CPU et mémoire des nœuds et des Pods,
pour l'autoscaling et `kubectl top`.

| Maillon | Rôle |
|---|---|
| kubelet (code de cAdvisor) | mesure l'usage des conteneurs, l'expose sur `/metrics/resource` |
| **metrics-server** | interroge chaque kubelet, garde les valeurs **en mémoire, à court terme** |
| API `metrics.k8s.io` | servie par metrics-server à travers l'apiserver (couche d'agrégation, `APIService`) |
| HPA, VPA, `kubectl top` | lisent cette API |

Le CPU y est un **débit moyen** en cœurs ; la mémoire, le **working set** à l'instant de la
mesure (mémoire utilisée qui ne peut pas être libérée, plus une part de cache). Sans
metrics-server (ou un adaptateur équivalent), `kubectl top` et l'HPA sur CPU ne
fonctionnent pas.

**Le pipeline complet** donne tout le reste. Les composants (apiserver, scheduler,
controller-manager, kube-proxy, kubelet) exposent leurs métriques au **format Prometheus**
sur `/metrics` ; le kubelet ajoute `/metrics/cadvisor` (conteneurs), `/metrics/resource` et
`/metrics/probes`. Un collecteur (Prometheus, le plus souvent) les lit régulièrement et les
stocke. Pour faire réagir l'HPA à ces métriques, un **adaptateur** les publie dans les API
`custom.metrics.k8s.io` ou `external.metrics.k8s.io` ([autoscaling.md](autoscaling.md)).

**kube-state-metrics** complète le tableau : il lit l'**état des objets** dans l'API
(phase des Pods, réplicas disponibles, labels…) et l'expose en métriques, par exemple
`kube_pod_container_info`. C'est lui qui permet d'alerter sur « des Pods bloqués en
`Terminating` » ou « un Deployment sans réplica disponible ».

Lire `/metrics` sur l'apiserver demande un droit RBAC sur une URL qui n'est pas une
ressource :

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: prometheus
rules:
  - nonResourceURLs:                  # URL hors ressources de l'API
      - "/metrics"
    verbs:
      - get                           # lecture seule
```

> [!NOTE]
> **Stabilité des métriques** : une métrique de composant passe par les stades alpha,
> beta, stable, puis dépréciée, cachée et supprimée. Une métrique **stable** n'est ni
> renommée ni supprimée sans dépréciation ; une métrique **alpha** peut changer à tout
> moment. Une métrique dépréciée l'annonce dans son texte d'aide
> (`(Deprecated since 1.15.0)`) : à surveiller avant une montée de version
> ([cycle-de-vie-cluster.md](cycle-de-vie-cluster.md)).

### 🧵 Traces

Une **trace** suit une requête à travers les services : chaque étape est un *span*, avec
sa durée et son parent.

**Les composants du cluster** savent produire des traces (stable depuis Kubernetes 1.34
pour l'apiserver et le kubelet) au format **OTLP**, envoyées en gRPC sur le port **4317**
par défaut. L'apiserver crée des spans pour les requêtes reçues et pour ses appels sortants
(webhooks d'admission, etcd) : utile pour savoir quel webhook ralentit les écritures
([admission-politiques.md](admission-politiques.md)). On l'active par un fichier passé à
`--tracing-config-file`, donc sur un plan de contrôle qu'on administre soi-même :

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: TracingConfiguration
# endpoint: localhost:4317            # défaut : un Collector OTLP local
samplingRatePerMillion: 100           # 100 requêtes sur un million, soit 1 sur 10 000
```

**Les applications** s'instrumentent avec **OpenTelemetry** (OTel) : le SDK dans le code,
ou l'**auto-instrumentation**. L'opérateur OpenTelemetry sait l'injecter dans les Pods
(.NET, Java, Node.js, Python, Go) : on décrit l'envoi dans une ressource `Instrumentation`,
puis on annote les Pods.

```yaml
apiVersion: opentelemetry.io/v1alpha1
kind: Instrumentation
metadata:
  name: instrumentation
  namespace: boutique
spec:
  exporter:
    endpoint: http://otel-collector:4318   # Collector, OTLP en HTTP (http/protobuf)
  propagators:                             # en-têtes transmis d'un service à l'autre
    - tracecontext                         # W3C Trace Context
    - baggage
  sampler:
    type: parentbased_traceidratio         # suit la décision du service appelant
    argument: "1"                          # traces qui démarrent ici : ratio 1 = 100 %
```

| Langage | Annotation sur le template de Pod |
|---|---|
| Java | `instrumentation.opentelemetry.io/inject-java: "true"` |
| Python | `instrumentation.opentelemetry.io/inject-python: "true"` |
| Node.js | `instrumentation.opentelemetry.io/inject-nodejs: "true"` |
| .NET | `instrumentation.opentelemetry.io/inject-dotnet: "true"` |
| Go | `instrumentation.opentelemetry.io/inject-go: "true"` (fonctionnalité à activer dans l'opérateur) |

**Le Collector OpenTelemetry** reçoit, enrichit et réexpédie les trois signaux. Bonne
pratique : les applications envoient au Collector, **pas directement** au stockage (secrets
au même endroit, nouvelles tentatives gérées hors de l'application, métadonnées ajoutées).
Deux façons de le déployer, souvent combinées :

| Composant | Rôle | Déploiement conseillé |
|---|---|---|
| processeur `k8sattributes` | ajoute namespace, Pod, nœud… à chaque span, métrique, log : **indispensable** pour recouper les signaux | agent ou gateway |
| receiver `kubeletstats` | métriques des nœuds, Pods, conteneurs depuis le kubelet | **DaemonSet** (agent) |
| receiver `filelog` | logs des conteneurs depuis les fichiers du nœud | **DaemonSet** (agent) |
| receiver `k8s_cluster` | métriques de l'état du cluster (phases, conditions des nœuds) | **une seule** instance (sinon doublons) |
| receiver `k8sobjects` | objets de l'API, surtout les **Events** | **une seule** instance (sinon doublons) |
| receiver `otlp` | traces, métriques et logs des applications | agent ou gateway |

### ☁️ Sur AKS

| Brique Azure | Ce qu'elle collecte |
|---|---|
| **Container insights** | logs stdout / stderr et Events de chaque nœud, par une version conteneurisée de l'agent Azure Monitor ; stockage dans un espace **Log Analytics** |
| **Prometheus managé** (Azure Monitor) | métriques au format Prometheus, sans Prometheus à exploiter ; y compris des métriques du **plan de contrôle** (apiserver, etcd, scheduler) |
| **Grafana** (tableaux de bord Azure Monitor, ou Azure Managed Grafana) | tableaux de bord prêts pour Kubernetes |
| **journaux de ressource** du plan de contrôle | `kube-apiserver`, `kube-audit`, `kube-scheduler`… : **rien n'est collecté** tant qu'on n'a pas créé de *diagnostic setting* |
| **Application Insights** | traces distribuées, métriques et logs des applications (OpenTelemetry) |

Le détail côté Azure (espaces de stockage, coûts, alertes, groupe d'actions) est dans
[supervision.md](../Azure/supervision.md).

AKS Automatic active Prometheus managé, Container insights et les tableaux de bord par
défaut ; sur AKS Standard, c'est à activer soi-même.

> [!CAUTION]
> Les journaux **`kube-audit`** coûtent cher : chaque `get` et chaque `list` de chaque
> client y passe. Collecter plutôt **`kube-audit-admin`**, qui les exclut, et ne garder
> `kube-audit` que pendant une enquête.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Les logs vivent avec le nœud** : sans agent de collecte, un nœud supprimé (montée de
>   version, autoscaler) emporte les logs de ses Pods.
> - **metrics-server n'est pas un outil de supervision** : valeurs en mémoire, sans
>   historique, réservées à l'autoscaling et à `kubectl top`. Pour des tableaux de bord et
>   des alertes, Prometheus ou équivalent.
> - **Cardinalité** : chaque combinaison de labels d'une métrique est une série à stocker.
>   Un label `user_id` ou `request_id` fait exploser le stockage ; ces détails vont dans
>   les logs ou les traces.
> - **Échantillonnage des traces** : c'est l'un des leviers les plus efficaces pour réduire
>   le coût. Un échantillonnage décidé d'après l'identifiant de trace (`traceidratio`,
>   ratio entre 0 et 1) garde des traces **entières**, sans span manquant ; la variante
>   `parentbased_…` suit la décision du service appelant.
> - **Un format par flux** : ne pas mélanger deux formats de log sur le même stdout ; un
>   sidecar par fichier si l'application en écrit plusieurs.

## Références

- [Logging Architecture](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
- [System Logs](https://kubernetes.io/docs/concepts/cluster-administration/system-logs/)
- [Metrics for Kubernetes System Components](https://kubernetes.io/docs/concepts/cluster-administration/system-metrics/)
- [Resource metrics pipeline](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/)
- [Tools for Monitoring Resources](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-usage-monitoring/)
- [Metrics for Kubernetes Object States (kube-state-metrics)](https://kubernetes.io/docs/concepts/cluster-administration/kube-state-metrics/)
- [Traces For Kubernetes System Components](https://kubernetes.io/docs/concepts/cluster-administration/system-traces/)
- [OpenTelemetry : composants du Collector pour Kubernetes](https://opentelemetry.io/docs/platforms/kubernetes/collector/components/)
- [OpenTelemetry Operator : auto-instrumentation](https://opentelemetry.io/docs/platforms/kubernetes/operator/automatic/)
- [AKS : supervision avec Azure Monitor](https://learn.microsoft.com/azure/aks/monitor-aks)
