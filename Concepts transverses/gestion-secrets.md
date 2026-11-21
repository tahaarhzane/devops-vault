---
titre: Gestion des secrets (coffres, rotation, identités sans secret)
domaine: Concepts transverses
tags: [secrets, key-vault, openbao, vault, rotation, identite-managee, workload-identity, oidc, securite]
derniere_revision: 2026-11-20
---

# Gestion des secrets

## Contexte

Un **secret** est ce qui donne un accès : mot de passe de base, clé d'API, certificat,
jeton. Le gérer pose toujours les mêmes questions : **où** il est stocké, **qui** peut le
lire, **comment** il change (rotation), et comment on le **révoque** s'il fuit. Plus un
secret vit longtemps et à d'endroits différents, plus il a de chances de fuir.

La mécanique Kubernetes (Secret, chiffrement d'etcd, External Secrets, Secrets Store CSI)
est dans [secrets-externes.md](../Kubernetes/secrets-externes.md) ; sa mise en pratique sur
le fil rouge dans les [exemples 10](../Kubernetes/exemples/10-secret-key-vault.md) et
[13](../Kubernetes/exemples/13-dynatrace-boutique.md). Cette note prend du recul : les
niveaux de maturité, les coffres, la rotation et, surtout, comment se passer de secrets.

## Notes

### 🗺️ Vue d'ensemble

![Gestion des secrets : du pire au mieux](assets/gestion-secrets-echelle.svg)

Le but n'est pas de « mieux cacher » les secrets, mais d'en avoir **moins**, de **plus
courte durée**, lus par des **identités** plutôt que par d'autres secrets.

### 🔐 Les coffres

Un coffre centralise les secrets, contrôle qui les lit et garde la trace des accès.

| | Azure Key Vault | HashiCorp Vault, OpenBao |
|---|---|---|
| Hébergement | service géré Azure | à exploiter soi-même (ou offre gérée) |
| Contenu | secrets, clés, certificats | secrets, clés, certificats, et secrets **générés à la demande** |
| Contrôle d'accès | Azure RBAC (*Key Vault Secrets User* pour lire, *Secrets Officer* pour écrire) | politiques du coffre, méthodes d'authentification (Kubernetes, OIDC…) |
| Protection | **protection contre la purge**, à activer à la création ([ACR et Key Vault](../Azure/acr-key-vault.md)) | baux (*leases*) et révocation |
| Depuis Kubernetes | External Secrets, Secrets Store CSI | External Secrets, injecteur, CSI |

**Secrets dynamiques** (Vault, OpenBao) : le coffre ne stocke pas un mot de passe de base,
il en **génère** un à la demande, avec un **bail** (*lease*) et une durée de vie (TTL). À
l'expiration, il le **révoque** lui-même. Une fuite n'expose qu'un identifiant temporaire,
et chaque client a le sien : on sait qui a fait quoi.

> [!NOTE]
> OpenBao est un projet communautaire, sous licence open source et gouvernance ouverte, qui
> couvre le même besoin que Vault (secrets, certificats, clés, secrets dynamiques).

### 🔄 La rotation

Changer un secret régulièrement limite la durée d'utilité d'une fuite. Elle se prépare à
trois endroits :

| Où | Ce qu'il faut |
|---|---|
| **Le coffre** | une nouvelle version du secret (Key Vault garde les versions) ou un nouvel identifiant dynamique |
| **La synchronisation** | qu'elle relise le coffre : `refreshInterval` d'External Secrets ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)), *autorotation* du Secrets Store CSI d'AKS (toutes les 2 minutes par défaut) |
| **L'application** | qu'elle prenne la nouvelle valeur : relire le fichier monté, ou **redémarrer** si le secret est lu en variable d'environnement |

> [!WARNING]
> Une variable d'environnement n'est **jamais** mise à jour dans un conteneur qui tourne. Un
> outil comme Reloader redémarre les Pods quand leur Secret change ; sinon, il faut le faire
> soi-même.

Pour un mot de passe de base de données, la rotation sans coupure demande deux identifiants
valides pendant la bascule (l'ancien et le nouveau), ou des secrets dynamiques qui
évitent la question.

### 🪪 Se passer de secrets : les identités

Le meilleur secret est celui qui n'existe pas. Les plateformes cloud donnent une
**identité** aux charges de travail ; l'accès se décide alors par des droits sur cette
identité, sans clé à stocker ni à faire tourner.

| Qui | Mécanisme | Ce qui remplace le secret |
|---|---|---|
| VM, App Service, Functions (Azure) | **identité managée** (système, liée à la ressource ; ou utilisateur, ressource à part réutilisable) | Azure délivre les jetons ; les identifiants ne sont même pas accessibles |
| Pod AKS | **Microsoft Entra Workload ID** | jeton de ServiceAccount projeté, échangé contre un jeton Entra par **fédération OIDC** ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md)) |
| Pipeline GitHub Actions | **OIDC** | jeton de courte durée, valable pour un seul job ; aucun secret cloud stocké dans GitHub ([pipeline](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)) |

> [!TIP]
> **Une identité par application** : une identité partagée donne à chaque application les
> droits de toutes les autres. L'exemple 13 donne au jeton Dynatrace son propre coffre et sa
> propre identité, pour que la lecture du jeton ne permette pas de lire le mot de passe de
> la base.

### 🧰 Les bonnes pratiques côté Kubernetes

| Pratique | Pourquoi |
|---|---|
| **chiffrement au repos** des Secrets dans etcd | par défaut, les Secrets y sont stockés **en clair** |
| **moindre privilège** sur `secrets` | `get`, `list` et `watch` révèlent les valeurs ([RBAC](rbac.md)) |
| monter un Secret **dans les seuls conteneurs** qui en ont besoin | un sidecar n'a pas à voir le mot de passe de la base |
| ne pas **partager** de manifestes de Secret | un base64 copié dans un ticket ou un dépôt est un secret en clair |
| préférer un **magasin externe** | rotation, audit et révocation centralisés |

### ⚠️ Points de vigilance

> [!WARNING]
> - **L'historique Git n'oublie rien** : un secret commité puis supprimé reste dans
>   l'historique. Il faut le **révoquer** et le remplacer, pas seulement nettoyer le dépôt.
> - **Le secret d'accès au coffre** : un coffre lu avec une clé stockée dans le cluster ne
>   fait que déplacer le problème (niveau ③ du schéma). Viser l'identité (④).
> - **Les journaux et les messages d'erreur** : une application qui logue sa configuration
>   au démarrage y écrit ses secrets. Le vérifier, en particulier pour les variables
>   d'environnement.
> - **Tester la rotation** avant d'en avoir besoin : une rotation jamais faite échoue le
>   jour d'une fuite, au pire moment.
> - **Protection contre la purge** : l'activer à la création du coffre Key Vault, comme le
>   fait la doc AKS (et l'exemple 10) ; elle protège les secrets d'une destruction définitive
>   par erreur.

## Références

- [Kubernetes : bonnes pratiques pour les Secrets](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
- [Microsoft Entra : identités managées](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
- [AKS : Microsoft Entra Workload ID](https://learn.microsoft.com/azure/aks/workload-identity-overview)
- [AKS : autorotation du Secrets Store CSI](https://learn.microsoft.com/azure/aks/csi-secrets-store-configuration-options)
- [GitHub Actions : OpenID Connect](https://docs.github.com/actions/concepts/security/openid-connect)
- [OpenBao : baux, renouvellement et révocation](https://openbao.org/docs/concepts/lease/)
- [OpenBao : secrets dynamiques de bases de données](https://openbao.org/docs/secrets/databases/)
