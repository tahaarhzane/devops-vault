---
titre: RBAC (contrôle d'accès par rôles)
domaine: Concepts transverses
tags: [rbac, kubernetes, openshift, azure, autorisation, securite]
derniere_revision: 2026-11-20
---

# RBAC (contrôle d'accès par rôles)

## Contexte

Le RBAC (*Role-Based Access Control*) répond à une question : **qui** peut faire **quelle
action** sur **quelle ressource**, et **où**. Le principe est le même partout : on ne donne
pas des droits à une personne, on lui attribue un **rôle** (un ensemble de droits) sur une
**portée**. Kubernetes, OpenShift et Azure l'appliquent chacun avec leurs objets ; cette note
détaille Kubernetes, puis fait le pont avec les deux autres.

Exemple concret, appliqué au fil rouge : [exemple 7](../Kubernetes/exemples/07-rbac.md).

## Notes

### 🛂 Où se place le RBAC : le chemin d'une requête

![Authentification, autorisation, admission dans l'apiserver](assets/rbac-chemin-requete.svg)

| Étape | Question | Mécanismes | Échec |
|---|---|---|---|
| ① Authentification | qui es-tu ? | certificat client x509, jeton de ServiceAccount, jeton OIDC (Entra ID sur AKS), proxy d'authentification | `401 Unauthorized` |
| ② Autorisation | as-tu le droit de faire **ce verbe** sur **cette ressource** ici ? | modes **Node** (kubelets), **RBAC**, **Webhook** (Azure RBAC sur AKS), consultés dans l'ordre | `403 Forbidden` |
| ③ Admission | l'objet envoyé est-il acceptable ? | contrôleurs *mutating* puis *validating* : Pod Security Admission, ValidatingAdmissionPolicy, webhooks (Kyverno, Gatekeeper) | refus avec message |

Chaque autorisateur répond **oui**, **non** ou **sans avis** ; le premier oui ou non est
définitif, et si tous sont sans avis la requête est refusée. Le RBAC ne fait **que des
autorisations** : il répond oui ou « sans avis », jamais non. On ne peut donc pas écrire
« tout sauf les Secrets » : il faut lister ce qui est permis.

> [!NOTE]
> Le RBAC ne voit que le **verbe**, la **ressource**, le **namespace** et éventuellement le
> **nom** de l'objet, jamais son contenu. « Interdire les Pods privilégiés » ou « n'autoriser
> que les images de notre registre » relève de l'admission (③), pas du RBAC
> ([securite-pod.md](../Kubernetes/securite-pod.md)).

### 👤 Les sujets : à qui on donne des droits

| Sujet | Est-ce un objet Kubernetes ? | D'où vient l'identité | Nom vu par le RBAC |
|---|---|---|---|
| **User** | non | certificat (champ CN), jeton OIDC | `alice@contoso.com`, ou un objectId sur AKS |
| **Group** | non | certificat (champ O), revendication `groups` du jeton OIDC | objectId du groupe Entra ID sur AKS |
| **ServiceAccount** | **oui**, namespacé | jeton monté dans le Pod ou créé par `kubectl create token` | `system:serviceaccount:<namespace>:<nom>` |

Groupes posés automatiquement :

| Groupe | Contient |
|---|---|
| `system:authenticated` | toute identité authentifiée |
| `system:unauthenticated` | les requêtes anonymes |
| `system:serviceaccounts` / `system:serviceaccounts:<ns>` | tous les ServiceAccounts / ceux d'un namespace |
| `system:masters` | super-administrateurs : **contournent** l'autorisation (voir les pièges) |

### 📜 Une règle : groupes d'API × ressources × verbes

```yaml
rules:
  - apiGroups: ["apps"]              # "" = groupe core (Pods, Services, Secrets…)
    resources: ["deployments", "deployments/scale"]   # sous-ressource : <ressource>/<sous-ressource>
    resourceNames: ["catalogue-api"] # optionnel : seulement ces objets (sans effet sur create : le nom n'existe pas encore)
    verbs: ["get", "patch"]
```

| Verbe RBAC | Requête HTTP | Commande typique |
|---|---|---|
| `get` | GET sur un objet | `kubectl get deploy x`, `kubectl describe` |
| `list` | GET sur une collection | `kubectl get deploy` |
| `watch` | GET avec `?watch=true` | `kubectl get -w`, contrôleurs |
| `create` | POST | `kubectl create`, premier `kubectl apply` |
| `update` | PUT | `kubectl replace` |
| `patch` | PATCH | `kubectl apply`, `kubectl edit`, `kubectl scale` |
| `delete` / `deletecollection` | DELETE | `kubectl delete` |

Verbes **spéciaux**, à réserver aux administrateurs :

| Verbe | Sur | Permet |
|---|---|---|
| `escalate` | `roles`, `clusterroles` | écrire un rôle contenant des droits qu'on n'a pas |
| `bind` | `roles`, `clusterroles` | lier un rôle dont on n'a pas les droits |
| `impersonate` | `users`, `groups`, `serviceaccounts` | agir sous une autre identité (`kubectl --as`) |
| `use` | `securitycontextconstraints` (OpenShift) | utiliser une SCC pour ses Pods |
| `approve` | `signers` (groupe `certificates.k8s.io`), avec `update` sur `certificatesigningrequests/approval` | approuver des demandes de certificats pour un signataire donné |

> [!TIP]
> Les sous-ressources se donnent **explicitement** : `pods` ne donne ni `pods/log`, ni
> `pods/exec`, ni `pods/portforward`. Ouvrir un shell (`kubectl exec`) demande le verbe
> `create` sur `pods/exec`. Les URL hors API (`/healthz`, `/metrics`) se donnent par
> `nonResourceURLs`, dans un ClusterRole seulement.

### 🧱 Rôles et liaisons : quatre objets, trois combinaisons

| Liaison | Rôle visé | Effet |
|---|---|---|
| RoleBinding (namespace A) | Role (namespace A) | droits dans A |
| RoleBinding (namespace A) | **ClusterRole** | droits du ClusterRole, **limités à A** : la façon idiomatique de réutiliser `view`, `edit`, `admin` |
| ClusterRoleBinding | ClusterRole | droits dans **tous** les namespaces, plus les objets du cluster (nœuds, PV, namespaces…) |
| ClusterRoleBinding | Role | impossible |

`roleRef` est **immuable** : changer le rôle d'une liaison impose de la supprimer et de la
recréer (`kubectl auth reconcile -f` le fait).

### 🏷️ Les rôles fournis

| ClusterRole | Usage | Particularités |
|---|---|---|
| `view` | lecture seule | pas les Secrets, ni les rôles et liaisons |
| `edit` | lecture/écriture applicative | lit et écrit les Secrets ; peut lancer des Pods sous n'importe quel ServiceAccount du namespace |
| `admin` | administrateur d'un namespace | `edit` + Roles et RoleBindings du namespace ; ne modifie ni les quotas ni le namespace lui-même |
| `cluster-admin` | tout, partout | via ClusterRoleBinding : super-utilisateur |
| `system:*` | composants internes | ne pas modifier : réconciliés par l'apiserver au démarrage |

**Agrégation** : `view`, `edit` et `admin` sont des ClusterRoles **agrégés**. Un ClusterRole
portant le label `rbac.authorization.k8s.io/aggregate-to-view: "true"` voit ses règles
ajoutées à `view`. C'est ainsi qu'un Operator rend ses CRD visibles par tous ceux qui ont
déjà `view` ([crd-operators.md](../Kubernetes/crd-operators.md)) :

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: databases-view
  labels:
    rbac.authorization.k8s.io/aggregate-to-view: "true"   # ces règles rejoignent le ClusterRole view
rules:
  - apiGroups: ["db.example.com"]
    resources: ["databases"]
    verbs: ["get", "list", "watch"]
```

### 🔁 Le même principe ailleurs

Les autres différences d'OpenShift (projets, SCC, Routes) sont dans
[differences-kubernetes.md](../OpenShift/differences-kubernetes.md).

| | Kubernetes | OpenShift | Azure (Azure RBAC) |
|---|---|---|---|
| Ensemble de droits | Role / ClusterRole | identique (mêmes objets) | *role definition* (Reader, Contributor, Owner, rôles custom) |
| Attribution | RoleBinding / ClusterRoleBinding | identique, plus `oc adm policy add-role-to-user` | *role assignment* |
| Portée | namespace ou cluster | projet (= namespace) ou cluster | groupe d'administration › abonnement › groupe de ressources › ressource, **héritée vers le bas** |
| Sujets | User, Group, ServiceAccount | idem | utilisateur, groupe, principal de service, identité managée |
| Refus explicite | non | non | *deny assignments*, créées et gérées par Azure (par exemple par une Deployment Stack), jamais à la main |
| Plan de données | ressources de l'API | idem | séparé : `Actions` (gérer la ressource) ≠ `DataActions` (lire un blob, un secret Key Vault) |

> [!NOTE]
> **Sur AKS, les deux se rencontrent.** Avec l'intégration Entra ID, on choisit pour
> l'intérieur du cluster soit le **RBAC Kubernetes** (RoleBindings vers des objectId de
> groupes Entra), soit **Azure RBAC pour Kubernetes** (rôles *Azure Kubernetes Service RBAC
> Reader / Writer / Admin / Cluster Admin* attribués dans Azure, sur le cluster ou un
> namespace, évalués par le mode Webhook). Dans les deux cas, le droit de **récupérer les
> identifiants** du cluster (`az aks get-credentials`) est un rôle Azure distinct.
> Les identités et rôles Azure du fil rouge sont détaillés dans
> [identites.md](../Azure/identites.md).

### ⚠️ Points de vigilance

> [!WARNING]
> - **`system:masters` contourne tout** : un certificat dont le champ O vaut
>   `system:masters` est super-administrateur, et aucun RoleBinding ne peut le lui retirer.
>   Sur AKS, `az aks get-credentials --admin` donne de même un certificat administrateur
>   qui contourne Entra ID, tant que les comptes locaux ne sont pas désactivés
>   ([exemple 7](../Kubernetes/exemples/07-rbac.md)).
> - **Lister les Secrets, c'est les lire** : `list` et `watch` renvoient les objets complets,
>   valeurs comprises.
> - **Créer un Pod, c'est emprunter un ServiceAccount** : qui peut créer des Pods (ou des
>   Deployments, Jobs…) dans un namespace peut les faire tourner sous n'importe quel
>   ServiceAccount de ce namespace et monter n'importe lequel de ses Secrets.
> - **`nodes/proxy`** donne accès à l'API du kubelet, donc à l'exécution de commandes dans
>   les conteneurs, sans passer par `pods/exec`.
> - **Jokers** : `resources: ["*"]` ou `verbs: ["*"]` couvrent aussi les ressources et verbes
>   **futurs** (nouvelles CRD, sous-ressources ajoutées par une montée de version).
> - **Lier à `system:authenticated`** donne le droit à **toute** identité capable de
>   s'authentifier, pas seulement aux humains de l'équipe.
> - **Le RBAC compare des chaînes** : un nom de groupe mal orthographié, ou le nom d'un groupe
>   Entra là où l'objectId est attendu, ne lève aucune erreur et ne donne aucun droit.

> [!TIP]
> Diagnostiquer :
> - `kubectl auth whoami` : l'identité et les groupes vus par l'apiserver ;
> - `kubectl auth can-i <verbe> <ressource> -n <ns> [--as=… --as-group=…]` : la réponse du
>   RBAC, sans essayer pour de vrai ; `--list` pour tout ce qui est permis ;
> - le message d'un `403` nomme l'identité, le verbe, la ressource et le namespace refusés.

## Références

- [Using RBAC Authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Authorization (modes et ordre d'évaluation)](https://kubernetes.io/docs/reference/access-authn-authz/authorization/)
- [Authenticating](https://kubernetes.io/docs/reference/access-authn-authz/authentication/)
- [RBAC Good Practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [Azure RBAC : vue d'ensemble](https://learn.microsoft.com/azure/role-based-access-control/overview)
- [AKS : Azure RBAC pour l'autorisation Kubernetes](https://learn.microsoft.com/azure/aks/manage-azure-rbac)
- [OpenShift : utilisation du RBAC](https://docs.redhat.com/en/documentation/openshift_container_platform/latest/html/authentication_and_authorization/using-rbac)
