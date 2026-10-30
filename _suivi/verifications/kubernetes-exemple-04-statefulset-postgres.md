# Vérification — Kubernetes/exemples/04-statefulset-postgres.md

Re-vérification (ligne E4 de la feuille de route) de
[04-statefulset-postgres.md](../../Kubernetes/exemples/04-statefulset-postgres.md).

Corrections apportées :
- **classe par défaut d'AKS** : elle s'appelle `default` (Standard SSD), pas `managed-csi` ;
- **ZRS** : la doc AKS parle de clusters déployés en zones (une ou plusieurs), pas
  seulement multi-zones ; formulation alignée ;
- port du Service headless : « ne sert qu'aux EndpointSlices » (non sourcé) remplacé par
  « pas de proxy, donc aucune traduction de port » ;
- seccomp : profil explicite exigé par `restricted` (`RuntimeDefault` ou `Localhost`).

Erreur trouvée dans un autre exemple : l'exemple 12 affirmait que le disque de
`postgres-0` est forcément lié à sa zone ; corrigé dans le même commit (ZRS par défaut
sur un cluster en zones depuis 1.29), fiche de l'exemple 12 complétée.

Vérifications faites dans le code : immuabilité de `volumeClaimTemplates` (validation
de l'API apps), utilisateur 999, `PGDATA`, `VOLUME` et `STOPSIGNAL` (Dockerfile de
l'image 18), serveur temporaire sans écoute TCP pendant l'initdb (`docker-entrypoint.sh`).
Le schéma `exemple-postgres-statefulset.svg` passe `check-svg.js`.

```yaml
note: Kubernetes/exemples/04-statefulset-postgres.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "headless : clusterIP None"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "and you additionally set `.spec.clusterIP` to None."
  - affirmation: "headless : ni IP virtuelle, ni proxy, ni répartition"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "For headless Services, a cluster IP is not allocated, kube-proxy does not handle these Services, and there is no load balancing or proxying done by the platform for them."
  - affirmation: "headless avec selector : enregistrements DNS vers les Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "A or AAAA records (IPv4 or IPv6 addresses) that point directly to the Pods backing the Service."
  - affirmation: "nom du Service : l'ensemble des IP des Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: "Unlike normal Services, this resolves to the set of IPs of all of the Pods selected by the Service."
  - affirmation: "Pod Ready nécessaire sauf publishNotReadyAddresses"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: "Also, the Pod needs to be ready in order to have a record unless `publishNotReadyAddresses=True` is set on the Service."
  - affirmation: "StatefulSet : Service headless obligatoire, à créer soi-même"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "StatefulSets currently require a [Headless Service](/docs/concepts/services-networking/service/#headless-services) to be responsible for the network identity of the Pods. You are responsible for creating this Service."
  - affirmation: "noms DNS des Pods <pod>.<service>"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "| cluster.local  | default/nginx     | default/web           | nginx.default.svc.cluster.local | web-{0..N-1}.nginx.default.svc.cluster.local | web-{0..N-1} |"
  - affirmation: "nom des Pods : <statefulset>-<ordinal>"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "is `$(statefulset name)-$(ordinal)`."
  - affirmation: "un PVC par Pod et par template ; classe par défaut si absente"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "If no StorageClass is specified, then the default StorageClass will be used."
  - affirmation: "PV non supprimés avec les Pods ou le StatefulSet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "Pods' PersistentVolume Claims are not deleted when the Pods, or StatefulSet are deleted."
  - affirmation: "OrderedReady par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "`OrderedReady` pod management is the default for StatefulSets."
  - affirmation: "RollingUpdate par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "StatefulSet. This is the default update strategy."
  - affirmation: "OnDelete : mise à jour à la suppression manuelle"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "Users must manually delete Pods to cause the controller to"
  - affirmation: "rolling update : suppression puis recréation, un Pod à la fois"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "StatefulSet controller will delete and recreate each Pod in the StatefulSet."
  - affirmation: "partition : ordinal >= partition mis à jour"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "ordinal that is greater than or equal to the partition will be updated"
  - affirmation: "minReadySeconds : 0 par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "This field defaults to 0 (the Pod will be considered available as soon as it is ready)."
  - affirmation: "revisionHistoryLimit : 10 ControllerRevisions par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "* **Default**: 10 revisions retained if unspecified"
  - affirmation: "rétention des PVC : Retain par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "`Retain` (default)"
  - affirmation: "rétention des PVC stable depuis 1.32"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/StatefulSetAutoDeletePVC.md
    citation: "- stage: stable defaultValue: true fromVersion: \"1.32\""
  - affirmation: "rollback bloqué avec OrderedReady : intervention manuelle"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "StatefulSet will continue to wait for the broken Pod to become Ready (which never happens) before it will attempt to revert it back to the working configuration."
  - affirmation: "supprimer les Pods cassés après le retour du template"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: "After reverting the template, you must also delete any Pods that StatefulSet had already attempted to run with the bad configuration."
  - affirmation: "volumeClaimTemplates immuable"
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/pkg/apis/apps/validation/validation.go
    citation: "allErrs = append(allErrs, apivalidation.ValidateImmutableField(statefulSet.Spec.VolumeClaimTemplates, oldStatefulSet.Spec.VolumeClaimTemplates, specPath.Child(\"volumeClaimTemplates\"))"
  - affirmation: "agrandir un PVC : allowVolumeExpansion"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: "You can only expand a PVC if its storage class's `allowVolumeExpansion` field is set to true."
  - affirmation: "ReadWriteOncePod : un seul Pod, CSI seulement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: "The `ReadWriteOncePod` access mode is only supported for"
  - affirmation: "at most one : jamais deux Pods de même identité"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/force-delete-stateful-set-pod.md
    citation: "there is at most one Pod with a given identity running in a cluster."
  - affirmation: "taint out-of-service"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/node-shutdown.md
    citation: "To mitigate the above situation, a user can manually add the taint `node.kubernetes.io/out-of-service`"
  - affirmation: "Pods du nœud supprimés de force avec ce taint"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/node-shutdown.md
    citation: "If a Node is marked out-of-service with this taint, the pods on the node will be forcefully deleted"
  - affirmation: "fsGroup : chown récursif par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: "By default, Kubernetes recursively changes ownership and permissions for the contents of each"
  - affirmation: "OnRootMismatch"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: "Only change permissions and ownership if the permission and the ownership of root directory does not match with expected permissions of the volume."
  - affirmation: "QoS Guaranteed : requests = limits"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-qos.md
    citation: "For a Pod to be given a QoS class of `Guaranteed`:"
  - affirmation: "emptyDir Memory : tmpfs compté dans la limite mémoire"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/volumes.md
    citation: "files you write count against the memory limit of the container that wrote them."
  - affirmation: "timeoutSeconds : 1 s par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/probes.md
    citation: "Number of seconds after which the probe times out. Defaults to 1 second."
  - affirmation: "readiness en échec : retiré des EndpointSlices"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "controller removes the Pod's IP address from the EndpointSlices of all Services that match the Pod."
  - affirmation: "grâce de 30 s par défaut"
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/staging/src/k8s.io/api/core/v1/types.go
    citation: "// Defaults to 30 seconds."
  - affirmation: "STOPSIGNAL respecté par les runtimes"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/pod-lifecycle.md
    citation: "Many container runtimes respect the `STOPSIGNAL` value defined in the container image and,"
  - affirmation: "variables POSTGRES_* seulement sur répertoire vide"
    source: https://raw.githubusercontent.com/docker-library/docs/master/postgres/content.md
    citation: "the Docker specific variables will only have an effect if you start the container with a data directory that is empty"
  - affirmation: "PGDATA 18 : /var/lib/postgresql/18/docker"
    source: https://raw.githubusercontent.com/docker-library/docs/master/postgres/content.md
    citation: "For 18 it is `/var/lib/postgresql/18/docker`."
  - affirmation: "/dev/shm 64 Mo par défaut dans un conteneur"
    source: https://raw.githubusercontent.com/docker-library/docs/master/postgres/content.md
    citation: "Also note that the default `/dev/shm` size for containers is 64MB."
  - affirmation: "utilisateur postgres : UID 999"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: "useradd -r -g postgres --uid=999 --home-dir=/var/lib/postgresql --shell=/bin/bash postgres;"
  - affirmation: "VOLUME /var/lib/postgresql en 18"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: "VOLUME /var/lib/postgresql"
  - affirmation: "STOPSIGNAL SIGINT"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: "STOPSIGNAL SIGINT"
  - affirmation: "/var/run/postgresql"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: "/var/run/postgresql"
  - affirmation: "image Debian (getent)"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: "FROM debian:trixie-slim"
  - affirmation: "18.6 : tag actuel"
    source: https://raw.githubusercontent.com/docker-library/official-images/master/library/postgres
    citation: "Tags: 18.6, 18, latest, 18.6-trixie, 18-trixie, trixie"
  - affirmation: "initdb : serveur temporaire sans écoute TCP"
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/docker-entrypoint.sh
    citation: "set -- \"$@\" -c listen_addresses='' -p \"${PGPORT:-5432}\""
  - affirmation: "AKS : classe default en Standard SSD"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: "The _default_ storage class provisions a [Standard SSD][standard-ssd] Azure Disk."
  - affirmation: "managed-csi-premium : Premium SSD"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: "The _managed-csi-premium_ storage class provisions a [Premium SSD][az-premium-ssd] Azure Disk."
  - affirmation: "classes AKS : WaitForFirstConsumer"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: "The default storage classes use `volumeBindingMode: WaitForFirstConsumer` class."
  - affirmation: "ZRS sur cluster en zones depuis 1.29"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: "Effective starting with Kubernetes version 1.29: When you deploy AKS clusters across one or multiple availability zones, AKS uses [zone-redundant storage (ZRS)][disk-redundancy]"
  - affirmation: "classes AKS : disque supprimé avec le PV (reclaim Delete)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-storage.md
    citation: "The reclaim policy again ensures that the underlying Azure Disk is deleted when the persistent volume used is deleted."
```
