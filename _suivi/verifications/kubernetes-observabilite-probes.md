# Vérification — Kubernetes/observabilite-probes.md

Double vérification de [observabilite-probes.md](../../Kubernetes/observabilite-probes.md).

Re-vérification R3 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- readiness en échec : l'IP du pod est retirée des **EndpointSlices** (et non plus « des Endpoints », API dépréciée) ; note et schéma ;
- sans readinessProbe : le conteneur est prêt dès qu'il a démarré (résultat `Success` par défaut), pas « dès sa création ».

```yaml
note: Kubernetes/observabilite-probes.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'startupProbe : liveness et readiness attendent'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: 'Liveness probes do not wait for readiness probes to succeed. If you want to

  wait before executing a liveness probe, you can either define

  `initialDelaySeconds` or use a [startup probe](#startup-probe).'
  - affirmation: 'liveness : redémarre le conteneur'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: the kubelet restarts that container.
  - affirmation: 'liveness : seulement pour un échec irrécupérable (deadlock)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: unrecoverable application failure, for example a deadlock.
  - affirmation: 'liveness mal faite : pannes en cascade'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: Incorrect implementation of liveness probes can lead to cascading failures.
  - affirmation: 'readiness : IP retirée des EndpointSlices'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: controller removes the Pod's IP address from the EndpointSlices of all Services
  - affirmation: 'sans probe : Success'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: 'If a container does not provide a particular probe, the kubelet always

  considers the result as `Success`.'
  - affirmation: 'httpGet : 200 à 399'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes.md
    citation: Any code greater than or equal to 200 and less than 400 indicates success.
  - affirmation: 'grpc : health check gRPC'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: should implement [gRPC health checks](https://grpc.io/grpc/core/md_doc_health-checking.html).
  - affirmation: 'logs : stdout/stderr, kubectl logs --previous'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    citation: kubectl logs --previous
  - affirmation: rotation 10 Mi × 5 par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/logging.md
    manuel: déjà vérifiée dans la fiche observabilite-cluster (containerLogMaxSize 10Mi, containerLogMaxFiles 5)
```
