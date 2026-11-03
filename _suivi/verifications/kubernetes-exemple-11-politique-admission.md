# Vérification — Kubernetes/exemples/11-politique-admission.md

Double vérification de [11-politique-admission.md](../../Kubernetes/exemples/11-politique-admission.md).

Corrections apportées pendant la vérification :
- labels : expressions protégées par `has(...)` ; le comportement de `in` sur un champ
  `labels` absent n'est pas documenté, l'affirmation correspondante a été retirée ;
- commande d'inventaire scindée en deux (`-L` n'a pas d'effet avec `custom-columns`) ;
- le message d'erreur du dry-run est présenté comme un exemple (« ressemble à »), d'après
  le format montré par la doc ;
- variables : « calculées une fois » précisé en « évaluées une seule fois » (évaluation
  paresseuse, résultat mémorisé).

Vérifications manuelles : images (`registry.example.com/catalogue-api`,
`docker.io/library/postgres:18.6`) et labels des gabarits relus dans les exemples 1, 4 et 8 ;
le Role `deployer` de l'exemple 7 donne bien l'écriture des `configmaps` de `boutique`.
Les expressions CEL n'ont pas pu être exécutées ici (pas d'apiserver) : leur syntaxe suit
les exemples de la doc, et la vérification de type d'un apiserver ne change pas le
comportement de la politique (citation ci-dessous).

```yaml
note: Kubernetes/exemples/11-politique-admission.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "VAP : alternative déclarative aux webhooks, dans l'apiserver"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Validating admission policies offer a declarative, in-process alternative to validating admission webhooks."
  - affirmation: "règles en CEL"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Validating admission policies use the Common Expression Language (CEL) to declare the validation rules of a policy."
  - affirmation: "paramètres séparés de la logique"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Parameter resources allow a policy configuration to be separate from its definition."
  - affirmation: "ConfigMap comme paramètre"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Note that the native types such like `ConfigMap` could also be used as parameter reference."
  - affirmation: "params dans les expressions"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Parameter resource referred to by the policy binding being evaluated."
  - affirmation: "contrôle params != null recommandé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "we recommend to add a param check in"
  - affirmation: "paramRef.namespace : recherche limitée à ce namespace"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "If you specify a `namespace` for the binding's `paramRef`, the control plane only searches for parameters in that namespace."
  - affirmation: "parameterNotFoundAction Deny : failurePolicy, Fail = refus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "If set to `Deny`, and no parameters are found, the binding enforces the `failurePolicy` of the policy. If the `failurePolicy` is `Fail`, the request is rejected."
  - affirmation: "parameterNotFoundAction Allow : validation réussie"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "If set to `Allow`, and no parameters are found, the binding treats the absence of parameters as a successful validation"
  - affirmation: "failurePolicy Fail : erreur = refus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Fail` means that an error calling the ValidatingAdmissionPolicy causes the admission to fail and the API request to be rejected."
  - affirmation: "failurePolicy Ignore : erreur ignorée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Ignore` means that an error calling the ValidatingAdmissionPolicy is ignored and the API request is allowed to continue."
  - affirmation: "erreurs prises en compte seulement avec Fail"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Failures defined by the `failurePolicy` are enforced according to these actions only if the `failurePolicy` is set to `Fail` (or not specified), otherwise the failures are ignored."
  - affirmation: "Warn : avertissement au client"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Warn`: Validation failure is reported to the request client"
  - affirmation: "Audit : journal d'audit"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Audit`: Validation failure is included in the audit event for the API request."
  - affirmation: "Deny et Warn incompatibles"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Deny` and `Warn` may not be used together"
  - affirmation: "messageExpression"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "to composite a message with `spec.validations[i].messageExpression`."
  - affirmation: "reason Forbidden"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "The currently supported reasons are: `Unauthorized`, `Forbidden`, `Invalid`, `RequestEntityTooLarge`."
  - affirmation: "variables évaluées une seule fois"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "A variable is lazily evaluated when it is first referred."
  - affirmation: "résultat des variables mémorisé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Both the result and potential error are memorized and count only once towards the runtime cost."
  - affirmation: "format du message de refus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "is forbidden: ValidatingAdmissionPolicy 'deploy-replica-policy.example.com' with binding 'demo-binding-test.example.com' denied request:"
  - affirmation: "politiques et bindings non protégeables par une politique"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "you can't create a ValidatingAdmissionPolicy that prevents changes to ValidatingAdmissionPolicyBindings."
  - affirmation: "la vérification de type ne change pas le comportement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Type Checking does not affect the policy behavior in any way."
  - affirmation: "exemple officiel : images filtrées puis startsWith"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/examples/access/image-matches-namespace-environment.policy.yaml
    citation: "variables.containersToCheck.all(c, c.image.startsWith(variables.environment + '.'))"
  - affirmation: "exemple officiel : liste des conteneurs du gabarit"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/examples/access/image-matches-namespace-environment.policy.yaml
    citation: "expression: \"object.spec.template.spec.containers\""
  - affirmation: "split et join (bibliothèque strings étendue)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/cel.md
    citation: "<code>upperAscii</code>, <code>replace</code>, <code>split</code>, <code>join</code>, <code>substring</code>,"
  - affirmation: "has() teste la présence d'un champ"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/cel.md
    citation: "The `has()` macro in CEL may be used in CEL expressions to check whether a field"
  - affirmation: "label kubernetes.io/metadata.name posé sur chaque namespace"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: "`kubernetes.io/metadata.name` on all namespaces."
  - affirmation: "l'admission n'agit que sur les requêtes, avant enregistrement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "An admission controller is a piece of code that intercepts requests to the Kubernetes API server prior to persistence of the resource"
  - affirmation: "Pod Security : warn/audit sur les workloads, enforce sur les Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-admission.md
    citation: "both the audit and warning modes are applied to the workload resources. However, enforce mode is **not** applied to workload resources, only to the resulting pod objects."
  - affirmation: "dry-run : admission exécutée, rien d'enregistré"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/api-concepts.md
    citation: "are run, validating admission controllers check the request post-mutation"
  - affirmation: "dry-run : pas de persistance"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/api-concepts.md
    citation: "The changes are not persisted to the underlying storage"
  - affirmation: "Deployment : condition ReplicaFailure FailedCreate"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "ReplicaFailure  True    FailedCreate"
  - affirmation: "message : Error creating pods forbidden"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "message: 'Error creating: pods \"nginx-deployment-4262182780-\" is forbidden: exceeded quota:"
  - affirmation: "pods/* = sous-ressources des Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "`\"pods/*\"` matches all subresources of pods."
  - affirmation: "conteneurs éphémères par un handler dédié"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/ephemeral-containers.md
    citation: "Ephemeral containers are created using a special `ephemeralcontainers` handler in the API rather than by adding them directly to `pod.spec`"
  - affirmation: "images et labels du fil rouge, droits de la CI sur les ConfigMaps"
    source: Kubernetes/exemples/07-rbac.md
    manuel: "relu dans les exemples 1, 4, 7 et 8 du vault"
  - affirmation: "les conteneurs ajoutés par un webhook sont jugés aussi : la validation passe après la mutation"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "The admission control process proceeds in two phases. In the first phase, mutating admission controllers are run. In the second phase, validating admission controllers are run."
  - affirmation: "l'init container injecté par Dynatrace a l'image de l'opérateur, sur public.ecr.aws"
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/_helpers.tpl
    citation: '{{- printf "%s:v%s" "public.ecr.aws/dynatrace/dynatrace-operator" .Chart.AppVersion }}'
```
