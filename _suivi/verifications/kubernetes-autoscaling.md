# Vérification — Kubernetes/autoscaling.md

Double vérification de [autoscaling.md](../../Kubernetes/autoscaling.md).

Corrections apportées pendant la vérification :
- sources d'événements KEDA limitées à celles citées par la doc AKS (Prometheus et planning
  horaire retirés) ; ajout de la mise en garde officielle KEDA + HPA ;
- point « un Pod en secondes, un nœud en minutes » retiré : non sourcé ;
- libellé « quelques minutes après » du schéma remplacé par « une fois le nœud prêt ».

Découverte à reporter : `scheduling-avance.md` présente le redimensionnement en place comme
« encore limité » ; il est stable depuis 1.35 (à corriger en R3).

```yaml
note: Kubernetes/autoscaling.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "descente à zéro de l'HPA : métriques d'objet ou externes seulement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: "Scaling to zero is only supported for object and external metrics. It is not available for resource metrics (such as CPU or memory utilization), because those can only be measured on running Pods."
  - affirmation: "HPAScaleToZero bêta, actif par défaut depuis 1.37"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/HPAScaleToZero.md
    citation: "- stage: beta defaultValue: true fromVersion: \"1.37\""
  - affirmation: "KEDA projet CNCF graduated"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "It's a Cloud Native Computing Foundation (CNCF) Graduate project."
  - affirmation: "KEDA descend à zéro"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "- Scale workloads to zero when demand drops."
  - affirmation: "KEDA : métriques externes (Kafka, Event Hub) exposées à l'HPA"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "exposes external metrics to Horizontal Pod Autoscaler (HPA) in Kubernetes for autoscaling purposes such as messages in a Kafka topic, or number of events in an Azure event hub."
  - affirmation: "ne pas combiner ScaledObject et HPA ; KEDA utilise un HPA en coulisses"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "It's not recommended to combine KEDA's `ScaledObject` with a Horizontal Pod Autoscaler (HPA) to scale the same workload. They compete with each other because KEDA uses Horizontal Pod Autoscaler (HPA) in the backgrou"
  - affirmation: "HPA d'abord : création du ScaledObject en échec"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "If an HPA is created first, then a KEDA `ScaledObject` is created and the KEDA `ScaledObject` would fail to be created."
  - affirmation: "KEDA 2.15 : pod identity retirée, passer à la workload identity"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "KEDA version 2.15+ introduces a breaking change that [removes pod identity support]"
  - affirmation: "KEDA préconfiguré dans AKS Automatic, module dans AKS Standard"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/keda-about.md
    citation: "- **AKS Standard**: Enable KEDA by turning on the AKS managed add-on."
  - affirmation: "VPA : CRD à installer séparément"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "Unlike HorizontalPodAutoscaler, which is part of the core Kubernetes API, VPA must be installed separately in your cluster."
  - affirmation: "VPA : API autoscaling.k8s.io/v1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "The current stable API version is `autoscaling.k8s.io/v1`."
  - affirmation: "VPA : recommender, updater, admission controller"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "* The _recommender_, which analyzes resource usage and provides recommendations."
  - affirmation: "recommandations dans .status.recommendation"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "These recommendations are stored in the VerticalPodAutoscaler resource's `.status.recommendation` field."
  - affirmation: "admission controller VPA = webhook mutating"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "The _admission controller_ operates as a mutating webhook that intercepts Pod creation requests."
  - affirmation: "mode Off : recommandations non appliquées"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "but these recommendations are not automatically applied to Pods."
  - affirmation: "mode Initial : à la création seulement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "In _Initial_ mode, VPA only sets resource requests when Pods are first created."
  - affirmation: "mode Recreate : éviction"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "In _Recreate_ mode, VPA actively manages Pod resources by evicting Pods when their current resource requests differ significantly from recommendations."
  - affirmation: "mode InPlaceOrRecreate : en place, éviction sinon"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "In `InPlaceOrRecreate` mode, VPA attempts to update Pod resource requests and limits without restarting the Pod when possible."
  - affirmation: "mode InPlace : jamais d'éviction"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "this mode **never falls"
  - affirmation: "Auto déprécié depuis VPA 1.4.0, alias de Recreate"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "The `Auto` update mode is **deprecated since VPA version 1.4.0**."
  - affirmation: "VPA module géré sur AKS, préconfiguré dans AKS Automatic"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/vertical-pod-autoscaler.md
    citation: "AKS Automatic is production ready by default and includes VPA as a preconfigured cluster capability."
  - affirmation: "VPA déconseillé avec un HPA sur CPU/mémoire"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/vertical-pod-autoscaler.md
    citation: "We don't recommend using VPA with the [Horizontal Pod Autoscaler (HPA)][horizontal-pod-autoscaler-overview], which scales based on the same CPU and memory usage metrics."
  - affirmation: "VPA peut recommander plus que le cluster"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/vertical-pod-autoscaler.md
    citation: "VPA might recommend more resources than available in the cluster"
  - affirmation: "VPA : huit jours d'historique"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/vertical-pod-autoscaler.md
    citation: "The VPA Recommender only stores up to _eight days_ of historical data."
  - affirmation: "redimensionnement en place stable depuis 1.35"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/InPlacePodVerticalScaling.md
    citation: "- stage: stable locked: true defaultValue: true fromVersion: \"1.35\""
  - affirmation: "sous-ressource resize"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "kubectl patch pod <pod-name> --subresource resize --patch"
  - affirmation: "NotRequired par défaut, RestartContainer"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "* `NotRequired`: (Default) Apply the resource change to the running container without restarting it."
  - affirmation: "RestartContainer : redémarre le conteneur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "* `RestartContainer`: Restart the container to apply the new resource values."
  - affirmation: "classe QoS conservée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "* **QoS Class:** The Pod's original [Quality of Service (QoS) class](/docs/concepts/workloads/pods/pod-qos/)"
  - affirmation: "pas sur Windows"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "* **Operating System:** Windows pods do not support in-place resize."
  - affirmation: "swap : pas de redimensionnement de la mémoire"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "cannot resize memory requests"
  - affirmation: "condition PodResizePending"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/resize-container-resources.md
    citation: "* `type: PodResizePending`: The Kubelet cannot immediately grant the request."
  - affirmation: "autoscalers de nœuds : requests, pas usage réel"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/node-autoscaling.md
    citation: "Consolidation, like provisioning, only considers Pod resource requests and not real resource usage"
  - affirmation: "Cluster Autoscaler : réagit aux Pods en attente, pas à la pression"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "The cluster autoscaler scales up based on pending pods rather than CPU or memory pressure on nodes."
  - affirmation: "AKS : groupes de nœuds sur Virtual Machine Scale Sets"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "the underlying Virtual Machine Scale Sets handle zone allocation."
  - affirmation: "blocages du retrait d'un nœud : Pod sans contrôleur, PDB, sélecteurs"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "A pod disruption budget (PDB) that's too restrictive and doesn't allow the number of pods to fall below a certain threshold."
  - affirmation: "Pod sans contrôleur bloque"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "A directly created pod not backed by a controller object, such as a Deployment or ReplicaSet."
  - affirmation: "ne pas modifier les nœuds d'un pool autoscalé"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "**Don't make changes to individual nodes within the autoscaled node pools**."
  - affirmation: "paramètres scan-interval et scale-down-unneeded-time"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler-overview.md
    citation: "Reduce `scale-down-unneeded-time`, which is the amount of time a node should be unneeded before it's eligible for scale down."
  - affirmation: "NAP : Karpenter géré par AKS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/node-auto-provisioning.md
    citation: "NAP automatically deploys, configures, and manages Karpenter on your AKS clusters"
  - affirmation: "NAP choisit la configuration de VM d'après les Pods en attente"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/node-auto-provisioning.md
    citation: "NAP uses pending pod resource requirements to decide the optimal VM conf"
  - affirmation: "NAP : NodePool et AKSNodeClass"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/node-auto-provisioning.md
    citation: "| `NodePool` and `AKSNodeClass` |"
  - affirmation: "NAP préconfiguré dans AKS Automatic"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/node-auto-provisioning.md
    citation: "In AKS Automatic, NAP is preconfigured by default."
  - affirmation: "NAP : pas de Windows ni d'IPv6"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/node-auto-provisioning.md
    citation: "- Windows node pools aren't supported. - IPv6 clusters aren't supported."
```
