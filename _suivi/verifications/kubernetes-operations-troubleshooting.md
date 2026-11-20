# Vérification — Kubernetes/operations-troubleshooting.md

Double vérification de [operations-troubleshooting.md](../../Kubernetes/operations-troubleshooting.md).

Re-vérification R3 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- PDB : « upscale du cluster » remplacé par le retrait de nœuds par l'autoscaler (une montée en charge n'évince rien) ;
- OOMKilled : visible dans le `Last State` du conteneur, pas dans les événements ;
- ajout de `kubectl debug` pour les images sans shell.

```yaml
note: Kubernetes/operations-troubleshooting.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'drain : éviction en respectant les PDB'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/safely-drain-node.md
    citation: have been safely evicted (respecting the desired graceful termination period,
  - affirmation: --ignore-daemonsets nécessaire
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/safely-drain-node.md
    citation: '`--ignore-daemonsets` with `kubectl` to successfully drain the node.'
  - affirmation: 'PDB : perturbations volontaires (dont autoscaling de nœuds)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: of cluster (node) autoscaling may cause voluntary disruptions to defragment and compact nodes.
  - affirmation: 'PDB : pas les pannes involontaires'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md
    citation: '[Involuntary disruptions](#voluntary-and-involuntary-disruptions) cannot be prevented by PDBs'
  - affirmation: OOMKilled dans Last State
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/manage-resources-containers.md
    citation: "    Last State:     Terminated\n      Reason:       OOMKilled"
  - affirmation: kubectl rollout restart / undo
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_rollout/_index.md
    manuel: commandes kubectl rollout (status, history, undo --to-revision, restart) relues dans l'aide kubectl
  - affirmation: 'kubectl top : metrics-server'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/manage-resources-containers.md
    manuel: kubectl top lit l'API metrics.k8s.io servie par metrics-server (voir fiche observabilite-cluster)
```
