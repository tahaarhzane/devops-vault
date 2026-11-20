---
titre: Pipeline GitHub Actions vers AKS, sans secret (OIDC)
domaine: Git & CI-CD
tags: [ci-cd, github-actions, oidc, aks, acr, helm, entra-id, workload-identity-federation]
derniere_revision: 2026-11-20
---

# Pipeline GitHub Actions vers AKS, sans secret (OIDC)

## Contexte

Le pipeline qui construit l'image de `catalogue-api` et la déploie sur AKS avec le chart de
[l'exemple 2](../Kubernetes/exemples/02-deployment-helm.md), en utilisant les droits limités
de [l'exemple 7](../Kubernetes/exemples/07-rbac.md) (groupe Entra `boutique-ci`, Role
`deployer`, `HELM_DRIVER=configmap`). Les branches et les pull requests qui le déclenchent
suivent le GitHub flow décrit dans [git-fondamentaux.md](git-fondamentaux.md).
Les notions générales de GitHub Actions (événements, jobs, runners, cache, sécurité) sont
dans [github-actions.md](github-actions.md). L'alternative où le pipeline ne touche plus au
cluster (Argo CD tire la configuration depuis Git) est dans [gitops-argocd.md](gitops-argocd.md).

Le point clé : **aucun secret Azure n'est stocké dans GitHub**. Plutôt qu'un mot de passe
de principal de service copié dans les secrets du dépôt (à faire tourner, qui peut fuiter),
le pipeline utilise la **fédération d'identité** (*workload identity federation*) : GitHub
signe un jeton OIDC décrivant le job (dépôt, branche, environnement), et Entra ID l'échange
contre un jeton Azure **si** ce job correspond exactement à une règle déclarée à l'avance.

## Notes

### 🗺️ Vue d'ensemble

![Pipeline GitHub Actions vers AKS, authentifié par OIDC](assets/pipeline-oidc-aks.svg)

| Étape | Qui | Quoi |
|---|---|---|
| ① | GitHub | délivre au job un jeton OIDC signé : `iss` = `https://token.actions.githubusercontent.com`, `sub` = `repo:contoso/catalogue-api:environment:production`… |
| ② | Entra ID | vérifie la signature, compare `iss` et `sub` aux **identifiants fédérés** de l'identité, et rend un jeton Azure valable quelques minutes |
| ③ | le job | pousse l'image dans ACR (`build`), ou récupère le kubeconfig et lance `helm upgrade` (`deploy`) |

### 🔐 Côté Azure : une identité, ses règles de confiance, ses droits

Une **identité managée affectée par l'utilisateur** (pas de secret à gérer, contrairement
à une inscription d'application avec mot de passe), puis une règle de confiance par
contexte de job :

```bash
az identity create --resource-group rg-boutique --name id-boutique-ci

# Job build : déclenché par un push sur main (pas d'environnement)
az identity federated-credential create --resource-group rg-boutique \
  --identity-name id-boutique-ci --name github-main \
  --issuer https://token.actions.githubusercontent.com \
  --subject repo:contoso/catalogue-api:ref:refs/heads/main \
  --audiences api://AzureADTokenExchange

# Job deploy : s'exécute dans l'environnement GitHub "production"
az identity federated-credential create --resource-group rg-boutique \
  --identity-name id-boutique-ci --name github-production \
  --issuer https://token.actions.githubusercontent.com \
  --subject repo:contoso/catalogue-api:environment:production \
  --audiences api://AzureADTokenExchange
```

> [!IMPORTANT]
> **Format du `sub` depuis le 15 juillet 2026.** Pour un dépôt créé après cette date (ou
> renommé, ou transféré, après cette date), GitHub utilise un `sub` **immuable** qui contient
> aussi les identifiants numériques du propriétaire et du dépôt :
> `repo:contoso@<id-propriétaire>/catalogue-api@<id-dépôt>:environment:production`. Les
> dépôts plus anciens gardent l'ancien format tant qu'on ne choisit pas le nouveau (réglage
> OIDC de l'organisation ou du dépôt). L'identifiant fédéré doit reprendre **exactement**
> le format du dépôt : les deux identifiants se lisent avec
> `gh api repos/contoso/catalogue-api --jq '.owner.id, .id'`.

Puis ses droits, chacun au plus juste :

| Droit | Où | Pourquoi |
|---|---|---|
| rôle Azure **AcrPush** | sur le registre ACR | pousser l'image (et la lire) |
| rôle Azure **Azure Kubernetes Service Cluster User Role** | sur le cluster AKS | télécharger un kubeconfig (sans droits dans le cluster) |
| membre du groupe Entra **`boutique-ci`** | Entra ID | le RoleBinding `ci-deployer` de l'exemple 7 donne le Role `deployer`, dans `boutique` seulement |

```bash
PRINCIPAL_ID=$(az identity show -g rg-boutique -n id-boutique-ci --query principalId -o tsv)
ACR_ID=$(az acr show -n acrboutique --query id -o tsv)
AKS_ID=$(az aks show -g rg-boutique -n aks-boutique --query id -o tsv)

az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
  --role AcrPush --scope "$ACR_ID"
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
  --role "Azure Kubernetes Service Cluster User Role" --scope "$AKS_ID"
az ad group member add --group boutique-ci --member-id "$PRINCIPAL_ID"
```

> [!NOTE]
> Le rôle **Cluster User** ne donne **aucun** droit dans le cluster : il permet seulement
> d'obtenir un kubeconfig qui renvoie vers Entra ID. Ce que l'identité peut faire ensuite
> dépend uniquement du RBAC Kubernetes (exemple 7). À ne pas confondre avec
> *Cluster Admin Role*, qui donne le kubeconfig `--admin` (compte local, `cluster-admin`).

### 🧱 Côté GitHub : variables et environnement

| Élément | Valeur | Type |
|---|---|---|
| `AZURE_CLIENT_ID` | client ID de `id-boutique-ci` | **variable** (pas un secret : inutilisable sans jeton OIDC valide) |
| `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` | identifiants du tenant et de l'abonnement | variables |
| environnement `production` | *required reviewers* + *deployment branches* limitées à `main` | règles de protection |

L'environnement fait d'une pierre deux coups : il impose une **approbation humaine** avant
le déploiement, et il **change le `sub`** du jeton OIDC
(`…:environment:production`). Seul un job rattaché à cet environnement, donc approuvé,
correspond à l'identifiant fédéré `github-production`.

### ⚙️ Le workflow

Fichier `.github/workflows/deploy.yml` du dépôt `catalogue-api` :

```yaml
name: catalogue-api — build et déploiement

on:
  push:
    branches: [main]
  workflow_dispatch:                  # relance manuelle depuis l'onglet Actions

permissions:
  contents: read                      # lire le dépôt, rien d'autre
  id-token: write                     # OBLIGATOIRE : demander un jeton OIDC à GitHub

concurrency:
  group: deploy-production            # un seul déploiement à la fois…
  cancel-in-progress: false           # …et ne jamais en interrompre un en cours

env:
  ACR_NAME: acrboutique
  IMAGE: acrboutique.azurecr.io/catalogue-api
  AKS_RESOURCE_GROUP: rg-boutique
  AKS_NAME: aks-boutique
  HELM_DRIVER: configmap              # exemple 7 : historique Helm en ConfigMaps, la CI n'a pas accès aux Secrets

jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      tag: ${{ steps.tag.outputs.tag }}
    steps:
      - uses: actions/checkout@v7

      - id: tag
        run: echo "tag=${GITHUB_SHA::12}" >> "$GITHUB_OUTPUT"   # tag immuable : le commit, jamais latest

      - uses: azure/login@v3          # ①② échange OIDC → jeton Azure
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

      - run: az acr login --name "$ACR_NAME"   # identifiants Docker temporaires, tirés du jeton Azure

      - uses: docker/setup-buildx-action@v4

      - uses: docker/build-push-action@v7      # ③ build et push
        with:
          context: .
          push: true
          tags: ${{ env.IMAGE }}:${{ steps.tag.outputs.tag }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: production           # approbation requise ; sub OIDC = …:environment:production
    steps:
      - uses: actions/checkout@v7     # le chart est dans le dépôt (charts/catalogue-api)

      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

      - uses: azure/setup-helm@v5
        with:
          version: v4.3.1             # version fixée : un runner qui change de Helm ne casse pas le déploiement

      - uses: azure/use-kubelogin@v1
        with:
          kubelogin-version: v0.2.22

      - name: Kubeconfig via Entra ID
        run: |
          az aks get-credentials --resource-group "$AKS_RESOURCE_GROUP" --name "$AKS_NAME" --overwrite-existing
          kubelogin convert-kubeconfig -l azurecli   # réutilise la session az du job, aucun mot de passe

      - name: Déployer                # ③
        env:
          TAG: ${{ needs.build.outputs.tag }}      # passé par variable d'environnement, pas inséré dans le script
        run: |
          helm upgrade --install catalogue-api ./charts/catalogue-api \
            --namespace boutique \
            -f ./charts/catalogue-api/values-prod.yaml \
            --set image.repository="$IMAGE" \
            --set image.tag="$TAG" \
            --wait --timeout 10m \
            --rollback-on-failure
```

| Option `helm upgrade` | Effet |
|---|---|
| `--install` | installe si la Release n'existe pas encore : une seule commande pour le premier et les suivants |
| `-f values-prod.yaml` | surcharges de production ([exemple 2](../Kubernetes/exemples/02-deployment-helm.md)) |
| `--wait` | attend que les objets soient prêts (Deployment disponible), jusqu'à `--timeout` |
| `--rollback-on-failure` | si l'attente échoue, revient à la Release précédente ; le job échoue quand même, l'erreur reste visible |

> [!IMPORTANT]
> **Helm 4** (novembre 2025) a renommé des options : `--atomic` devient
> `--rollback-on-failure` et `--force` devient `--force-replace` (anciens noms dépréciés,
> encore acceptés en 4.3 avec un avertissement). `--wait` choisit désormais une
> stratégie : seul, il vaut `--wait=watcher` ; sans `--wait`, Helm n'attend que les hooks.
> D'où la version de Helm fixée dans le workflow.

### 🚀 Vérifier

| Où | Ce qu'on doit voir |
|---|---|
| onglet **Actions** du dépôt | `build` vert, puis `deploy` en attente d'approbation, puis vert |
| étape `azure/login` | `Login successful` ; en cas d'échec, l'erreur Entra ID dit pourquoi (voir les pièges) |
| cluster | `helm history catalogue-api -n boutique` (avec `HELM_DRIVER=configmap`) liste une révision par déploiement |
| registre | `az acr repository show-tags -n acrboutique --repository catalogue-api` contient le sha du commit |

### ⚠️ Points de vigilance

> [!WARNING]
> - **`sub` qui ne correspond pas** : Entra ID refuse l'échange quand le `sub` du jeton ne
>   correspond à aucun identifiant fédéré. Causes habituelles : job avec `environment:`
>   alors que l'identifiant fédéré attend `ref:refs/heads/main` (ou l'inverse),
>   déclenchement par `pull_request` (`sub` = `…:pull_request`), dépôt renommé ou transféré
>   (le `sub` passe au format immuable), casse différente. Juste après la création d'un
>   identifiant fédéré, attendre quelques minutes : il met du temps à se propager.
> - **`id-token: write` oublié** : sans cette permission, GitHub ne délivre pas de jeton
>   et `azure/login` échoue avant même de contacter Entra ID.
> - **Pull requests de forks** : on ne peut en général pas leur donner de permission en
>   écriture (donc pas `id-token: write`), et elles ne reçoivent pas les secrets. Ne jamais
>   contourner avec `pull_request_target` sur du code non relu.
> - **Fixer les actions** : `@v7` suit les nouvelles versions de la branche majeure. Une
>   action compromise (incident `tj-actions/changed-files`, mars 2025) s'exécute alors avec
>   le jeton du job. Pour un pipeline de production, épingler chaque action sur un **SHA de
>   commit** (`actions/checkout@<sha> # v7.0.1`) et laisser Dependabot proposer les mises à
>   jour.
> - **Même `HELM_DRIVER` pour tout le monde** : un déploiement manuel lancé sans
>   `HELM_DRIVER=configmap` cherche la Release dans les Secrets, ne la trouve pas et tente
>   une installation, qui échoue sur des objets déjà existants. Le fixer aussi dans le
>   profil des personnes qui interviennent à la main.
> - **Une identité par rôle** : ici, une seule identité pousse l'image **et** déploie. Si le
>   job `build` (qui exécute le Dockerfile et les dépendances du projet) est compromis, il
>   pourrait déployer. Deux identités séparées (une AcrPush, une AKS) réduisent ce risque.
> - **Injection dans les scripts** : `${{ … }}` est remplacé **avant** l'exécution du shell.
>   Une valeur contrôlée par un tiers (titre de PR, nom de branche) insérée ainsi dans `run:`
>   devient du code. Passer ces valeurs par `env:`, comme `TAG` ci-dessus.

## Références

- [GitHub : OpenID Connect dans Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure)
- [GitHub : référence OIDC (format du sub, sub immuable)](https://docs.github.com/en/actions/reference/security/oidc)
- [GitHub : environnements de déploiement](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment)
- [Entra ID : fédération d'identité de charge de travail](https://learn.microsoft.com/entra/workload-id/workload-identity-federation)
- [azure/login](https://github.com/Azure/login)
- [kubelogin](https://azure.github.io/kubelogin/)
- [Helm 4 : changements par rapport à Helm 3](https://helm.sh/docs/overview/)
- [GitHub : durcissement de la sécurité des workflows](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
