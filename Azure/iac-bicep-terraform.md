---
titre: IaC Azure (le cluster du fil rouge en Bicep et en Terraform)
domaine: Azure
tags: [azure, iac, bicep, terraform, aks, deployment-stacks, what-if, azurerm, avm]
derniere_revision: 2026-11-21
---

# IaC Azure : le fil rouge en Bicep et en Terraform

## Contexte

Les notes précédentes construisent `aks-boutique` et ses voisins (réseau, identités,
registre, coffre, supervision) à coups de commandes `az`. En production, cette
infrastructure se décrit **en code** : relue en pull request, rejouable, comparable à ce
qui tourne. Les concepts (état, plan, dérive, idempotence, comparaison des outils) sont
dans [infrastructure-as-code.md](../Concepts%20transverses/infrastructure-as-code.md).
Cette note montre le **même cluster** en Bicep et en Terraform, et l'organisation du dépôt.

Les objets **dans** le cluster (namespaces, Deployments) ne sont pas ici : ils relèvent de
[GitOps](../Git%20%26%20CI-CD/gitops-argocd.md).

## Notes

### 🗺️ Vue d'ensemble

![Le fil rouge en code : modules et dépendances](assets/iac-modules.svg)

Un **module par brique**, dans un dépôt `infra-boutique` ; les **sorties** d'un module
(identifiant d'un sous-réseau, d'un espace de supervision, URL de l'émetteur OIDC)
deviennent les **paramètres** du suivant. Ni Bicep ni Terraform ne demandent d'écrire
l'ordre : il se déduit des références.

```text
infra-boutique/
├── bicep/
│   ├── main.bicep              # appelle les modules
│   ├── prod.bicepparam         # valeurs de production
│   └── modules/ reseau.bicep, identites.bicep, acr-kv.bicep, supervision.bicep, aks.bicep, roles.bicep
└── terraform/
    ├── main.tf, variables.tf, outputs.tf
    ├── prod.tfvars
    └── modules/ reseau/, identites/, acr-kv/, supervision/, aks/, roles/
```

### 🦾 Bicep : le cluster

Bicep décrit directement les ressources ARM ; la version d'API fixe le schéma. Celle-ci,
`2025-10-01`, est la version utilisée par le module vérifié Azure (AVM) du cluster.

```bicep
// modules/aks.bicep : aks-boutique, comme dans l'architecture AKS (A1)
param location string = resourceGroup().location

@description('objectId du groupe Entra aks-admins')
param adminGroupObjectId string

resource aks 'Microsoft.ContainerService/managedClusters@2025-10-01' = {
  name: 'aks-boutique'
  location: location
  sku: {
    name: 'Base'                  // AKS Standard ('Automatic' pour AKS Automatic)
    tier: 'Standard'              // SLA ; sans ce champ, le niveau est Free
  }
  identity: {
    type: 'SystemAssigned'        // identité du cluster
  }
  properties: {
    dnsPrefix: 'aks-boutique'
    disableLocalAccounts: true    // pas de kubeconfig administrateur par certificat
    aadProfile: {
      managed: true
      adminGroupObjectIDs: [ adminGroupObjectId ]
      enableAzureRBAC: false      // RBAC Kubernetes sur des groupes Entra (exemple 7)
    }
    oidcIssuerProfile: { enabled: true }                     // émetteur OIDC du cluster
    securityProfile: { workloadIdentity: { enabled: true } } // workload identity
    autoUpgradeProfile: {
      upgradeChannel: 'none'                // montées de version manuelles (exemple 12)
      nodeOSUpgradeChannel: 'NodeImage'     // image des nœuds chaque semaine
    }
    networkProfile: {
      networkPlugin: 'azure'
      networkPluginMode: 'overlay'          // Pods hors du VNet
      networkDataplane: 'cilium'
      networkPolicy: 'cilium'
    }
    agentPoolProfiles: [
      {
        name: 'system'
        mode: 'System'
        count: 3
        vmSize: 'Standard_D4s_v5'           // 4 vCPU au moins pour un pool système
        osType: 'Linux'
        availabilityZones: [ '1', '2', '3' ]
        nodeTaints: [ 'CriticalAddonsOnly=true:NoSchedule' ]
      }
      {
        name: 'apps'
        mode: 'User'
        count: 3
        enableAutoScaling: true
        minCount: 3
        maxCount: 9
        vmSize: 'Standard_D4s_v5'
        osType: 'Linux'
        availabilityZones: [ '1', '2', '3' ]
      }
    ]
  }
}

// Sorties : pour les identifiants fédérés (exemple 10) et les rôles
output oidcIssuerUrl string = aks.properties.oidcIssuerProfile.issuerURL
```

```bicep
// prod.bicepparam
using 'main.bicep'
param adminGroupObjectId = '<objectId du groupe aks-admins>'
```

Pour le réseau privé de [reseau.md](reseau.md), on ajoute `vnetSubnetID` aux pools et
`outboundType` au `networkProfile`.

**Déployer** : voir d'abord, puis appliquer dans une **deployment stack**, qui suit les
ressources gérées et sait quoi faire de celles retirées du code.

```bash
az deployment group what-if -g rg-boutique --template-file main.bicep --parameters prod.bicepparam

az stack group create --name infra-boutique -g rg-boutique \
  --template-file main.bicep --parameters prod.bicepparam \
  --action-on-unmanage detachAll \
  --deny-settings-mode none
```

| `--action-on-unmanage` | Une ressource retirée du code… |
|---|---|
| `detachAll` | reste dans Azure, détachée de la stack |
| `deleteResources` | est **supprimée** (les groupes de ressources sont détachés) |
| `deleteAll` | est supprimée, groupes de ressources compris |

### 🧱 Terraform : le même cluster

Avec le fournisseur `azurerm` (version 4.x), le cluster, le pool d'applications et le
rôle `AcrPull` :

```hcl
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.81"
    }
  }
  # état distant dans un blob Azure, verrouillé : voir infrastructure-as-code.md
}

provider "azurerm" {
  features {}
}

resource "azurerm_kubernetes_cluster" "boutique" {
  name                      = "aks-boutique"
  location                  = azurerm_resource_group.boutique.location
  resource_group_name       = azurerm_resource_group.boutique.name
  dns_prefix                = "aks-boutique"
  sku_tier                  = "Standard"
  local_account_disabled    = true
  oidc_issuer_enabled       = true
  workload_identity_enabled = true
  node_os_upgrade_channel   = "NodeImage"
  # automatic_upgrade_channel omis : vaut "none" (montées manuelles)

  default_node_pool {
    name                         = "system"
    vm_size                      = "Standard_D4s_v5"
    node_count                   = 3
    zones                        = ["1", "2", "3"]
    only_critical_addons_enabled = true          # taint CriticalAddonsOnly=true:NoSchedule
    temporary_name_for_rotation  = "systemtmp"   # requis pour changer ce pool sans le recréer
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    network_data_plane  = "cilium"
    network_policy      = "cilium"               # impose network_data_plane = "cilium"
  }

  azure_active_directory_role_based_access_control {
    admin_group_object_ids = [var.admin_group_object_id]
    azure_rbac_enabled     = false
  }
}

resource "azurerm_kubernetes_cluster_node_pool" "apps" {
  name                  = "apps"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.boutique.id
  mode                  = "User"
  vm_size               = "Standard_D4s_v5"
  zones                 = ["1", "2", "3"]
  auto_scaling_enabled  = true
  min_count             = 3
  max_count             = 9
}

resource "azurerm_role_assignment" "kubelet_acrpull" {
  scope                = azurerm_container_registry.boutique.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.boutique.kubelet_identity[0].object_id
}
```

```bash
terraform init
terraform plan -var-file=prod.tfvars -out=plan.tfplan   # relire, faire relire
terraform apply plan.tfplan                             # applique exactement ce plan
```

> [!WARNING]
> **Le pool système en Terraform** : changer certains réglages de `default_node_pool`
> (taille de VM, `only_critical_addons_enabled`…) fait **remplacer** le pool par un pool
> temporaire, **sans cordon ni drain** : les Pods du pool système sont interrompus. D'où
> `temporary_name_for_rotation`, et une fenêtre de maintenance.

### ⚖️ Correspondances

| Réglage (A1) | Bicep (`managedClusters`) | Terraform (`azurerm_kubernetes_cluster`) |
|---|---|---|
| niveau Standard | `sku.tier: 'Standard'` | `sku_tier = "Standard"` |
| comptes locaux désactivés | `disableLocalAccounts: true` | `local_account_disabled = true` |
| Entra ID, groupe administrateur | `aadProfile.adminGroupObjectIDs` | `azure_active_directory_role_based_access_control.admin_group_object_ids` |
| émetteur OIDC, workload identity | `oidcIssuerProfile`, `securityProfile.workloadIdentity` | `oidc_issuer_enabled`, `workload_identity_enabled` |
| Overlay et Cilium | `networkProfile.networkPluginMode`, `networkDataplane` | `network_plugin_mode`, `network_data_plane` |
| taint du pool système | `nodeTaints` | `only_critical_addons_enabled` |
| canaux de mise à jour | `autoUpgradeProfile.upgradeChannel` / `nodeOSUpgradeChannel` | `automatic_upgrade_channel` / `node_os_upgrade_channel` |
| pool d'applications | un élément de `agentPoolProfiles` | `azurerm_kubernetes_cluster_node_pool` |

> [!TIP]
> **Modules vérifiés Azure (AVM)** : Microsoft publie des modules Bicep et Terraform
> maintenus pour les ressources courantes, dont le cluster AKS
> (`avm/res/container-service/managed-cluster`). Partir d'un module AVM évite de
> réécrire les bonnes pratiques ; le module expose les mêmes réglages en paramètres
> (`skuTier`, `networkDataplane`, `disableLocalAccounts`, `agentPools`…).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Un seul outil par ressource** : un cluster créé par `az aks create` puis repris en
>   code doit être **importé** (bloc `import` en Terraform ; en Bicep, le redéploiement
>   reprend la ressource existante), sans qu'un autre outil continue de le modifier.
> - **Versions d'API et de fournisseur figées** : `@2025-10-01` en Bicep, `~> 4.81` en
>   Terraform. Une nouvelle version peut changer des valeurs par défaut ; la monter
>   délibérément, avec un what-if ou un plan.
> - **Relire le plan** : un changement qui **remplace** le cluster ou un pool apparaît
>   dans `terraform plan` ou dans le what-if. Ne jamais appliquer sans l'avoir lu.
> - **Le fichier de plan** (`plan.tfplan`) contient en clair les valeurs sensibles, même
>   masquées à l'écran : le traiter comme un secret (artefact de CI à durée courte).
> - **`deleteResources` / `deleteAll`** dans une stack suppriment vraiment ce qui sort du
>   code ; `detachAll` le laisse.
> - **L'état Terraform** contient des valeurs sensibles (le kubeconfig `kube_config_raw`,
>   par exemple) :
>   backend distant, accès restreint ([infrastructure as code](../Concepts%20transverses/infrastructure-as-code.md)).
> - **Les droits du pipeline d'infrastructure** sont plus larges que ceux du pipeline
>   applicatif (créer des ressources, attribuer des rôles) : identité à part, environnement
>   protégé, approbation ([GitHub Actions](../Git%20%26%20CI-CD/github-actions.md)).

## Références

- [Bicep : vue d'ensemble (dépendances automatiques)](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview)
- [Bicep : fichiers de paramètres .bicepparam](https://learn.microsoft.com/azure/azure-resource-manager/bicep/parameter-files)
- [Bicep : what-if](https://learn.microsoft.com/azure/azure-resource-manager/bicep/deploy-what-if)
- [Bicep : deployment stacks](https://learn.microsoft.com/azure/azure-resource-manager/bicep/deployment-stacks)
- [ARM : schéma de managedClusters 2025-10-01](https://github.com/Azure/azure-rest-api-specs/blob/main/specification/containerservice/resource-manager/Microsoft.ContainerService/aks/stable/2025-10-01/managedClusters.json)
- [AVM : module managed-cluster](https://github.com/Azure/bicep-registry-modules/tree/main/avm/res/container-service/managed-cluster)
- [Terraform azurerm : azurerm_kubernetes_cluster](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/kubernetes_cluster)
- [Terraform azurerm : azurerm_kubernetes_cluster_node_pool](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/kubernetes_cluster_node_pool)
- [Terraform azurerm : azurerm_role_assignment](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/role_assignment)
- [AKS : déployer avec le module Terraform vérifié](https://learn.microsoft.com/azure/aks/deploy-cluster-terraform-verified-module)
