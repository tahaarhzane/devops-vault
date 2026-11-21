# Vérification — Concepts transverses/ingress-gateway-api.md

Double vérification de [ingress-gateway-api.md](../../Concepts transverses/ingress-gateway-api.md).

Re-vérification C2 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- Gateway API **v1.6** (30 juin 2026) ajoutée : TCPRoute et UDPRoute passent au canal Standard et en `v1` ; les nouvelles ressources expérimentales vivent dans `gateway.networking.x-k8s.io`, avec un préfixe `X` ;
- AKS : le mode Gateway API du module application routing n'est plus « annoncé en preview » : successeur du module NGINX, par défaut sur les nouveaux clusters AKS Automatic depuis 1.36.

```yaml
note: Concepts transverses/ingress-gateway-api.md
verifie_le: 2026-11-03
verifications:
  - affirmation: Ingress figée ; Gateway recommandée
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: The Ingress API has been frozen.
  - affirmation: 'Ingress : sans contrôleur, rien'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress-controllers.md
    citation: In order for an [Ingress](/docs/concepts/services-networking/ingress/) to work in your cluster,
  - affirmation: classe par défaut si ingressClassName omis
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: If the `ingressClassName` is omitted, a [default Ingress class](#default-ingress-class)
  - affirmation: jokers d'hôte
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: Hosts can be precise matches (for example “`foo.bar.com`”) or a wildcard (for
  - affirmation: pathType obligatoire, Prefix par segment
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: '`/foo/bar` matches `/foo/bar/baz`, but does not match `/foo/barbaz`'
  - affirmation: chemin le plus long, puis Exact avant Prefix
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: cases precedence will be given first to the longest matching path.
  - affirmation: annotation kubernetes.io/ingress.class dépréciée
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/ingress.md
    citation: '`kubernetes.io/ingress.class` annotation'
  - affirmation: 'Gateway API : CRD installées à part'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/gateway.md
    citation: the Gateway API CRDs or follow the installation instructions of your selected implementation.
  - affirmation: Gateway API v1.0 GA en octobre 2023
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/gateway-api-ga/index.md
    citation: 'date: 2023-10-31T10:00:00-08:00'
  - affirmation: v1.5 publiée le 27 février 2026
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-5/index.md
    citation: Released on February 27, 2026, version 1.5 is our biggest release yet
  - affirmation: 'v1.5 : release train'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-5/index.md
    citation: As of Gateway API v1.5, the project has moved to a release train model
  - affirmation: TLSRoute Standard en v1.5
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-5/index.md
    citation: The [TLSRoute resource](https://gateway-api.sigs.k8s.io/api-types/tlsroute/) allows you to route requests by matching the Server Name Indication (SNI)
  - affirmation: v1.6 publiée le 30 juin 2026
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-6-release/index.md
    citation: which was released on June 30th of this year!
  - affirmation: TCPRoute et UDPRoute Standard et v1 en v1.6
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-6-release/index.md
    citation: With this release, both have graduated from the Experimental channel to Standard, and moved to the `v1` API version.
  - affirmation: 'ressources expérimentales : groupe gateway.networking.x-k8s.io, préfixe X'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2026/gateway-api-v1-6-release/index.md
    citation: and the names of their API types get an `X` prefix - for example XBackend and XMesh.
  - affirmation: GRPCRoute GA en v1.1
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2024/gateway-api-v1-1/index.md
    citation: 'title: "Gateway API v1.1: Service mesh, GRPCRoute, and a whole lot more"'
  - affirmation: 'allowedRoutes : Same, All, Selector'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: NamespacesFromSame FromNamespaces = "Same"
  - affirmation: ReferenceGrant pour un certificat dans un autre namespace
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: // is a ReferenceGrant in the target namespace that allows the certificate
  - affirmation: filtre RequestRedirect
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/httproute_types.go
    citation: HTTPRouteFilterRequestRedirect HTTPRouteFilterType = "RequestRedirect"
  - affirmation: conditions Accepted, ResolvedRefs
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/shared_types.go
    citation: RouteConditionResolvedRefs RouteConditionType = "ResolvedRefs"
  - affirmation: raison RefNotPermitted
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/gateway_types.go
    citation: '"RefNotPermitted" reason.'
  - affirmation: BackendTLSPolicy en v1
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/apis/v1/backendtlspolicy_types.go
    citation: BackendTLSPolicy
  - affirmation: ingress-nginx retiré en mars 2026
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2025/ingress-nginx-retirement.md
    citation: In March 2026, Ingress NGINX maintenance will be halted
  - affirmation: 'AKS : NGINX géré, correctifs critiques jusqu''en novembre 2026'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/includes/ingress-nginx-retirement.md
    citation: Microsoft will provide official support for critical security patches for application routing add-on NGINX Ingress resources through **November 2026**.
  - affirmation: 'AKS : mode Gateway API basé sur Istio, classe approuting-istio'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: '| Gateway Class name | `approuting-istio` | `istio` |'
  - affirmation: 'AKS Automatic 1.36 : Gateway API par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: Starting with AKS version 1.36, new AKS Automatic clusters use Kubernetes Gateway API via the application routing add-on by default.
  - affirmation: 'Application Gateway for Containers : Ingress et Gateway API'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/includes/ingress-nginx-retirement.md
    citation: '[Application Gateway for Containers](/azure/application-gateway/for-containers/overview), which supports both Ingress API and Gateway API.'
  - affirmation: 'OpenShift : Ingress converti en Route automatiquement'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/main/modules/nw-ingress-creating-a-route-via-an-ingress.adoc
    citation: automatically manages the lifecycle of the corresponding route objects
  - affirmation: 'Route : terminaisons edge, passthrough, reencrypt'
    source: https://raw.githubusercontent.com/openshift/api/master/route/v1/types.go
    citation: TLSTerminationEdge TLSTerminationType = "edge"
  - affirmation: 'Route : passthrough'
    source: https://raw.githubusercontent.com/openshift/api/master/route/v1/types.go
    citation: TLSTerminationPassthrough TLSTerminationType = "passthrough"
  - affirmation: 'Route : alternateBackends (canary)'
    source: https://raw.githubusercontent.com/openshift/api/master/route/v1/types.go
    citation: // alternateBackends allows up to 3 additional backends to be assigned to the route.
  - affirmation: 'OpenShift : sharding des contrôleurs Ingress'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/main/modules/nw-ingress-sharding.adoc
    citation: = Ingress Controller sharding
  - affirmation: 'externalTrafficPolicy : Local garde l''IP source'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: '### External traffic policy'
  - affirmation: 'ingress2gateway : conversion à relire'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/blog/_posts/2023/introducing-ingress2gateway/index.md
    citation: Review the converted Gateway API resources, validate them, and then apply them to your cluster.
```
