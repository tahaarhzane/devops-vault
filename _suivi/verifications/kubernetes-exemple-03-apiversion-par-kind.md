# Vérification — Kubernetes/exemples/03-apiversion-par-kind.md

Re-vérification (ligne E3 de la feuille de route) de
[03-apiversion-par-kind.md](../../Kubernetes/exemples/03-apiversion-par-kind.md).

Corrections apportées :
- **API beta** : « plus activées par défaut depuis 1.24 » remplacé par la règle écrite dans
  la doc : désactivées par défaut, sauf les API beta apparues avant Kubernetes 1.22 ;
  ajout de la durée de vie limitée ;
- **GA** : formulation alignée sur la doc (disponible dans toutes les versions d'une même
  version majeure) ;
- **RuntimeClass** : gVisor retiré (non cité par les sources lues), Kata Containers gardé
  avec un lien vers securite-cluster.md ;
- tableau des retraits : ReplicaSet ajouté à `apps/v1beta1` (retiré en 1.16 d'après le guide) ;
- outils : périmètre de pluto et de kubent précisé d'après leurs README ; « les exemples 1
  et 2 passent kubeconform » remplacé par ce qui est réellement fait (validation par
  `check-manifests.py` contre les schémas que kubeconform utilise par défaut).

```yaml
note: Kubernetes/exemples/03-apiversion-par-kind.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "erreur no matches for kind"
    source: https://raw.githubusercontent.com/kubernetes/apimachinery/master/pkg/api/meta/errors.go
    citation: "return fmt.Sprintf(\"no matches for kind %q in version %q\", e.GroupKind.Kind, searchedVersions.List()[0])"
  - affirmation: "groupe core sans préfixe : apiVersion v1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "The core group is not specified as part of the `apiVersion` field, for example, `apiVersion: v1`."
  - affirmation: "alpha désactivée par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "Built-in alpha API versions are disabled by default and must be explicitly enabled in the `kube-apiserver` configuration to be used."
  - affirmation: "alpha retirée sans préavis"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "Support for an alpha API may be dropped at any time without notice."
  - affirmation: "beta désactivée par défaut, sauf avant 1.22"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "(**except** for beta versions of APIs introduced prior to Kubernetes 1.22, which were enabled by default)."
  - affirmation: "beta : durée de vie limitée"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "Built-in beta API versions have a maximum lifetime of 9 months or 3 minor releases (whichever is longer) from introduction"
  - affirmation: "GA disponible dans toute la version majeure"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/_index.md
    citation: "Stable API versions remain available for all future releases within a Kubernetes major version,"
  - affirmation: "une seule donnée, plusieurs versions servies"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/kubernetes-api.md
    citation: "API versions transparently: all the different versions are actually representations"
  - affirmation: "Deployment, DaemonSet, ReplicaSet extensions/v1beta1 retirés en 1.16"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **extensions/v1beta1**, **apps/v1beta1**, and **apps/v1beta2** API versions of Deployment are no longer served as of v1.16."
  - affirmation: "ReplicaSet : mêmes versions retirées en 1.16"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **extensions/v1beta1**, **apps/v1beta1**, and **apps/v1beta2** API versions of ReplicaSet are no longer served as of v1.16."
  - affirmation: "StatefulSet apps/v1beta1 et v1beta2 retirés en 1.16"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **apps/v1beta1** and **apps/v1beta2** API versions of StatefulSet are no longer served as of v1.16."
  - affirmation: "DaemonSet extensions/v1beta1 et apps/v1beta2 retirés en 1.16"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **extensions/v1beta1** and **apps/v1beta2** API versions of DaemonSet are no longer served as of v1.16."
  - affirmation: "NetworkPolicy extensions/v1beta1 retirée en 1.16"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **extensions/v1beta1** API version of NetworkPolicy is no longer served as of v1.16."
  - affirmation: "Ingress retiré en 1.22"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **extensions/v1beta1** and **networking.k8s.io/v1beta1** API versions of Ingress is no longer served as of v1.22."
  - affirmation: "CRD v1beta1 retirée en 1.22"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **apiextensions.k8s.io/v1beta1** API version of CustomResourceDefinition is no longer served as of v1.22."
  - affirmation: "RBAC v1beta1 retiré en 1.22"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "Role, and RoleBinding is no longer served as of v1.22."
  - affirmation: "webhooks d'admission v1beta1 retirés en 1.22"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "and ValidatingWebhookConfiguration is no longer served as of v1.22."
  - affirmation: "CronJob batch/v1beta1 retirée en 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **batch/v1beta1** API version of CronJob is no longer served as of v1.25."
  - affirmation: "PDB policy/v1beta1 retirée en 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **policy/v1beta1** API version of PodDisruptionBudget is no longer served as of v1.25."
  - affirmation: "PodSecurityPolicy retirée en 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "PodSecurityPolicy in the **policy/v1beta1** API version is no longer served as of v1.25,"
  - affirmation: "EndpointSlice v1beta1 retirée en 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **discovery.k8s.io/v1beta1** API version of EndpointSlice is no longer served as of v1.25."
  - affirmation: "HPA v2beta1 retirée en 1.25"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **autoscaling/v2beta1** API version of HorizontalPodAutoscaler is no longer served as of v1.25."
  - affirmation: "HPA v2beta2 retirée en 1.26"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "The **autoscaling/v2beta2** API version of HorizontalPodAutoscaler is no longer served as of v1.26."
  - affirmation: "Ingress v1 : service.name et service.port.number"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "Numeric backend `servicePort` fields are renamed to `service.port.number`"
  - affirmation: "Ingress v1 : pathType obligatoire"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "`pathType` is now required for each specified path."
  - affirmation: "CRD v1 : schéma structurel"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "and must be a [structural schema]"
  - affirmation: "PDB policy/v1 : selector vide = tous les Pods"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: "an empty `spec.selector` (`{}`) written to a `policy/v1` PodDisruptionBudget selects all"
  - affirmation: "Endpoints déprécié depuis 1.33"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "### Endpoints (deprecated) {#endpoints} {{< feature-state for_k8s_version=\"v1.33\" state=\"deprecated\" >}}"
  - affirmation: "HPA v2 : mémoire et métriques custom ; v1 plus limité"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: "the `autoscaling/v2` API version which includes support for scaling on memory and custom metrics."
  - affirmation: "behavior : API v2"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: "If you use the `v2` HorizontalPodAutoscaler API, you can use the `behavior` field"
  - affirmation: "Lease : élection de leader"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/leases.md
    citation: "which are used for system-critical capabilities such as node heartbeats and component-level leader election."
  - affirmation: "RuntimeClass : configuration du runtime"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/containers/runtime-class.md
    citation: "RuntimeClass is a feature for selecting the container runtime configuration."
  - affirmation: "Kata Containers comme runtime alternatif (AKS)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-pod-sandboxing.md
    citation: "Pod sandboxing on AKS uses Kata Containers to run each sandboxed pod in a lightweight virtual machine (VM) with its own guest kernel."
  - affirmation: "ValidatingAdmissionPolicy stable depuis 1.30"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/ValidatingAdmissionPolicy.md
    citation: "- stage: stable defaultValue: true fromVersion: \"1.30\""
  - affirmation: "ServiceMonitor : CRD de Prometheus Operator"
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/README.md
    citation: "* **`ServiceMonitor`**, which declaratively specifies how groups of Kubernetes services should be monitored."
  - affirmation: "monitoring.coreos.com/v1 stable"
    source: https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/README.md
    citation: "* `monitoring.coreos.com/v1`: **stable** CRDs and API"
  - affirmation: "Certificate cert-manager.io/v1"
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: "apiVersion: cert-manager.io/v1"
  - affirmation: "Gateway API : ressources custom, gateway.networking.k8s.io/v1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/gateway.md
    citation: "apiVersion: gateway.networking.k8s.io/v1"
  - affirmation: "VPA autoscaling.k8s.io/v1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/vertical-pod-autoscale.md
    citation: "apiVersion: autoscaling.k8s.io/v1"
  - affirmation: "kubectl api-resources --api-group"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_api-resources/_index.md
    citation: "kubectl api-resources --api-group=rbac.authorization.k8s.io"
  - affirmation: "kubectl api-versions : group/version"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_api-versions/_index.md
    citation: "Print the supported API versions on the server, in the form of \"group/version\"."
  - affirmation: "kubectl explain --api-version"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/kubectl/generated/kubectl_explain/_index.md
    citation: "kubectl explain deployments --api-version=apps/v1"
  - affirmation: "pluto : dépôts de code et Releases Helm"
    source: https://raw.githubusercontent.com/FairwindsOps/pluto/master/README.md
    citation: "in their code repositories and their helm releases."
  - affirmation: "kubent : objets du cluster (last-applied) et Releases Helm 3"
    source: https://raw.githubusercontent.com/doitintl/kube-no-trouble/master/README.md
    citation: "**Helm v3** - uses Helm manifests stored as Secrets or ConfigMaps directly in individual namespaces"
  - affirmation: "Helm : Capabilities.APIVersions.Has"
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/chart_template_guide/builtin_objects.md
    citation: "`Capabilities.APIVersions.Has $version` indicates whether a version (e.g.,"
  - affirmation: "kubeconform -kubernetes-version"
    source: https://raw.githubusercontent.com/yannh/kubeconform/master/Readme.md
    citation: "version of Kubernetes to validate against, e.g.: 1.18.0 (default \"master\")"
  - affirmation: "kubeconform : schémas yannh/kubernetes-json-schema par défaut"
    source: https://raw.githubusercontent.com/yannh/kubeconform/master/Readme.md
    citation: "uses by default a [self-updating fork](https://github.com/yannh/kubernetes-json-schema) of the schemas registry maintained"
```
