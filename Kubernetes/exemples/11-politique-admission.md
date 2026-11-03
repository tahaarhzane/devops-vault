---
titre: Exemple 11 — Une politique d'admission pour le namespace boutique
domaine: Kubernetes
tags: [kubernetes, exemple, admission, validatingadmissionpolicy, cel, securite]
derniere_revision: 2026-11-03
---

# Exemple 11 — Une politique d'admission pour le namespace boutique

## Contexte

Onzième exemple du [fil rouge](README.md). Le RBAC de [l'exemple 7](07-rbac.md) dit **qui**
peut déployer dans `boutique` ; il ne regarde pas **ce qui** est déployé. Rien n'empêche
encore la CI, ou quelqu'un de l'astreinte, d'y lancer une image venue de n'importe où, ou un
Pod sans les labels sur lesquels reposent les NetworkPolicy ([exemple 5](05-exposition-networkpolicy.md))
et le monitoring ([exemple 9](09-observabilite-prometheus.md)).

Deux règles pour tous les Pods du namespace :

| Règle | Pourquoi |
|---|---|
| l'image vient d'un **registre autorisé** : `registry.example.com/` (l'API), `docker.io/library/postgres:` (la base et ses sauvegardes) | une image inconnue est un code inconnu qui tourne à côté de la base |
| le Pod porte `app.kubernetes.io/name`, et `app.kubernetes.io/part-of: boutique` | les NetworkPolicy, Services et PDB sélectionnent par labels : un Pod sans eux échappe aux règles |

On les écrit en **ValidatingAdmissionPolicy** (CEL, évaluée dans l'apiserver, sans webhook à
exploiter) ; la théorie est dans [admission-politiques.md](../admission-politiques.md).

## Notes

### 🗺️ Vue d'ensemble

![Politiques d'admission du namespace boutique](../assets/exemple-politique-admission.svg)

Pourquoi **deux** politiques ? Une règle qui ne vise que les Pods ne refuse rien au
`kubectl apply` d'un Deployment : c'est ensuite le contrôleur qui échoue à créer les Pods,
loin des yeux de celui qui a déployé. On vérifie donc aussi les **gabarits** de Pods
(Deployments, StatefulSets, DaemonSets, Jobs), mais en simple **avertissement** ; le refus
reste sur les Pods. C'est la façon de faire de Pod Security.

### ⚙️ Les paramètres, hors de portée de la CI

La liste des registres est une donnée, pas de la logique : elle va dans un ConfigMap que la
politique lit comme **paramètre** (`params`). Le Role `deployer` de la CI peut écrire les
ConfigMaps de `boutique` ([exemple 7](07-rbac.md)) : le ConfigMap est donc rangé dans un
namespace à part, `politiques`, où la CI n'a aucun droit.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: politiques
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: registres-autorises
  namespace: politiques
data:
  prefixes: "registry.example.com/,docker.io/library/postgres:"   # préfixes séparés par des virgules
```

### 🧾 La politique sur les Pods (refus)

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: boutique-pods
spec:
  failurePolicy: Fail                 # erreur d'évaluation ou paramètre introuvable → refus
  paramKind:                          # type du paramètre : un ConfigMap
    apiVersion: v1
    kind: ConfigMap
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]           # les Pods, pas leurs sous-ressources
  variables:                          # évaluées une seule fois, réutilisées dans les validations
    - name: prefixes
      expression: "params.data['prefixes'].split(',')"
    - name: images
      expression: >-
        object.spec.containers.map(c, c.image)
        + (has(object.spec.initContainers) ? object.spec.initContainers.map(c, c.image) : [])
    - name: refusees
      expression: "variables.images.filter(i, !variables.prefixes.exists(p, i.startsWith(p)))"
  validations:
    - expression: "params != null"
      message: "paramètre politiques/registres-autorises introuvable"
    - expression: "size(variables.refusees) == 0"
      messageExpression: "'images hors des registres autorisés : ' + variables.refusees.join(', ')"
      reason: Forbidden
    - expression: "has(object.metadata.labels) && 'app.kubernetes.io/name' in object.metadata.labels"
      message: "label app.kubernetes.io/name obligatoire"
    - expression: >-
        has(object.metadata.labels)
        && 'app.kubernetes.io/part-of' in object.metadata.labels
        && object.metadata.labels['app.kubernetes.io/part-of'] == 'boutique'
      message: "label app.kubernetes.io/part-of=boutique obligatoire"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: boutique-pods
spec:
  policyName: boutique-pods
  validationActions: [Deny]           # après une période en [Warn, Audit], voir plus bas
  paramRef:
    name: registres-autorises
    namespace: politiques             # cherché seulement dans ce namespace
    parameterNotFoundAction: Deny     # paramètre absent → failurePolicy (Fail) → refus
  matchResources:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: boutique   # label posé automatiquement sur chaque namespace
```

Lecture des expressions :

| Expression | Sens |
|---|---|
| `params.data['prefixes'].split(',')` | la liste des préfixes, depuis le ConfigMap |
| `containers.map(c, c.image)` | la liste des images ; les conteneurs d'init sont ajoutés s'il y en a (`has(...)`) |
| `filter(i, !prefixes.exists(p, i.startsWith(p)))` | les images qui ne commencent par **aucun** préfixe autorisé |
| `messageExpression` | un message qui **nomme** les images refusées, plus utile qu'un texte fixe |

### 📝 La politique sur les gabarits (avertissement)

Même logique, appliquée à `spec.template` des contrôleurs. Les quatre types visés ont
tous leur gabarit de Pod au même endroit, ce qui garde des expressions simples (un
CronJob crée des Jobs, qui passent eux-mêmes par cette politique).

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: boutique-gabarits
spec:
  failurePolicy: Ignore               # simple avertissement : une erreur ne bloque rien
  paramKind:
    apiVersion: v1
    kind: ConfigMap
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments", "statefulsets", "daemonsets"]
      - apiGroups: ["batch"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["jobs"]
  variables:
    - name: prefixes
      expression: "params.data['prefixes'].split(',')"
    - name: images
      expression: >-
        object.spec.template.spec.containers.map(c, c.image)
        + (has(object.spec.template.spec.initContainers)
           ? object.spec.template.spec.initContainers.map(c, c.image) : [])
    - name: refusees
      expression: "variables.images.filter(i, !variables.prefixes.exists(p, i.startsWith(p)))"
  validations:
    - expression: "size(variables.refusees) == 0"
      messageExpression: "'les Pods seront refusés, images hors des registres autorisés : ' + variables.refusees.join(', ')"
    - expression: >-
        has(object.spec.template.metadata.labels)
        && 'app.kubernetes.io/name' in object.spec.template.metadata.labels
        && 'app.kubernetes.io/part-of' in object.spec.template.metadata.labels
        && object.spec.template.metadata.labels['app.kubernetes.io/part-of'] == 'boutique'
      message: "les Pods seront refusés : labels app.kubernetes.io/name et part-of=boutique obligatoires dans le gabarit"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: boutique-gabarits
spec:
  policyName: boutique-gabarits
  validationActions: [Warn, Audit]    # avertit kubectl et note l'échec dans le journal d'audit
  paramRef:
    name: registres-autorises
    namespace: politiques
    parameterNotFoundAction: Allow    # pas de paramètre : on n'avertit pas
  matchResources:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: boutique
```

### 🚀 Mise en place progressive

Une politique ne revérifie **jamais** les objets existants : elle ne juge que les
prochaines créations et modifications. Avant de refuser, on regarde donc ce qui tourne :

```bash
# Labels et images des Pods actuels
kubectl get pods -n boutique -L app.kubernetes.io/name,app.kubernetes.io/part-of
kubectl get pods -n boutique -o custom-columns='POD:.metadata.name,IMAGES:.spec.containers[*].image'
```

1. Appliquer les deux politiques, avec **`[Warn, Audit]`** aussi pour `boutique-pods`.
2. Laisser passer quelques déploiements et la sauvegarde nocturne : chaque non-conformité
   s'affiche dans la sortie de `kubectl` et s'inscrit dans le journal d'audit
   ([securite-cluster.md](../securite-cluster.md)).
3. Corriger, puis passer `boutique-pods` en **`[Deny]`** (`Deny` et `Warn` ne se combinent
   pas).

### ✅ Vérifier

Le **dry-run côté serveur** passe par toute l'admission sans rien enregistrer ; le refus
ressemble à ceci :

```bash
kubectl run essai -n boutique --image=nginx:1.29 --dry-run=server \
  -l app.kubernetes.io/name=essai,app.kubernetes.io/part-of=boutique
# Error from server (Forbidden): pods "essai" is forbidden: ValidatingAdmissionPolicy
# 'boutique-pods' with binding 'boutique-pods' denied request:
# images hors des registres autorisés : nginx:1.29
```

Un Deployment non conforme est **accepté avec un avertissement** ; ses Pods, eux, sont
refusés, ce que montre le Deployment :

```bash
kubectl describe deployment <nom> -n boutique
#   ReplicaFailure  True    FailedCreate
```

### ⚠️ Points de vigilance

> [!WARNING]
> - **Préfixe, pas inclusion** : `startsWith` évite qu'une image `pirate.io/registry.example.com/x`
>   passe pour une image du registre. Chaque préfixe se termine par `/` ou `:` pour la même
>   raison (`registry.example.com.pirate.io/…` ne commence pas par `registry.example.com/`).
> - **`nginx` n'est pas `docker.io/library/nginx`** : la règle compare le texte du champ
>   `image`, pas l'image résolue. Écrire les noms complets dans les manifestes, comme le
>   fait déjà l'exemple 4.
> - **`kubectl debug`** ajoute un conteneur éphémère par la sous-ressource
>   `pods/ephemeralcontainers`, que `resources: ["pods"]` ne vise pas : l'image de
>   débogage n'est pas contrôlée ici. L'ajouter à la règle impose une image de débogage
>   venue d'un registre autorisé ([pods.md](../pods.md)).
> - **`has()` avant de lire un champ facultatif** : un Pod sans aucun label n'a pas de
>   `metadata.labels`. Le tester d'abord garde le message de la règle ; sans ce test, une
>   erreur d'évaluation serait traitée par `failurePolicy`, avec un message moins clair.
> - **Les conteneurs ajoutés par un webhook sont jugés aussi** : la validation passe après
>   la mutation. L'init container que Dynatrace injecte vient de `public.ecr.aws` : son
>   préfixe s'ajoute au paramètre avant la première injection ([exemple 13](13-dynatrace-boutique.md)).
> - **Politiques et bindings sont des objets cluster** : seul un administrateur les crée,
>   et une politique ne peut pas protéger ses propres bindings (types exemptés par
>   l'apiserver). Le RBAC sur `validatingadmissionpolicies` et sur le namespace
>   `politiques` fait partie de la sécurité de la règle.

## Références

- [Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
- [Common Expression Language in Kubernetes](https://kubernetes.io/docs/reference/using-api/cel/)
- [Dry-run (API concepts)](https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run)
- [Deployments : conditions de progression](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#failed-deployment)
- [Dynamic Admission Control : règles de correspondance](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/#matching-requests-rules)
