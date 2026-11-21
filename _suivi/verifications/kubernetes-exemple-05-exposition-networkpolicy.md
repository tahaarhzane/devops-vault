# Vérification — Kubernetes/exemples/05-exposition-networkpolicy.md

Double vérification de [05-exposition-networkpolicy.md](../../Kubernetes/exemples/05-exposition-networkpolicy.md).

Re-vérification (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- AKS : le mode Gateway API du module application routing n'est plus « annoncé, en preview » ; la doc actuelle en fait le successeur du module NGINX (classe `approuting-istio`) et le défaut des nouveaux clusters AKS Automatic depuis 1.36 ;
- moteur de NetworkPolicy AKS : il ne se choisit pas seulement à la création (Calico et Azure NPM s'ajoutent par `az aks update`) ; Azure NPM ajouté, avec sa fin de support Linux (30 septembre 2028), et Cilium donné comme recommandé ;
- encadré « le contrôleur joint directement les Pods » : non sourcé, remplacé par ce que dit la doc (une NetworkPolicy ne vise pas un Service par son nom) ;
- commentaire DNS TCP « réponses volumineuses » remplacé par un fait vérifiable (Service kube-dns en 53/UDP et 53/TCP) ;
- types propres aux moteurs : « refus et règles à l'échelle du cluster » non sourcés, remplacés par FQDN et niveau 7 (Cilium sur AKS) et les politiques par défaut des projets tiers ;
- délai dépassé au test : présenté comme le comportement de la plupart des moteurs, pas comme une règle ;
- cert-manager : nom de l'option qui active la Gateway API ajouté ; Traefik présenté comme listé par la doc Kubernetes.

```yaml
note: Kubernetes/exemples/05-exposition-networkpolicy.md
verifie_le: 2026-11-03
verifications:
  - affirmation: par défaut, un Pod n'est pas isolé en sortie
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: By default, a pod is non-isolated for egress; all outbound connections are allowed.
  - affirmation: 'LoadBalancer AKS : Azure Load Balancer et IP externe'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-services.md
    citation: '`LoadBalancer` creates an Azure load balancer resource, configures an external IP address, and connects the requested pods to the load balancer backend pool.'
  - affirmation: 'ingress-nginx : maintenance arrêtée en mars 2026, plus aucun correctif'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2025/ingress-nginx-retirement.md
    citation: Best-effort maintenance will continue until March 2026. Afterward, there will be no further releases, no bugfixes, and no updates to resolve any security vulnerabilities that may be discovered.
  - affirmation: 'déploiements existants : continuent de tourner'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2025/ingress-nginx-retirement.md
    citation: Existing deployments of Ingress NGINX will continue to function and installation artifacts will remain available.
  - affirmation: Ingress figée, Gateway recommandée
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: The Kubernetes project recommends using [Gateway](https://gateway-api.sigs.k8s.io/) instead of [Ingress](/docs/concepts/services-networking/ingress/). The Ingress API has been frozen.
  - affirmation: Ingress GA, pas de retrait prévu
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: The Kubernetes project has no plans to remove Ingress from Kubernetes.
  - affirmation: 'AKS : NGINX du module application routing, correctifs critiques jusqu''en novembre 2026'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/includes/ingress-nginx-retirement.md
    citation: Microsoft will provide official support for critical security patches for application routing add-on NGINX Ingress resources through **November 2026**.
  - affirmation: 'AKS : mode Gateway API du module, basé sur Istio'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: The application routing add-on Kubernetes Gateway API implementation deploys an Istio control plane to manage infrastructure for Kubernetes Gateway API resources.
  - affirmation: classe approuting-istio
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: '| Gateway Class name | `approuting-istio` | `istio` |'
  - affirmation: défaut des nouveaux clusters AKS Automatic depuis 1.36
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: Starting with AKS version 1.36, new AKS Automatic clusters use Kubernetes Gateway API via the application routing add-on by default.
  - affirmation: networking.k8s.io/v1 seule servie depuis 1.22
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: The **extensions/v1beta1** and **networking.k8s.io/v1beta1** API versions of Ingress is no longer served as of v1.22.
  - affirmation: 'Ingress : Service dans le même namespace'
    source: https://raw.githubusercontent.com/kubernetes/api/master/networking/v1/types.go
    citation: "// name is the referenced service. The service must exist in\n\t// the same namespace as the Ingress object."
  - affirmation: cert-manager crée le Certificate (nom = secretName) dans le namespace de l'Ingress
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/ingress.md
    citation: it will ensure a `Certificate` resource with the name provided in the `tls.secretName` field and configured as described on the `Ingress` exists in the `Ingress`'s namespace.
  - affirmation: annotation cert-manager.io/cluster-issuer
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/ingress.md
    citation: '- `cert-manager.io/cluster-issuer`: the name of a `cert-manager.io` `ClusterIssuer`'
  - affirmation: 'Traefik : contrôleur listé par la doc'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress-controllers.md
    citation: The [Traefik Kubernetes Ingress provider](https://doc.traefik.io/traefik/providers/kubernetes-ingress/) is an
  - affirmation: 'secret TLS : clés tls.crt et tls.key, type kubernetes.io/tls'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: must contain keys named `tls.crt` and `tls.key` that contain the certificate
  - affirmation: routage des hôtes TLS par SNI
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: multiplexed on the same port according to the hostname specified through the SNI TLS extension
  - affirmation: pathType obligatoire
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: Paths that do not include an explicit `pathType` will fail validation.
  - affirmation: 'Prefix par segment : /foo/bar couvre /foo/bar/baz, pas /foo/barbaz'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: '`/foo/bar` matches `/foo/bar/baz`, but does not match `/foo/barbaz`'
  - affirmation: TLS terminé au point d'entrée, HTTP clair vers les Pods
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: assumes TLS termination at the ingress point (traffic to the Service and its Pods is in plaintext).
  - affirmation: 'NetworkPolicy : pas de ciblage de Service par nom'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Targeting of services by name (you can, however, target pods or namespaces by their
  - affirmation: 'Gateway API : ressources personnalisées, CRD installées à part ou avec l''implémentation'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/gateway.md
    citation: the Gateway API CRDs or follow the installation instructions of your selected implementation.
  - affirmation: 'implémentations : Istio, Cilium, Envoy Gateway, Traefik'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/conformance/list/implementations/envoy-gateway/details.yaml
    citation: 'fullName: Envoy Gateway'
  - affirmation: implémentation Traefik
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/conformance/list/implementations/traefik-traefik/details.yaml
    citation: 'fullName: Traefik Proxy'
  - affirmation: 'cert-manager : support Gateway API à activer'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: Since cert-manager 1.15, the Gateway API support is no longer gated behind a feature flag, but you still need to enable the Gateway API support.
  - affirmation: option config.gatewayAPI.enabled
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: --set config.gatewayAPI.enabled=true
  - affirmation: 'cert-manager : Secret dans le namespace de la Gateway'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: this mechanism can only be used to create Secrets in the same namespace as the Gateway
  - affirmation: 'allowedRoutes : Same et Selector'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: NamespacesFromSelector FromNamespaces = "Selector"
  - affirmation: label kubernetes.io/metadata.name posé sur tous les namespaces
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The Kubernetes control plane sets an immutable label `kubernetes.io/metadata.name` on all
  - affirmation: TLS Terminate
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: TLSModeTerminate TLSModeType = "Terminate"
  - affirmation: 'certificateRefs vers un autre namespace : invalide sans ReferenceGrant'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: "// References to a resource in different namespace are invalid UNLESS there\n\t// is a ReferenceGrant in the target namespace that allows the certificate\n\t// to be attached."
  - affirmation: filtre RequestRedirect standard ; 301 en support Core
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/httproute_types.go
    citation: '// Support: statusCode 301 and 302 are Core; all others are Extended.'
  - affirmation: 'backendRef : port obligatoire pour un Service, port du Service'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/object_reference_types.go
    citation: "// Port is required when the referent is a Kubernetes Service. In this\n\t// case, the port number is the service port number, not the target port."
  - affirmation: 'backendRef : port numérique'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/shared_types.go
    citation: type PortNumber = int32
  - affirmation: Gateway API v1.0 GA, octobre 2023
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/gateway-api-ga/index.md
    citation: 'date: 2023-10-31T10:00:00-08:00'
  - affirmation: 'v1.0 : APIs en GA'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/gateway-api-ga/index.md
    citation: Several key APIs are graduating to GA (generally available)
  - affirmation: conditions Accepted et ResolvedRefs
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/shared_types.go
    citation: RouteConditionAccepted RouteConditionType = "Accepted"
  - affirmation: condition ResolvedRefs
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/shared_types.go
    citation: RouteConditionResolvedRefs RouteConditionType = "ResolvedRefs"
  - affirmation: policies additives, ordre sans effet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Network policies do not conflict; they are additive.
  - affirmation: isolé en sortie dès qu'une policy Egress le sélectionne
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A pod is isolated for egress if there is any NetworkPolicy that both selects the pod and has "Egress" in its `policyTypes`
  - affirmation: default-deny en egress bloque aussi le DNS
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A default deny-all egress policy also blocks DNS traffic.
  - affirmation: namespaceSelector et podSelector dans le même élément = ET
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A single `to`/`from` entry that specifies both `namespaceSelector` and `podSelector` selects particular Pods within particular namespaces.
  - affirmation: deux éléments = OU
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: '*or* from any Pod in any namespace with the label'
  - affirmation: 'podSelector seul : même namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: '**podSelector**: This selects particular Pods in the same namespace as the NetworkPolicy which'
  - affirmation: label k8s-app=kube-dns des Pods CoreDNS
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/dns-debugging-resolution.md
    citation: kubectl get pods --namespace=kube-system -l k8s-app=kube-dns
  - affirmation: Service kube-dns en 53/UDP et 53/TCP
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/dns-debugging-resolution.md
    citation: 53/UDP,53/TCP
  - affirmation: port nommé du Pod accepté
    source: https://raw.githubusercontent.com/kubernetes/api/master/networking/v1/types.go
    citation: "This can either be a numerical or named\n\t// port on a pod."
  - affirmation: il faut l'egress de la source et l'ingress de la destination
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: For a connection from a source pod to a destination pod to be allowed, both the egress policy on the source pod and the ingress policy on the destination pod need to allow the connection.
  - affirmation: réponses implicitement autorisées
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Reply traffic for those allowed connections will also be implicitly allowed.
  - affirmation: trafic depuis le nœud du Pod toujours autorisé
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: traffic to and from the node where a Pod is running is always allowed,
  - affirmation: readiness /ready vérifie PostgreSQL (exemple 1)
    source: Kubernetes/exemples/01-deployment-annote.md
    manuel: 'relu dans l''exemple 1 : readinessProbe path /ready « vérifie aussi que PostgreSQL répond »'
  - affirmation: 'délai dépassé plutôt que refus : selon le moteur'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    manuel: comportement du moteur (paquet jeté) non décrit par la doc Kubernetes ; formulé avec « la plupart des moteurs » et donné comme attendu, à constater au test
  - affirmation: sorties de kubectl get (ingress, certificate, networkpolicy)
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    manuel: 'sorties d''exemple, colonnes relues : Ingress NAME CLASS HOSTS ADDRESS PORTS AGE ; Certificate READY SECRET AGE ; NetworkPolicy NAME POD-SELECTOR AGE'
  - affirmation: 'sans moteur : aucun effet'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Creating a NetworkPolicy resource without a controller that implements it will have no effect.
  - affirmation: 'AKS : moteurs Cilium, Azure NPM, Calico'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-network-policies.md
    citation: '- **Cilium** (for AKS clusters using [Azure CNI Powered by Cilium](./azure-cni-powered-by-cilium.md))'
  - affirmation: Cilium recommandé ; FQDN et niveau 7
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-network-policies.md
    citation: We recommend using Cilium, which provides robust support for Kubernetes-native policies, extended features such as [Layer 7 policy](./container-network-security-l7-policy-concepts.md) and [FQDN filtering](./container-network-security-fqdn-filtering-concepts.md)
  - affirmation: 'Azure NPM Linux : fin le 30 septembre 2028'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/includes/azure-network-policy-manager-linux-retirement.md
    citation: Starting on **September 30, 2028**, Azure Kubernetes Service (AKS) no longer supports Azure Network Policy Manager (NPM) on **Linux** nodes.
  - affirmation: NPM ou Calico sur un cluster existant par az aks update
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-network-policies.md
    citation: Update an existing cluster to install Azure NPM or Calico using the [`az aks update`][az-aks-update] command and specifying `azure` or `calico` for the `--network-policy` parameter.
  - affirmation: erreur de résolution PostgreSQL
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/interfaces/libpq/fe-connect.c
    citation: 'could not translate host name \"%s\" to address: %s'
  - affirmation: pas de refus explicite
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The ability to explicitly deny policies (currently the model for NetworkPolicies are deny by default, with only the ability to add allow rules).
  - affirmation: 'politiques par défaut pour tous les namespaces : projets tiers'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Default policies which are applied to all namespaces or pods (there are some third party Kubernetes distributions and projects which can do this).
  - affirmation: 'TLS : service mesh ou contrôleur Ingress'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Anything TLS related (use a service mesh or ingress controller for this).
  - affirmation: ingress2gateway convertit des Ingress en Gateway API
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/introducing-ingress2gateway/index.md
    citation: assists in the migration by converting your existing Ingress resources into Gateway API resources.
  - affirmation: relire les ressources converties
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/introducing-ingress2gateway/index.md
    citation: Review the converted Gateway API resources, validate them, and then apply them to your cluster.
```
