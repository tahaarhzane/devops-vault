---
titre: Admission et politiques (contrôleurs d'admission, ValidatingAdmissionPolicy, webhooks, Kyverno, Gatekeeper)
domaine: Kubernetes
tags: [kubernetes, admission, politiques, cel, validatingadmissionpolicy, webhook, kyverno, gatekeeper, azure-policy]
derniere_revision: 2026-10-30
---

# Admission et politiques

## Contexte

Le [RBAC](../Concepts%20transverses/rbac.md) répond à « **qui** a le droit de faire ce
verbe sur cette ressource ». Il ne regarde jamais le **contenu** de l'objet. Interdire les
conteneurs privilégiés, imposer un registre d'images, exiger des `resources` ou un label
`app.kubernetes.io/name` : tout cela se fait à l'**admission**, l'étape qui suit
l'authentification et l'autorisation, juste avant l'écriture dans etcd.

Pod Security Admission ([securite-pod.md](securite-pod.md)) est un cas particulier
d'admission, déjà en place. Cette note couvre le mécanisme général et les moyens d'écrire ses
propres règles.

## Notes

### 🗺️ Vue d'ensemble

![Admission : mutating, validation du schéma, validating](assets/admission.svg)

| Règle | Conséquence |
|---|---|
| l'admission s'applique aux **écritures** (create, update, delete, et verbes comme `connect`) | les lectures (`get`, `list`, `watch`) n'y passent pas : on ne cache rien par admission |
| deux phases : **mutating** d'abord, **validating** ensuite | une politique de validation voit l'objet **après** toutes les modifications |
| un seul refus, dans l'une ou l'autre phase | la requête entière est rejetée |
| les contrôleurs intégrés sont compilés dans l'apiserver | seul l'administrateur du cluster les active ; sur AKS, c'est Azure |

### 🧱 Les contrôleurs intégrés

Activés par défaut dans un cluster actuel (extrait) :

| Contrôleur | Phase | Rôle |
|---|---|---|
| `NamespaceLifecycle` | validating | refuse la création d'objets dans un namespace en cours de suppression ou inexistant ; protège `default`, `kube-system`, `kube-public` |
| `ServiceAccount` | mutating + validating | rattache le ServiceAccount `default` et automatise les comptes de service |
| `DefaultStorageClass` | mutating | ajoute la StorageClass par défaut aux PVC qui n'en demandent pas ([stockage.md](stockage.md)) |
| `LimitRanger` | mutating + validating | applique les valeurs par défaut et les bornes d'un `LimitRange` ([namespaces.md](namespaces.md)) |
| `ResourceQuota` | validating | refuse ce qui dépasserait un `ResourceQuota` |
| `PodSecurity` | validating | applique les Pod Security Standards selon les labels du namespace |
| `MutatingAdmissionWebhook`, `ValidatingAdmissionWebhook` | l'une, l'autre | appellent les **webhooks** déclarés dans l'API |
| `MutatingAdmissionPolicy`, `ValidatingAdmissionPolicy` | l'une, l'autre | évaluent les **politiques CEL** déclarées dans l'API, sans appel externe |

Les quatre derniers sont les **points d'extension** : c'est par eux qu'on ajoute ses règles.

### ✍️ ValidatingAdmissionPolicy : des règles en CEL, sans webhook

Stable depuis Kubernetes 1.30. Les règles s'écrivent en **CEL** (*Common Expression
Language*) et sont évaluées **dans l'apiserver** : pas de service à déployer, pas d'appel
réseau, pas de panne possible du côté de la règle. Trois objets au plus :

| Objet | Rôle |
|---|---|
| `ValidatingAdmissionPolicy` | la **logique** : quelles ressources (`matchConstraints`), quelles expressions (`validations`) |
| ressource de paramètres (optionnelle) | les **valeurs** : un ConfigMap ou une CRD référencée par `paramKind` |
| `ValidatingAdmissionPolicyBinding` | le **branchement** : quelle politique, sur quel périmètre, avec quelle action |

Exemple : refuser les images au tag `latest` dans les Deployments du namespace `boutique`
(un cas complet, avec paramètres et mise en place progressive, est dans
[l'exemple 11](exemples/11-politique-admission.md)).

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: interdire-tag-latest                  # objet cluster
spec:
  failurePolicy: Fail                         # erreur d'évaluation de l'expression → refus
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments"]
  validations:
    - expression: >-
        object.spec.template.spec.containers.all(c, !c.image.endsWith(':latest'))
      message: "Image au tag latest interdite : utiliser un tag fixe (exemple 1)."
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: interdire-tag-latest-boutique
spec:
  policyName: interdire-tag-latest
  validationActions: [Deny]                   # Deny, Warn et/ou Audit
  matchResources:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: boutique
```

| `validationActions` | Effet d'un échec |
|---|---|
| `Deny` | requête refusée |
| `Warn` | requête acceptée, avertissement affiché par `kubectl` |
| `Audit` | requête acceptée, échec noté dans le journal d'audit |

`Deny` et `Warn` ne se combinent pas (le refus apparaîtrait en double, dans la réponse et
dans les en-têtes d'avertissement) ;
`[Warn, Audit]` est la bonne façon de **tester** une règle avant de l'imposer, comme les
modes `warn` et `audit` de Pod Security.

> [!NOTE]
> **MutatingAdmissionPolicy**, la même idée pour **modifier** les objets (ajouter un label,
> un `securityContext` par défaut) en CEL, est stable depuis Kubernetes 1.36 : une alternative
> déclarative, sans appel HTTP, aux webhooks mutating.

### 🌐 Webhooks d'admission

Avant CEL, le seul moyen d'écrire ses règles : l'apiserver envoie l'objet (`AdmissionReview`)
à un service HTTPS, qui répond « oui », « non », ou (mutating) un correctif à appliquer.
Les réglages qui comptent dans une `ValidatingWebhookConfiguration` /
`MutatingWebhookConfiguration` :

| Champ | Défaut | Rôle |
|---|---|---|
| `failurePolicy` | `Fail` | service injoignable ou en erreur : `Fail` refuse la requête, `Ignore` la laisse passer |
| `timeoutSeconds` | 10 | au-delà, l'appel échoue et `failurePolicy` s'applique ; à garder court |
| `sideEffects` | à déclarer | `None` / `NoneOnDryRun` : le webhook n'a pas d'effet de bord hors de sa réponse |
| `namespaceSelector`, `objectSelector`, `matchConditions` | tout | restreindre le périmètre (ne pas intercepter `kube-system`) |
| `reinvocationPolicy` (mutating) | `Never` | `IfNeeded` : rappelé si un autre webhook a modifié l'objet après lui |

> [!CAUTION]
> **Le webhook qui bloque son propre redémarrage.** Un webhook qui tourne dans le cluster et
> intercepte la création des Pods peut empêcher **ses propres** Pods de redémarrer (nœud en
> panne, montée de version) : avec `failurePolicy: Fail`, plus aucun Pod n'est accepté nulle
> part, y compris les siens. Exclure son propre namespace et `kube-system`, le déployer en
> plusieurs réplicas, et préférer une `ValidatingAdmissionPolicy` quand la règle s'exprime en
> CEL.

### 🧭 Choisir son outil

| | ValidatingAdmissionPolicy | Kyverno | Gatekeeper (OPA) |
|---|---|---|---|
| Où tourne la règle | dans l'apiserver | webhook (Pods du cluster) | webhook (Pods du cluster) |
| Langage | CEL | politiques en YAML (*policy-as-code*) | politiques OPA, via `ConstraintTemplate` et contraintes |
| Valider | ✅ | ✅ | ✅ |
| Modifier | via MutatingAdmissionPolicy | ✅ | ✅ |
| Générer des objets, nettoyer | — | ✅ | — |
| Vérifier les signatures d'images ([chaîne d'approvisionnement](../Git%20%26%20CI-CD/supply-chain.md)) | — | ✅ | — |
| Audit de l'existant | non (seulement les nouvelles requêtes) | ✅ (analyses en arrière-plan) | ✅ |
| Bibliothèque de règles | exemples de la doc | politiques communautaires | `gatekeeper-library` |

> [!TIP]
> **Sur AKS, Azure Policy** pour Kubernetes s'appuie sur Gatekeeper : on affecte des
> initiatives (par exemple la base *Pod Security*) dans Azure, avec l'effet `audit` pour
> mesurer puis `deny` pour bloquer, et les refus apparaissent comme des refus d'admission
> (`denied by azurepolicy-…`). Pratique pour appliquer la même règle à toute une flotte de
> clusters depuis Azure.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Ordre des webhooks mutating** : il n'est pas garanti. Un webhook ne doit pas supposer
>   passer en dernier ; seule la phase validating voit l'objet final.
> - **Latence** : chaque webhook appelé ajoute son temps de réponse à **chaque** requête
>   concernée. Limiter le périmètre (`matchConditions`, sélecteurs) et le délai.
> - **`failurePolicy: Ignore`** évite le blocage du cluster mais laisse passer, pendant une
>   panne du webhook, exactement ce qu'il devait interdire. Pour une règle de sécurité,
>   préférer `Fail` avec un webhook haute disponibilité, ou une politique CEL.
> - **Les objets déjà créés** ne sont pas revérifiés par l'admission : une règle ajoutée
>   aujourd'hui n'agit qu'à la prochaine création ou modification. Kyverno et Gatekeeper
>   proposent un audit de l'existant ; pour une `ValidatingAdmissionPolicy`, commencer par
>   `[Warn, Audit]`.
> - **Pod et Deployment** : une règle qui ne vise que les `pods` ne refuse rien au
>   `kubectl apply` d'un Deployment ; c'est ensuite la création de ses Pods par le
>   contrôleur qui échoue. Pod Security procède ainsi : `enforce` ne s'applique qu'aux Pods,
>   mais `warn` et `audit` s'appliquent aussi aux ressources de workload, pour signaler le
>   problème dès l'apply. Faire de même avec ses propres règles.

## Références

- [Admission Control in Kubernetes](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
- [Mutating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/mutating-admission-policy/)
- [Dynamic Admission Control (webhooks)](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/)
- [Admission Webhook Good Practices](https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/)
- [Kyverno](https://kyverno.io/docs/)
- [Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/)
- [AKS : Azure Policy](https://learn.microsoft.com/azure/aks/use-azure-policy)
