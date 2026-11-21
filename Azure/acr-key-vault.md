---
titre: Registre et secrets (Azure Container Registry, Key Vault)
domaine: Azure
tags: [azure, acr, container-registry, key-vault, secrets, rbac, abac, soft-delete, purge-protection]
derniere_revision: 2026-11-21
---

# Registre et secrets : ACR et Key Vault

## Contexte

Deux services Azure portent ce que le cluster consomme sans le contenir : **Azure Container
Registry** (`acrboutique`) pour les images et les charts, **Key Vault** (`kv-boutique`)
pour les secrets. Les deux sont déjà utilisés par le fil rouge : le
[pipeline](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md) pousse dans le registre,
AKS en tire les images, [External Secrets](../Kubernetes/exemples/10-secret-key-vault.md)
lit le coffre. Cette note décrit leurs réglages : niveaux, accès, cycle de vie du contenu,
protections.

Leur exposition réseau (endpoints privés, accès public fermé) est dans
[reseau.md](reseau.md) ; les identités et les rôles dans [identites.md](identites.md).

## Notes

### 🗺️ Vue d'ensemble

![Registre et coffre du fil rouge](assets/acr-key-vault.svg)

### 📦 Azure Container Registry

#### Les niveaux

| Niveau | Pour | En plus |
|---|---|---|
| **Basic** | apprendre, développer | presque toutes les fonctions, stockage et débit plus faibles |
| **Standard** | beaucoup de cas de production | plus de stockage et de débit |
| **Premium** | gros volumes, exigences réseau | **géoréplication**, **endpoints privés**, plus de concurrence et de débit |

Les trois niveaux ont les **mêmes API** ; on peut changer de niveau sans interruption
(en descendant de Premium, ses fonctions propres sont désactivées). `acrboutique` est en
**Premium**, pour les endpoints privés.

#### L'accès

| Qui | Comment | Remarque |
|---|---|---|
| une personne | `az acr login --name acrboutique` (identité Entra) | jeton valable **3 heures** |
| AKS | identité kubelet avec `AcrPull` (`--attach-acr`) | [architecture AKS](aks-architecture.md) |
| la CI | identité fédérée avec `AcrPush` | [pipeline](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md) |
| compte **admin** | identifiant et mot de passe partagés | **désactivé par défaut** ; un seul utilisateur, pour des tests : le laisser désactivé |

> [!IMPORTANT]
> **Mode RBAC + ABAC par dépôt.** Un registre peut passer en mode *RBAC Registry + ABAC
> Repository Permissions* : les rôles peuvent alors être limités à un **dépôt**
> (`Container Registry Repository Reader`, `…Writer`), et ce mode deviendra le **défaut**.
> Mais les anciens rôles `AcrPull`, `AcrPush`, `AcrDelete` n'y sont **plus pris en
> compte** : attribuer les nouveaux rôles **avant** de basculer, sinon les identités
> existantes perdent l'accès (et `--attach-acr` ne fonctionne pas dans ce mode).

#### Tags : uniques pour déployer

| Tag | Exemple | Usage conseillé |
|---|---|---|
| **stable** (réutilisé) | `python:3.13`, `catalogue-api:2.4` | images **de base** ; son contenu change à chaque mise à jour |
| **unique** | `catalogue-api:7f3c9e1` (SHA du commit) | **déploiements** : chaque nœud qui redémarre ou s'ajoute tire exactement la même image |

#### Cycle de vie du contenu

| Besoin | Fonction | État |
|---|---|---|
| empêcher qu'une image de production soit écrasée ou supprimée | **verrou** : `az acr repository update … --write-enabled false` | disponible |
| supprimer automatiquement les manifestes **sans tag** | **politique de rétention** (en jours) | préversion, Premium |
| purger par âge et filtre de tag | `acr purge`, lancé par une ACR Task (à la demande ou planifiée) | préversion |
| récupérer un artefact supprimé par erreur | **suppression réversible** (*soft delete*) | préversion |
| relayer les images publiques (limites de Docker Hub) | **cache d'artefacts** (règles de cache) | tous niveaux |
| répliquer dans d'autres régions | **géoréplication** | Premium |
| analyser les vulnérabilités | Microsoft Defender for Cloud | — |

```bash
# Verrouiller l'image en production : ni écrasement ni suppression
az acr repository update --name acrboutique \
  --image catalogue-api:7f3c9e1 \
  --write-enabled false

# Purger les tags de plus de 30 jours, en gardant les 10 plus récents (ACR Task)
az acr run --registry acrboutique \
  --cmd 'acr purge --filter "catalogue-api:.*" --ago 30d --keep 10' /dev/null
```

> [!CAUTION]
> **Rétention et purge suppriment définitivement.** Si quelque chose tire une image **par
> digest** (un manifeste sans tag, ou une image déployée par `@sha256:`), ne pas activer la
> rétention des manifestes sans tag ni purger les images sans tag. Les images verrouillées
> ne sont pas purgées par défaut.

### 🔐 Key Vault

#### Le modèle d'autorisation

| Plan | Autorisé par | Exemples de rôles |
|---|---|---|
| **gestion** (créer le coffre, ses réglages) | toujours **Azure RBAC** | Contributor, Owner |
| **données** (lire, écrire les secrets) | **Azure RBAC** (défaut des nouveaux coffres) ou anciennes *access policies* | Key Vault Secrets User (lire), Key Vault Secrets Officer (gérer), Key Vault Certificates Officer, Key Vault Crypto User, Key Vault Reader (métadonnées seulement) |

En mode Azure RBAC, les *access policies* sont **ignorées**. Les rôles de données ne
marchent qu'avec ce mode. Le fil rouge : `Secrets Officer` pour les administrateurs,
`Secrets User` pour chaque identité de lecture, chacune sur **son** coffre
([identites.md](identites.md)).

#### Versions, suppression et purge

| Mécanisme | Effet | Réglage |
|---|---|---|
| **versions** | écrire un secret existant crée une **nouvelle version** ; les lecteurs prennent la dernière, sauf version demandée | — |
| **suppression réversible** (*soft delete*) | un secret ou un coffre supprimé reste **récupérable** pendant la durée de rétention | de 7 à 90 jours, **90 par défaut** |
| **protection contre la purge** | personne, administrateur compris, ne peut supprimer définitivement avant la fin de la rétention | à activer ; **irréversible** une fois activée |

```bash
az keyvault create \
  --resource-group rg-boutique \
  --name kv-boutique \
  --enable-rbac-authorization true \
  --retention-days 90 \
  --enable-purge-protection true \
  --public-network-access Disabled
```

#### Du coffre au cluster

| Outil | Mise à jour d'un secret | Fil rouge |
|---|---|---|
| **External Secrets** | relit le coffre à chaque `refreshInterval` et met à jour le Secret Kubernetes | [exemple 10](../Kubernetes/exemples/10-secret-key-vault.md) |
| **Secrets Store CSI** (module AKS) | *autorotation* : relecture toutes les 2 minutes par défaut | [secrets externes](../Kubernetes/secrets-externes.md) |

Dans les deux cas, l'application doit **relire** la nouvelle valeur ou redémarrer
([gestion des secrets](../Concepts%20transverses/gestion-secrets.md)).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Compte admin d'ACR** : un mot de passe partagé, sans traçabilité ; le laisser
>   désactivé et passer par Entra ID.
> - **Basculer ACR en mode ABAC** sans avoir attribué les nouveaux rôles coupe l'accès
>   (CI, AKS) : les rôles `AcrPull` et `AcrPush` n'y comptent plus.
> - **Déployer un tag stable** (`latest`, `2.4`) : deux nœuds peuvent tirer deux images
>   différentes. Un tag unique, ou un digest.
> - **Rétention, purge et digest** : une purge peut supprimer une image encore déployée
>   par digest. Verrouiller ce qui tourne en production.
> - **Protection contre la purge** : irréversible ; un coffre supprimé ne peut plus être
>   purgé avant la fin de la rétention. C'est voulu ; le savoir avant un environnement
>   jetable.
> - **Une identité, un coffre** : un coffre partagé par plusieurs applications donne à
>   chaque lecteur tous les secrets ; un coffre par périmètre (l'exemple 13 a le sien).

## Références

- [ACR : niveaux de service](https://learn.microsoft.com/azure/container-registry/container-registry-skus)
- [ACR : authentification](https://learn.microsoft.com/azure/container-registry/container-registry-authentication)
- [ACR : permissions par dépôt (ABAC)](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-abac-repository-permissions)
- [ACR : tags et versions](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version)
- [ACR : verrouiller une image](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock)
- [ACR : politique de rétention](https://learn.microsoft.com/azure/container-registry/container-registry-retention-policy)
- [ACR : acr purge](https://learn.microsoft.com/azure/container-registry/container-registry-auto-purge)
- [ACR : suppression réversible](https://learn.microsoft.com/azure/container-registry/container-registry-soft-delete-policy)
- [ACR : cache d'artefacts](https://learn.microsoft.com/azure/container-registry/artifact-cache-overview)
- [ACR : géoréplication](https://learn.microsoft.com/azure/container-registry/container-registry-geo-replication)
- [ACR : analyse par Defender for Cloud](https://learn.microsoft.com/azure/container-registry/scan-images-defender)
- [Azure CLI : az keyvault create](https://learn.microsoft.com/cli/azure/keyvault#az-keyvault-create)
- [Azure : rôles intégrés de Key Vault](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles)
- [SDK Azure : secrets Key Vault (versions, suppression)](https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/keyvault/azure-keyvault-secrets)
