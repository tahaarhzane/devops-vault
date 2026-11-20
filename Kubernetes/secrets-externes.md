---
titre: Secrets externes (chiffrement au repos, External Secrets, Secrets Store CSI, Sealed Secrets)
domaine: Kubernetes
tags: [kubernetes, secret, securite, key-vault, external-secrets, csi, sealed-secrets, kms, workload-identity]
derniere_revision: 2026-10-30
---

# Secrets externes

## Contexte

Un Secret Kubernetes ([configmap-secret.md](configmap-secret.md)) n'est pas un coffre-fort :

- ses valeurs sont seulement **encodées en base64**, pas chiffrées ;
- par défaut, il est **stocké en clair dans etcd** ;
- quiconque peut le lire par l'API, accéder à etcd, ou **créer un Pod** dans son namespace
  peut en lire le contenu.

Deux questions distinctes en découlent :

1. **protéger les Secrets dans le cluster** : chiffrement d'etcd au repos, RBAC ;
2. **où vit la valeur de référence**, et comment l'amener au Pod sans jamais l'écrire dans
   Git : un coffre externe (Azure Key Vault, HashiCorp Vault…) et un mécanisme de
   synchronisation.

L'exemple concret du fil rouge, avec le mot de passe PostgreSQL de `catalogue-api`, est
prévu en E10 dans la [feuille de route](../_suivi/feuille-de-route.md).

## Notes

### 🗺️ Trois façons de ne pas mettre un secret dans Git

![External Secrets, Secrets Store CSI, Sealed Secrets](assets/secrets-externes.svg)

| | External Secrets Operator | Secrets Store CSI Driver | Sealed Secrets |
|---|---|---|---|
| Source de vérité | le coffre (Key Vault…) | le coffre | **Git**, valeur chiffrée |
| Ce qui arrive au Pod | un Secret Kubernetes, créé et tenu à jour par le contrôleur | des **fichiers** montés par un volume CSI | un Secret Kubernetes, déchiffré par le contrôleur |
| Secret dans etcd | oui | **non**, sauf synchronisation optionnelle vers un Secret | oui |
| Rotation | relecture du coffre à intervalle (`refreshInterval`) | rotation automatique des fichiers montés, à activer sur AKS (`enableSecretRotation`, intervalle de 2 min dans la configuration fournie) | nouveau SealedSecret à committer |
| Objets | `SecretStore` / `ClusterSecretStore`, `ExternalSecret` | `SecretProviderClass` | `SealedSecret` |
| Projet | `external-secrets/external-secrets` | `kubernetes-sigs/secrets-store-csi-driver` ; module géré sur AKS | `bitnami-labs/sealed-secrets` |

### 🔐 Protéger les Secrets dans etcd

Le chiffrement au repos se configure côté apiserver (`EncryptionConfiguration`), par une
liste de **fournisseurs** (*providers*) :

| Fournisseur | Protection |
|---|---|
| `identity` | **aucune** : écrit tel quel ; c'est le comportement par défaut |
| `aescbc`, `aesgcm`, `secretbox` | chiffrement par une clé écrite dans le fichier de configuration de l'apiserver |
| `kms` (v2) | chiffrement **par enveloppe** : une clé de données (DEK) chiffre le Secret, elle-même chiffrée par une clé maîtresse (KEK) gardée dans un service externe (Key Vault, HSM) |

Le **premier** fournisseur de la liste chiffre les écritures ; les suivants ne servent qu'à
relire les données existantes. Changer de fournisseur ne rechiffre donc rien tout seul : il
faut réécrire chaque Secret.

```bash
# Réécrire tous les Secrets avec le fournisseur courant (après un changement de configuration)
kubectl get secrets --all-namespaces -o json | kubectl replace -f -
```

> [!NOTE]
> **Sur AKS**, le plan de contrôle est géré par Azure : on ne touche pas à
> l'`EncryptionConfiguration`. Les disques sont toujours chiffrés par la plateforme (AES
> 256 bits), et le chiffrement **KMS** des Secrets est une couche **optionnelle** en plus.
> Depuis Kubernetes 1.33, la nouvelle expérience KMS d'AKS propose des clés gérées par la
> plateforme ou par le client, avec rotation automatique.

### 🔄 External Secrets Operator

Le contrôleur lit le coffre et crée un Secret Kubernetes, qu'il **réconcilie** : une valeur
changée dans le coffre est reportée dans le Secret au prochain cycle. La séparation des
rôles est nette :

- le **SecretStore** dit **comment** accéder au coffre (URL, méthode d'authentification) ;
- l'**ExternalSecret** dit **quoi** aller chercher et quel Secret produire.

Avec Azure Key Vault et *Microsoft Entra Workload ID*, aucun mot de passe : un ServiceAccount
Kubernetes est fédéré avec une identité managée Entra, qui a le droit de lire le coffre.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lecteur-key-vault
  namespace: boutique
  annotations:
    azure.workload.identity/client-id: 00000000-0000-0000-0000-000000000000   # client ID de l'identité managée
---
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: key-vault-boutique
  namespace: boutique
spec:
  provider:
    azurekv:
      authType: WorkloadIdentity                    # pas de secret client : jeton du ServiceAccount
      vaultUrl: "https://kv-boutique.vault.azure.net"
      serviceAccountRef:
        name: lecteur-key-vault                     # « référencé » : mode recommandé par le projet
---
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: catalogue-db-credentials
  namespace: boutique
spec:
  refreshInterval: 1h                               # relit le coffre toutes les heures ; 0 = une seule fois
  secretStoreRef:
    kind: SecretStore
    name: key-vault-boutique
  target:
    name: catalogue-db-credentials                  # le Secret Kubernetes produit
  data:
    - secretKey: password                           # clé dans le Secret Kubernetes
      remoteRef:
        key: catalogue-db-password                  # nom du secret dans Key Vault
```

> [!TIP]
> Le projet distingue deux montages de l'identité : la **monter sur le contrôleur** (tous
> ceux qui peuvent créer un SecretStore héritent de ses droits : déconseillé) ou la
> **référencer** depuis le SecretStore via `serviceAccountRef` (le contrôleur n'a lui-même
> aucun droit Azure : recommandé). Chaque équipe garde ainsi son identité et son coffre.

### 📁 Secrets Store CSI Driver

Un DaemonSet sur chaque nœud permet au kubelet de récupérer les secrets **au montage du
volume** et de les écrire en fichiers dans le Pod. Sur AKS, c'est un module géré
(`azure-keyvault-secrets-provider`) :

```bash
az aks enable-addons --addons azure-keyvault-secrets-provider \
  --resource-group rg-boutique --name aks-boutique
```

```yaml
apiVersion: secrets-store.csi.x-k8s.io/v1
kind: SecretProviderClass
metadata:
  name: key-vault-boutique
  namespace: boutique
spec:
  provider: azure
  parameters:
    usePodIdentity: "false"
    clientID: "00000000-0000-0000-0000-000000000000"   # identité managée fédérée (workload identity)
    keyvaultName: kv-boutique
    tenantId: "00000000-0000-0000-0000-000000000000"
    objects: |
      array:
        - |
          objectName: catalogue-db-password
          objectType: secret                         # secret, key ou cert
```

Le Pod monte un volume `csi` (`driver: secrets-store.csi.k8s.io`,
`volumeAttributes.secretProviderClass: key-vault-boutique`) avec le ServiceAccount fédéré ;
le mot de passe apparaît comme un fichier, par exemple `/mnt/secrets/catalogue-db-password`.

### 🔏 Sealed Secrets

Pour garder **Git** comme seule source ([GitOps](../Git%20%26%20CI-CD/gitops-argocd.md)) sans coffre externe : l'outil `kubeseal`
chiffre un Secret avec la **clé publique** du contrôleur. Le résultat, un `SealedSecret`,
peut être stocké sans risque, même dans un dépôt public ; seul le contrôleur du cluster
cible, qui détient la clé privée, peut le déchiffrer et créer le Secret.

> [!WARNING]
> La clé privée du contrôleur devient le secret le plus précieux : perdue (cluster recréé
> sans sauvegarde), plus aucun SealedSecret n'est déchiffrable ; volée, tous le sont.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Créer un Pod, c'est lire les Secrets** de son namespace : aucun mécanisme ci-dessus ne
>   change cela pour un Secret présent dans le cluster ([exemple 7](exemples/07-rbac.md)).
>   Séparer les namespaces et restreindre `list` / `watch` sur les Secrets.
> - **Variables d'environnement figées** : comme pour un ConfigMap, une valeur injectée en
>   variable d'environnement n'est pas mise à jour ; il faut redémarrer le Pod. La rotation
>   (ESO, CSI) ne sert que si l'application relit le fichier, ou si un redémarrage est
>   déclenché.
> - **`subPath` ne reçoit jamais les mises à jour** : un Secret ou un volume monté en
>   `subPath` ne voit pas la rotation (limitation de Kubernetes, rappelée par la doc AKS).
> - **Synchroniser le CSI vers un Secret** réintroduit un Secret dans etcd : on perd le
>   principal avantage du CSI.
> - **Workload identity** : au plus 20 identifiants fédérés par identité managée, et
>   quelques secondes de propagation après leur création ; une application doit lire le
>   jeton depuis la variable `AZURE_FEDERATED_TOKEN_FILE`, pas depuis un chemin écrit en dur.

Pour la démarche générale (coffres, rotation, identités sans secret) :
[gestion des secrets](../Concepts%20transverses/gestion-secrets.md).

## Références

- [Secrets (doc officielle)](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Good practices for Kubernetes Secrets](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
- [Encrypting Confidential Data at Rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [Using a KMS provider for data encryption](https://kubernetes.io/docs/tasks/administer-cluster/kms-provider/)
- [External Secrets Operator : vue d'ensemble](https://external-secrets.io/latest/introduction/overview/)
- [External Secrets Operator : Azure Key Vault](https://external-secrets.io/latest/provider/azure-key-vault/)
- [Secrets Store CSI Driver](https://secrets-store-csi-driver.sigs.k8s.io/)
- [AKS : Key Vault provider pour le Secrets Store CSI Driver](https://learn.microsoft.com/azure/aks/csi-secrets-store-driver)
- [AKS : Microsoft Entra Workload ID](https://learn.microsoft.com/azure/aks/workload-identity-overview)
- [AKS : chiffrement des données au repos (KMS)](https://learn.microsoft.com/azure/aks/kms-data-encryption-concepts)
- [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)
