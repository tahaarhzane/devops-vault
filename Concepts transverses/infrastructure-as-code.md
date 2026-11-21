---
titre: Infrastructure as Code (état, dérive, idempotence, Terraform, Bicep, Pulumi)
domaine: Concepts transverses
tags: [iac, terraform, opentofu, bicep, pulumi, etat, derive, idempotence, azure]
derniere_revision: 2026-11-20
---

# Infrastructure as Code

## Contexte

L'**Infrastructure as Code** (IaC) décrit l'infrastructure (réseau, cluster AKS, coffre Key
Vault…) dans des fichiers versionnés, au lieu de clics dans un portail. On y gagne ce qu'on
a déjà pour le code : revue en pull request, historique, retour arrière, environnements
identiques. Le cluster `aks-boutique` du fil rouge et ses ressources Azure gagnent à être
décrits ainsi.

Pour les objets **dans** Kubernetes (manifestes, Kustomize, Helm, Terraform), voir
[deploiement-iac.md](../Kubernetes/deploiement-iac.md). Cette note traite les concepts
communs à tous les outils, puis compare Terraform, Bicep et Pulumi. Le cluster du fil rouge écrit
en Bicep et en Terraform est dans [iac-bicep-terraform.md](../Azure/iac-bicep-terraform.md).

## Notes

### 🗺️ Vue d'ensemble

![Infrastructure as Code : code, état et réalité](assets/iac-cycle.svg)

### 🧠 Les notions clés

| Notion | Sens |
|---|---|
| **Déclaratif** | on décrit le résultat voulu (« un cluster de 3 nœuds »), l'outil calcule les actions |
| **Idempotence** | appliquer deux fois le même code donne le même résultat ; le second passage ne change rien |
| **État** (*state*) | ce que l'outil sait des ressources qu'il gère : le lien entre un bloc du code et un objet réel |
| **Plan** | la comparaison entre le code, l'état et la réalité, **avant** d'agir : créer, modifier, supprimer |
| **Dérive** (*drift*) | un écart entre la réalité et le code, créé par une modification faite hors de l'outil |
| **Import** | faire entrer sous gestion une ressource créée avant, sans la recréer |

### 💾 L'état

| | Terraform, OpenTofu | Bicep | Pulumi |
|---|---|---|---|
| Fichier d'état | **oui** : il lie les objets réels aux blocs du code | **non** : Azure stocke tout ; Azure Resource Manager fait foi | **oui**, une par *stack* |
| Où le ranger | un **backend** distant (par exemple un blob Azure Storage) | — | Pulumi Cloud par défaut, ou un stockage choisi (blob, fichier local) |
| Écritures concurrentes | **verrou** automatique pendant toute opération qui écrit l'état | gérées par Azure | gérées par le backend |
| Contenu sensible | peut contenir des valeurs sensibles : protéger le backend | — | les identifiants cloud n'y sont pas stockés |

```hcl
# Terraform : état du fil rouge dans un blob Azure, verrouillé, accès par Entra ID
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-boutique-tfstate"
    storage_account_name = "stboutiquetfstate"
    container_name       = "tfstate"
    key                  = "aks-boutique.tfstate"   # nom du blob
    use_azuread_auth     = true                     # pas de clé de compte de stockage
  }
}
```

> [!WARNING]
> **L'état est une donnée critique** : le perdre, c'est perdre le lien entre le code et les
> ressources (l'outil voudrait tout recréer) ; le laisser lisible, c'est exposer les valeurs
> sensibles qu'il contient. Backend distant, accès restreint, versions du blob activées.

### 🔍 Plan et dérive

| Besoin | Terraform | Bicep | Pulumi |
|---|---|---|---|
| Voir ce qui va changer | `terraform plan` | `az deployment group what-if` | `pulumi preview` |
| Voir la dérive | `terraform plan -refresh-only` | *what-if* (compare le fichier aux ressources déployées) | `pulumi refresh` : `preview` et `up` comparent le programme à l'état enregistré, sans relire le cloud |
| Adopter une ressource existante | bloc `import` | rien à faire : le déploiement la reprend | `pulumi import` |
| Renommer sans détruire | bloc `moved` | — (le nom est l'identité de la ressource) | alias |

> [!NOTE]
> `terraform refresh` est **déprécié** : utiliser `-refresh-only` avec `plan` ou `apply`,
> qui montre l'écart avant de mettre l'état à jour.

### 🗑️ Ce qui disparaît du code

| Outil | Une ressource retirée du code… |
|---|---|
| Terraform, Pulumi | est **détruite** au prochain `apply` (le plan l'annonce) |
| Bicep (mode incrémental, le défaut) | **reste** dans Azure, non gérée |
| Bicep avec une **deployment stack** | est supprimée ou détachée selon le réglage ; la stack peut aussi interdire les modifications hors du code (*deny settings*) |

Le mode **complet** des déploiements ARM/Bicep, qui supprimait ce qui n'était plus dans le
fichier, sera progressivement déprécié : Microsoft oriente vers les deployment stacks.

### ⚖️ Terraform, Bicep ou Pulumi ?

| | Terraform / OpenTofu | Bicep | Pulumi |
|---|---|---|---|
| Langage | HCL, déclaratif | DSL déclaratif propre à Azure | langages généralistes (TypeScript, Python, Go, .NET, Java) |
| Portée | multi-cloud et au-delà (fournisseurs) | **Azure seulement** | multi-cloud |
| État | à gérer (backend) | aucun | à gérer (Pulumi Cloud ou stockage) |
| Nouvelles API Azure | quand le fournisseur les ajoute | dès leur sortie dans ARM | quand le fournisseur les ajoute |
| Point fort | écosystème, modules | rien à exploiter, intégré à Azure | logique, tests et réutilisation d'un vrai langage |

OpenTofu est un outil open source de la même famille que Terraform (sa documentation décrit
la migration depuis Terraform), pour qui préfère un projet communautaire.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Un seul maître par ressource** : la même ressource gérée par deux outils (ou par un
>   outil et des clics) dérive sans fin, chacun annulant l'autre.
> - **Relire le plan** : un renommage mal fait apparaît comme « détruire puis recréer ».
>   Pour une base ou un cluster, c'est une perte de données ; le plan le dit, encore faut-il
>   le lire (et le faire relire en pull request).
> - **Modifications d'urgence** : un correctif fait dans le portail pendant un incident doit
>   être reporté dans le code aussitôt ; sinon le prochain `apply` l'annule.
> - **Secrets dans le code** : jamais en clair dans les fichiers ; les lire depuis un coffre
>   au déploiement ([gestion des secrets](gestion-secrets.md)), et rappeler que l'état
>   Terraform peut, lui, contenir des valeurs sensibles.
> - **Identité du pipeline** : déployer par OIDC, sans secret stocké, avec les droits
>   strictement nécessaires ([pipeline GitHub Actions](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)).

## Références

- [Terraform : état](https://developer.hashicorp.com/terraform/language/state)
- [Terraform : verrouillage de l'état](https://developer.hashicorp.com/terraform/language/state/locking)
- [Terraform : backend azurerm](https://developer.hashicorp.com/terraform/language/backend/azurerm)
- [Terraform : plan et mode refresh-only](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [Bicep : vue d'ensemble](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview)
- [Bicep : what-if](https://learn.microsoft.com/azure/azure-resource-manager/bicep/deploy-what-if)
- [Deployment stacks](https://learn.microsoft.com/azure/azure-resource-manager/bicep/deployment-stacks)
- [ARM : modes de déploiement](https://learn.microsoft.com/azure/azure-resource-manager/templates/deployment-modes)
- [Pulumi : état et backends](https://www.pulumi.com/docs/iac/concepts/state-and-backends/)
- [OpenTofu](https://github.com/opentofu/opentofu)
