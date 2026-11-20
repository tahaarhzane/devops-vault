# Vérification — Kubernetes/services-reseau.md

Double vérification de [services-reseau.md](../../Kubernetes/services-reseau.md).

Re-vérification R2 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- IPVS présenté comme l'alternative performante : il est **déprécié depuis 1.35** (désactivé par défaut en 1.40, retiré en 1.43) ; nftables ajouté (successeur d'iptables, futur défaut) ;
- détail des probabilités 1/N des règles iptables : non sourcé, remplacé par « backend au hasard par connexion » ;
- API Endpoints dépréciée depuis 1.33 : diagnostic par `kubectl get endpointslices -l kubernetes.io/service-name=…`.

```yaml
note: Kubernetes/services-reseau.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'iptables : backend au hasard (ou affinité), DNAT'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: A backend is chosen (either based on session affinity or randomly) and packets are
  - affirmation: 'nftables : Linux, noyau 5.13+'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: 'This proxy mode is only available on Linux nodes, and requires kernel

  5.13 or later.'
  - affirmation: 'nftables : backend au hasard'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: 'installs nftables rules which, by default, select a backend Pod at

  random.'
  - affirmation: 'nftables : successeur, plus performant'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: 'The nftables API is the successor to the iptables API and is designed

  to provide better performance and scalability than iptables.'
  - affirmation: 'nftables : futur défaut'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: but a future version of Kubernetes will change the default to `nftables`.
  - affirmation: IPVS déprécié, désactivé en 1.40
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: '**The `ipvs` proxy mode is deprecated**. Support for `ipvs` mode will be disabled by default from Kubernetes v1.40'
  - affirmation: IPVS retiré en 1.43
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: '`ipvs` mode will be fully removed in Kubernetes v1.43.'
  - affirmation: 'IPVS : round-robin'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: '* `rr` (Round Robin): Traffic is equally distributed amongst the backing servers.'
  - affirmation: API Endpoints dépréciée depuis 1.33
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: '### Endpoints (deprecated) {#endpoints}


  {{< feature-state for_k8s_version="v1.33" state="deprecated" >}}'
  - affirmation: 'Endpoints : pas de double pile'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: '  - It does not support dual-stack clusters.'
  - affirmation: label kubernetes.io/service-name des EndpointSlices
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: reference on each EndpointSlice as well as a `kubernetes.io/service-name`
  - affirmation: 'NodePort : plage 30000-32767 par défaut'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: 'allocates a port from a range specified by `--service-node-port-range` flag (default: 30000-32767).'
  - affirmation: 'ExternalName : CNAME'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: DNS server to return a `CNAME` record with that external hostname value.
  - affirmation: 'Headless : pas de ClusterIP, pas de kube-proxy'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: For headless Services, a cluster IP is not allocated, kube-proxy does not handle
  - affirmation: 'DNS : <service>.<namespace>.svc.cluster.local'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: search <namespace>.svc.cluster.local svc.cluster.local cluster.local
  - affirmation: répartition par connexion (TCP) et non par requête
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    manuel: conséquence du choix d'un backend par connexion (DNAT au début de la connexion, citation iptables ci-dessus)
```
