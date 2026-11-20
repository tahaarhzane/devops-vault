# Vérification — Kubernetes/workloads-deployment.md

Double vérification de [workloads-deployment.md](../../Kubernetes/workloads-deployment.md).

Re-vérification R1 (note écrite avant la mise en place des fiches). Aucune correction nécessaire.

```yaml
note: Kubernetes/workloads-deployment.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Deployment : nouveau ReplicaSet à chaque changement de template, montée progressive'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: A new ReplicaSet is created, and the Deployment gradually scales it up while scaling
  - affirmation: 'ReplicaSet : maintient un nombre de réplicas'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/replicaset.md
    citation: A ReplicaSet's purpose is to maintain a stable set of replica Pods running at any given time.
  - affirmation: RollingUpdate par défaut, ou Recreate
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: '`.spec.strategy.type` can be "Recreate" or "RollingUpdate". "RollingUpdate" is

  the default value.'
  - affirmation: 'Recreate : anciens Pods tués avant les nouveaux'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: All existing Pods are killed before new ones are created when `.spec.strategy.type==Recreate`.
  - affirmation: maxUnavailable / maxSurge 25 % par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: 'RollingUpdateStrategy:  25% max unavailable, 25% max surge'
  - affirmation: 'canary : plusieurs Deployments'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: can create multiple Deployments, one for each release, following the canary pattern described in
  - affirmation: backend choisi au hasard par kube-proxy (iptables)
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: random.
  - affirmation: ancien ReplicaSet gardé à 0 ; rollback impossible une fois supprimé
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: once an old ReplicaSet is deleted, you lose the ability to rollback to that revision of Deployment.
  - affirmation: revisionHistoryLimit 10 par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: By default, 10 old ReplicaSets will be kept
  - affirmation: Blue/Green, routage fin par Ingress ou mesh
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    manuel: 'motifs construits par-dessus le Deployment (non natifs : seules Recreate et RollingUpdate existent, citation ci-dessus)'
```
