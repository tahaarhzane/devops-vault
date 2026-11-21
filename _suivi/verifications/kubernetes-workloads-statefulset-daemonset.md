# Vérification — Kubernetes/workloads-statefulset-daemonset.md

Double vérification de [workloads-statefulset-daemonset.md](../../Kubernetes/workloads-statefulset-daemonset.md).

Re-vérification R1 (note écrite avant la mise en place des fiches). Aucune correction nécessaire.

```yaml
note: Kubernetes/workloads-statefulset-daemonset.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'StatefulSet : identité réseau stable et unique'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: '* Stable, unique network identifiers.'
  - affirmation: stockage persistant stable
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: '* Stable, persistent storage.'
  - affirmation: 'ordre : prédécesseurs Running et Ready'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: Before a scaling operation is applied to a Pod, all of its predecessors must be Running and Ready.
  - affirmation: 'suppression : ordre inverse'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: When Pods are being deleted, they are terminated in reverse order, from {N-1..0}.
  - affirmation: 'supprimer le StatefulSet : aucune garantie d''ordre ; scaler à 0 d''abord'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: StatefulSets do not provide any guarantees on the termination of pods when a StatefulSet is
  - affirmation: scaler à 0 avant suppression
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: possible to scale the StatefulSet down to 0 prior to deletion.
  - affirmation: OrderedReady par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: '`OrderedReady` pod management is the default for StatefulSets.'
  - affirmation: 'Parallel : création/suppression en parallèle'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: '`Parallel` pod management tells the StatefulSet controller to launch or'
  - affirmation: 'DaemonSet : une copie sur tous (ou certains) nœuds'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/daemonset.md
    citation: A _DaemonSet_ ensures that all (or some) Nodes run a copy of a Pod.
  - affirmation: nœud ajouté / retiré
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/daemonset.md
    citation: As nodes are added to the
  - affirmation: 'usages : stockage, logs, monitoring'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/daemonset.md
    citation: '- running a logs collection daemon on every node'
```
