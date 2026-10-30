# Vérification — Kubernetes/admission-politiques.md

Double vérification de [admission-politiques.md](../../Kubernetes/admission-politiques.md).

Corrections apportées pendant la vérification :
- raison de l'interdiction `Deny` + `Warn` réécrite d'après la doc (double affichage du refus) ;
- `sideEffects` « obligatoire » remplacé par « à déclarer » : non confirmé tel quel ;
- « CEL dans Kyverno » et « Rego » pour Gatekeeper retirés : absents des sources lues ;
- vérification de signatures « via extension » pour Gatekeeper retirée : non confirmée ;
- piège Pod / Deployment réécrit d'après le comportement documenté de Pod Security ;
- MutatingAdmissionPolicy : « remplace les webhooks » adouci en « alternative ».

```yaml
note: Kubernetes/admission-politiques.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "admission après authentification et autorisation, avant persistance"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "An admission controller is a piece of code that intercepts requests to the Kubernetes API server prior to persistence of the resource, but after the request is authenticated and authorized."
  - affirmation: "les lectures ne passent pas par l'admission"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "Admission controllers do _not_ (and cannot) block requests to read (**get**, **watch** or **list**) objects, because reads bypass the admission control layer."
  - affirmation: "verbes personnalisés comme connect"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "Admission controllers can also block custom verbs, such as a request to connect to a pod via an API server proxy."
  - affirmation: "deux phases : mutating puis validating"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "In the first phase, mutating admission controllers are run. In the second phase, validating admission controllers are run."
  - affirmation: "un seul refus rejette la requête"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "If any of the controllers in either phase reject the request, the entire request is rejected immediately and an error is returned to the end-user."
  - affirmation: "contrôleurs compilés, configurés par l'administrateur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "are compiled into the `kube-apiserver` binary, and may only be configured by the cluster administrator."
  - affirmation: "liste des contrôleurs actifs par défaut (dont les 4 points d'extension)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "LimitRanger, MutatingAdmissionPolicy, MutatingAdmissionWebhook, NamespaceLifecycle, PersistentVolumeClaimResize, PodSecurity, Priority, ResourceQuota, RuntimeClass, ServiceAccount"
  - affirmation: "NamespaceLifecycle : namespaces en suppression ou inexistants, namespaces réservés"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "This admission controller enforces that a `Namespace` that is undergoing termination cannot have new objects created in it, and ensures that requests in a non-existent `Namespace` are rejected."
  - affirmation: "ServiceAccount : mutating et validating"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "This admission controller implements automation for [serviceAccounts](/docs/tasks/configure-pod-container/configure-service-account/)."
  - affirmation: "DefaultStorageClass : ajoute la classe par défaut aux PVC"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "This admission controller observes creation of `PersistentVolumeClaim` objects that do not request any specific storage class and automatically adds a default storage class to them."
  - affirmation: "LimitRanger et ResourceQuota appliquent leurs objets"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "any of the constraints enumerated in the `ResourceQuota` object in a `Namespace`."
  - affirmation: "PodSecurity applique les Pod Security Standards"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "The PodSecurity admission controller checks new Pods before they are admitted"
  - affirmation: "points d'extension : webhooks et politiques sans appel HTTP"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: "MutatingAdmissionPolicy and ValidatingAdmissionPolicy provides a way to embed declarative mutation/validation code within the API, without relying on any external HTTP callouts."
  - affirmation: "ValidatingAdmissionPolicy stable en 1.30"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/ValidatingAdmissionPolicy.md
    citation: "- stage: stable defaultValue: true fromVersion: \"1.30\""
  - affirmation: "MutatingAdmissionPolicy stable en 1.36"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/MutatingAdmissionPolicy.md
    citation: "- stage: stable defaultValue: true fromVersion: \"1.36\""
  - affirmation: "VAP : CEL, en processus, alternative aux webhooks"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "Validating admission policies offer a declarative, in-process alternative to validating admission webhooks."
  - affirmation: "trois objets : politique, paramètres, binding"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "A `ValidatingAdmissionPolicyBinding` links the above resources together and provides scoping."
  - affirmation: "politique + binding au minimum"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "At least a `ValidatingAdmissionPolicy` and a corresponding  `ValidatingAdmissionPolicyBinding` must be defined for a policy to have an effect."
  - affirmation: "validationActions Deny, Warn, Audit"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "- `Deny`: Validation failure results in a denied request."
  - affirmation: "Audit : échec noté dans l'événement d'audit"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "- `Audit`: Validation failure is included in the audit event for the API request."
  - affirmation: "Deny et Warn incompatibles (double affichage)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "`Deny` and `Warn` may not be used together since this combination needlessly duplicates the validation failure both in the API response body and the HTTP warning headers."
  - affirmation: "[Warn, Audit] possible"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "validationActions: [Warn, Audit]"
  - affirmation: "paramKind optionnel"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/validating-admission-policy.md
    citation: "If a `ValidatingAdmissionPolicy` does not need to be configured via parameters, simply leave `spec.paramKind` in  `ValidatingAdmissionPolicy` not specified."
  - affirmation: "webhook : délai par défaut 10 s"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "Default timeout for a webhook call is 10 seconds,"
  - affirmation: "webhook : failurePolicy Fail par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "failurePolicy: 'Fail' # Fail-closed (the default)"
  - affirmation: "webhook : Ignore laisse passer"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "failurePolicy: 'Ignore' # Fail-open (optional)"
  - affirmation: "webhook : sideEffects"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "Webhooks indicate whether they have side effects using the `sideEffects` field in the webhook configuration:"
  - affirmation: "reinvocationPolicy Never par défaut, IfNeeded"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "`reinvocationPolicy` may be set to `Never` or `IfNeeded`. It defaults to `Never`."
  - affirmation: "ne pas intercepter kube-system"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/admission-webhooks-good-practices.md
    citation: "Avoid matching objects in the `kube-system` namespace."
  - affirmation: "un webhook peut bloquer le redémarrage de ses propres Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/admission-webhooks-good-practices.md
    citation: "A webhook running inside the cluster might cause deadlocks for its own deployment if it is configured to intercept resources required to start its own Pods."
  - affirmation: "ordre des webhooks mutating non garanti"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/cluster-administration/admission-webhooks-good-practices.md
    citation: "Mutating admission webhooks don't run in a consistent order."
  - affirmation: "les webhooks ajoutent de la latence ; délai court"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md
    citation: "it is encouraged to use a short timeout for webhooks."
  - affirmation: "Pod Security : enforce sur les Pods seulement, warn/audit aussi sur les workloads"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-admission.md
    citation: "both the audit and warning modes are applied to the workload resources. However, enforce mode is **not** applied to workload resources, only to the resulting pod objects."
  - affirmation: "Kyverno : valider, modifier, générer, nettoyer ; analyses en arrière-plan"
    source: https://raw.githubusercontent.com/kyverno/kyverno/main/README.md
    citation: "- Validate, mutate, generate, and clean up resources using Kubernetes admission controls and background scans."
  - affirmation: "Kyverno : signatures d'images"
    source: https://raw.githubusercontent.com/kyverno/kyverno/main/README.md
    citation: "- Validate container image sources and signatures"
  - affirmation: "Gatekeeper : ConstraintTemplate, mutation, audit"
    source: https://raw.githubusercontent.com/open-policy-agent/gatekeeper/master/README.md
    citation: "* Native Kubernetes CRDs for extending the policy library (aka \"constraint templates\")"
  - affirmation: "Gatekeeper : audit"
    source: https://raw.githubusercontent.com/open-policy-agent/gatekeeper/master/README.md
    citation: "* Audit functionality"
  - affirmation: "Gatekeeper : mutation"
    source: https://raw.githubusercontent.com/open-policy-agent/gatekeeper/master/README.md
    citation: "Native Kubernetes CRDs for [mutation](https://open-policy-agent.github.io/gatekeeper/website/docs/mutation/) support"
  - affirmation: "Azure Policy AKS : audit puis deny"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-azure-policy.md
    citation: "update the **Effect** from `audit` to `deny` to block new deployments that violate the baseline initiative."
  - affirmation: "Azure Policy AKS : refus visibles comme denied by azurepolicy-…"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-azure-policy.md
    citation: "Error from server ([denied by azurepolicy-container-no-privilege-"
  - affirmation: "Azure Policy AKS s'appuie sur Gatekeeper"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-azure-policy.md
    citation: "Verify that the Gatekeeper constraint templates were installed successfully."
```
