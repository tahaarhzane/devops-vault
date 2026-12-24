---
titre: Exemple 7 — RBAC (la CI déploie, l'astreinte regarde)
domaine: Kubernetes
tags: [kubernetes, exemple, rbac, role, rolebinding, clusterrole, entra-id, aks]
derniere_revision: 2026-11-03
---

# Exemple 7 — RBAC : la CI déploie, l'astreinte regarde

## Contexte

Septième exemple du [fil rouge](README.md). Jusqu'ici, tous les manifestes ont été
appliqués avec un compte qui peut tout faire. En production, deux populations accèdent au
cluster, avec des besoins opposés :

| Qui | Besoin | Ne doit pas pouvoir |
|---|---|---|
| **La CI** (GitHub Actions) | déployer `catalogue-api` dans `boutique` | lire les Secrets, toucher aux NetworkPolicy de [l'exemple 5](05-exposition-networkpolicy.md), agir hors de `boutique` |
| **L'astreinte** (humains) | tout **voir**, dans tous les namespaces, pour diagnostiquer | modifier quoi que ce soit, lire les Secrets |

Ce sont les deux lignes « Sécurité (RBAC) » de [l'exemple 3](03-apiversion-par-kind.md).
Le RBAC répond à « **qui** peut faire **quel verbe** sur **quelle ressource**, **où** ».

## Notes

### 🗺️ Vue d'ensemble

![Chaînes RBAC : sujet, binding, rôle, droits](../assets/exemple-rbac.svg)

Quatre objets, deux portées :

| Objet | Contient | Portée |
|---|---|---|
| **Role** | une liste de règles (groupes d'API × ressources × verbes) | un namespace |
| **ClusterRole** | idem | tout le cluster, ou un namespace si on l'utilise via un RoleBinding |
| **RoleBinding** | un rôle + des sujets (User, Group, ServiceAccount) | donne les droits **dans son namespace** |
| **ClusterRoleBinding** | un ClusterRole + des sujets | donne les droits **partout** |

> [!NOTE]
> **Kubernetes ne connaît pas les utilisateurs** : il n'existe pas d'objet `User`. Sur AKS
> avec l'intégration Entra ID, l'authentification se fait auprès d'Entra ID (via
> `kubelogin`), et le RBAC voit l'identité sous forme de chaînes : un nom d'utilisateur et
> des **groupes**, ici les **objectId** des groupes Entra. Seuls les ServiceAccounts sont
> de vrais objets Kubernetes.

### 🤖 La CI : un Role limité à `boutique`

La CI déploie avec le chart de [l'exemple 2](02-deployment-helm.md). Le pipeline GitHub
Actions s'authentifie auprès d'Entra ID par **OIDC** (fédération d'identité, aucun secret
stocké dans GitHub) avec une identité membre du groupe Entra `boutique-ci`.

Fichier `rbac-ci.yaml` :

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: deployer
  namespace: boutique                # le Role n'existe et ne vaut que dans ce namespace
rules:
  # Objets que le chart crée, met à jour et supprime (helm upgrade supprime ce qui a disparu du chart)
  - apiGroups: ["apps"]              # "" = groupe core (v1) ; sinon le groupe sans la version
    resources: ["deployments"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: [""]
    resources: ["services", "configmaps", "serviceaccounts"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["networking.k8s.io"]
    resources: ["ingresses"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["gateway.networking.k8s.io"]
    resources: ["httproutes"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["autoscaling"]
    resources: ["horizontalpodautoscalers"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["policy"]
    resources: ["poddisruptionbudgets"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  # Lecture seule : suivre le rollout et diagnostiquer un échec
  - apiGroups: ["apps"]
    resources: ["replicasets"]       # lus par l'attente de helm (--wait) et kubectl rollout history
    verbs: ["get", "list", "watch"]
  - apiGroups: [""]
    resources: ["pods", "pods/log", "events"]   # pods/log est une sous-ressource, à nommer explicitement
    verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: ci-deployer
  namespace: boutique
subjects:
  - kind: Group
    apiGroup: rbac.authorization.k8s.io
    name: 3b9f2c1e-8a47-4d1b-9c3e-5f6a7b8c9d01   # objectId du groupe Entra ID "boutique-ci" (pas son nom)
roleRef:                             # IMMUABLE : pour changer de rôle, supprimer et recréer le binding
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: deployer
```

Ce que le Role **ne donne pas**, volontairement :

| Absent du Role | Pourquoi |
|---|---|
| `secrets` | le Secret `catalogue-db-credentials` est créé hors de la CI ([exemple 1](01-deployment-annote.md), puis par External Secrets : [exemple 10](10-secret-key-vault.md)) |
| `networkpolicies` | une CI compromise ne doit pas pouvoir rouvrir l'accès à la base |
| `statefulsets` | la base est gérée à part, par l'équipe qui la sauvegarde |
| `roles`, `rolebindings` | sinon la CI pourrait s'accorder de nouveaux droits (bloqué de toute façon par la règle anti-escalade, voir plus bas) |
| `pods/exec`, `pods/portforward` | ouvrir un shell dans un Pod, c'est lire ses variables, donc le mot de passe de la base |
| tout objet cluster (`priorityclasses`, `namespaces`, `nodes`) | un Role ne peut de toute façon pas les viser |

> [!IMPORTANT]
> **Helm et les Secrets.** Par défaut, Helm 3 stocke l'historique de chaque Release dans des
> **Secrets** du namespace (`sh.helm.release.v1.catalogue-api.v1`, `.v2`…). Avec le Role
> ci-dessus, `helm upgrade` échoue (`secrets is forbidden`). Deux solutions :
> - donner `secrets` à la CI : elle peut alors lire **tous** les Secrets du namespace,
>   identifiants PostgreSQL compris (le RBAC ne sait pas filtrer un `list` par nom) ;
> - **stocker les Releases dans des ConfigMaps** (choix du fil rouge) : `HELM_DRIVER=configmap`
>   dans le pipeline, et `configmaps` est déjà dans le Role. Acceptable ici parce que le
>   chart ne contient aucune valeur sensible : une Release contient les values et le
>   manifeste rendu, en clair.

### 👀 L'astreinte : lecture seule sur tout le cluster

Kubernetes fournit quatre ClusterRoles « utilisateur » prêts à l'emploi :

| ClusterRole | Donne | Secrets | Rôles et bindings |
|---|---|---|---|
| `view` | lecture de la plupart des objets d'un namespace | ❌ | ❌ |
| `edit` | lecture/écriture de la plupart des objets | ✅ lecture et écriture, et lancer des Pods avec **n'importe quel** ServiceAccount du namespace | ❌ |
| `admin` | `edit` + gérer les Roles et RoleBindings du namespace | ✅ | ✅ dans le namespace |
| `cluster-admin` | tout, partout | ✅ | ✅ |

`view` correspond au besoin, mais il ne couvre que des objets **namespacés** : les nœuds,
les PersistentVolumes et les StorageClasses n'y sont pas. On le complète par un petit
ClusterRole maison.

Fichier `rbac-astreinte.yaml` :

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: node-reader                  # pas de namespace : objet cluster
rules:
  - apiGroups: [""]
    resources: ["nodes", "persistentvolumes"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["storage.k8s.io"]
    resources: ["storageclasses"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["metrics.k8s.io"]    # kubectl top nodes / kubectl top pods
    resources: ["nodes", "pods"]
    verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: astreinte-view
subjects:
  - kind: Group
    apiGroup: rbac.authorization.k8s.io
    name: 7e4d1a2b-5c6f-4e8a-b9d0-1c2e3f4a5b67   # objectId du groupe Entra ID "astreinte"
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: view                         # ClusterRole intégré, maintenu par Kubernetes
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: astreinte-nodes
subjects:
  - kind: Group
    apiGroup: rbac.authorization.k8s.io
    name: 7e4d1a2b-5c6f-4e8a-b9d0-1c2e3f4a5b67
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: node-reader
```

> [!TIP]
> **Un ClusterRole dans un RoleBinding** : le ClusterRole sert de modèle, appliqué au seul
> namespace du RoleBinding. Pour donner `view` à une équipe sur `boutique` seulement, pas
> besoin d'écrire un Role : un RoleBinding dans `boutique` avec `roleRef.kind: ClusterRole`
> et `name: view` suffit. C'est la façon idiomatique de réutiliser `view`, `edit` et `admin`.

### 🧱 La règle anti-escalade

On ne peut pas donner plus que ce qu'on a. L'apiserver refuse :

- de **créer ou modifier un Role** contenant une permission qu'on ne possède pas
  soi-même, sauf avec le verbe `escalate` sur `roles` / `clusterroles` ;
- de **créer un binding** vers un rôle dont on n'a pas toutes les permissions, sauf avec le
  verbe `bind` sur ce rôle.

Même si la CI avait le droit de créer des RoleBindings, elle ne pourrait donc pas se lier à
`cluster-admin`. Les verbes `escalate`, `bind` et `impersonate` sont à réserver aux
administrateurs.

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f rbac-ci.yaml -f rbac-astreinte.yaml
kubectl get role,rolebinding -n boutique
kubectl get clusterrolebinding astreinte-view astreinte-nodes
```

Tester les droits **sans** se connecter avec ces identités, par emprunt d'identité
(`--as` exige soi-même le verbe `impersonate`, donc un compte administrateur) :

```bash
CI=3b9f2c1e-8a47-4d1b-9c3e-5f6a7b8c9d01
ASTREINTE=7e4d1a2b-5c6f-4e8a-b9d0-1c2e3f4a5b67

kubectl auth can-i patch deployments  -n boutique --as=test --as-group=$CI          # yes
kubectl auth can-i get secrets        -n boutique --as=test --as-group=$CI          # no
kubectl auth can-i delete networkpolicies -n boutique --as=test --as-group=$CI      # no
kubectl auth can-i create deployments -n default  --as=test --as-group=$CI          # no
kubectl auth can-i create pods --subresource=exec -n boutique --as=test --as-group=$CI   # no

kubectl auth can-i list pods -A       --as=test --as-group=$ASTREINTE               # yes
kubectl auth can-i list nodes         --as=test --as-group=$ASTREINTE               # yes
kubectl auth can-i get secrets -n boutique --as=test --as-group=$ASTREINTE          # no
kubectl auth can-i delete pods -n boutique --as=test --as-group=$ASTREINTE          # no

# Tout ce qu'une identité peut faire dans un namespace
kubectl auth can-i --list -n boutique --as=test --as-group=$CI
```

Côté pipeline, `kubectl auth whoami` affiche l'identité réellement vue par l'apiserver
(nom d'utilisateur et groupes) : le premier réflexe quand une CI reçoit `Forbidden`.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Créer un Deployment, c'est presque lire les Secrets** : la CI ne peut pas faire
>   `kubectl get secret`, mais elle peut déployer un Pod qui monte n'importe quel Secret du
>   namespace (ou qui tourne avec n'importe quel ServiceAccount) et en affiche le contenu
>   dans ses logs, qu'elle sait lire. Le RBAC ne voit que l'objet Deployment, pas ce qu'il
>   référence. Parades : revue des manifestes dans Git, politique d'admission
>   (`ValidatingAdmissionPolicy`, Kyverno, Gatekeeper) qui limite les Secrets et
>   ServiceAccounts utilisables, et des ServiceAccounts sans droits dans `boutique`.
> - **`list` et `watch` sur les Secrets suffisent à les lire** : la réponse contient les
>   objets complets, valeurs comprises. Donner `list secrets` « pour voir les noms »
>   revient à donner leur contenu.
> - **`roleRef` est immuable** : `kubectl apply` d'un binding dont on a changé le rôle échoue.
>   Supprimer et recréer le binding (`kubectl auth reconcile -f` le fait automatiquement).
> - **Group = objectId sur AKS** : écrire le **nom** du groupe Entra (`boutique-ci`) dans
>   `subjects` ne lève aucune erreur, mais ne correspond à personne. Le RBAC compare des
>   chaînes, sans vérifier qu'elles existent.
> - **Comptes locaux AKS** : activés par défaut ; tant qu'ils le sont,
>   `az aks get-credentials --admin` donne un certificat `cluster-admin` qui contourne
>   Entra ID et tout ce RBAC. Les désactiver (`az aks update --disable-local-accounts`) une
>   fois l'intégration Entra ID en place, puis **faire tourner les certificats du cluster**
>   (`az aks rotate-certs`) : sinon un certificat déjà récupéré reste valable.
> - **Autre modèle sur AKS : Azure RBAC pour Kubernetes**, où les droits sont des
>   attributions de rôles Azure (*Azure Kubernetes Service RBAC Reader*, *Writer*…) sur le
>   cluster ou un namespace, gérées dans Azure et non par des objets Kubernetes. Choisir l'un
>   des deux modèles comme référence, pour ne pas chercher les droits à deux endroits.

## Références

- Théorie : [RBAC](../../Concepts%20transverses/rbac.md)
- Le pipeline qui utilise ce Role : [GitHub Actions vers AKS](../../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)
- [Using RBAC Authorization (doc officielle)](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [RBAC Good Practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [kubectl auth can-i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/)
- [Helm : stockage des Releases (HELM_DRIVER)](https://helm.sh/docs/topics/advanced/#storage-backends)
- [AKS : contrôle d'accès avec Entra ID et le RBAC Kubernetes](https://learn.microsoft.com/azure/aks/kubernetes-rbac-entra-id)
- [AKS : désactiver les comptes locaux](https://learn.microsoft.com/azure/aks/local-accounts)
- [AKS : Azure RBAC pour Kubernetes](https://learn.microsoft.com/azure/aks/entra-id-authorization)
