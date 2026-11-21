---
titre: Architecture AKS du fil rouge (plan de contrôle, pools de nœuds, réseau, identités)
domaine: Azure
tags: [azure, aks, architecture, node-pool, zones, azure-cni-overlay, cilium, entra-id, identite-managee]
derniere_revision: 2026-11-21
---

# Architecture AKS du fil rouge

## Contexte

Les [exemples Kubernetes](../Kubernetes/exemples/README.md) déploient `catalogue-api` et
PostgreSQL dans le namespace `boutique` du cluster **`aks-boutique`**. Cette note décrit ce
cluster lui-même : ce que Microsoft gère, ce qu'on choisit (niveau, pools de nœuds, zones,
réseau, identités, mises à jour), et pourquoi. Les choix sont ceux que les exemples
supposent déjà : RBAC Kubernetes sur des groupes Entra ([exemple 7](../Kubernetes/exemples/07-rbac.md)),
workload identity ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)), montées
de version manuelles ([exemple 12](../Kubernetes/exemples/12-montee-version-aks.md)).

## Notes

### 🗺️ Vue d'ensemble

![Architecture du cluster aks-boutique](assets/aks-architecture.svg)

### 🧭 AKS Automatic ou AKS Standard ?

| | AKS Automatic | AKS Standard |
|---|---|---|
| Principe | Azure configure le cluster ; bonnes pratiques **préconfigurées** (non modifiables) | tout se choisit ; le cluster reflète **vos** choix |
| Pools de nœuds | pool système géré par AKS ; nœuds créés à la demande (*node autoprovisioning*) | pools définis par vous (système et utilisateur) |
| Niveau | Standard (SLA) préconfiguré | au choix : Free, Standard, Premium |
| Montées de version | automatiques : canal `stable` (N-1) et `NodeImage` | manuelles par défaut |
| Authentification | Azure RBAC pour l'autorisation Kubernetes | comptes locaux par défaut ; Entra ID en option |
| Réseau | Azure CNI Overlay avec Cilium, NAT gateway géré | au choix (Azure CNI Overlay par défaut) |
| Politiques | *Deployment safeguards* et Pod Security *baseline*, en mode bloquant | en option |

Microsoft présente **AKS Automatic comme le choix par défaut** pour la plupart des charges
de production. Le fil rouge utilise **AKS Standard** : les exemples manipulent
explicitement les pools de nœuds, les montées de version et le RBAC Kubernetes, ce
qu'Automatic prend en charge à notre place.

### 🧠 Le plan de contrôle et ses niveaux

Le plan de contrôle (`kube-apiserver`, `etcd`, `kube-scheduler`,
`kube-controller-manager`, `cloud-controller-manager`, voir
[architecture](../Kubernetes/architecture.md)) est **opéré par Azure**, dans les deux
modes. On choisit son **niveau** :

| Niveau | Pour | SLA de l'API | Taille |
|---|---|---|---|
| **Free** | dev, test, évaluation | aucun SLA financier | jusqu'à 1 000 nœuds ; moins de 10 conseillés |
| **Standard** | production | **99,95 %** avec zones de disponibilité, 99,9 % sans | jusqu'à 5 000 nœuds |
| **Premium** | production avec support long terme (LTS, 24 mois) | comme Standard | jusqu'à 5 000 nœuds |

`aks-boutique` est en **Standard**, ses nœuds répartis sur **trois zones**. Dans une région
qui a des zones, AKS répartit de toute façon le plan de contrôle sur plusieurs zones, même
si les pools n'en utilisent pas.

### 🖥️ Les pools de nœuds

Les nœuds sont regroupés en **pools** (des *Virtual Machine Scale Sets* par défaut). Deux
modes :

| | Pool **système** | Pool **utilisateur** |
|---|---|---|
| Rôle | Pods critiques du cluster (CoreDNS, `konnectivity-agent`…) | les applications |
| Minimum | 2 nœuds, **3 conseillés** en production | 0 ou plus |
| VM | au moins 4 vCPU et 4 Go de mémoire | au choix |
| Label posé par AKS | `kubernetes.azure.com/mode: system` | — |
| Pour le réserver | taint `CriticalAddonsOnly=true:NoSchedule` | — |

Le label seul **n'empêche pas** les applications d'aller sur le pool système : c'est la
taint qui les en écarte. Sans elle, un Pod applicatif mal réglé peut gêner les Pods
système.

| Pool de `aks-boutique` | Mode | Nœuds | Zones | Charges |
|---|---|---|---|---|
| `system` | System | 3 | 1, 2, 3 | CoreDNS, agents d'AKS |
| `apps` | User | 3 à 9 (autoscaler) | 1, 2, 3 | `catalogue-api`, PostgreSQL, agents Dynatrace… |

> [!NOTE]
> **Le groupe des nœuds** : AKS crée un **second groupe de ressources**,
> `MC_rg-boutique_aks-boutique_francecentral` par défaut, avec les VM, le réseau et les
> disques. Il est **supprimé avec le cluster** : n'y mettre que des ressources qui
> partagent le cycle de vie du cluster.

### 🌐 Le réseau

| Choix | Valeur | Pourquoi |
|---|---|---|
| Plugin | **Azure CNI Overlay** (le défaut si on ne précise rien) | les Pods prennent leurs adresses dans une plage **hors du VNet** (`10.244.0.0/16` par défaut) : pas de sous-réseau géant à prévoir |
| Plan de données | **Cilium** (`--network-dataplane cilium`) | NetworkPolicy appliquées par Cilium, eBPF ([NetworkPolicy](../Concepts%20transverses/networkpolicy.md)) |
| Sortie | load balancer standard | le défaut d'AKS ; NAT Gateway et réseau privé : note A3 du dossier Azure (à venir) |

Les détails du CNI (overlay contre réseau plat, kube-proxy, Cilium) sont dans
[reseau-cluster-cni.md](../Kubernetes/reseau-cluster-cni.md).

### 🪪 Les identités

Les règles générales (identités managées, fédération, Azure RBAC) sont dans
[identites.md](identites.md).

| Identité | Qui l'utilise | Pour |
|---|---|---|
| **identité du cluster** (managée, système par défaut) | le plan de contrôle | obtenir des jetons Entra pour agir sur les ressources Azure, selon ses rôles |
| **identité kubelet** (managée, utilisateur, créée dans le groupe des nœuds) | le kubelet de chaque nœud | tirer les images d'ACR : `--attach-acr` lui donne `AcrPull` |
| **workload identity** (une identité managée par application) | les Pods, via leur ServiceAccount | lire Key Vault, etc. ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)) |
| **utilisateurs et pipelines** (groupes Entra) | `kubectl`, CI | s'authentifier à l'API ([exemple 7](../Kubernetes/exemples/07-rbac.md)) |

Pour l'**autorisation** dans le cluster, deux modèles :

| | RBAC Kubernetes avec Entra ID | Azure RBAC pour Kubernetes |
|---|---|---|
| Les droits sont | des `Role`/`RoleBinding` dont les sujets sont des groupes Entra (objectId) | des **affectations de rôles Azure** (ex. *Azure Kubernetes Service RBAC Reader*), sur le cluster ou un namespace |
| Géré dans | le cluster (manifestes, GitOps) | Azure (portail, CLI, IaC) |
| Fil rouge | ✅ ([exemple 7](../Kubernetes/exemples/07-rbac.md)) | préconfiguré sur AKS Automatic |

Les **comptes locaux** (certificat `clusterAdmin`) sont **désactivés** : sans eux, tout
accès passe par Entra ID. Un groupe `aks-admins` reçoit les droits d'administration.

### 🔄 Les mises à jour

| Quoi | Canal | Choix de `aks-boutique` |
|---|---|---|
| Version Kubernetes | `none`, `patch`, `stable` (N-1), `rapid` | **`none`** : montées manuelles ([exemple 12](../Kubernetes/exemples/12-montee-version-aks.md)) |
| Image d'OS des nœuds | `None`, `Unmanaged`, `SecurityPatch`, `NodeImage` | **`NodeImage`** (défaut d'un cluster Standard) : nouvelle image chaque semaine, dans la fenêtre de maintenance |

> [!WARNING]
> Un cluster resté sur une version **non supportée** au-delà de 60 jours de grâce est
> **monté d'office** par AKS, quel que soit son canal, même hors de la fenêtre de
> maintenance. Le canal `stable` avec une fenêtre de maintenance évite cette surprise ;
> en manuel, il faut suivre le calendrier ([cycle de vie](../Kubernetes/cycle-de-vie-cluster.md)).

### 🛠️ La création, commentée

```bash
# Identifiant du groupe Entra des administrateurs du cluster
ADMINS=$(az ad group show --group aks-admins --query id -o tsv)

az aks create \
  --resource-group rg-boutique \
  --name aks-boutique \
  --location francecentral \
  --tier standard \
  --zones 1 2 3 \
  --nodepool-name system \
  --node-count 3 \
  --nodepool-taints CriticalAddonsOnly=true:NoSchedule \
  --network-plugin azure \
  --network-plugin-mode overlay \
  --network-dataplane cilium \
  --enable-aad \
  --aad-admin-group-object-ids "$ADMINS" \
  --disable-local-accounts \
  --enable-oidc-issuer \
  --enable-workload-identity \
  --attach-acr acrboutique \
  --auto-upgrade-channel none \
  --node-os-upgrade-channel NodeImage \
  --generate-ssh-keys

# Pool des applications : 3 zones, autoscaler de 3 à 9 nœuds
az aks nodepool add \
  --resource-group rg-boutique \
  --cluster-name aks-boutique \
  --name apps \
  --mode User \
  --zones 1 2 3 \
  --enable-cluster-autoscaler \
  --min-count 3 \
  --max-count 9
```

| Option | Rôle |
|---|---|
| `--tier standard` | SLA de l'API |
| `--zones 1 2 3` | nœuds répartis sur trois zones |
| `--nodepool-taints` | réserve le pool système aux Pods critiques |
| `--network-plugin-mode overlay`, `--network-dataplane cilium` | Azure CNI Overlay avec Cilium |
| `--enable-aad`, `--aad-admin-group-object-ids` | authentification Entra ID, groupe administrateur |
| `--disable-local-accounts` | plus de kubeconfig `--admin` par certificat |
| `--enable-oidc-issuer`, `--enable-workload-identity` | workload identity pour les Pods |
| `--attach-acr` | `AcrPull` pour l'identité kubelet |
| `--auto-upgrade-channel`, `--node-os-upgrade-channel` | politique de mise à jour |

En pratique, ce cluster se décrit en code plutôt qu'en commandes (note A6 du dossier Azure,
à venir) : voir [infrastructure as code](../Concepts%20transverses/infrastructure-as-code.md).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Free en production** : pas de SLA de l'API. Standard (ou Premium) pour la
>   production.
> - **Un seul pool, sans taint** : les applications partagent les nœuds des Pods
>   système. Un pool système dédié, avec la taint `CriticalAddonsOnly`.
> - **Pool système à 2 nœuds** : le minimum, pas la recommandation ; 3 en production, un
>   par zone.
> - **Disques et zones** : un disque LRS reste dans sa zone ; sur un cluster en zones,
>   les classes de stockage intégrées créent des disques ZRS ([stockage](../Kubernetes/stockage.md)).
> - **Le groupe des nœuds** n'est pas un groupe de ressources ordinaire : tout ce qu'on y
>   ajoute disparaît avec le cluster.
> - **Comptes locaux** : les désactiver une fois Entra ID en place, et vérifier qu'un
>   groupe administrateur existe et qu'on en fait partie, avant.

## Références

- [AKS : concepts de base](https://learn.microsoft.com/azure/aks/core-aks-concepts)
- [AKS Automatic](https://learn.microsoft.com/azure/aks/intro-aks-automatic)
- [AKS : niveaux Free, Standard et Premium](https://learn.microsoft.com/azure/aks/free-standard-pricing-tiers)
- [AKS : pools de nœuds système](https://learn.microsoft.com/azure/aks/use-system-pools)
- [AKS : zones de disponibilité](https://learn.microsoft.com/azure/aks/reliability-availability-zones-configure)
- [AKS : Azure CNI Overlay](https://learn.microsoft.com/azure/aks/azure-cni-overlay)
- [AKS : Azure CNI powered by Cilium](https://learn.microsoft.com/azure/aks/azure-cni-powered-by-cilium)
- [AKS : identités managées](https://learn.microsoft.com/azure/aks/managed-identity-overview)
- [AKS : authentification Entra ID](https://learn.microsoft.com/azure/aks/entra-id-control-plane-authentication)
- [AKS : Azure RBAC pour l'autorisation Kubernetes](https://learn.microsoft.com/azure/aks/entra-id-authorization)
- [AKS : intégration avec ACR](https://learn.microsoft.com/azure/aks/cluster-container-registry-integration)
- [AKS : montée automatique du cluster](https://learn.microsoft.com/azure/aks/auto-upgrade-cluster)
- [AKS : montée automatique de l'image des nœuds](https://learn.microsoft.com/azure/aks/auto-upgrade-node-os-image)
- [AKS : FAQ (groupe des nœuds)](https://learn.microsoft.com/azure/aks/faq)
- [Azure CLI : az aks create](https://learn.microsoft.com/cli/azure/aks#az-aks-create)
