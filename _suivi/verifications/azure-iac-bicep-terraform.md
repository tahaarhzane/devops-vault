# Vérification — Azure/iac-bicep-terraform.md

Double vérification de [iac-bicep-terraform.md](../../Azure/iac-bicep-terraform.md).

Note nouvelle (A6). Sources : spécification REST `managedClusters` 2025-10-01 (azure-rest-api-specs), module AVM managed-cluster, doc du fournisseur azurerm v4.81.0, docs Bicep (azure-docs), docs Terraform v1.17.x (web-unified-docs).

Retiré ou reformulé pendant la vérification :
- « must be replaced » (texte de sortie de Terraform) : non sourcé, reformulé ;
- ajouté d'après la doc Terraform : le fichier de plan contient les valeurs sensibles en clair ;
- options réseau privé (vnetSubnetID, outboundType) laissées hors du code Bicep, pour coller à A1 ;
- au passage : la spécification REST confirme que le niveau par défaut d'un cluster est Free (A1 dit « au choix », ce qui reste juste).

```yaml
note: Azure/iac-bicep-terraform.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Bicep : dépendances automatiques'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: Bicep automatically manages dependencies between resources. You can avoid setting `dependsOn` when the symbolic name of a resource is used in another resource declaration.
  - affirmation: ARM ordonne le déploiement
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: Azure Resource Manager orchestrates the deployment of interdependent resources so that they're created in the correct order.
  - affirmation: API 2025-10-01 utilisée par le module AVM
    source: https://raw.githubusercontent.com/Azure/bicep-registry-modules/main/avm/res/container-service/managed-cluster/README.md
    citation: '| `Microsoft.ContainerService/managedClusters` | 2025-10-01 |'
  - affirmation: 'AVM : paramètres skuTier, networkDataplane, disableLocalAccounts, agentPools'
    source: https://raw.githubusercontent.com/Azure/bicep-registry-modules/main/avm/res/container-service/managed-cluster/README.md
    citation: '| [`networkDataplane`](#parameter-networkdataplane) | string | Network dataplane used in the Kubernetes cluster. Not compatible with kubenet network plugin. |'
  - affirmation: 'AVM : agentPools'
    source: https://raw.githubusercontent.com/Azure/bicep-registry-modules/main/avm/res/container-service/managed-cluster/README.md
    citation: '| [`agentPools`](#parameter-agentpools) | array | Define one or more secondary/additional agent pools. |'
  - affirmation: 'sku.name : Base ou Automatic'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"Automatic"'
  - affirmation: 'tier : défaut Free'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"description": "The tier of a managed cluster SKU. If not specified, the default is ''Free''.'
  - affirmation: 'aadProfile : adminGroupObjectIDs, enableAzureRBAC, managed'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"adminGroupObjectIDs"'
  - affirmation: disableLocalAccounts
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"disableLocalAccounts"'
  - affirmation: workloadIdentity
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"description": "Whether to enable workload identity."'
  - affirmation: oidcIssuerProfile / issuerURL
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"issuerURL"'
  - affirmation: 'upgradeChannel : défaut none'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"description": "The upgrade channel for auto upgrade. The default is ''none''.'
  - affirmation: 'nodeOSUpgradeChannel : défaut NodeImage'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: Manner in which the OS on your nodes is updated. The default is NodeImage.
  - affirmation: networkPluginMode overlay, networkDataplane cilium
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"networkDataplane"'
  - affirmation: 'agentPool : nodeTaints, availabilityZones, enableAutoScaling'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"nodeTaints"'
  - affirmation: 'agentPool : availabilityZones'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"availabilityZones"'
  - affirmation: 'agentPool : enableAutoScaling'
    source: https://raw.githubusercontent.com/Azure/azure-rest-api-specs/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json
    citation: '"enableAutoScaling"'
  - affirmation: .bicepparam
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/parameter-files.md
    citation: The file extension for a Bicep parameters file is `.bicepparam`.
  - affirmation: using
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/parameter-files.md
    citation: using '<path>/<file-name>.bicep' | using none
  - affirmation: az deployment group what-if
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deploy-what-if.md
    citation: '- [az deployment group what-if](/cli/azure/deployment/group#az-deployment-group-what-if) for resource group deployments'
  - affirmation: 'deployment stack : unité, deny settings'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: An Azure deployment stack is a resource that enables you to manage a group of Azure resources as a single, cohesive unit.
  - affirmation: az stack group create, --action-on-unmanage, --deny-settings-mode
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: '  --action-on-unmanage ''detachAll'' \'
  - affirmation: deleteAll
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: '- `deleteAll`: Use delete rather than detach for managed resources and resource groups.'
  - affirmation: deleteResources
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: '- `deleteResources`: Use delete rather than detach for managed resources only.'
  - affirmation: azurerm 4.81 (dernière version)
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    manuel: 'git ls-remote --tags https://github.com/hashicorp/terraform-provider-azurerm le 2026-11-21 : dernière version v4.81.0'
  - affirmation: sku_tier
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '`sku_tier`'
  - affirmation: local_account_disabled, oidc_issuer_enabled, workload_identity_enabled
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '`workload_identity_enabled`'
  - affirmation: automatic_upgrade_channel omis = none
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: Omitting this field sets this value to `none`.
  - affirmation: node_os_upgrade_channel défaut NodeImage
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: Possible values are `Unmanaged`, `SecurityPatch`, `NodeImage` and `None`. Defaults to `NodeImage`.
  - affirmation: only_critical_addons_enabled = taint
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '* `only_critical_addons_enabled` - (Optional) Enabling this option will taint default node pool with `CriticalAddonsOnly=true:NoSchedule` taint.'
  - affirmation: temporary_name_for_rotation requis
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '`temporary_name_for_rotation` must be specified when changing this property.'
  - affirmation: rotation du pool système sans cordon ni drain
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: When cycling the system node pool, it doesn't perform cordon and drain, and it will disrupt rescheduling pods currently running on the previous system node pool.
  - affirmation: network_policy cilium impose network_data_plane cilium
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: ~> **Note:** When `network_policy` is set to `cilium`, the `network_data_plane` field must be set to `cilium`.
  - affirmation: azure_active_directory_role_based_access_control, admin_group_object_ids, azure_rbac_enabled
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '`admin_group_object_ids`'
  - affirmation: kubelet_identity exporté (object_id)
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: 'The `kubelet_identity` block exports the following:'
  - affirmation: kube_config_raw dans l'état
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster.html.markdown
    citation: '* `kube_config_raw` - Raw Kubernetes config to be used by'
  - affirmation: 'node_pool : kubernetes_cluster_id, mode, zones, autoscaler'
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/kubernetes_cluster_node_pool.html.markdown
    citation: '`auto_scaling_enabled`'
  - affirmation: 'role_assignment : scope, role_definition_name, principal_id'
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/role_assignment.html.markdown
    citation: '`role_definition_name`'
  - affirmation: plan -out puis apply
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/cli/commands/plan.mdx
    citation: You can use the optional `-out=FILE` option to save the generated plan to a
  - affirmation: 'fichier de plan : valeurs sensibles en clair'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/cli/commands/plan.mdx
    citation: be saved in cleartext in the plan file. You should therefore treat any
  - affirmation: import de ressources existantes
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/import/index.mdx
    citation: If you have existing infrastructure resources, you can import them to your Terraform workspace so that you can begin managing the resources as code.
  - affirmation: 'état : valeurs sensibles'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/manage-sensitive-data/index.mdx
    manuel: citation déjà vérifiée dans la fiche C7 (concepts-transverses-infrastructure-as-code)
  - affirmation: 'Bicep : le redéploiement reprend une ressource existante'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    manuel: 'affirmation vérifiée dans la fiche C7 (« rien à faire : le déploiement la reprend »)'
  - affirmation: module Terraform vérifié pour AKS
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/deploy-cluster-terraform-verified-module.md
    manuel: page « Deploy an AKS cluster using the Terraform verified module » lue le 2026-11-21
```
