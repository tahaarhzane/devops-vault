# Vérification — Azure/aks-architecture.md

Double vérification de [aks-architecture.md](../../Azure/aks-architecture.md).

Note nouvelle (A1). Sources : MicrosoftDocs/azure-aks-docs (branche main, lue le 2026-11-21), aide d'Azure CLI 2.93.0 (`acs/_help.py`).

Retiré ou reformulé pendant la vérification :
- « AKS Standard : niveau Free par défaut » : non sourcé, remplacé par « au choix » ;
- rôle de l'identité du cluster (« load balancer, disques ») : non sourcé, reformulé d'après la doc (jetons Entra, selon ses rôles) ;
- schéma : « N-1 au plus tard » retiré, flèche kubelet → ACR retirée (texte de la case suffisant) ;
- liens vers les notes A3 et A6, pas encore écrites : remplacés par du texte.

```yaml
note: Azure/aks-architecture.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'AKS Automatic : choix par défaut recommandé'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: For most production workloads, AKS Automatic is the recommended production-ready default experience for AKS.
  - affirmation: Preconfigured / Default / Optional
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured** features are always enabled and you can''t disable or change their settings.'
  - affirmation: 'Automatic : pool système géré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '[AKS Automatic with managed system node pools][managed-system-node-pool] creates, scales, upgrades the system nodes and system components on your behalf'
  - affirmation: 'Automatic : node autoprovisioning'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '| Node autoprovisioning | **Preconfigured**: AKS Automatic manages the node pools using [node autoprovisioning][node-autoprovisioning].'
  - affirmation: 'Automatic : niveau Standard'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: Standard tier cluster with up to 5,000 nodes'
  - affirmation: 'Automatic : canal stable N-1'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: Clusters are [automatically upgraded using the stable channel][cluster-upgrade-channels] to minor version N-1'
  - affirmation: 'Automatic : NodeImage'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: Clusters are [automatically upgraded using the NodeImage channel][nodeos-updates]'
  - affirmation: 'Standard : montée manuelle par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Default**: Manual upgrade. <br> **Optional**: Automati'
  - affirmation: 'Automatic : Azure RBAC ; Standard : comptes locaux par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: [Azure RBAC for Kubernetes authorization][azure-rbac-for-k8s-auth] for managing cluster authentication and authorization by using Azure role-based access control.  | **Default**: Local accounts'
  - affirmation: 'Automatic : CNI Overlay + Cilium'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: AKS Automatic clusters use [managed Virtual Network powered by Azure CNI Overlay with Cilium][azure-cni-powered-by-cilium]
  - affirmation: 'Automatic : NAT gateway géré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: [AKS managed NAT gateway][managed-nat-gateway]'
  - affirmation: 'Automatic : safeguards et PSS baseline en enforce'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/intro-aks-automatic.md
    citation: '**Preconfigured**: [Deployment safeguards][deployment-safeguards] and [baseline Pod Security Standards][pod-security-standards] that enforce Kubernetes best practices in your AKS cluster through Azure Policy controls in enforce mode.'
  - affirmation: 'Standard : flexibilité et contrôle'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/core-aks-concepts.md
    citation: '- AKS Standard is designed for teams that want maximum flexibility and direct control over cluster configuration, node pools, scaling, networking, and operations.'
  - affirmation: plan de contrôle géré dans les deux modes
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/core-aks-concepts.md
    citation: The control plane remains Azure-managed in both AKS Automatic and AKS Standard.
  - affirmation: 'Free : dev/test, <10 nœuds, 1000 max, pas de SLA'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: Recommended for clusters with fewer than 10 nodes.
  - affirmation: 'Free : pas de SLA'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: Supports up to 1,000 nodes. No financially backed uptime SLA.
  - affirmation: 'Standard : production, SLA, 5000'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: Uptime SLA enabled by default. Higher reliability profile. Includes all current AKS features. Supports up to 5,000 nodes.
  - affirmation: 'Premium : LTS 24 mois'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: '| Premium | Production workloads requiring uptime SLA plus 24-month [Long Term Support (LTS)][long-term-support] Kubernetes version support.'
  - affirmation: SLA 99,95 % avec zones
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: '- **With availability zones**: 99.95% availability of the Kubernetes API server'
  - affirmation: SLA 99,9 % sans zones
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: '- **Without availability zones**: 99.9% availability of the Kubernetes API server'
  - affirmation: plan de contrôle réparti sur les zones
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: the AKS control plane is automatically distributed across multiple zones by default, regardless of whether the node pools are configured to use availability zones.
  - affirmation: --tier standard
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/free-standard-pricing-tiers.md
    citation: Create an AKS cluster in the Standard tier using the [`az aks create`][az-aks-create] command with the `--tier` parameter set to `standard`.
  - affirmation: 'pools : VMSS par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/core-aks-concepts.md
    citation: By default, node pools use Virtual Machine Scale Sets to manage the VMs that run your applications.
  - affirmation: 'pool système : CoreDNS, konnectivity'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/core-aks-concepts.md
    citation: System node pools serve the primary purpose of hosting critical system pods, such as CoreDNS (`coredns`) and konnectivity (`konnectivity-agent`).
  - affirmation: 'pool utilisateur : applications'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/core-aks-concepts.md
    citation: User node pools serve the primary purpose of hosting your application pods.
  - affirmation: 'pool système : 2 min, 3 conseillés ; user 0+'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-system-pools.md
    citation: '- System pools must contain at least two nodes but the recommendation is three nodes. User node pools can contain zero or more nodes.'
  - affirmation: VM 4 vCPU 4 Go
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-system-pools.md
    citation: '- System node pools require a VM SKU of at least 4 vCPUs and 4 GB of memory.'
  - affirmation: 'label kubernetes.azure.com/mode: system'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-system-pools.md
    citation: 'For a system node pool, AKS automatically assigns the label `kubernetes.azure.com/mode: system` to its nodes.'
  - affirmation: le label n'empêche pas
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-system-pools.md
    citation: This label doesn't prevent you from scheduling application pods on system node pools.
  - affirmation: taint CriticalAddonsOnly
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-system-pools.md
    citation: Use the `CriticalAddonsOnly=true:NoSchedule` taint to prevent application pods from being scheduled on system node pools.
  - affirmation: 'groupe des nœuds : nom par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/faq.yml
    citation: By default, AKS names the node resource group *MC_resourcegroupname_clustername_location*, but you can provide your own name.
  - affirmation: groupe des nœuds supprimé avec le cluster
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/faq.yml
    citation: AKS automatically deletes the node resource group whenever you delete the cluster. Use this resource group only for resources that share the cluster's lifecycle.
  - affirmation: Overlay par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-overlay.md
    citation: '- If you don''t specify `--network-plugin`, AKS defaults to Azure CNI Overlay.'
  - affirmation: pod-cidr 10.244.0.0/16 par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-overlay.md
    citation: If you don't specify a value for `--pod-cidr`, AKS assigns the default value of `10.244.0.0/16`.
  - affirmation: 'overlay : plage hors du VNet'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network.md
    citation: Pods are given an IP address from a private, logically separate CIDR from the Azure virtual network subnet where AKS nodes are deployed.
  - affirmation: 'Cilium : --network-dataplane cilium'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-powered-by-cilium.md
    citation: '  --network-dataplane cilium \'
  - affirmation: 'Cilium : eBPF'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-powered-by-cilium.md
    citation: by making use of eBPF programs loaded into the Linux kernel
  - affirmation: 'sortie : load balancer standard par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: By default, AKS uses a Standard Load Balancer for egress.
  - affirmation: identité système par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/managed-identity-overview.md
    citation: When you deploy an AKS cluster, a system-assigned managed identity is created for you by default.
  - affirmation: 'identité du cluster : jetons Entra, rôles'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/managed-identity-overview.md
    citation: AKS clusters use system-assigned or user-assigned [managed identities](/entra/identity/managed-identities-azure-resources/overview) to request tokens from Microsoft Entra.
  - affirmation: identité kubelet créée dans le groupe des nœuds
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/managed-identity-overview.md
    citation: If you don't specify a user-assigned managed identity for kubelet, AKS creates a user-assigned kubelet identity in the node resource group.
  - affirmation: identités ≠ workload identity
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/managed-identity-overview.md
    citation: The system-assigned and user-assigned identity types differ from a [workload identity][workload-identity-overview], which is intended for use by an application running on a pod.
  - affirmation: '--attach-acr : AcrPull à l''identité du pool'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-container-registry-integration.md
    citation: The AKS to ACR integration assigns the [AcrPull role][acr-pull] to the [Microsoft Entra ID managed identity][aad-identity] associated with the agent pool in your AKS cluster.
  - affirmation: RBAC Kubernetes avec sujets Entra
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-authorization.md
    citation: you can use Microsoft Entra users, groups, or service principals as subjects in [Kubernetes role-based access control (Kubernetes RBAC)][kubernetes-rbac].
  - affirmation: 'Azure RBAC : rôles AKS sur cluster ou namespace'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-authorization.md
    citation: assign one of the AKS built-in roles (such as Azure Kubernetes Service RBAC Reader) at the cluster or namespace scope.
  - affirmation: Azure RBAC préconfiguré sur Automatic
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-authorization.md
    citation: AKS Automatic clusters are preconfigured to use Azure RBAC for Kubernetes authorization.
  - affirmation: --enable-aad, --aad-admin-group-object-ids
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: '  --aad-admin-group-object-ids $AAD_ADMIN_GROUP_OBJECT_IDS \'
  - affirmation: --disable-local-accounts
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: az aks update --resource-group $RESOURCE_GROUP --name $CLUSTER_NAME --disable-local-accounts
  - affirmation: --enable-oidc-issuer, --enable-workload-identity
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: command with the `--enable-oidc-issuer` parameter to enable OIDC issuer and the `--enable-workload-identity` parameter to enable Microsoft Entra Workload ID.
  - affirmation: 'canaux Kubernetes : patch, stable N-1, rapid, none'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: '`stable` targets the latest supported patch on minor version N-1, and `rapid` targets the latest supported minor version and patch.'
  - affirmation: canal none
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: The `none` channel disables channel-driven Kubernetes version upgrades.
  - affirmation: montée d'office après 60 jours
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: If a cluster stays on an unsupported version after the 60-day platform support grace period, AKS upgrades it through a [platform-initiated upgrade][platform-initiated-upgrades].
  - affirmation: 'montée d''office : quel que soit le canal, hors fenêtre'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: It can occur outside your maintenance window.
  - affirmation: stable + fenêtre évite la montée d'office
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-cluster.md
    citation: Setting the `stable` channel together with a [maintenance window][planned-maintenance] helps keep your cluster on a supported minor version and avoid a platform-initiated upgrade.
  - affirmation: 'canaux OS : None, Unmanaged, SecurityPatch, NodeImage'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: '| `NodeImage`| AKS updates the nodes with a newly patched VHD containing security fixes and bug fixes on a weekly cadence.'
  - affirmation: canal OS None
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: '| `None`| Your nodes don''t have secur'
  - affirmation: NodeImage par défaut sur Standard
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: the default for any new **AKS Standard** cluster is `NodeImage`.
  - affirmation: 'NodeImage : fenêtres de maintenance'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/auto-upgrade-node-os-image.md
    citation: The update to the new VHD is disruptive, following maintenance windows and surge settings.
  - affirmation: --zones 1 2 3
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/reliability-availability-zones-configure.md
    citation: az aks create --resource-group example-rg --name example-cluster --node-count 3 --zones 1 2 3
  - affirmation: 'autoscaler : --enable-cluster-autoscaler, --min-count, --max-count'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-autoscaler.md
    citation: using the `--enable-cluster-autoscaler` parameter and specifying a node `--min-count` and `--max-count`.
  - affirmation: az aks create --nodepool-taints
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --nodepool-taints'
  - affirmation: az aks create --auto-upgrade-channel
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --auto-upgrade-channel'
  - affirmation: az aks create --node-os-upgrade-channel
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --node-os-upgrade-channel'
  - affirmation: az aks create --network-dataplane
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --network-dataplane'
  - affirmation: az aks create --attach-acr
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --attach-acr'
  - affirmation: az aks nodepool add --mode
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --mode'
  - affirmation: disques ZRS sur cluster en zones
    source: Kubernetes/stockage.md
    manuel: 'relu dans stockage.md (vérifié en R2) : classes intégrées en ZRS sur un cluster déployé en zones'
```
