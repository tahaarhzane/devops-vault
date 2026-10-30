---
titre: Exemple 10 — Le Secret de la base tiré d'Azure Key Vault
domaine: Kubernetes
tags: [kubernetes, exemple, secret, key-vault, external-secrets, workload-identity, aks]
derniere_revision: 2026-10-30
---

# Exemple 10 — Le Secret de la base tiré d'Azure Key Vault

## Contexte

Dixième exemple du [fil rouge](README.md). Depuis [l'exemple 1](01-deployment-annote.md),
le Secret `catalogue-db-credentials` est créé **à la main** (`kubectl create secret`) : il
n'est nulle part ailleurs que dans le cluster, personne ne sait qui l'a changé ni quand, et
un cluster reconstruit repart sans lui. Quatre objets en dépendent déjà : l'API
(`DB_USER`, `DB_PASSWORD`), la base `postgres-0` ([exemple 4](04-statefulset-postgres.md))
et les deux Jobs de sauvegarde et de restauration ([exemple 8](08-cronjob-backup-postgres.md)).

Cet exemple déplace les identifiants dans **Azure Key Vault**, qui devient la source de
vérité, et laisse **External Secrets Operator** (ESO) produire le Secret Kubernetes, **sous
le même nom et avec les mêmes clés** : aucun manifeste existant ne change. L'accès au coffre
passe par **Microsoft Entra Workload ID** : aucun mot de passe Azure stocké nulle part. La
théorie est dans [secrets-externes.md](../secrets-externes.md).

## Notes

### 🗺️ Vue d'ensemble

![Le Secret de la base tiré d'Azure Key Vault](../assets/exemple-secret-key-vault.svg)

| Objet | Où | Rôle |
|---|---|---|
| Key Vault `kv-boutique` | Azure | les secrets `catalogue-db-username` et `catalogue-db-password` |
| identité managée `id-eso-boutique` | Azure | a le rôle **Key Vault Secrets User** sur le coffre, et rien d'autre |
| identifiant fédéré | Azure | « le ServiceAccount `boutique/lecteur-key-vault` de ce cluster peut agir en tant que cette identité » |
| ServiceAccount `lecteur-key-vault` | `boutique` | l'identité Kubernetes fédérée ; aucun Pod ne l'utilise |
| SecretStore `key-vault-boutique` | `boutique` | **comment** joindre le coffre |
| ExternalSecret `catalogue-db-credentials` | `boutique` | **quoi** lire, et quel Secret produire |
| Secret `catalogue-db-credentials` | `boutique` | inchangé pour ses lecteurs ; désormais écrit par ESO |

### ☁️ Côté Azure

Variables communes, puis le cluster : il doit publier un **émetteur OIDC** et avoir la
**workload identity** activée.

```bash
RG=rg-boutique
CLUSTER=aks-boutique
LOCATION=francecentral

az aks update --resource-group $RG --name $CLUSTER \
  --enable-oidc-issuer --enable-workload-identity

AKS_OIDC_ISSUER=$(az aks show --resource-group $RG --name $CLUSTER \
  --query "oidcIssuerProfile.issuerUrl" --output tsv)
```

Le coffre, en modèle **Azure RBAC** et avec protection contre la purge :

```bash
az keyvault create --name kv-boutique --resource-group $RG --location $LOCATION \
  --enable-purge-protection --enable-rbac-authorization

KV_ID=$(az keyvault show --name kv-boutique --resource-group $RG --query id --output tsv)

# Le droit d'écrire des secrets, pour soi (propagation : jusqu'à 10 minutes, sinon 403)
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" \
  --role "Key Vault Secrets Officer" --scope "$KV_ID"
```

On y recopie les **valeurs actuelles** du Secret : la base a été initialisée avec ce mot de
passe, et `POSTGRES_PASSWORD` ne sert plus jamais après l'initialisation
([exemple 4](04-statefulset-postgres.md)). En mettre un nouveau ici couperait l'API de sa
base.

```bash
az keyvault secret set --vault-name kv-boutique --name catalogue-db-username \
  --value "$(kubectl get secret catalogue-db-credentials -n boutique -o jsonpath='{.data.username}' | base64 -d)"
az keyvault secret set --vault-name kv-boutique --name catalogue-db-password \
  --value "$(kubectl get secret catalogue-db-credentials -n boutique -o jsonpath='{.data.password}' | base64 -d)"
```

L'identité qu'utilisera ESO, avec la **lecture seule** des secrets du coffre, puis la
fédération avec le ServiceAccount Kubernetes :

```bash
az identity create --name id-eso-boutique --resource-group $RG
ESO_CLIENT_ID=$(az identity show --name id-eso-boutique --resource-group $RG --query clientId -o tsv)
ESO_PRINCIPAL_ID=$(az identity show --name id-eso-boutique --resource-group $RG --query principalId -o tsv)

az role assignment create --assignee-object-id "$ESO_PRINCIPAL_ID" \
  --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" --scope "$KV_ID"

az identity federated-credential create --name eso-boutique \
  --identity-name id-eso-boutique --resource-group $RG \
  --issuer "$AKS_OIDC_ISSUER" \
  --subject system:serviceaccount:boutique:lecteur-key-vault \
  --audience api://AzureADTokenExchange
```

Le `--subject` désigne **un** ServiceAccount d'**un** namespace : un autre ServiceAccount,
même dans `boutique`, n'obtiendra pas cette identité.

### 📦 Installer External Secrets Operator

Une fois par cluster, dans son propre namespace, avec ses CRD :

```bash
helm repo add external-secrets https://charts.external-secrets.io
helm install external-secrets external-secrets/external-secrets \
  -n external-secrets --create-namespace
```

Le contrôleur n'a **aucun droit Azure** : il s'authentifie avec le ServiceAccount que lui
désigne chaque SecretStore (mode *référencé*, recommandé par le projet).

### 🧾 Les trois objets du namespace

Fichier `catalogue-db-credentials-externe.yaml` :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lecteur-key-vault
  namespace: boutique
  annotations:
    azure.workload.identity/client-id: 00000000-0000-0000-0000-000000000000   # $ESO_CLIENT_ID
automountServiceAccountToken: false   # aucun Pod ne s'en sert : seul ESO l'emprunte
---
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: key-vault-boutique
  namespace: boutique
spec:
  provider:
    azurekv:
      authType: WorkloadIdentity                    # jeton du ServiceAccount, échangé auprès d'Entra ID
      vaultUrl: "https://kv-boutique.vault.azure.net"
      serviceAccountRef:
        name: lecteur-key-vault                     # identité empruntée par le contrôleur
---
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: catalogue-db-credentials
  namespace: boutique
spec:
  refreshInterval: 1h                               # relit le coffre toutes les heures
  secretStoreRef:
    kind: SecretStore
    name: key-vault-boutique
  target:
    name: catalogue-db-credentials                  # même nom : rien à changer chez ses lecteurs
    creationPolicy: Orphan                          # reprend le Secret existant ; il survit à la suppression de l'ExternalSecret
  data:
    - secretKey: username                           # clé dans le Secret Kubernetes
      remoteRef:
        key: catalogue-db-username                  # nom du secret dans Key Vault
    - secretKey: password
      remoteRef:
        key: catalogue-db-password
```

**Pourquoi `Orphan` ?** Avec `Owner` (le défaut), le Secret reçoit une `ownerReference` vers
l'ExternalSecret ([objets-api.md](../objets-api.md)) : supprimer l'ExternalSecret, par
erreur ou lors d'une migration, supprimerait le Secret, et l'API, la base et les
sauvegardes perdraient leurs identifiants. `Orphan` crée le Secret s'il manque, **met à
jour** celui qui existe déjà, et le laisse en place si l'ExternalSecret disparaît.

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f catalogue-db-credentials-externe.yaml

kubectl describe externalsecret catalogue-db-credentials -n boutique
#   Conditions:
#     Reason:  SecretSynced
#     Status:  True
#     Type:    Ready

# Les valeurs n'ont pas changé : rien à redémarrer
kubectl get secret catalogue-db-credentials -n boutique -o jsonpath='{.data.username}' | base64 -d
```

En cas d'échec, `kubectl describe` montre la condition et les événements. Deux causes
fréquentes juste après la mise en place : un `403` du coffre tant que l'attribution de rôle
n'est pas propagée (jusqu'à 10 minutes), ou un refus d'Entra ID dans les secondes qui
suivent la création de l'identifiant fédéré.

### 🔄 Changer le mot de passe

Key Vault est maintenant la source de vérité, mais PostgreSQL garde son propre mot de
passe. L'ordre reste celui de [l'exemple 4](04-statefulset-postgres.md) :

```bash
# 1. Dans la base
kubectl exec -n boutique postgres-0 -- psql -U catalogue -d catalogue \
  -c "ALTER ROLE catalogue PASSWORD '<nouveau>'"

# 2. Dans le coffre
az keyvault secret set --vault-name kv-boutique --name catalogue-db-password --value '<nouveau>'

# 3. Dans le Secret, sans attendre la prochaine relecture (1 h)
kubectl annotate externalsecret catalogue-db-credentials -n boutique force-sync=$(date +%s) --overwrite

# 4. L'API lit le mot de passe en variable d'environnement : il faut redémarrer ses Pods
kubectl rollout restart deployment/catalogue-api -n boutique
```

Les Jobs de sauvegarde lisent le Secret à chaque création de Pod : ils prennent le nouveau
mot de passe d'eux-mêmes.

### 🔐 Qui a le droit de quoi

| Objet | Géré par | Pourquoi |
|---|---|---|
| Key Vault, rôles, identifiant fédéré | l'équipe plateforme (ou la sécurité) | c'est là que se décide qui lit quoi |
| SecretStore, ExternalSecret | l'équipe plateforme, **pas la CI** | le Role `deployer` de [l'exemple 7](07-rbac.md) n'a pas `externalsecrets` ni `secretstores` |
| Secret produit | ESO | personne n'a besoin de l'écrire à la main |

> [!IMPORTANT]
> Écrire un ExternalSecret dans `boutique`, c'est pouvoir recopier **n'importe quel secret
> que l'identité du SecretStore peut lire** dans un Secret du namespace. D'où un coffre (ou
> au moins un périmètre de rôle) **par application**, et des SecretStores tenus par les
> administrateurs : c'est le modèle « un SecretStore géré par namespace » du projet ESO,
> où les droits réels sont décidés côté Azure.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Le Secret existe toujours dans etcd** : ESO ne change rien au chiffrement au repos ni
>   au RBAC sur les Secrets du namespace ([secrets-externes.md](../secrets-externes.md)).
>   Ce qui change : la source de vérité, la traçabilité côté Azure, la reconstruction d'un
>   cluster.
> - **Propagations** : jusqu'à 10 minutes pour une attribution de rôle Azure, quelques
>   secondes pour un identifiant fédéré. Un échec juste après la création n'est pas
>   forcément une erreur de configuration.
> - **Pas de mise à jour à chaud** : la relecture du coffre met à jour le Secret, pas les
>   variables d'environnement des Pods déjà lancés. Sans redémarrage, l'API garde l'ancien
>   mot de passe.
> - **Changer la valeur dans Key Vault avant la base** casse tout au prochain redémarrage
>   des Pods de l'API : toujours la base d'abord.
> - **L'audience** `api://AzureADTokenExchange` est la valeur par défaut recommandée ; la
>   changer peut casser la compatibilité.

## Références

- [External Secrets : Azure Key Vault](https://external-secrets.io/latest/provider/azure-key-vault/)
- [External Secrets : ExternalSecret (rafraîchissement, force-sync)](https://external-secrets.io/latest/api/externalsecret/)
- [External Secrets : installation](https://external-secrets.io/latest/introduction/getting-started/)
- [External Secrets : multi-tenancy](https://external-secrets.io/latest/guides/multi-tenancy/)
- [AKS : déployer et configurer Microsoft Entra Workload ID](https://learn.microsoft.com/azure/aks/workload-identity-deploy-cluster)
- [AKS : Microsoft Entra Workload ID](https://learn.microsoft.com/azure/aks/workload-identity-overview)
