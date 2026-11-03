# Vérification — Kubernetes/observabilite-cluster.md

Double vérification de [observabilite-cluster.md](../../Kubernetes/observabilite-cluster.md).

Corrections apportées pendant la vérification :
- « impossible sur un plan de contrôle géré comme AKS » retiré (non sourcé) : remplacé par
  « sur un plan de contrôle qu'on administre soi-même » ;
- point de vigilance sur l'échantillonnage réécrit d'après la doc OpenTelemetry (coût,
  traces entières, `parentbased_…`) ; commentaire du ratio corrigé (il ne s'applique
  qu'aux traces qui démarrent dans le service) ;
- « écrire en JSON » retiré du dernier point : la doc dit seulement de ne pas mélanger deux
  formats sur un même flux ;
- version de l'API `metrics.k8s.io` volontairement non citée (la doc montre `v1`,
  metrics-server sert historiquement `v1beta1`) ;
- schéma : ligne « Logs » réalignée sur les colonnes source / collecte / stockage / usage.

Découverte reportée : `observabilite-probes.md` affirmait « pas de rotation gérée par
Kubernetes » ; le kubelet fait tourner les logs (stable depuis 1.21). Section corrigée et
renvoyée vers cette note.

```yaml
note: Kubernetes/observabilite-cluster.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "le runtime capte stdout et stderr"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "A container runtime handles and redirects any output generated to a containerized application's `stdout` and `stderr` streams."
  - affirmation: "format commun CRI"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "the integration with the kubelet is standardized as the _CRI logging format_."
  - affirmation: "fichiers sous /var/log/pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "By default, kubelet directs your container runtime to write logs into directories within `/var/log/pods`."
  - affirmation: "kubectl logs : le kubelet lit les fichiers"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "the kubelet on the node handles the request and reads directly from the log file."
  - affirmation: "le kubelet fait tourner les logs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "The kubelet is responsible for rotating container logs and managing the logging directory structure."
  - affirmation: "10Mi et 5 fichiers par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "`containerLogMaxSize` (default 10Mi) and `containerLogMaxFiles` (default 5)"
  - affirmation: "kubectl logs ne lit que le dernier fichier"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Only the contents of the latest log file are available through `kubectl logs`."
  - affirmation: "exemple des 40 Mi"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "if a Pod writes 40 MiB of logs and the kubelet rotates logs after 10 MiB, running `kubectl logs` returns at most 10MiB of data."
  - affirmation: "un conteneur terminé gardé avec ses logs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "By default, if a container restarts, the kubelet keeps one terminated container with its logs."
  - affirmation: "kubectl logs --previous"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "You can use `kubectl logs --previous` to retrieve logs from a previous instantiation of a container."
  - affirmation: "Pod évincé : logs perdus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "If a pod is evicted from the node, all corresponding containers are also evicted, along with their logs."
  - affirmation: "aucun stockage de logs fourni"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Kubernetes does not provide a native storage solution for log data."
  - affirmation: "cycle de vie indépendant des Pods et nœuds"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "In a cluster, logs should have a separate storage and lifecycle independent of nodes, pods, or containers."
  - affirmation: "agent en DaemonSet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "it is recommended to run the agent as a `DaemonSet`."
  - affirmation: "agent : lit les fichiers de tous les conteneurs du nœud"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Commonly, the logging agent is a container that has access to a directory with log files from all of the application containers on that node."
  - affirmation: "un agent par nœud, sans changement des applications"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Node-level logging creates only one agent per node and doesn't require any changes to the applications running on the node."
  - affirmation: "sidecar de relais vers son stdout"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Each sidecar container prints a log to its own `stdout` or `stderr` stream."
  - affirmation: "sidecar de relais : double l'espace disque"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "can double how much storage you need on the node."
  - affirmation: "sidecar avec agent : coûteux"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Using a logging agent in a sidecar container can lead to significant resource consumption."
  - affirmation: "sidecar avec agent : pas de kubectl logs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "you won't be able to access those logs using `kubectl logs` because they are not controlled by the kubelet."
  - affirmation: "envoi direct hors périmètre"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Cluster-logging that exposes or pushes logs directly from every application is outside the scope of Kubernetes."
  - affirmation: "un seul fichier : /dev/stdout"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "it's recommended to set `/dev/stdout` as the destination rather than implement the streaming sidecar container approach."
  - affirmation: "kubelet et runtime hors conteneurs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "The kubelet and container runtime do not run in containers."
  - affirmation: "journald avec systemd"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "On Linux nodes that use systemd, the kubelet and container runtime write to journald by default."
  - affirmation: "journalctl -u kubelet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "`journalctl -u kubelet`"
  - affirmation: "apiserver, scheduler, controller-manager en Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "The Kubernetes scheduler, controller manager, and API server run within pods"
  - affirmation: "ne pas mélanger deux formats sur un flux"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "It is not recommended to write log entries with different formats to the same log stream"
  - affirmation: "un sidecar par fichier"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: "Each sidecar container could tail a particular log file from a shared volume"
  - affirmation: "format structuré clé=valeur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-logs.md
    citation: '<klog header> "<message>" <key1>="<value1>" <key2>="<value2>"'
  - affirmation: "--logging-format=json"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-logs.md
    citation: "The `--logging-format=json` flag changes the format of logs from klog native format to JSON format."
  - affirmation: "lignes non structurées à accepter"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-logs.md
    citation: "When parsing log files, you must also handle unstructured log messages."
  - affirmation: "kubectl events"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_events/_index.md
    citation: "Prints a table of the most important information about events."
  - affirmation: "événements conservés une heure par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/kube-apiserver.md
    citation: "--event-ttl duration&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Default: 1h0m0s"
  - affirmation: "--event-ttl : durée de rétention des événements"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/kube-apiserver.md
    citation: "Amount of time to retain events."
  - affirmation: "receiver k8sobjects : surtout les Events"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "The most common use case for this receiver is watching Kubernetes events"
  - affirmation: "pipeline de ressources : le minimum CPU et mémoire"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "only offers the minimum CPU and memory metrics to enable automatic scaling using HPA and / or VPA."
  - affirmation: "HPA et VPA lisent l'API"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "use data from the metrics API to adjust workload replicas and resources to meet customer demand."
  - affirmation: "kubectl top"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "You can also view these metrics using the `kubectl top` command."
  - affirmation: "cAdvisor dans le kubelet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "Daemon for collecting, aggregating and exposing container metrics included in Kubelet."
  - affirmation: "kubelet : /metrics/resource"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "Resource metrics are accessible using the `/metrics/resource` and `/stats` kubelet API endpoints."
  - affirmation: "metrics-server : en mémoire, court terme"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-usage-monitoring.md
    citation: "These metrics are collected by the lightweight, short-term, in-memory"
  - affirmation: "metrics-server interroge les kubelets et sert l'API par l'apiserver"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "The metrics-server fetches resource metrics from the kubelets and exposes them in the Kubernetes API server through the Metrics API for use by the HPA and VPA."
  - affirmation: "couche d'agrégation et APIService"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "and register an [APIService](/docs/reference/kubernetes-api/cluster-resources/api-service-v1/) for the `metrics.k8s.io` API."
  - affirmation: "CPU : débit moyen en cœurs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "CPU is reported as the average core usage measured in cpu units."
  - affirmation: "mémoire : working set à l'instant de la mesure"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "Memory is reported as the working set, measured in bytes, at the instant the metric was collected."
  - affirmation: "working set : mémoire non libérable"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: 'the "working set" is the amount of memory in-use that cannot be freed under memory pressure.'
  - affirmation: "working set : une part de cache"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "The working set metric typically also includes some cached (file-backed) memory"
  - affirmation: "sans metrics-server, pas d'API"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-metrics-pipeline.md
    citation: "You must deploy the metrics-server or alternative adapter that serves the Metrics API to be able to access it."
  - affirmation: "composants au format Prometheus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "Kubernetes components emit metrics in [Prometheus format]"
  - affirmation: "point /metrics"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "In most cases metrics are available on `/metrics` endpoint of the HTTP server."
  - affirmation: "kubelet : /metrics/cadvisor, /metrics/resource, /metrics/probes"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "`/metrics/cadvisor`, `/metrics/resource` and `/metrics/probes` endpoints."
  - affirmation: "collecte régulière par Prometheus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "or some other metrics scraper to periodically gather these metrics"
  - affirmation: "RBAC : ClusterRole sur /metrics"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "reading metrics requires authorization via a user, group or ServiceAccount with a ClusterRole that allows accessing `/metrics`."
  - affirmation: "stades de vie d'une métrique"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "Alpha metric → Beta metric → Stable metric → Deprecated metric → Hidden metric → Deleted metric"
  - affirmation: "métrique stable ni supprimée ni renommée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "A stable metric without a deprecated signature will not be deleted or renamed"
  - affirmation: "métrique alpha sans garantie"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "Alpha metrics have no stability guarantees. These metrics can be modified or deleted at any time."
  - affirmation: "texte d'aide d'une métrique dépréciée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-metrics.md
    citation: "(Deprecated since 1.15.0)"
  - affirmation: "adaptateur custom.metrics / external.metrics"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/resource-usage-monitoring.md
    citation: "exposes them to Kubernetes via an adapter by implementing either the `custom.metrics.k8s.io` or `external.metrics.k8s.io` API."
  - affirmation: "kube-state-metrics : état des objets"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/kube-state-metrics.md
    citation: "can connect to the Kubernetes API server and expose a HTTP endpoint with metrics generated from the state of individual objects in the cluster."
  - affirmation: "kube-state-metrics : labels, statut, phase"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/kube-state-metrics.md
    citation: "It exposes various information about the state of objects like labels and annotations, startup and termination times, status or the phase the object currently is in."
  - affirmation: "kube_pod_container_info"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/kube-state-metrics.md
    citation: "For example, containers running in pods create a `kube_pod_container_info` metric."
  - affirmation: "alerte Pods bloqués en Terminating"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/kube-state-metrics.md
    citation: "the following alert will fire if there are pods that have been in a `Terminating` state for more than 5 minutes"
  - affirmation: "traces des composants : opérations et durées"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "System component traces record the latency of and relationships between operations in the cluster."
  - affirmation: "format OTLP en gRPC"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "Kubernetes components emit traces using the [OpenTelemetry Protocol](https://opentelemetry.io/docs/specs/otlp/) with the gRPC exporter"
  - affirmation: "port 4317 par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "By default, Kubernetes components export traces using the grpc exporter for OTLP on the"
  - affirmation: "spans de l'apiserver : requêtes, webhooks, etcd"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "The kube-apiserver generates spans for incoming HTTP requests, and for outgoing requests to webhooks, etcd, and re-entrant requests."
  - affirmation: "--tracing-config-file"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "`--tracing-config-file=<path-to-config>`"
  - affirmation: "exemple : 1 requête sur 10 000"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "records spans for 1 in 10000 requests"
  - affirmation: "samplingRatePerMillion: 100"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "samplingRatePerMillion: 100"
  - affirmation: "endpoint par défaut localhost:4317"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/system-traces.md
    citation: "#endpoint: localhost:4317"
  - affirmation: "traces de l'apiserver stables depuis 1.34"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/APIServerTracing.md
    citation: '- stage: stable defaultValue: true fromVersion: "1.34"'
  - affirmation: "traces du kubelet stables depuis 1.34"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/KubeletTracing.md
    citation: '- stage: stable locked: true defaultValue: true fromVersion: "1.34"'
  - affirmation: "kubelet : CRI et serveurs HTTP instrumentés"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/KubeletTracing.md
    citation: "When enabled, kubelet CRI interface and authenticated http servers are instrumented to generate"
  - affirmation: "opérateur : .NET, Java, Node.js, Python, Go"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "auto-instrumentation libraries for .NET, Java, Node.js, Python, and Go services."
  - affirmation: "ressource Instrumentation"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "This is done via the [Instrumentation CRD]"
  - affirmation: "Go : fonctionnalité à activer"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "If you want to use Go auto-instrumentation, you need to enable the feature"
  - affirmation: "annotation Java"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: '- Java: `instrumentation.opentelemetry.io/inject-java: "true"`'
  - affirmation: "annotation Python"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: '- Python: `instrumentation.opentelemetry.io/inject-python: "true"`'
  - affirmation: "annotation Node.js"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: '- Node.js: `instrumentation.opentelemetry.io/inject-nodejs: "true"`'
  - affirmation: "annotation .NET"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: '- .NET: `instrumentation.opentelemetry.io/inject-dotnet: "true"`'
  - affirmation: "annotation Go"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: '- Go: `instrumentation.opentelemetry.io/inject-go: "true"`'
  - affirmation: "port 4318 : OTLP en HTTP"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "example uses `http://demo-collector:4318`, which will connect to the `http` port"
  - affirmation: "tracecontext = W3C Trace Context"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/configuration/sdk-environment-variables.md
    citation: '- `"tracecontext"`: [W3C Trace Context](https://www.w3.org/TR/trace-context/)'
  - affirmation: "parentbased_traceidratio : suit le parent, ratio à la racine"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/configuration/sdk-environment-variables.md
    citation: '- `"parentbased_traceidratio"`: `ParentBased(root=TraceIdRatioBased)`'
  - affirmation: "ratio entre 0 et 1"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/configuration/sdk-environment-variables.md
    citation: "Sampling probability, a number in the [0..1] range"
  - affirmation: "bonne pratique : passer par un Collector"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "It is a best practice to send telemetry from containers to an"
  - affirmation: "Collector : secrets, nouvelles tentatives, métadonnées"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: "The Collector helps simplify secret management, decouples data export problems (such as a need to do retries) from your apps, and lets you add additional data to your telemetry"
  - affirmation: "k8sattributes indispensable"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "Any collector receiving application data should use it."
  - affirmation: "k8sattributes ajoute les métadonnées aux trois signaux"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "extracts their metadata, and adds the extracted metadata to spans, metrics, and logs as resource attributes."
  - affirmation: "kubeletstats"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "pulls node, pod, and container metrics from the API server on a kubelet."
  - affirmation: "filelog"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "collects Kubernetes logs and application logs written to stdout/stderr."
  - affirmation: "kubeletstats et filelog : DaemonSet de préférence"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "| DaemonSet (agent) | Preferred"
  - affirmation: "k8s_cluster : état du cluster"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "Use this receiver to answer questions about pod phases, node conditions, and other cluster-wide questions."
  - affirmation: "k8s_cluster et k8sobjects : une seule instance"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "only one instance of the receiver is needed across the cluster in order to collect all the data."
  - affirmation: "plusieurs réplicas : doublons"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "Yes, but more than one replica results in duplicate data"
  - affirmation: "receiver OTLP pour les applications"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/collector/components.md
    citation: "For application traces, metrics, or logs, we recommend the"
  - affirmation: "échantillonnage : levier de coût"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: "Sampling is one of the most effective ways to reduce the costs of observability"
  - affirmation: "décision d'après l'identifiant de trace"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: "a sampling decision is made based on the trace ID and the desired percentage of traces to sample."
  - affirmation: "traces entières, sans span manquant"
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: "This ensures that whole traces are sampled - no missing spans"
  - affirmation: "chaque combinaison de labels = une série"
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/practices/naming.md
    citation: "every unique combination of key-value label pairs represents a new time series"
  - affirmation: "pas d'identifiants utilisateur en label"
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/practices/naming.md
    citation: "Do not use labels to store dimensions with high cardinality (many different label values), such as user IDs"
  - affirmation: "Container insights : agent Azure Monitor conteneurisé"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Uses a containerized version of the [Azure Monitor Agent]"
  - affirmation: "Container insights : stdout, stderr et Events"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "to collect `stdout` and `stderr` logs and Kubernetes events from each node in your cluster."
  - affirmation: "Container insights : Log Analytics"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Container insights collects various logs and performance data from a cluster and stores them in a [Log Analytics workspace]"
  - affirmation: "Prometheus managé"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "The managed service for Prometheus in Azure Monitor is a fully managed Prometheus-compatible monitoring solution."
  - affirmation: "métriques du plan de contrôle"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "AKS also exposes metrics from critical control plane components like the API server, etcd, and the scheduler through the managed service for Prometheus in Azure Monitor."
  - affirmation: "tableaux Grafana prêts"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Multiple predefined Grafana dashboards are available for monitoring Kubernetes"
  - affirmation: "tableaux Azure Monitor avec Grafana / Azure Managed Grafana"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "| Azure Managed Grafana | Optional | Optional |"
  - affirmation: "journaux du plan de contrôle : rien sans diagnostic setting"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Resource logs aren't collected and stored until you create a diagnostic setting to route them to at least one location."
  - affirmation: "catégorie kube-apiserver"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: '"category": "kube-apiserver"'
  - affirmation: "catégorie kube-scheduler"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: '"category": "kube-scheduler"'
  - affirmation: "Application Insights : traces distribuées"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "collects logs, metrics, and distributed traces."
  - affirmation: "Application Insights et OpenTelemetry"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Enable Azure Monitor OpenTelemetry"
  - affirmation: "AKS Automatic : activé par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "For AKS Automatic clusters, monitoring is enabled by default with managed Prometheus, Container insights, and Azure Monitor dashboards preconfigured."
  - affirmation: "AKS Standard : à activer"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "For AKS Standard clusters, you must manually enable monitoring"
  - affirmation: "kube-audit coûteux"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "You can incur substantial cost when you collect resource logs for AKS, particularly for _kube-audit_ logs."
  - affirmation: "kube-audit-admin exclut get et list"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Enable collection from `kube-audit-admin`, which excludes the `get` and `list` audit events."
  - affirmation: "désactiver kube-audit hors besoin"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: "Disable `kube-audit` logging when not required."
```
