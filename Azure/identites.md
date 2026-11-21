---
titre: Identités Azure (Entra ID, identités managées, fédération, Azure RBAC)
domaine: Azure
tags: [azure, entra-id, identite-managee, principal-de-service, workload-identity, federation, azure-rbac, pim]
derniere_revision: 2026-11-21
---

# Identités Azure

## Contexte

Tout accès à une ressource Azure se décide en deux temps : **qui** demande (une identité
Microsoft Entra ID authentifiée) et **ce qu'elle a le droit de faire, où** (Azure RBAC).
Le fil rouge en utilise déjà beaucoup, chacune introduite au fil des exemples : le
pipeline GitHub ([G1](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)), External
Secrets ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)), Dynatrace
([exemple 13](../Kubernetes/exemples/13-dynatrace-boutique.md)), le cluster
([architecture AKS](aks-architecture.md)). Cette note les rassemble et explique les règles
communes.

Le RBAC **dans** Kubernetes et sa comparaison avec Azure RBAC sont dans
[rbac.md](../Concepts%20transverses/rbac.md).

## Notes

### 🗺️ Vue d'ensemble

![Identités et rôles Azure du fil rouge](assets/identites-roles.svg)

### 👥 Les objets d'identité dans Entra ID

| Objet | Ce que c'est | Exemple |
|---|---|---|
| **utilisateur**, **groupe** | une personne ; un ensemble de membres | groupe `aks-admins` |
| **inscription d'application** (*application object*) | le modèle d'une application, dans son tenant d'origine ; porte l'ID d'application (client ID), les secrets ou certificats | une application web |
| **principal de service** (*service principal*) | l'instance locale de l'application dans un tenant : c'est lui qui reçoit des rôles | créé avec l'inscription |
| **identité managée** | un principal de service d'un type spécial, dont **Azure gère les identifiants** | `id-boutique-ci`, l'identité kubelet |

Une inscription d'application avec un secret est une identité **à secret** : il faut le
stocker, le faire tourner, il peut fuir. Une identité managée n'a **pas d'identifiant
accessible** : c'est le choix par défaut pour tout ce qui tourne dans Azure ou s'y fédère.

### 🪪 Identité managée : système ou utilisateur ?

| | Affectée par le **système** | Affectée par l'**utilisateur** |
|---|---|---|
| Création | activée sur une ressource (VM, App Service…) | ressource Azure à part entière |
| Cycle de vie | **lié** à la ressource : supprimée avec elle | **indépendant** : à supprimer explicitement |
| Partage | une seule ressource | plusieurs ressources possibles |
| Fédération (GitHub, Kubernetes) | — | ✅ |
| Recommandée pour | journaux qui doivent nommer la ressource ; droits retirés avec la ressource | la plupart des cas : création rapide, ressources répliquées, accès nécessaire **avant** le déploiement |

Toutes les identités de charge du fil rouge sont **affectées par l'utilisateur** : elles
existent avant le cluster ou le pipeline, et c'est le seul type que la fédération accepte
(avec les inscriptions d'applications).

### 🔗 La fédération : se connecter sans secret depuis l'extérieur

La **fédération d'identité de charge** (*workload identity federation*) permet à une
charge hors d'Entra ID de recevoir un jeton Entra **sans secret** : on déclare sur
l'identité un **identifiant fédéré** (émetteur et sujet attendus), et Entra échange le
jeton de la plateforme externe contre un jeton Entra.

| Charge | Jeton externe | Sujet déclaré (exemple) | Identité |
|---|---|---|---|
| GitHub Actions | jeton OIDC du job | `repo:contoso/catalogue-api:environment:production` ([G1](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)) | `id-boutique-ci` |
| Pod AKS | jeton du ServiceAccount, émis par l'émetteur OIDC du cluster | `system:serviceaccount:boutique:lecteur-key-vault` ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)) | `id-eso-boutique` |
| tout Kubernetes, autres clouds | jeton OIDC de la plateforme | selon la plateforme | identité managée ou application |

> [!NOTE]
> Un identifiant fédéré met un moment à se **propager** après sa création : un échange
> tenté aussitôt peut échouer, puis réussir quelques minutes plus tard.

### 🛂 Azure RBAC : rôle, portée, attribution

Une **attribution de rôle** relie trois éléments : un **principal** (utilisateur, groupe,
principal de service, identité managée), une **définition de rôle** (un ensemble
d'actions) et une **portée**.

| Portée | Exemple | Hérite vers |
|---|---|---|
| groupe d'administration | `mg-contoso` | abonnements du groupe |
| abonnement | `sub-boutique-prod` | groupes de ressources |
| groupe de ressources | `rg-boutique` | ressources du groupe |
| ressource | `kv-boutique` | — |

Les droits sont **additifs** : les droits effectifs sont la somme des attributions. Seule
une **attribution de refus** (*deny assignment*) bloque une action malgré un rôle ; elle est
créée par Azure (par exemple par une *deployment stack*), pas à la main.

Une définition de rôle :

```json
{
  "Name": "Key Vault Secrets User",
  "Actions": [],
  "NotActions": [],
  "DataActions": ["Microsoft.KeyVault/vaults/secrets/getSecret/action",
                  "Microsoft.KeyVault/vaults/secrets/readMetadata/action"],
  "NotDataActions": [],
  "AssignableScopes": ["/"]
}
```

| Champ | Contient |
|---|---|
| `Actions` / `NotActions` | les actions du **plan de contrôle** (gérer la ressource) permises / retirées |
| `DataActions` / `NotDataActions` | les actions du **plan de données** (lire un secret, un blob) |
| `AssignableScopes` | où le rôle peut être attribué |

> [!IMPORTANT]
> **Le plan de contrôle ne donne pas les données.** Un joker `*` dans `Actions`
> (Contributor) ne couvre pas les `DataActions` : un Reader de l'abonnement voit le compte
> de stockage, pas son contenu. Pour lire un secret Key Vault, il faut un rôle de données
> comme **Key Vault Secrets User** (sur un coffre en mode Azure RBAC).

### 🏷️ Les rôles intégrés à connaître

| Rôle | Type | Permet |
|---|---|---|
| **Owner** | administrateur privilégié | tout gérer **et** attribuer des rôles |
| **Contributor** | administrateur privilégié | tout gérer, **sans** attribuer de rôles |
| **Reader** | fonction | voir les ressources |
| **User Access Administrator** | administrateur privilégié | gérer les accès (attribuer des rôles, y compris Owner) |
| **Role Based Access Control Administrator** | administrateur privilégié | attribuer des rôles, éventuellement **limités par une condition** |
| AcrPull / AcrPush | fonction | tirer / pousser et tirer des images ACR |
| Key Vault Secrets User / Secrets Officer | fonction | lire le contenu des secrets / les gérer |
| Azure Kubernetes Service Cluster User Role | fonction | récupérer le kubeconfig utilisateur du cluster |

**Déléguer sans tout ouvrir** : une **condition** sur une attribution de *Role Based Access
Control Administrator* restreint ce que le délégué peut attribuer (par exemple : seulement
AcrPull et Key Vault Secrets User, seulement à des principaux de service). C'est la façon
de laisser une équipe gérer ses accès sans lui donner Owner.

### 🔐 Rôles Entra et rôles Azure : deux mondes

| | Rôles Microsoft Entra | Rôles Azure (Azure RBAC) |
|---|---|---|
| Portent sur | l'annuaire : utilisateurs, groupes, applications | les ressources Azure |
| Exemple | Global Administrator, User Administrator | Owner, Contributor, AcrPush |
| Lien | par défaut, aucun : un Global Administrator n'a pas de droit sur les ressources Azure… | … sauf s'il **élève** son accès : il reçoit alors User Access Administrator sur tous les abonnements du tenant |

**PIM** (*Privileged Identity Management*) rend les rôles privilégiés **éligibles** plutôt
que permanents : la personne active le rôle quand elle en a besoin, pour une durée
limitée, éventuellement après approbation. Pour le fil rouge : Owner sur `rg-boutique`
éligible pour l'équipe plateforme, aucun Owner permanent. PIM a des prérequis de licence.

### 🧾 Les identités du fil rouge

```bash
RG=rg-boutique
ACR_ID=$(az acr show -g $RG -n acrboutique --query id -o tsv)
KV_ID=$(az keyvault show -g $RG -n kv-boutique --query id -o tsv)
AKS_ID=$(az aks show -g $RG -n aks-boutique --query id -o tsv)

# Pipeline : pousser les images, récupérer le kubeconfig (G1)
CI=$(az identity show -g $RG -n id-boutique-ci --query principalId -o tsv)
az role assignment create --assignee-object-id "$CI" --assignee-principal-type ServicePrincipal \
  --role AcrPush --scope "$ACR_ID"
az role assignment create --assignee-object-id "$CI" --assignee-principal-type ServicePrincipal \
  --role "Azure Kubernetes Service Cluster User Role" --scope "$AKS_ID"

# External Secrets : lire les secrets du coffre de l'application (exemple 10)
ESO=$(az identity show -g $RG -n id-eso-boutique --query principalId -o tsv)
az role assignment create --assignee-object-id "$ESO" --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" --scope "$KV_ID"

# Lister les rôles d'une identité dans l'abonnement, y compris ceux posés sur des ressources
az role assignment list --assignee "$ESO" --all -o table
```

Chaque attribution vise la **ressource**, pas le groupe de ressources : `id-eso-boutique`
lit `kv-boutique`, pas `kv-boutique-dynatrace`.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Délai de prise en compte** : une attribution ou un retrait de rôle peut mettre
>   jusqu'à **10 minutes** à s'appliquer ; un nouveau groupe, quelques minutes avant de
>   pouvoir recevoir un rôle. Pour des identités managées membres d'un **groupe** qui porte
>   le rôle, le cache peut durer **environ 24 heures** : attribuer le rôle directement à
>   l'identité.
> - **Owner et Contributor par défaut** : préférer un rôle de fonction (AcrPush, Key Vault
>   Secrets User) ; et si un rôle privilégié est nécessaire, sur la portée la plus étroite
>   (groupe de ressources ou ressource, pas l'abonnement).
> - **User Access Administrator** et **Role Based Access Control Administrator** peuvent
>   s'attribuer Owner : ce sont des rôles privilégiés, à limiter par une condition.
> - **Une identité partagée** par plusieurs applications donne à chacune les droits de
>   toutes : une identité par usage ([gestion des secrets](../Concepts%20transverses/gestion-secrets.md)).
> - **Les secrets d'inscription d'application** expirent et fuient : fédération ou identité
>   managée dès que possible.
> - **Élévation du Global Administrator** : elle donne User Access Administrator sur tous
>   les abonnements du tenant ; à n'utiliser que ponctuellement, puis la retirer.

## Références

- [Entra : applications et principaux de service](https://learn.microsoft.com/entra/identity-platform/app-objects-and-service-principals)
- [Entra : identités managées](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
- [Entra : identité système ou utilisateur, recommandations](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations)
- [Entra : fédération d'identité de charge](https://learn.microsoft.com/entra/workload-id/workload-identity-federation)
- [Entra : limites de la fédération](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations)
- [Entra : Privileged Identity Management](https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-configure)
- [Azure RBAC : vue d'ensemble](https://learn.microsoft.com/azure/role-based-access-control/overview)
- [Azure RBAC : définitions de rôles](https://learn.microsoft.com/azure/role-based-access-control/role-definitions)
- [Azure RBAC : étapes d'une attribution (rôles privilégiés, portées)](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-steps)
- [Azure RBAC : rôles intégrés](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles)
- [Azure RBAC : déléguer avec des conditions](https://learn.microsoft.com/azure/role-based-access-control/delegate-role-assignments-overview)
- [Azure RBAC : rôles Azure et rôles Entra](https://learn.microsoft.com/azure/role-based-access-control/rbac-and-directory-admin-roles)
- [Azure RBAC : bonnes pratiques](https://learn.microsoft.com/azure/role-based-access-control/best-practices)
- [Azure RBAC : dépannage (délais, cache)](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting)
