# Vérification — Concepts transverses/networkpolicy.md

Double vérification de [networkpolicy.md](../../Concepts transverses/networkpolicy.md).

Re-vérification C3 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- ClusterNetworkPolicy : n'est plus alpha ; **v1beta1** (servie et stockée) depuis la version v0.3.0 du projet (4 novembre 2026) ; implémentations mises à jour d'après la liste du projet ;
- AKS : le moteur n'est pas seulement choisi à la création (Calico et NPM s'ajoutent par `az aks update`) ; fin du support NPM sur Linux (30 septembre 2028) ; Cilium recommandé ;
- Cilium : « règles à l'échelle du cluster » rattachées au bon objet (`CiliumClusterwideNetworkPolicy`).

```yaml
note: Concepts transverses/networkpolicy.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'par défaut : non isolé, tout sort'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: By default, a pod is non-isolated for egress; all outbound connections are allowed.
  - affirmation: isolé en sortie dès qu'une policy Egress le sélectionne
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A pod is isolated for egress if there is any NetworkPolicy that both selects the pod and has "Egress" in its `policyTypes`
  - affirmation: policies additives, pas de conflit, ordre sans effet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Network policies do not conflict; they are additive.
  - affirmation: les deux côtés
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: both the egress policy on the source pod and the ingress policy on the destination pod need to allow the connection.
  - affirmation: réponses implicitement autorisées
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Reply traffic for those allowed connections will also be implicitly allowed.
  - affirmation: trafic du nœud toujours autorisé
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: traffic to and from the node where a Pod is running is always allowed,
  - affirmation: pas de refus explicite
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The ability to explicitly deny policies (currently the model for NetworkPolicies are deny by default, with only the ability to add allow rules).
  - affirmation: 'podSelector seul : même namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: '**podSelector**: This selects particular Pods in the same namespace as the NetworkPolicy which'
  - affirmation: 'namespaceSelector seul : tous les Pods des namespaces'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: '**namespaceSelector**: This selects particular namespaces for which all Pods should be allowed as'
  - affirmation: ET dans un même élément
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A single `to`/`from` entry that specifies both `namespaceSelector` and `podSelector` selects particular Pods within particular namespaces.
  - affirmation: 'ipBlock : IP hors cluster'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: These should be cluster-external IPs, since Pod IPs are ephemeral and unpredictable.
  - affirmation: traduction d'adresses avant ou après le filtrage
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: it is not defined whether this happens before or after NetworkPolicy processing
  - affirmation: label kubernetes.io/metadata.name automatique
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The Kubernetes control plane sets an immutable label `kubernetes.io/metadata.name` on all
  - affirmation: port numérique ou nommé ; TCP par défaut
    source: https://raw.githubusercontent.com/kubernetes/api/master/networking/v1/types.go
    citation: "This can either be a numerical or named\n\t// port on a pod."
  - affirmation: endPort
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The `endPort` field must be equal to or greater than the `port` field.
  - affirmation: 'sans plugin : aucun effet'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Creating a NetworkPolicy resource without a controller that implements it will have no effect.
  - affirmation: default-deny en sortie bloque le DNS
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: A default deny-all egress policy also blocks DNS traffic.
  - affirmation: 'hostNetwork : comportement non défini'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: NetworkPolicy behaviour for `hostNetwork` pods is undefined
  - affirmation: pas de journalisation en standard
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: The ability to log network security events (for example connections that are blocked or accepted).
  - affirmation: 'Cilium : toFQDNs'
    source: https://raw.githubusercontent.com/cilium/cilium/main/Documentation/security/dns.rst
    citation: '``toFQDNs: matchName``'
  - affirmation: 'Cilium : règles HTTP'
    source: https://raw.githubusercontent.com/cilium/cilium/main/Documentation/security/http.rst
    citation: Identity-Aware and HTTP-Aware Policy Enforcement
  - affirmation: 'Cilium : CiliumClusterwideNetworkPolicy'
    source: https://raw.githubusercontent.com/cilium/cilium/main/Documentation/security/policy/intro.rst
    citation: 'kind: CiliumClusterwideNetworkPolicy'
  - affirmation: 'OpenShift : NetworkPolicy par défaut dans le modèle de projet'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/main/modules/nw-networkpolicy-project-defaults.adoc
    citation: = Add network policies to the new project template
  - affirmation: 'AKS : Cilium, NPM, Calico ; Cilium recommandé (FQDN, L7)'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-network-policies.md
    citation: We recommend using Cilium, which provides robust support for Kubernetes-native policies
  - affirmation: 'AKS : NPM Linux retiré le 30 septembre 2028'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/includes/azure-network-policy-manager-linux-retirement.md
    citation: Starting on **September 30, 2028**, Azure Kubernetes Service (AKS) no longer supports Azure Network Policy Manager (NPM) on **Linux** nodes.
  - affirmation: 'AKS : NPM ou Calico sur un cluster existant'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-network-policies.md
    citation: Update an existing cluster to install Azure NPM or Calico using the [`az aks update`][az-aks-update] command
  - affirmation: 'ClusterNetworkPolicy : tiers Admin et Baseline'
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/apis/v1beta1/clusternetworkpolicy_types.go
    citation: AdminTier    Tier = "Admin"
  - affirmation: actions Accept, Deny, Pass
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/apis/v1beta1/clusternetworkpolicy_types.go
    citation: // +kubebuilder:validation:Enum={"Accept", "Deny", "Pass"}
  - affirmation: v1beta1 servie et stockée dans la version v0.3.1
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/config/crd/standard/policy.networking.k8s.io_clusternetworkpolicies.yaml
    citation: 'policy.networking.k8s.io/bundle-version: v0.3.1'
  - affirmation: v0.3.0 publiée le 4 novembre 2026
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/README.md
    manuel: 'date du tag v0.3.0 lue dans le dépôt git (commit du 4 novembre 2026) ; v1beta1 storage: true dans la CRD standard'
  - affirmation: 'implémentations : kube-network-policies, Calico v3.32, Kube-OVN expérimental'
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/site-src/implementations.md
    citation: '- [Calico CNI](https://github.com/projectcalico/calico) (Standard support in Calico v3.32)'
  - affirmation: Kube-OVN expérimental
    source: https://raw.githubusercontent.com/kubernetes-sigs/network-policy-api/v0.3.1/site-src/implementations.md
    citation: '- [Kube-OVN CNI](https://github.com/kubeovn/kube-ovn) (Experimental support)'
  - affirmation: 'Azure CNI Overlay : sortie avec l''IP du nœud (NAT)'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-azure-cni-overlay.md
    citation: uses the node IP through network address translation (NAT).
  - affirmation: Calico GlobalNetworkPolicy (ordre, Deny, Log)
    source: https://docs.tigera.io/calico/latest/reference/resources/globalnetworkpolicy
    manuel: doc Calico (docs.tigera.io) non téléchargeable ici ; GlobalNetworkPolicy avec order et actions Allow/Deny/Log/Pass, connu de la doc Calico
```
