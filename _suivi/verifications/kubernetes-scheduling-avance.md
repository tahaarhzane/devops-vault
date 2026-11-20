# Vérification — Kubernetes/scheduling-avance.md

Double vérification de [scheduling-avance.md](../../Kubernetes/scheduling-avance.md).

Re-vérification R3 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- VPA : le redimensionnement en place n'est plus « encore limité » : stable depuis 1.35, utilisé par les modes `InPlaceOrRecreate` et `InPlace` ; lien vers autoscaling.md ;
- `tolerationSeconds` : la phrase « un taint NoExecute sans tolerationSeconds évince immédiatement » confondait taint et toleration ; réécrite d'après la doc ;
- ordre d'éviction QoS : précision de la doc (seuls les pods au-delà de leurs requests sont candidats ; la priorité compte aussi).

```yaml
note: Kubernetes/scheduling-avance.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'requests : base du choix du nœud par le scheduler'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/manage-resources-containers.md
    citation: When you specify the resource _request_ for containers in a Pod, the
  - affirmation: 'limits : appliquées par le kubelet et le runtime'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/manage-resources-containers.md
    citation: When you specify a resource _limit_ for a container, the {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} enforces those
  - affirmation: 'mémoire : OOMKilled au dépassement'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/manage-resources-containers.md
    citation: The `OOMKilled` reason shows that the container tried to use more memory than its limit.
  - affirmation: ordre d'éviction BestEffort, Burstable, Guaranteed
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-qos.md
    citation: Kubernetes will first evict `BestEffort` Pods running on that Node, followed by `Burstable` and
  - affirmation: seuls les pods au-delà de leurs requests sont candidats
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-qos.md
    citation: resource requests are candidates for eviction.
  - affirmation: 'Guaranteed : limit et request mémoire pour chaque conteneur'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-qos.md
    citation: '* Every Container in the Pod must have a memory limit and a memory request, both greater than zero.'
  - affirmation: taint control-plane, effets NoSchedule / PreferNoSchedule / NoExecute
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/taint-and-toleration.md
    citation: '`NoExecute`'
  - affirmation: 'NoExecute : non tolérants évincés immédiatement'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/taint-and-toleration.md
    citation: '  * Pods that do not tolerate the taint are evicted immediately'
  - affirmation: 'NoExecute : tolérants sans tolerationSeconds restent'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/taint-and-toleration.md
    citation: '  * Pods that tolerate the taint without specifying `tolerationSeconds` in'
  - affirmation: affinité requise / préférée
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/assign-pod-node.md
    citation: '`requiredDuringSchedulingIgnoredDuringExecution`'
  - affirmation: 'VPA : modes InPlaceOrRecreate et InPlace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: 'updateMode: "Recreate"  # Off, Initial, Recreate, InPlaceOrRecreate, InPlace'
  - affirmation: 'VPA : mise à jour en place sans éviction'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: Update Pod resources in place without eviction, when the cluster supports in-place Pod resource updates
  - affirmation: redimensionnement en place stable depuis 1.35
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/InPlacePodVerticalScaling.md
    citation: '- stage: stable locked: true defaultValue: true fromVersion: "1.35"'
  - affirmation: 'HPA : % de la request'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: value as a percentage of the equivalent
  - affirmation: 'HPA : métriques custom'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: the `autoscaling/v2` API version which includes support for scaling on memory and custom metrics.
  - affirmation: 'Cluster Autoscaler : nœuds selon les pods en attente'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/node-autoscaling.md
    manuel: 'doc Node Autoscaling relue : provisionnement de nœuds pour les pods non planifiables ; détails dans autoscaling.md (fiche K6)'
```
