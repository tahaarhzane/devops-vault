# Vérification — Kubernetes/exemples/06-hpa-pdb-priorityclass.md

Double vérification de [06-hpa-pdb-priorityclass.md](../../Kubernetes/exemples/06-hpa-pdb-priorityclass.md).

Re-vérification (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- AKS et PDB `maxUnavailable: 0` : la montée ne « échoue pas au bout du délai de drain » ; AKS refuse de la commencer (`UnsatisfiablePDB`, contrôle préalable). L'arrêt au bout du délai (30 min) vaut pour les autres PDB bloquants, et l'opération reprend à la suivante. Même correction dans l'exemple 12 et dans cycle-de-vie-cluster.md ;
- PriorityClass : « changer la `value` ne touche pas les Pods existants » remplacé par la règle de l'API (`value` et `preemptionPolicy` ne se modifient pas) ;
- metrics-server « installé par défaut sur AKS » ramené à ce que dit la doc AKS (fourni, avec son autoscaling vertical) ;
- `system-cluster-critical` : exemples alignés sur la doc (DNS, metrics-server).

```yaml
note: Kubernetes/exemples/06-hpa-pdb-priorityclass.md
verifie_le: 2026-11-03
verifications:
  - affirmation: metrics-server fourni par AKS
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-metrics-server-vertical-pod-autoscaler.md
    citation: With Azure Kubernetes Service (AKS), vertical pod autoscaling is enabled for the Metrics Server.
  - affirmation: 'autoscaling/v2 : mémoire et métriques custom'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: the `autoscaling/v2` API version which includes support for scaling on memory and custom metrics.
  - affirmation: utilisation en % des requests
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: value as a percentage of the equivalent
  - affirmation: 'sans request sur un conteneur : aucune décision pour cette métrique'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: Please note that if some of the Pod's containers do not have the relevant resource request set, CPU utilization for the Pod will not be defined and the autoscaler will not take any action for that metric.
  - affirmation: boucle toutes les 15 s
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: (and the default interval is 15 seconds).
  - affirmation: formule du nombre désiré
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: desiredReplicas = ceil\left\lceil currentReplicas \times \frac{currentMetricValue}{desiredMetricValue} \right\rceil
  - affirmation: tolérance 10 % par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: If you don't set this field, the HPA applies the default cluster-wide tolerance of 10%.
  - affirmation: 'comportement par défaut : scaleUp 100 % ou 4 Pods / 15 s, Max ; scaleDown 300 s, 100 % / 15 s'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: "behavior:\n  scaleDown:\n    stabilizationWindowSeconds: 300\n    policies:\n    - type: Percent\n      value: 100\n      periodSeconds: 15\n  scaleUp:\n    stabilizationWindowSeconds: 0\n    policies:\n    - type: Percent\n      value: 100\n      periodSeconds: 15\n    - type: Pods\n      value: 4\n      periodSeconds: 15\n    selectPolicy: Max"
  - affirmation: retirer spec.replicas sinon chaque apply remet la valeur
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: this will instruct Kubernetes to scale the current number of Pods to the value of the `spec.replicas` key.
  - affirmation: 'retirer replicas : retombée à 1 Pod'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: Upon the update, all Pods except 1 will begin their termination procedures.
  - affirmation: procédure edit-last-applied
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: 1. `kubectl apply edit-last-applied deployment/<deployment_name>`
  - affirmation: 'server-side apply : transfert de propriété'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: you can follow the [transferring ownership](/docs/reference/using-api/server-side-apply/#transferring-ownership)
  - affirmation: 'chart de l''exemple 2 : replicas omis si autoscaling.enabled'
    source: Kubernetes/exemples/02-deployment-helm.md
    manuel: 'relu dans l''exemple 2 : {{- if not .Values.autoscaling.enabled }} autour de replicas ; le chart ne contient pas d''HPA'
  - affirmation: 'PDB : perturbations volontaires par l''API Eviction (drain)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: respect PodDisruptionBudgets by calling the [Eviction API](/docs/tasks/administer-cluster/safely-drain-node/#eviction-api)
  - affirmation: 'autoscaling du cluster : perturbation volontaire'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: of cluster (node) autoscaling may cause voluntary disruptions to defragment and compact nodes.
  - affirmation: 'suppression de Pod : contourne le PDB'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: deleting deployments or pods bypasses Pod Disruption Budgets.
  - affirmation: 'pannes involontaires : non empêchées'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: '[Involuntary disruptions](#voluntary-and-involuntary-disruptions) cannot be prevented by PDBs'
  - affirmation: rolling update non limité par le PDB
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: are not limited by PDBs when doing rolling upgrades.
  - affirmation: 'scale down de l''HPA : suppression de Pods par le contrôleur, pas une éviction'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    manuel: 'raisonnement : l''HPA change spec.replicas, le ReplicaSet supprime des Pods sans passer par l''API Eviction (cf. « deleting deployments or pods bypasses »)'
  - affirmation: 'maxUnavailable 1 : marche quelle que soit l''échelle'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: 'Possible Solution 1: set maxUnavailable to 1 (works with varying scale of application).'
  - affirmation: 'AlwaysAllow : Pods non sains évincés quel que soit le budget'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: Running pods (`.status.phase="Running"`), but not yet healthy are considered disrupted and can be evicted regardless of whether the criteria in a PDB is met.
  - affirmation: défaut IfHealthyBudget
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: The default behavior when no policy is specified corresponds to the `IfHealthyBudget` policy.
  - affirmation: IfHealthyBudget bloque le drain avec des Pods en CrashLoopBackOff
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: This has negative implications for draining nodes, which can be blocked by misbehaving applications that are guarded by a PDB.
  - affirmation: AlwaysAllow recommandé
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: It is recommended to set `AlwaysAllow` [Unhealthy Pod Eviction Policy]
  - affirmation: 'application à instance unique : pas de PDB'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: 'Possible Solution 1: Do not use a PDB and tolerate occasional downtime.'
  - affirmation: ou PDB maxUnavailable 0, supprimé puis recréé par un humain
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: and then delete the PDB to indicate readiness for disruption. Recreate afterwards.
  - affirmation: 'AKS : contrôle préalable des PDB à maxUnavailable 0'
    source: https://raw.githubusercontent.com/MicrosoftDocs/SupportArticles-docs/main/support/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error.md
    citation: Before starting an upgrade operation, AKS checks the cluster for any existing [Pod Disruption Budgets (PDBs)](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/#pod-disruption-budgets) that have the `maxUnavailable` parameter set to 0.
  - affirmation: code UnsatisfiablePDB
    source: https://raw.githubusercontent.com/MicrosoftDocs/SupportArticles-docs/main/support/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error.md
    citation: '> Code: UnsatisfiablePDB'
  - affirmation: délai de drain 30 min par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: The default node drain timeout value is 30 minutes.
  - affirmation: 'délai écoulé : la montée s''arrête, reprise à l''opération suivante'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: If the drain timeout value elapses and pods are still running, the upgrade operation stops. Any subsequent `PUT` operation resumes the stopped upgrade.
  - affirmation: préemption
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: Preemption removes existing Pods from a cluster under resource pressure
  - affirmation: 'kubelet : évince d''abord les priorités basses'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/node-pressure-eviction.md
    citation: will choose to evict pods of lowest Priority first.
  - affirmation: valeur max 1 milliard
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: A PriorityClass object can have any 32-bit integer value smaller than or equal to 1 billion.
  - affirmation: valeurs des classes système
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: their priority values are 2000000000 for `system-cluster-critical` and 2000001000 for `system-node-critical`.
  - affirmation: 'system-cluster-critical : DNS, metrics-server'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/guaranteed-scheduling-critical-addon-pods.md
    citation: Some of these add-ons are critical to a fully functional cluster, such as metrics-server, DNS, and UI.
  - affirmation: 'globalDefault : une seule classe'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: '`globalDefault` set to true can exist in the system.'
  - affirmation: preemptionPolicy par défaut PreemptLowerPriority
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: '`preemptionPolicy` defaults to `PreemptLowerPriority`,'
  - affirmation: 'Never : devant dans la file, sans préempter'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: 'Pods with `preemptionPolicy: Never` will be placed in the scheduling queue ahead of lower-priority pods, but they cannot preempt other pods.'
  - affirmation: priorité recopiée par l'admission
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: controller uses the `priorityClassName` field and populates the integer value of the priority.
  - affirmation: value et preemptionPolicy non modifiables
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/pkg/apis/scheduling/validation/validation.go
    citation: // set and are valid. PriorityClass does not allow updating name, value, and preemptionPolicy.
  - affirmation: PDB respecté au mieux par la préemption
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: PDB when preempting Pods, but respecting PDB is best effort.
  - affirmation: 'Pods sans classe : priorité 0'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md
    citation: the priority of Pods with no
  - affirmation: sorties de kubectl get hpa,pdb
    source: https://raw.githubusercontent.com/MicrosoftDocs/SupportArticles-docs/main/support/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error.md
    citation: NAME         MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
  - affirmation: 'hey : outil de charge'
    source: Kubernetes/exemples/06-hpa-pdb-priorityclass.md
    manuel: outil tiers github.com/rakyll/hey, cité comme exemple ; la NetworkPolicy de l'exemple 5 n'accepte vers l'API que le namespace edge (relu)
  - affirmation: VPA et HPA pas sur la même métrique
    source: https://raw.githubusercontent.com/kubernetes/autoscaler/master/vertical-pod-autoscaler/docs/known-limitations.md
    citation: Vertical Pod Autoscaler **should not be used with the [Horizontal Pod
  - affirmation: 'PostgreSQL : max_connections 100 par défaut'
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/config.sgml
    citation: The default is typically 100 connections
  - affirmation: mémoire rarement rendue par les runtimes
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    manuel: raisonnement d'exploitation (pas une affirmation de la doc), formulé comme une mise en garde
```
