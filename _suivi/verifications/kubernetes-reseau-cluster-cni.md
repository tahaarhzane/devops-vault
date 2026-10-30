# Vérification — Kubernetes/reseau-cluster-cni.md

Double vérification de [reseau-cluster-cni.md](../../Kubernetes/reseau-cluster-cni.md).
Les faits AKS sont vérifiés sur les sources de learn.microsoft.com, publiées sur GitHub
(`MicrosoftDocs/azure-aks-docs`).

Corrections apportées pendant la vérification :
- « sans CNI, les nœuds restent NotReady » retiré : non confirmé par la doc ;
- IP de sortie en réseau plat : « celle du Pod » remplacé par « dépend de l'option », comme
  le dit la doc AKS ;
- libellé du schéma : le sous-réseau des nœuds 10.224.0.0/16 présenté comme un exemple, pas
  comme une valeur par défaut (non confirmé).

Découverte à reporter : le mode IPVS est déprécié depuis 1.35 ; `services-reseau.md` le
présente encore comme l'alternative performante (à corriger en R2).

```yaml
note: Kubernetes/reseau-cluster-cni.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "une IP unique par Pod dans le cluster"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/_index.md
    citation: "own unique cluster-wide IP address."
  - affirmation: "les conteneurs d'un Pod se parlent sur localhost"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/_index.md
    citation: "Processes running in different containers in the same pod can communicate with each other over `localhost`."
  - affirmation: "Pods joignables directement, sans NAT"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/_index.md
    citation: "Pods can communicate with each other directly, without the use of proxies or address translation (NAT)."
  - affirmation: "les agents du nœud joignent les Pods du nœud"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/_index.md
    citation: "Agents on a node (such as system daemons, or kubelet) can communicate with all pods on that node."
  - affirmation: "un proxy de Services programme le plan de données d'après Services et EndpointSlices"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/_index.md
    citation: "A service proxy implementation monitors the set of Service and EndpointSlice objects, and programs the data plane to route service traffic to its backends"
  - affirmation: "plugin CNI obligatoire pour le modèle réseau"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins.md
    citation: "A CNI plugin is required to implement the [Kubernetes network model](/docs/concepts/services-networking/#the-kubernetes-network-model)."
  - affirmation: "le runtime de conteneurs charge les plugins CNI"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins.md
    citation: "the Container Runtime must be configured to load the CNI plugins required to implement the Kubernetes network model."
  - affirmation: "iptables : mode par défaut, futur passage à nftables"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "but a future version of Kubernetes will change the default to `nftables`."
  - affirmation: "backend choisi au hasard, par connexion, par DNAT"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "When a client connects to the Service's virtual IP address the iptables rule kicks in. A backend is chosen (either based on session affinity or randomly)"
  - affirmation: "iptables : des dizaines de milliers de règles, mises à jour lentes"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "this means tens of thousands of iptables rules, and kube-proxy may take a long time to update the rules"
  - affirmation: "nftables stable depuis 1.33"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/NFTablesProxyMode.md
    citation: "- stage: stable defaultValue: true locked: true fromVersion: \"1.33\""
  - affirmation: "nftables : noyau 5.13 ou plus"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "This proxy mode is only available on Linux nodes, and requires kernel 5.13 or later."
  - affirmation: "nftables : successeur d'iptables, plus performant"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "The nftables API is the successor to the iptables API and is designed to provide better performance and scalability than iptables."
  - affirmation: "nftables : NodePort sur l'IP principale par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "so the `nftables` mode defaults to `--nodeport-addresses primary`"
  - affirmation: "ipvs déprécié en 1.35, désactivé en 1.40, retiré en 1.43"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "**The `ipvs` proxy mode is deprecated**. Support for `ipvs` mode will be disabled by default from Kubernetes v1.40"
  - affirmation: "ipvs retiré en 1.43"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "`ipvs` mode will be fully removed in Kubernetes v1.43."
  - affirmation: "ipvs n'a jamais couvert tous les cas des Services"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: "never able to implement all of the edge cases of Kubernetes Service functionality correctly."
  - affirmation: "mode de kube-proxy lisible sur le port 10249"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tutorials/services/source-ip.md
    citation: "curl http://localhost:10249/proxyMode"
  - affirmation: "100 endpoints par EndpointSlice par défaut, 1000 au maximum"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: "By default, the control plane creates and manages EndpointSlices to have no more than 100 endpoints each."
  - affirmation: "maximum 1000"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: "flag, up to a maximum of 1000."
  - affirmation: "trois conditions serving, terminating, ready"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: "The three conditions are `serving`, `terminating`, and `ready`."
  - affirmation: "endpoints serving+terminating utilisés si tous sont en arrêt"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: "but they may route traffic to endpoints that are both `serving` and `terminating` if all available endpoints are `terminating`."
  - affirmation: "label kubernetes.io/service-name"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/endpoint-slices.md
    citation: "reference on each EndpointSlice as well as a `kubernetes.io/service-name`"
  - affirmation: "Endpoints déprécié depuis 1.33"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "### Endpoints (deprecated) {#endpoints} {{< feature-state for_k8s_version=\"v1.33\" state=\"deprecated\" >}}"
  - affirmation: "externalTrafficPolicy Local préserve l'IP source ; nœud sans endpoint : paquets abandonnés"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tutorials/services/source-ip.md
    citation: "This approach preserves the original source IP address. If there are no local endpoints, packets sent to the node are dropped"
  - affirmation: "Local : répartition par nœud, pas par Pod"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/access-application-cluster/create-external-load-balancer.md
    citation: "The external load balancer is unaware of the number of Pods on each node that are used as a target."
  - affirmation: "internalTrafficPolicy Local : Service vide pour un nœud sans endpoint"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service-traffic-policy.md
    citation: "For pods on nodes with no endpoints for a given Service, the Service behaves as if it has zero endpoints (for Pods on this node) even if the service does have endpoints on other nodes."
  - affirmation: "trafficDistribution : préférences PreferSameZone, PreferSameNode, PreferClose déprécié"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/service.md
    citation: "`PreferClose` (deprecated) : This is an older alias for `PreferSameZone` that is less clear about the semantics."
  - affirmation: "AKS : Azure CNI Overlay par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-overlay.md
    citation: "If you don't specify `--network-plugin`, AKS defaults to Azure CNI Overlay."
  - affirmation: "AKS : plage de Pods 10.244.0.0/16 par défaut"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-overlay.md
    citation: "If you don't specify a value for `--pod-cidr`, AKS assigns the default value of `10.244.0.0/16`."
  - affirmation: "AKS : plage de Services 10.0.0.0/16 (partie IPv4 du défaut documenté)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-overlay.md
    citation: "the parameter uses the default value of `10.0.0.0/16,fd12:3456:789a:1::/108`."
  - affirmation: "Overlay : sortie traduite vers l'IP du nœud"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "Traffic that leaves the cluster is Source Network Address Translated (SNAT'd) to the node's IP address."
  - affirmation: "Overlay : 250 Pods par nœud"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "Maximum node count supported by API server plus 250 pods per node"
  - affirmation: "Pod Subnet recommandé pour le réseau plat"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "the recommended IPAM option for flat networking scenarios."
  - affirmation: "Node Subnet historique"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "a legacy CNI model for flat networks."
  - affirmation: "kubenet retiré le 31 mars 2028"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "Retires on March 31, 2028; [migrate to Azure CNI Overlay][update-azure-cni] before the retirement date"
  - affirmation: "IP de sortie en réseau plat : dépend de l'option"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "For private network traffic, the source IP address that a destination sees depends on the IPAM option."
  - affirmation: "Cilium utilisable avec les trois options Azure CNI"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "You can use the Azure CNI Powered by Cilium data plane with Azure CNI Overlay, Azure CNI Pod Subnet, or Azure CNI Node Subnet."
  - affirmation: "Cilium applique les NetworkPolicy sans moteur séparé"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-powered-by-cilium.md
    citation: "With Cilium, you don't need to install a separate network policy engine such as Azure Network Policy Manager or Calico."
  - affirmation: "Cilium : pas d'ipBlock vers les IP de nœuds ou de Pods"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/azure-cni-powered-by-cilium.md
    citation: "Network policies can't use `ipBlock` to allow access to node or pod IPs."
  - affirmation: "plages réservées par AKS"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-cni-overview.md
    citation: "| `172.30.0.0/16` | Kubernetes service, pod, and cluster virtual network address ranges | All AKS clusters |"
```
