# Vérification — Concepts transverses/service-mesh.md

Double vérification de [service-mesh.md](../../Concepts transverses/service-mesh.md).

Nouvelle note C4. Sources : doc Istio (istio.io, dépôt GitHub), Linkerd (dépôt du site), Gateway API (GAMMA), doc AKS.

Points ajustés pendant la vérification :
- `parentRefs` d'une route de mesh : `group: core`, comme dans l'exemple de la doc GAMMA ;
- règle de port d'une AuthorizationPolicy : forme `ports: ["5432"]` vérifiée dans un exemple de la doc Istio.

```yaml
note: Concepts transverses/service-mesh.md
verifie_le: 2026-11-03
verifications:
  - affirmation: plan de données (proxys) et plan de contrôle
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: The {{< gloss >}}control plane{{< /gloss >}} manages and configures the proxies in the data plane.
  - affirmation: certificat X.509 de courte durée encodant le ServiceAccount (SPIFFE)
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: Istio issues a short-lived X.509 certificate that encodes the pod's service account identity.
  - affirmation: 'autorisation L4 : A peut appeler B'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: A can accept inbound calls from only "10.2.0.0/16";
  - affirmation: 'autorisation L7 : GET /foo avec jeton'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: A can GET /foo on B only with valid end-user credentials containing the READ scope.
  - affirmation: L7 coûte nettement plus que L4
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: The overhead for processing protocols at Layer 7 is substantially higher than processing network packets at Layer 4.
  - affirmation: 'PeerAuthentication : PERMISSIVE, STRICT, DISABLE'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/concepts/security/index.md
    citation: '- STRICT: Workloads only accept mutual TLS traffic.'
  - affirmation: 'PERMISSIVE : migration'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/concepts/security/index.md
    citation: '- PERMISSIVE: Workloads accept both mutual TLS and plain text traffic.'
  - affirmation: 'mode non défini : PERMISSIVE par défaut'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/concepts/security/index.md
    citation: 'Mesh-wide

  peer authentication policies with an unset mode use the `PERMISSIVE` mode by'
  - affirmation: 'AuthorizationPolicy : principals cluster.local/ns/<ns>/sa/<sa>'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/concepts/security/index.md
    citation: 'principals: ["cluster.local/ns/default/sa/curl"]'
  - affirmation: règle sur un port
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/concepts/security/index.md
    citation: 'ports: ["27017"]'
  - affirmation: deux modes au choix par namespace ou workload
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: You can opt certain namespaces or workloads into each mode.
  - affirmation: 'sidecar : un Envoy par Pod, L4 et L7'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: '* **sidecar mode**, which deploys an Envoy proxy along with each pod that you start in your cluster'
  - affirmation: 'ambient : proxy L4 par nœud, Envoy L7 optionnel par namespace'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: '* **ambient mode**, which uses a per-node Layer 4 proxy, and optionally a per-namespace Envoy proxy for Layer 7 features.'
  - affirmation: 'ztunnel : écrit en Rust'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/ambient/overview/index.md
    citation: The ztunnel proxy is written in Rust
  - affirmation: ambient GA en 1.24
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/news/releases/1.24.x/announcing-1.24/_index.md
    citation: '### Ambient mode is generally available'
  - affirmation: 'ajout au mesh : redémarrage (sidecar) ou non (ambient)'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: Label a namespace - no pod restart required
  - affirmation: 'label istio.io/dataplane-mode: ambient'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/ambient/usage/waypoint/index.md
    citation: 'confirm the namespace is labeled with `istio.io/dataplane-mode: ambient`'
  - affirmation: latences moyennes p90/p99
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: 0.63ms-0.88ms
  - affirmation: latence ambient
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: 'Ambient: 0.16ms-0.20ms<br />Waypoint: 0.40ms-0.50ms'
  - affirmation: 'Jobs : compliqué avec sidecar'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: Complicated by long life of sidecar
  - affirmation: 'sécurité : clés par workload / par nœud'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: 'Strong: each node agent has only the keys for workloads on that node'
  - affirmation: EnvoyFilter non supporté en ambient ; WebAssembly via waypoint
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: The EnvoyFilter API is not supported.
  - affirmation: 'support : sidecar multi-cluster, ambient mono-cluster'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    citation: Stable, only single-cluster
  - affirmation: 'Istio 1.27 : sidecars natifs par défaut'
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/news/releases/1.27.x/announcing-1.27/change-notes/index.md
    citation: '- **Promoted** the environment variable `ENABLE_NATIVE_SIDECARS` to default to `true`.'
  - affirmation: 'Linkerd : micro-proxys Rust'
    source: https://raw.githubusercontent.com/linkerd/website/main/linkerd.io/content/2-edge/overview/_index.md
    citation: micro-proxies are written in [Rust](https://www.rust-lang.org/) and specialized
  - affirmation: 'Linkerd : mTLS automatique'
    source: https://raw.githubusercontent.com/linkerd/website/main/linkerd.io/content/2-edge/features/automatic-mtls.md
    citation: Linkerd automatically enables mutual Transport Layer Security (TLS) for all
  - affirmation: 'Linkerd : annotation linkerd.io/inject: enabled'
    source: https://raw.githubusercontent.com/linkerd/website/main/linkerd.io/content/2-edge/features/proxy-injection.md
    citation: '`linkerd.io/inject: enabled` annotation is present on a namespace or any'
  - affirmation: 'Linkerd : types Gateway API'
    source: https://raw.githubusercontent.com/linkerd/website/main/linkerd.io/content/2-edge/features/gateway-api.md
    citation: Linkerd uses Gateway API resource types to configure certain features.
  - affirmation: 'GAMMA : Gateway API pour le mesh'
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/site/content/en/docs/mesh/gamma.md
    citation: 'title: "The GAMMA Initiative (Gateway API for Service Mesh)"'
  - affirmation: route liée à un Service (parentRefs kind Service, group core)
    source: https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/main/site/content/en/docs/mesh/mesh-overview.md
    citation: "    - name: smiley\n      kind: Service\n      group: core\n      port: 80"
  - affirmation: 'AKS : module Istio supporté'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-about.md
    citation: Official Azure support provided for the add-on.
  - affirmation: 'AKS : pas d''ambient'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-about.md
    citation: The add-on doesn't yet support the sidecar-less Ambient mode.
  - affirmation: 'AKS : pas de multi-cluster'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-about.md
    citation: The add-on doesn't yet support multi-cluster deployments.
  - affirmation: 'AKS : EnvoyFilter hors support'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-about.md
    citation: While the add-on allows the use of `EnvoyFilter`'s
  - affirmation: 'AKS : montée mineure par révision canary'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-upgrade.md
    citation: Istio add-on allows upgrading the minor revision using [canary upgrade process][istio-canary-upstream].
  - affirmation: 'AKS : pas de montée automatique, peut bloquer celle du cluster'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/istio-upgrade.md
    citation: The service mesh add-on doesn't support automatic upgrades.
  - affirmation: 'module application routing : plan de contrôle Istio, sans sidecars'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/app-routing-gateway-api.md
    citation: The application routing add-on Kubernetes Gateway API implementation deploys an Istio control plane to manage infrastructure for Kubernetes Gateway API resources.
  - affirmation: quand s'en passer ; STRICT casse les clients hors mesh
    source: https://raw.githubusercontent.com/istio/istio.io/master/content/en/docs/overview/dataplane-modes/index.md
    manuel: raisonnement de la note, tiré des définitions de STRICT et des coûts décrits par Istio
```
