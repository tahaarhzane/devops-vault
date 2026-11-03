# Vérification — Kubernetes/cycle-de-vie-cluster.md

Double vérification de [cycle-de-vie-cluster.md](../../Kubernetes/cycle-de-vie-cluster.md).

Corrections apportées pendant la vérification :
- « une mineure environ trois fois par an » retiré : non confirmé par les pages lues ;
  remplacé par la fenêtre des trois dernières mineures ;
- « pas de retour arrière » remplacé par ce que dit AKS (retour vers une version non
  supportée non supporté) et par la montée bleu/vert, qui garde les nœuds d'origine ;
- exemple de PDB bloquant réduit à `maxUnavailable=0`, celui que cite la doc AKS ;
- AKS : sauter des mineures n'est possible que depuis une LTS (ou en chemin de récupération
  non supporté) ; une version supportée non-LTS monte une mineure à la fois ;
- schéma : lignes de grille verticales retirées (elles traversaient barres et textes).

```yaml
note: Kubernetes/cycle-de-vie-cluster.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "trois dernières mineures maintenues"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "The Kubernetes project maintains release branches for the most recent three minor releases"
  - affirmation: "environ un an de correctifs par mineure"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Kubernetes 1.19 and newer receive [approximately 1 year of patch support]"
  - affirmation: "version x.y.z : majeure, mineure, patch"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Kubernetes versions are expressed as **x.y.z**, where **x** is the major version, **y** is the minor version, and **z** is the patch version"
  - affirmation: "se mettre sur le dernier patch de sa mineure avant de monter"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Ensure that components are on the most recent patch version of your current minor version."
  - affirmation: "viser le dernier patch de la mineure cible"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Upgrade components to the most recent patch version of the target minor version."
  - affirmation: "apiserver HA : une mineure d'écart au plus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "the newest and oldest `kube-apiserver` instances must be within one minor version."
  - affirmation: "contrôleurs et scheduler jamais plus récents, N-1 toléré"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "They are expected to match the `kube-apiserver` minor version, but may be up to one minor version older (to allow live upgrades)."
  - affirmation: "kubelet jamais plus récent que l'apiserver"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kubelet` must not be newer than `kube-apiserver`."
  - affirmation: "kubelet jusqu'à trois mineures de retard"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kubelet` may be up to three minor versions older than `kube-apiserver`"
  - affirmation: "kube-proxy jamais plus récent"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kube-proxy` must not be newer than `kube-apiserver`."
  - affirmation: "kube-proxy jusqu'à trois mineures de retard"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kube-proxy` may be up to three minor versions older than `kube-apiserver`"
  - affirmation: "kubectl à une mineure d'écart dans les deux sens"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "`kubectl` is supported within one minor version (older or newer) of `kube-apiserver`."
  - affirmation: "kubelet trois mineures en retard en permanence : à monter avant le plan de contrôle"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Running a cluster with `kubelet` instances that are persistently three minor versions behind `kube-apiserver` means they must be upgraded before the control plane can be upgraded."
  - affirmation: "l'apiserver ne saute jamais de mineure, même à une seule instance"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "require `kube-apiserver` to not skip minor versions when upgrading, even in single-instance clusters."
  - affirmation: "prérequis apiserver : webhooks capables de traiter les nouvelles versions d'API"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "Registered admission webhooks are able to handle the data the new `kube-apiserver` instance will send them"
  - affirmation: "contrôleurs : toutes les instances de l'apiserver montées d'abord"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "all `kube-apiserver` instances must be upgraded before upgrading these components"
  - affirmation: "contrôleurs et scheduler dans n'importe quel ordre"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "You can upgrade these components in any order, or even simultaneously."
  - affirmation: "drainer le nœud avant une montée de mineure du kubelet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "pods from that node."
  - affirmation: "montée de mineure du kubelet en place non supportée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/releases/version-skew-policy.md
    citation: "In-place minor version `kubelet` upgrades are not supported."
  - affirmation: "CronJob batch/v1beta1 plus servie depuis 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **batch/v1beta1** API version of CronJob is no longer served as of v1.25."
  - affirmation: "migrer vers batch/v1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "Migrate manifests and API clients to use the **batch/v1** API version, available since v1.21."
  - affirmation: "HPA autoscaling/v2beta2 plus servie depuis 1.26"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **autoscaling/v2beta2** API version of HorizontalPodAutoscaler is no longer served as of v1.26."
  - affirmation: "kubeadm : sauter une mineure n'est pas supporté"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "Skipping MINOR versions when upgrading is unsupported."
  - affirmation: "kubeadm upgrade plan"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "sudo kubeadm upgrade plan"
  - affirmation: "autres nœuds du plan de contrôle : kubeadm upgrade node"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "sudo kubeadm upgrade node"
  - affirmation: "drain avec --ignore-daemonsets"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "kubectl drain <node-to-drain> --ignore-daemonsets"
  - affirmation: "uncordon à la fin"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "kubectl uncordon <node-to-uncordon>"
  - affirmation: "kubeadm upgrade ne touche pas aux workloads"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "`kubeadm upgrade` does not touch your workloads, only components internal to Kubernetes"
  - affirmation: "sauvegarde des données etcd locales"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "`kubeadm-backup-etcd` contains a backup of the local etcd member data for this control plane Node."
  - affirmation: "sauvegarde des manifestes de Pods statiques"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "`kubeadm-backup-manifests` contains a backup of the static Pod manifest files for this control plane Node."
  - affirmation: "sauvegardes à nettoyer à la main"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "these backup files will need to be cleared manually."
  - affirmation: "récupération par upgrade apply --force sans changer de version"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade.md
    citation: "To recover from a bad state, you can also run `sudo kubeadm upgrade apply --force` without changing the version that your cluster is running."
  - affirmation: "etcdctl : client réseau"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "This is the primary command-line client for interacting with etcd over a network."
  - affirmation: "etcdutl : travaille directement sur les fichiers, restaure et valide"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "This is an administration utility designed to operate directly on etcd data files"
  - affirmation: "instantané par etcdctl snapshot save"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "ETCDCTL_API=3 etcdctl --endpoints $ENDPOINT snapshot save snapshot.db"
  - affirmation: "vérification par etcdutl snapshot status"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "etcdutl --write-out=table snapshot status snapshot.db"
  - affirmation: "etcdctl snapshot status déprécié depuis etcd 3.5"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "The usage of `etcdctl snapshot status` has been **deprecated** since etcd v3.5.x"
  - affirmation: "restauration par etcdutl snapshot restore"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/configure-upgrade-etcd.md
    citation: "etcdutl --data-dir <data-dir-location> snapshot restore snapshot.db"
  - affirmation: "AKS : etcd fait partie du plan de contrôle géré"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "Use `default` if you want to control the upgrade schedule for AKS control plane components (such as API Server, ETCD, etc.)"
  - affirmation: "AKS supporte trois mineures GA"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "AKS supports three GA minor versions of Kubernetes:"
  - affirmation: "N-1 et N-2"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "The two previous minor versions (_N-1_ and _N-2_)."
  - affirmation: "support plateforme en N-3"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "The platform support window of Kubernetes versions on AKS is known as _N-3_."
  - affirmation: "support plateforme : problèmes liés à Azure seulement"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "During platform support, customers only receive support from Microsoft for AKS/Azure platform related issues."
  - affirmation: "délai de grâce de 60 jours puis montée par AKS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "Platform support gives you a **60-day grace period** to upgrade on your own terms. When the grace period ends, AKS automatically upgrades the cluster to a supported version."
  - affirmation: "AKS monte une mineure à la fois"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "AKS moves the cluster one minor version at a time until it reaches a supported version."
  - affirmation: "LTS : environ 24 mois au total"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/long-term-support.md
    citation: "Together, the community support and LTS periods provide approximately 24 months of total support"
  - affirmation: "LTS : niveau Premium obligatoire"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/long-term-support.md
    citation: "Enabling LTS requires moving your cluster to the Premium tier and explicitly selecting the LTS support plan"
  - affirmation: "non-LTS supportée : une mineure à la fois"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "| Supported non-LTS | Higher community version | No | Upgrade one minor version at a time. | Supported |"
  - affirmation: "exemple 1.33 vers 1.35 impossible directement"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "you can't skip directly from **1.33** to **1.35**"
  - affirmation: "LTS vers LTS plus récente : saut possible"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "| LTS | Higher LTS | Yes | Target must be listed by AKS and satisfy version skew and validation checks. | Supported |"
  - affirmation: "az aks get-upgrades"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "az aks get-upgrades --resource-group <resource-group-name> --name <cluster-name>"
  - affirmation: "canal none par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "| `none`| Disables autoupgrades and keeps the cluster at its current version of Kubernetes.| Default setting if left unchanged.|"
  - affirmation: "canal patch"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "Automatically upgrades the cluster to the latest supported patch version when it becomes available while keeping the minor version the same."
  - affirmation: "canal stable : mineure N-1"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "Automatically upgrades the cluster to the latest supported patch release on minor version _N-1_"
  - affirmation: "canal rapid : dernière mineure"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "Automatically upgrades the cluster to the latest supported patch release on the latest supported minor version."
  - affirmation: "canal node-image legacy, à ne plus utiliser"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "which is now legacy and should no longer be used"
  - affirmation: "montée automatique : plan de contrôle et pools ensemble, pas de --control-plane-only"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "Cluster autoupgrade always upgrades the control plane and the node pools together. You can't upgrade the control plane only."
  - affirmation: "paramètre auto-upgrade-channel"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "--auto-upgrade-channel stable"
  - affirmation: "AKS Automatic : stable préconfiguré"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: "| Default channel | stable (preconfigured) | Manual selection required |"
  - affirmation: "AKS Automatic : NodeImage"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "**AKS Automatic** clusters always use the `NodeImage` channel by default."
  - affirmation: "canal OS None : à la charge de l'utilisateur"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "This means you're solely responsible for your security updates."
  - affirmation: "canal OS Unmanaged : mécanismes de l'OS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "The OS built-in patching infrastructure automatically applies OS updates."
  - affirmation: "canal OS SecurityPatch : correctifs de sécurité testés par AKS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "OS security patches, which are AKS-tested, fully managed, and applied with safe deployment practices."
  - affirmation: "canal OS NodeImage : sécurité et bugs, chaque semaine"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "AKS updates the nodes with a newly patched VHD containing security fixes and bug fixes on a weekly cadence."
  - affirmation: "NodeImage par défaut des nouveaux clusters Standard"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "Starting with API version 2023-06-01, the default for any new **AKS Standard** cluster is `NodeImage`."
  - affirmation: "paramètre node-os-upgrade-channel"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: "--node-os-upgrade-channel SecurityPatch"
  - affirmation: "aksManagedAutoUpgradeSchedule"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "`aksManagedAutoUpgradeSchedule` controls when to perform cluster upgrades scheduled by your designated auto-upgrade channel."
  - affirmation: "aksManagedNodeOSUpgradeSchedule"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "`aksManagedNodeOSUpgradeSchedule` controls when to perform the node OS security patching scheduled by your node OS auto-upgrade channel."
  - affirmation: "default : publications hebdomadaires d'AKS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "The `default` option is meant exclusively for AKS weekly releases."
  - affirmation: "fenêtre d'au moins quatre heures"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "When you're using auto-upgrade, to ensure proper functionality, use a maintenance window with a duration of four hours or more."
  - affirmation: "commande az aks maintenanceconfiguration"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: "az aks maintenanceconfiguration add"
  - affirmation: "nœuds temporaires (surge)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Adds temporary surge capacity based on upgrade settings."
  - affirmation: "cordonne et draine"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Cordons and drains nodes to move workloads."
  - affirmation: "nœuds temporaires retirés à la fin"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Removes temporary surge capacity after completion."
  - affirmation: "nœuds réimagés dans la nouvelle version"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Cordoned and reimaged to v1.31"
  - affirmation: "maxSurge : plus rapide mais plus gourmand"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Higher values speed up upgrades but consume more resources."
  - affirmation: "33 % conseillé en production"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Use 33% for production."
  - affirmation: "délai de drainage 30 minutes par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Configure pod eviction wait duration. The default is 30 minutes."
  - affirmation: "soak 0 par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Stagger upgrades to minimize downtime. The default is 0 minutes."
  - affirmation: "undrainable-node-behavior Cordon"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "--undrainable-node-behavior Cordon"
  - affirmation: "nœud bloqué par un PDB laissé dans l'ancienne version"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Blocked nodes might remain on an older version"
  - affirmation: "PDB mal configuré : exemple maxUnavailable=0"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Checks for misconfigured PDBs (for example, `maxUnavailable=0`)."
  - affirmation: "PDB restrictif : drainage retardé ou empêché"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "If a restrictive PDB blocks eviction, node draining can be delayed or prevented."
  - affirmation: "montée imposée par la plateforme : PDB outrepassés après échec du drainage"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "AKS attempts a normal drain first, but if the drain times out or fails, it overrides the PDB so that the cluster reaches a supported Kubernetes version."
  - affirmation: "retour vers une version non supportée non supporté"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/supported-kubernetes-versions.md
    citation: "Downgrades or rollback to an unsupported version aren't supported."
  - affirmation: "bleu/vert : nouveau pool dans la version cible"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "New node pool you create running the target Kubernetes version."
  - affirmation: "bleu/vert : nœuds d'origine disponibles jusqu'à suppression"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Original nodes remain available until you delete them."
  - affirmation: "bleu/vert : double capacité"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-conceptual.md
    citation: "Requires 2x the node capacity during upgrade."
  - affirmation: "quota pour les nœuds temporaires"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Confirms enough quota for surge nodes."
  - affirmation: "échec si les nœuds temporaires ne peuvent pas être créés"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "upgrades might fail when surge nodes can't be provisioned."
  - affirmation: "baisser maxSurge"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Lower `maxSurge` to reduce extra capacity needs."
  - affirmation: "disques LRS liés à la zone"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "Persistent volume claims that use Azure locally redundant storage disks are zone bound and might cause downtime if surge nodes are in a different zone."
  - affirmation: "surge multiple de trois pour l'équilibre des zones"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/upgrade-options.md
    citation: "To keep zones balanced, set surge to a multiple of three nodes."
  - affirmation: "PDB maxUnavailable 0 : AKS refuse de commencer la montée (UnsatisfiablePDB)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/SupportArticles-docs/main/support/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error.md
    citation: "Before starting an upgrade operation, AKS checks the cluster for any existing [Pod Disruption Budgets (PDBs)](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/#pod-disruption-budgets) that have the `maxUnavailable` parameter set to 0."
```
