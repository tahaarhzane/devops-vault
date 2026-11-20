# Vérification — Kubernetes/pods.md (sections ajoutées le 2026-10-30)

Double vérification des sections **Sidecars natifs**, **Arrêt d'un Pod** et **Déboguer** de
[pods.md](../../Kubernetes/pods.md). Les sections plus anciennes de la note seront vérifiées
avec la re-vérification R1 de la feuille de route.

Corrections apportées pendant la vérification :
- ligne « changer l'image d'un sidecar redémarre le conteneur, pas le Pod » retirée du tableau :
  vraie pour un Pod modifié en place, trompeuse pour un Deployment (le template change, donc
  un nouveau Pod) ;
- encadré sur la course arrêt / trafic réécrit d'après le KEP 3960, seule source officielle
  qui décrit le phénomène ;
- « --profile=sysadmin sera refusé » remplacé par « un conteneur éphémère privilégié sera
  refusé », que les Pod Security Standards confirment.

Re-vérification R1 (2026-11-20) : sections anciennes (Définition, Cycle de vie, Init containers, Ressources) ajoutées à la fiche ; aucune correction nécessaire.

```yaml
note: Kubernetes/pods.md
verifie_le: 2026-11-20
verifications:
  - affirmation: "sidecar natif = init container avec restartPolicy Always"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "In this example, the sidecar container is intentionally defined under `initContainers` with `restartPolicy: Always`."
  - affirmation: "sidecars actifs par défaut depuis 1.29"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "(the feature is active by default since Kubernetes v1.29)"
  - affirmation: "sidecars stables depuis 1.33"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/SidecarContainers.md
    citation: "- stage: stable defaultValue: true locked: true fromVersion: \"1.33\""
  - affirmation: "l'init suivant attend que le sidecar soit started (startupProbe)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "After a sidecar-style init container is running (the kubelet has set the `started` status for that init container to true), the kubelet then starts the next init container from the ordered `.spec.initContainers` list."
  - affirmation: "started dépend de la startupProbe"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "That status either becomes true because there is a process running in the container and no startup probe defined, or as a result of its `startupProbe` succeeding."
  - affirmation: "la readinessProbe du sidecar compte pour le Pod"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "If a `readinessProbe` is specified for this init container, its result will be used to determine the `ready` state of the Pod."
  - affirmation: "sidecars arrêtés après le conteneur principal, en ordre inverse"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "The sidecar containers are then shut down in the opposite order of their appearance in the Pod specification."
  - affirmation: "les sidecars acceptent des sondes, pas les init classiques"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "sidecar containers support [probes](/docs/concepts/workloads/pods/pod-lifecycle/#types-of-probe) to control their lifecycle."
  - affirmation: "un sidecar n'empêche pas un Job de se terminer"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "the sidecar container in each Pod does not prevent the Job from completing after the main container has finished."
  - affirmation: "conteneurs ordinaires : pas d'ordre de démarrage/arrêt contrôlé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/sidecar-containers.md
    citation: "but you don't need to control which containers start or stop first."
  - affirmation: "Pod Succeeded seulement quand tous les conteneurs sont terminés"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "All containers in the Pod have terminated in success, and will not be restarted."
  - affirmation: "action sleep des hooks stable depuis 1.34"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/PodLifecycleSleepAction.md
    citation: "- stage: stable locked: true defaultValue: true fromVersion: \"1.34\""
  - affirmation: "retrait des EndpointSlices en parallèle de l'arrêt"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "At the same time as the kubelet is starting graceful shutdown of the Pod, the control plane evaluates whether to remove that shutting-down Pod from EndpointSlice objects,"
  - affirmation: "endpoints en arrêt marqués ready=false"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "Terminating endpoints always have their `ready` status as `false`"
  - affirmation: "preStop exécuté par le kubelet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "in the Pod spec is not set to 0, the kubelet runs that hook inside of the container."
  - affirmation: "SIGTERM au processus 1 de chaque conteneur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "The kubelet triggers the container runtime to send a TERM signal to process 1 inside each container."
  - affirmation: "30 s par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "The default `terminationGracePeriodSeconds` setting is 30 seconds."
  - affirmation: "le délai de grâce inclut le preStop"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/containers/container-lifecycle-hooks.md
    citation: "grace period countdown begins before the `PreStop` hook is executed"
  - affirmation: "SIGKILL à l'expiration"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "The container runtime sends `SIGKILL` to any processes still running in any container in the Pod."
  - affirmation: "sidecars : SIGTERM après la sortie du dernier conteneur principal"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "the kubelet will delay sending the TERM signal to these sidecar containers until the last main container has fully terminated."
  - affirmation: "course : connexions de clients pas encore informés du retrait (motivation de sleep)"
    source: https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/sig-node/3960-pod-lifecycle-sleep-action/README.md
    citation: "and to handle new connections from clients that have not yet finished endpoint termination during the pod termination."
  - affirmation: "kubelet et contrôleur des endpoints prévenus simultanément"
    source: https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/sig-node/3960-pod-lifecycle-sleep-action/README.md
    citation: "A delete pod event is sent to notify the kubelet and the Endpoint Controller (which manages the Service endpoints) simultaneously."
  - affirmation: "conteneurs éphémères stables depuis 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "{{< feature-state state=\"stable\" for_k8s_version=\"v1.25\" >}}"
  - affirmation: "jamais redémarrés, sans garantie de ressources"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Ephemeral containers differ from other containers in that they lack guarantees for resources or execution, and they will never be automatically restarted"
  - affirmation: "pas de ports ni de sondes"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Ephemeral containers may not have ports, so fields such as `ports`, `livenessProbe`, `readinessProbe` are disallowed."
  - affirmation: "pas de resources"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Pod resource allocations are immutable, so setting `resources` is disallowed."
  - affirmation: "impossible par kubectl edit"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "so it's not possible to add an ephemeral container using `kubectl edit`."
  - affirmation: "impossible à modifier ou retirer"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Like regular containers, you may not change or remove an ephemeral container after you have added it to a Pod."
  - affirmation: "utiles quand l'image n'a pas d'outils (distroless)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Ephemeral containers are useful for interactive troubleshooting when `kubectl exec` is insufficient because a container has crashed or a container image doesn't include debugging utilities."
  - affirmation: "kubectl debug --target"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-application/debug-running-pod.md
    citation: "kubectl debug -it ephemeral-demo --image=busybox:1.28 --target=ephemeral-demo"
  - affirmation: "--target dépend du runtime"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-application/debug-running-pod.md
    citation: "When not supported, the Ephemeral Container may not be started, or it may be started with an isolated process namespace so that `ps` does not reveal processes in other containers."
  - affirmation: "copie du Pod avec une autre commande"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-application/debug-running-pod.md
    citation: "kubectl debug myapp -it --copy-to=myapp-debug --container=myapp -- sh"
  - affirmation: "débogage de nœud --profile=sysadmin"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-application/debug-running-pod.md
    citation: "kubectl debug --profile=sysadmin node/${NODE_NAME} -it --image=ubuntu:latest"
  - affirmation: "système de fichiers du nœud monté sur /host"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/debug/debug-cluster/kubectl-node-debug.md
    citation: "The debugging Pod can access the root filesystem of the Node, mounted at `/host` in the Pod."
  - affirmation: "Pod Security s'applique aux conteneurs éphémères (privileged interdit)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: "<li><code>spec.ephemeralContainers[*].securityContext.privileged</code></li>"
  - affirmation: "autorisation RBAC séparée des autres opérations sur les Pods"
    source: https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/sig-node/277-ephemeral-containers/README.md
    citation: "Cluster Administrators are able to authorize Ephemeral Containers independent of other pod operations."
  - affirmation: "sous-ressource ephemeralcontainers"
    source: https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/sig-node/277-ephemeral-containers/README.md
    citation: "removing authorization to `ephemeralcontainers` subresource"
  - affirmation: "image otel/opentelemetry-collector:0.164.0 de l'exemple"
    source: https://github.com/open-telemetry/opentelemetry-collector-releases
    manuel: "dernier tag v0.164.0 lu avec git ls-remote --tags le 2026-10-30"
  - affirmation: 'Pod : conteneurs co-localisés et co-planifiés, contexte partagé'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    citation: A Pod's contents are always co-located and co-scheduled, and run in a shared context.
  - affirmation: même namespace réseau, IP et ports ; localhost
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    citation: Every container in a Pod shares the network namespace, including the IP address and network ports.
  - affirmation: volumes partagés
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    citation: in the Pod can access the shared volumes, allowing those containers to
  - affirmation: on crée rarement des Pods directement
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    citation: You'll rarely create individual Pods directly in Kubernetes—even singleton Pods.
  - affirmation: 'Pod sans contrôleur : pas recréé (reste sur son nœud jusqu''à suppression, éviction ou panne)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    citation: The Pod remains on that node until the Pod finishes execution, the Pod object is deleted, the Pod is *evicted* for lack of resources, or the node fails.
  - affirmation: phase Pending
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: '`Pending`   | The Pod has been accepted by the Kubernetes cluster, but one or more of the containers has not been set up and made ready to run.'
  - affirmation: phase Running
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: '`Running`   | The Pod has been bound to a node, and all of the containers have been created. At least one container is still running, or is in the process of starting or restarting.'
  - affirmation: phase Succeeded
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: '`Succeeded` | All containers in the Pod have terminated in success, and will not be restarted.'
  - affirmation: phase Failed
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: '`Failed`    | All containers in the Pod have terminated, and at least one container has terminated in failure.'
  - affirmation: phase Unknown
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: This phase typically occurs due to an error in communicating with the node where the Pod should be running.
  - affirmation: 'init containers : avant les applicatifs, l''un après l''autre, jusqu''au bout'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/init-containers.md
    citation: '* Each init container must complete successfully before the next one starts.'
  - affirmation: 'init container en échec : redémarré'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/init-containers.md
    citation: If a Pod's init container fails, the kubelet repeatedly restarts that init container until it succeeds.
  - affirmation: 'requests et limits : recommandation'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/_index.md
    manuel: recommandation de la note (bonne pratique d'exploitation), pas une règle de la doc
```
