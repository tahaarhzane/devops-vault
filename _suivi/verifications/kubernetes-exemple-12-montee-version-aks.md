# Vérification — Kubernetes/exemples/12-montee-version-aks.md

Double vérification de [12-montee-version-aks.md](../../Kubernetes/exemples/12-montee-version-aks.md).

Corrections apportées pendant la vérification :
- quota : « quota de vCPU » remplacé par « quota de l'abonnement » (formulation de la doc) ;
- seul `max-surge` est documenté comme conservé sur le pool : la phrase a été restreinte ;
- zones : « la base attend » remplacé par ce que dit AKS (coupure possible si le surplus est
  dans une autre zone) ;
- PDB bloquant : l'exemple `minAvailable` égal au nombre de réplicas, non sourcé, retiré ;
- `kubectl wait` : condition `Complete` (avec la majuscule de la condition de Job) ;
- sortie de `kubectl get pdb` complétée avec la colonne `AGE`, comme dans la doc.

Correction ultérieure (re-vérification de l'exemple 4, 2026-10-30) : depuis Kubernetes
1.29, sur un cluster AKS en zones, les classes intégrées créent des disques **ZRS** ; la
contrainte de zone ne vaut que pour une classe LRS personnalisée. Tableau et encadré
« Zones de disponibilité » corrigés.

Découverte à reporter (re-vérification E1–E9) : l'exemple 6 écrit que la mise à niveau
« échoue (`UnsatisfiablePDB`) » au bout du délai de drain ; la doc AKS actuelle dit que
l'opération **s'arrête** et reprend à l'opération suivante.

Correction ultérieure (re-vérification de l'exemple 6, 2026-11-03) : avec un PDB à
`maxUnavailable: 0`, AKS ne commence même pas la montée (`UnsatisfiablePDB`, contrôle
préalable) ; l'arrêt au bout du délai de drain vaut pour les autres PDB bloquants.
Point de vigilance corrigé.

```yaml
note: Kubernetes/exemples/12-montee-version-aks.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "non-LTS : une version mineure à la fois"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "When you upgrade a supported non-LTS AKS cluster, you can't skip Kubernetes minor versions."
  - affirmation: "az aks get-upgrades"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "az aks get-upgrades --resource-group <resource-group-name> --name <cluster-name> --output table"
  - affirmation: "kubent pour trouver les API dépréciées"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "Before upgrading, check for deprecated APIs using tools like [kube-no-trouble (kubent)](https://github.com/doitintl/kube-no-trouble):"
  - affirmation: "sortie de kubent"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "identifies each affected resource by `KIND`, `NAMESPACE`, `NAME`, and `API_VERSION`."
  - affirmation: "AKS bloque une montée mineure sur usage d'API dépréciée"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stop-cluster-upgrade-api-breaking-changes.md
    citation: "AKS can block minor version upgrade operations when it detects recent usage of APIs deprecated or removed in the target Kubernetes version."
  - affirmation: "fenêtre de détection : 12 heures"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stop-cluster-upgrade-api-breaking-changes.md
    citation: "The last-seen usage of deprecated APIs for the target version occurred within 12 hours before the upgrade operation."
  - affirmation: "code UpgradeBlockedOnDeprecatedAPIUsage"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stop-cluster-upgrade-api-breaking-changes.md
    citation: "\"subcode\": \"UpgradeBlockedOnDeprecatedAPIUsage\""
  - affirmation: "monter au moins une fois par an"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stop-cluster-upgrade-api-breaking-changes.md
    citation: "you must upgrade your cluster at least once per year"
  - affirmation: "colonnes de kubectl get pdb"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/run-application/configure-pdb.md
    citation: "NAME     MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE"
  - affirmation: "nœuds en surplus : quota de l'abonnement"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "Node surges require subscription quota for the requested max surge count for each upgrade operation."
  - affirmation: "quota insuffisant : échec possible"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "Ensure you have sufficient compute quota before upgrading. If quota is low, the upgrade might fail."
  - affirmation: "créer un Job depuis un CronJob"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_create/kubectl_create_job.md
    citation: "kubectl create job test-job --from=cronjob/a-cronjob"
  - affirmation: "kubectl wait --for=condition"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_wait/_index.md
    citation: "kubectl wait --for=condition=Ready pod/busybox1"
  - affirmation: "condition Complete d'un Job réussi"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: "Succeeded:  Job condition `Complete`"
  - affirmation: "plan de contrôle toujours en premier"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "The control plane version must always be equal to or greater than any node pool version. You must upgrade the control plane first."
  - affirmation: "plan de contrôle seul : valider les API avant les workloads"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "Upgrading the control plane first allows you to validate Kubernetes API compatibility before affecting running workloads."
  - affirmation: "--control-plane-only"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "--control-plane-only"
  - affirmation: "vérifier les versions des pools"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "az aks nodepool list --resource-group <resource-group-name> --cluster-name <cluster-name> --query \"[].{Name:name,Version:orchestratorVersion}\" --output table"
  - affirmation: "plan de contrôle seul : pools inchangés"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "No. A control-plane-only upgrade doesn't change node pools."
  - affirmation: "plan de contrôle jusqu'à trois mineures d'avance"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "Starting with Kubernetes 1.28, the control plane can be up to three minor versions ahead of node pools."
  - affirmation: "montée automatique : pas de control-plane-only"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-control-plane.md
    citation: "it doesn't support control-plane-only upgrades and upgrades the control plane and all node pools together."
  - affirmation: "helm --dry-run=server"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/helm/helm_upgrade.md
    citation: "Must be one of: \"none\" (default), \"client\", or \"server\"."
  - affirmation: "dry-run serveur : admission exécutée, rien d'enregistré"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/api-concepts.md
    citation: "The changes are not persisted to the underlying storage"
  - affirmation: "max-surge conservé sur le pool"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "The max surge setting on a node pool is persistent."
  - affirmation: "pourcentage arrondi au supérieur"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "A percent value is rounded up to the nearest node count."
  - affirmation: "33 % conseillé en production"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "| **Max surge** | Set to 33% for production node pools |"
  - affirmation: "drain timeout : 30 minutes par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "The default node drain timeout value is 30 minutes."
  - affirmation: "délai dépassé : la montée s'arrête, reprise à la prochaine opération"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "If the drain timeout value elapses and pods are still running, the upgrade operation stops. Any subsequent `PUT` operation resumes the stopped upgrade."
  - affirmation: "soak entre deux nœuds"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "To enable a waiting period for a specified duration of time between draining a node and proceeding to reimage it and move on to the next node, you can set the soak time."
  - affirmation: "soak court conseillé"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "| **Soak time** | Use a short duration (0-5 minutes) unless you need manual verification |"
  - affirmation: "--node-soak-duration"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "--node-soak-duration 5"
  - affirmation: "--drain-timeout"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "--drain-timeout 45"
  - affirmation: "une seule commande nodepool upgrade, pas de drain manuel"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stateful-workload-upgrades.md
    citation: "Don't run the command once for each node or manually drain the nodes before the managed operation."
  - affirmation: "déroulé : surplus, cordon, drain, réimage"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stateful-workload-upgrades.md
    citation: "AKS adds surge capacity, cordons and drains old nodes, reimages them, and repeats the process according to the node pool upgrade settings."
  - affirmation: "az aks nodepool upgrade --kubernetes-version"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/stateful-workload-upgrades.md
    citation: "--kubernetes-version <target-version>"
  - affirmation: "surplus retiré à la fin"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "After all nodes are upgraded, any remaining buffer nodes are removed"
  - affirmation: "suivre les événements Drain, Surge, Upgrade"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "kubectl get events --field-selector reason=Drain,reason=Surge,reason=Upgrade"
  - affirmation: "zones : surplus multiple de trois"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "To keep zones balanced, set surge to a multiple of three nodes."
  - affirmation: "disques LRS liés à la zone"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Persistent volume claims that use Azure locally redundant storage disks are zone bound and might cause downtime if surge nodes are in a different zone."
  - affirmation: "zone du nœud en surplus inconnue"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "During an upgrade surge, the zones for surge nodes in virtual machine scale sets are unknown ahead of time"
  - affirmation: "montée imposée : ni fenêtre ni vérification des API"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Platform-initiated upgrades don't follow your maintenance window and don't run the deprecated API check."
  - affirmation: "PDB maxUnavailable=0 signalé comme mal configuré"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Checks for misconfigured PDBs (for example, `maxUnavailable=0`)."
  - affirmation: "pools non critiques d'abord"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-aks-node-pools-rolling.md
    citation: "| **Upgrade order** | Upgrade non-production node pools first to validate the new version |"
  - affirmation: "état du pool après montée ou retour arrière"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "--query '{provisioningState:provisioningState,kubernetesVersion:currentOrchestratorVersion,nodeImageVersion:nodeImageVersion}'"
  - affirmation: "retour arrière : sept jours"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "Available only for seven days after upgrade completion."
  - affirmation: "retour arrière : pas de retours successifs"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "Can't perform consecutive rollbacks to go back multiple versions."
  - affirmation: "retour arrière : couper le canal automatique"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "You must disable the Kubernetes automatic upgrade channel before rollback."
  - affirmation: "retour arrière : remplace les nœuds, PDB et capacité"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "Rollback replaces the nodes in the node pool and can temporarily disrupt workloads."
  - affirmation: "retour arrière : temporaire, correctifs perdus"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "Rolling back removes security patches and updates from the newer version."
  - affirmation: "get-rollback-versions"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "az aks nodepool get-rollback-versions \\"
  - affirmation: "az aks nodepool rollback"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "az aks nodepool rollback \\"
  - affirmation: "Azure CLI 2.88.0"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/roll-back-node-pool-version.md
    citation: "Azure CLI version 2.88.0 or later."
  - affirmation: "kubectl à une version mineure du serveur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kubectl` is supported within one minor version (older or newer) of `kube-apiserver`."
  - affirmation: "objets du fil rouge (PDB, HPA, terminationGracePeriodSeconds, disque LRS, chart)"
    source: Kubernetes/exemples/06-hpa-pdb-priorityclass.md
    manuel: "relu dans les exemples 2 (values-prod.yaml), 4 (grace period 60 s, managed-csi-premium), 6 (PDB, minReplicas 3, pas de PDB pour postgres) et 8 (CronJob postgres-backup)"
  - affirmation: "classes intégrées AKS : disques ZRS sur un cluster en zones depuis 1.29"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-storage.md
    citation: "Effective starting with Kubernetes version 1.29, in Azure Kubernetes Service (AKS) clusters deployed across multiple availability zones, this storage class utilizes Azure Premium zone-redundant storage (ZRS) to create managed disks."
  - affirmation: "PDB maxUnavailable 0 : AKS refuse de commencer la montée (UnsatisfiablePDB)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/SupportArticles-docs/main/support/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error.md
    citation: "Before starting an upgrade operation, AKS checks the cluster for any existing [Pod Disruption Budgets (PDBs)](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/#pod-disruption-budgets) that have the `maxUnavailable` parameter set to 0."
```
