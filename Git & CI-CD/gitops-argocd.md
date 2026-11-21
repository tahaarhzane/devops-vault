---
titre: GitOps avec Argo CD (le fil rouge déployé depuis Git)
domaine: Git & CI-CD
tags: [gitops, argo-cd, aks, helm, oci, acr, workload-identity, ci-cd, kubernetes]
derniere_revision: 2026-11-20
---

# GitOps avec Argo CD

## Contexte

Le [pipeline GitHub Actions](pipeline-github-actions-aks.md) déploie `catalogue-api` en
**poussant** : un job obtient des droits sur le cluster et lance `helm upgrade`. Le
**GitOps** inverse le sens : l'état voulu est décrit dans un dépôt Git, et un agent **dans
le cluster** le **tire** et l'applique en continu. Le pipeline ne touche plus au cluster ;
il modifie Git.

**Argo CD** est l'un de ces agents. Cette note déploie le chart de
[l'exemple 2](../Kubernetes/exemples/02-deployment-helm.md) sur `aks-boutique` avec Argo CD
v3.6, installé par l'extension AKS.

## Notes

### 🗺️ Vue d'ensemble

![GitOps avec Argo CD sur le fil rouge](assets/gitops-argocd.svg)

### 📜 Les quatre principes (OpenGitOps)

| Principe | Sens | Sur le fil rouge |
|---|---|---|
| **Déclaratif** | l'état voulu du système est décrit de façon déclarative | chart Helm et ses valeurs |
| **Versionné et immuable** | l'état voulu est stocké de façon immuable, versionnée, avec tout son historique | le dépôt Git `boutique-config` |
| **Tiré automatiquement** | des agents **tirent** l'état voulu depuis la source | Argo CD lit Git et le registre |
| **Réconcilié en continu** | les agents observent l'état réel et tentent d'appliquer l'état voulu | synchronisation automatique, *self-heal* |

C'est la [boucle de réconciliation](../Kubernetes/architecture.md) de Kubernetes, appliquée
au contenu du cluster tout entier, avec Git comme source.

### 🧠 Le vocabulaire d'Argo CD

| Terme | Sens |
|---|---|
| **Application** | une ressource personnalisée (CRD) : **quoi** déployer (`source` : dépôt, révision, chemin ou chart) et **où** (`destination` : cluster, namespace) |
| **Target state** | l'état voulu, tel que décrit dans Git |
| **Live state** | l'état réel dans le cluster |
| **Sync status** | `Synced` si l'état réel correspond à l'état voulu, sinon `OutOfSync` |
| **Sync** | l'opération qui amène l'application à l'état voulu (appliquer les manifestes) |
| **Refresh** | comparer la dernière version de Git avec l'état réel |
| **Health** | la santé de l'application : tourne-t-elle, sert-elle des requêtes ? |
| **AppProject** | un regroupement d'Applications avec ses limites : dépôts sources, destinations, types d'objets permis |

### 📁 Deux dépôts : le code et la configuration

Argo CD recommande de **séparer** les manifestes du code source :

| Raison | Ce que ça donne pour `catalogue-api` |
|---|---|
| changer la configuration sans relancer de build | passer de 3 à 4 réplicas ne reconstruit pas l'image |
| un historique d'audit propre | `boutique-config` ne contient que des changements de déploiement |
| des droits séparés | les développeurs poussent sur le code, pas forcément en production |
| pas de boucle infinie | la CI qui écrit dans le dépôt qu'elle surveille se redéclencherait sans fin |

```text
contoso/catalogue-api                  contoso/boutique-config
├── src/ …                             ├── projects/boutique.yaml         # AppProject
├── Dockerfile                         ├── apps/catalogue-api.yaml        # Application
└── charts/catalogue-api/              └── catalogue-api/
    ├── Chart.yaml                         └── values-prod.yaml           # image.tag, ressources…
    ├── values.yaml
    └── templates/
```

Le pipeline GitHub Actions change de fin : après le build, il **publie le chart** dans ACR comme
artefact OCI (`helm package`, puis `helm push … oci://acrboutique.azurecr.io/helm`), et
ouvre une **pull request** sur `boutique-config` qui change `image.tag`. Le `GITHUB_TOKEN`
d'un workflow n'agit que sur son propre dépôt : pour écrire dans un autre dépôt, il faut le
jeton d'une **GitHub App** installée sur `boutique-config`.

### ☁️ Installer Argo CD sur AKS : l'extension

GitOps avec Argo CD est **GA pour AKS** (en préversion pour Azure Arc) sous forme
d'**extension de cluster** (`Microsoft.ArgoCD`), qui installe le chart Helm communautaire
d'Argo CD :

```bash
# Installation simple, mono-nœud (le mode haute disponibilité, par défaut, demande 4 nœuds)
az k8s-extension create \
  --resource-group rg-boutique \
  --cluster-name aks-boutique \
  --cluster-type managedClusters \
  --name argocd \
  --extension-type Microsoft.ArgoCD \
  --config "redis-ha.enabled=false"
```

Pour la production, Microsoft recommande l'installation avec **workload identity** (un
modèle Bicep de la doc) : Argo CD s'authentifie à Azure par une identité managée, sans
secret dans Git ([exemple 10](../Kubernetes/exemples/10-secret-key-vault.md) pour le
mécanisme). L'identité doit pouvoir **lire** le registre : `AcrPull`, ou
`Container Registry Repository Reader` sur un registre ACR à permissions ABAC.

> [!NOTE]
> AKS propose aussi **Flux v2** comme extension GitOps (`microsoft.flux`). Même principe
> (agents dans le cluster qui tirent Git), autres objets (sources, `Kustomization`,
> `HelmRelease`).

### 🔐 Les accès d'Argo CD : dépôt et registre

```yaml
# Registre ACR (chart OCI), lu avec la workload identity du repo-server : aucun mot de passe
apiVersion: v1
kind: Secret
metadata:
  name: acr-boutique-helm
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: repository   # Argo CD reconnaît ce Secret comme un dépôt
stringData:
  type: helm
  url: acrboutique.azurecr.io/helm               # sans le préfixe oci://
  name: acrboutique
  enableOCI: "true"
  useAzureWorkloadIdentity: "true"
```

Le dépôt `boutique-config`, privé, se déclare de la même façon (`type: git`), avec une
clé SSH en lecture seule ou une GitHub App. Ce Secret-là contient une clé : il ne va
**pas** dans Git, il se crée à l'installation (ou depuis un coffre).

### 🧱 L'AppProject : les limites de l'équipe boutique

Le projet `default` autorise **tout** (n'importe quel dépôt, cluster, type d'objet) : à
réserver aux essais. Un projet dédié :

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: boutique
  namespace: argocd
spec:
  sourceRepos:                                   # seules sources permises
    - https://github.com/contoso/boutique-config.git
    - acrboutique.azurecr.io/helm
  destinations:                                  # seul endroit où déployer
    - server: https://kubernetes.default.svc     # le cluster où tourne Argo CD
      namespace: boutique
  # pas de clusterResourceWhitelist : les objets de portée cluster (CRD, ClusterRole,
  # Namespace…) sont refusés, ils passent par une liste d'autorisation
```

### 🚀 L'Application `catalogue-api`

Deux sources : le **chart** (dans ACR, version figée) et les **valeurs** de production
(dans `boutique-config`). `ref: values` donne la variable `$values`, la racine du dépôt de
configuration.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: catalogue-api
  namespace: argocd                              # le namespace d'Argo CD
  finalizers:
    - resources-finalizer.argocd.argoproj.io     # supprimer l'Application supprime ses objets
spec:
  project: boutique
  sources:
    - repoURL: acrboutique.azurecr.io/helm       # chart OCI publié par la CI
      chart: catalogue-api
      targetRevision: 2.4.1                      # version du chart, jamais « latest »
      helm:
        releaseName: catalogue-api
        valueFiles:
          - $values/catalogue-api/values-prod.yaml
    - repoURL: https://github.com/contoso/boutique-config.git
      targetRevision: main
      ref: values                                # source de valeurs seulement (pas de path)
  destination:
    server: https://kubernetes.default.svc
    namespace: boutique
  syncPolicy:
    automated:                                   # synchroniser dès qu'un écart est vu
      prune: true                                # supprimer ce qui a disparu de Git
      selfHeal: true                             # annuler les modifications faites à la main
    retry:
      limit: 5                                   # nouvelles tentatives en cas d'échec
      backoff:
        duration: 5s
        factor: 2
        maxDuration: 3m
```

> [!TIP]
> Si un HPA gère le nombre de réplicas ([exemple 6](../Kubernetes/exemples/06-hpa-pdb-priorityclass.md)),
> `replicas` ne doit **pas** être dans Git : `autoscaling.enabled: true` dans
> `values-prod.yaml`, et le template n'écrit plus `replicas`
> ([exemple 2](../Kubernetes/exemples/02-deployment-helm.md)). Sinon, chaque décision de
> l'HPA serait un écart à corriger.

### 🔄 Le cycle de synchronisation

| Réglage | Par défaut | Effet |
|---|---|---|
| détection des changements de Git | toutes les **120 s**, plus jusqu'à 60 s d'aléa (3 min au plus) | `timeout.reconciliation` dans `argocd-cm` ; un webhook du dépôt accélère |
| `automated` | désactivé | synchronise quand l'application est `OutOfSync`, une fois par commit et par jeu de paramètres |
| `prune` | désactivé | sans lui, un objet retiré de Git **reste** dans le cluster |
| `selfHeal` | désactivé | sans lui, une modification faite dans le cluster ne déclenche pas de synchronisation |
| `retry` | à configurer | réessaie une synchronisation échouée, avec un délai exponentiel |

**Ordonner** : l'annotation `argocd.argoproj.io/sync-wave` (entier, 0 par défaut, négatif
permis) applique les objets vague par vague. Les **hooks** (`PreSync`, `Sync`, `PostSync`,
`SyncFail`…) lancent un objet, souvent un Job, à un moment donné : une migration de schéma
de base en `PreSync`, des tests de fumée en `PostSync`.

> [!IMPORTANT]
> **Helm ne sert qu'au rendu** : Argo CD exécute `helm template`, puis applique et suit
> lui-même les objets. Il n'y a **pas de Release Helm** : `helm list` ne montre rien, et
> `helm rollback` ne s'applique pas. Le retour arrière se fait dans Git.

### ↩️ Revenir en arrière

Avec la synchronisation automatique, Argo CD **refuse** le *rollback* (vers une
synchronisation précédente). On annule donc le commit fautif dans `boutique-config` :

```bash
git revert 7f3c9e1        # nouveau commit qui remet l'ancien image.tag
git push                  # (ou via une pull request) ; Argo CD synchronise au prochain refresh
```

Une [annulation par `git revert`](git-fondamentaux.md) garde la trace de l'incident dans
l'historique.

### ⚖️ Pousser (pipeline) ou tirer (GitOps) ?

| | Pipeline qui pousse (G1) | GitOps avec Argo CD |
|---|---|---|
| Qui a des droits sur le cluster | le pipeline (identité OIDC, Role `deployer`) | Argo CD seulement, dans le cluster |
| Ce que fait la CI | build, push, `helm upgrade` | build, push, pull request sur la configuration |
| Modification faite à la main | reste jusqu'au prochain déploiement | annulée par le *self-heal* |
| Écart entre Git et le cluster | invisible | affiché (`OutOfSync`) |
| Retour arrière | `helm rollback` ou nouveau run | `git revert` |
| Composant à exploiter en plus | aucun | Argo CD (montées de version, haute disponibilité) |

### 🔑 Les secrets en GitOps

Argo CD **recommande fortement** de laisser les secrets **hors** de la génération des
manifestes : External Secrets, Secrets Store CSI ou Sealed Secrets les créent dans le
cluster, et Argo CD n'a jamais à les lire. L'injection pendant la génération (plugin)
expose les valeurs, car Argo CD garde les manifestes générés en clair dans son cache Redis.
C'est le choix de [l'exemple 10](../Kubernetes/exemples/10-secret-key-vault.md) : seul
l'`ExternalSecret`, sans valeur, est dans Git ([secrets externes](../Kubernetes/secrets-externes.md)).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Un seul maître** : ne pas garder le `helm upgrade` du pipeline à côté d'Argo CD ;
>   les deux se battraient sur les mêmes objets
>   ([infrastructure as code](../Concepts%20transverses/infrastructure-as-code.md)).
> - **Le projet `default`** autorise tout : créer un AppProject par équipe, limité à ses
>   dépôts, à ses namespaces et sans objets de portée cluster.
> - **`prune` et le finalizer** suppriment vraiment : un fichier retiré de Git par erreur,
>   ou une Application supprimée, supprime les objets. Relire les PR de
>   configuration comme du code.
> - **Des références mobiles** (`targetRevision: HEAD`, base Kustomize distante sans
>   version, chart sans version figée) changent le déploiement sans aucun commit dans
>   `boutique-config`. Figer chart, image et bases.
> - **Les champs gérés par d'autres** (`replicas` sous HPA, champs remplis par un
>   webhook) : les retirer de Git, ou les déclarer dans `ignoreDifferences`, sinon
>   l'application reste `OutOfSync`.
> - **Le mode haute disponibilité** de l'extension demande 4 nœuds : le désactiver sur un
>   petit cluster de test, pas en production.

## Références

- [OpenGitOps : principes](https://github.com/open-gitops/documents/blob/main/PRINCIPLES.md)
- [Argo CD : concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/)
- [Argo CD : déclaration des Applications, dépôts et projets](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/)
- [Argo CD : synchronisation automatique](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Argo CD : phases et vagues de synchronisation](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Argo CD : Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/)
- [Argo CD : sources multiples](https://argo-cd.readthedocs.io/en/stable/user-guide/multiple_sources/)
- [Argo CD : projets](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
- [Argo CD : dépôts privés (ACR avec workload identity)](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)
- [Argo CD : gestion des secrets](https://argo-cd.readthedocs.io/en/stable/operator-manual/secret-management/)
- [Argo CD : bonnes pratiques](https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/)
- [Argo CD : suppression d'une Application](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)
- [Microsoft : GitOps avec Argo CD sur AKS](https://learn.microsoft.com/azure/azure-arc/kubernetes/tutorial-use-gitops-argocd)
- [Microsoft : GitOps avec Flux v2](https://learn.microsoft.com/azure/azure-arc/kubernetes/conceptual-gitops-flux2)
- [GitHub : portée du GITHUB_TOKEN](https://docs.github.com/actions/concepts/security/github_token)
