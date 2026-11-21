# Vérification — Réseau & sécurité/dns.md

Double vérification de [dns.md](../../Réseau & sécurité/dns.md).

Note nouvelle (S1). Sources : Azure DNS (azure-docs), Kubernetes (website), AKS (azure-aks-docs), page de manuel resolv.conf (miroir GitHub de man-pages). Les RFC (rfc-editor, ietf.org) ne sont pas joignables ici : les notions générales s'appuient sur la doc d'Azure DNS.

Retiré ou reformulé pendant la vérification :
- type `PTR` (résolution inverse) : description non sourcée, ligne retirée ;
- « 3 600 s, valeur courante » : réduit à l'exemple de la doc ;
- schéma : « 2 points » corrigé en 3 pour kv-boutique.vault.azure.net ; « point final dans le nom » non sourcé, remplacé par dnsConfig ; caches nommés (CoreDNS, LocalDNS) remplacés par « résolveurs et caches DNS ».

```yaml
note: Réseau & sécurité/dns.md
verifie_le: 2026-11-03
verifications:
  - affirmation: nom relatif / FQDN
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: A *fully qualified* domain name (FQDN) includes the zone name, whereas a *relative* name doesn't.
  - affirmation: apex, @
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: An *apex* record is a DNS record at the root (or *apex*) of a DNS zone.
  - affirmation: 'A : adresse IPv4 ; MX : messagerie'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: The most common type is an 'A' record, which maps a name to an IPv4 address. Another common type is an 'MX' record, which maps a name to a mail
  - affirmation: types pris en charge
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: 'Azure DNS supports all common DNS record types: A, AAAA, CAA, CNAME, MX, NS, PTR, SOA, SRV, and TXT.'
  - affirmation: 'jeu d''enregistrements : même nom, même type'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: A record set (also known as a *resource* record set) is the collection of DNS records in a zone that have the same name and are of the same type.
  - affirmation: 'SOA et CNAME : un seul enregistrement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/includes/dns-about-records-include.md
    citation: The SOA and CNAME record types are exceptions. The DNS standards don't permit multiple records with the same name for these types
  - affirmation: CNAME ne coexiste pas
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: CNAME record sets can't coexist with other record sets with the same name.
  - affirmation: pas de CNAME à l'apex
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: you can't create a CNAME record set at the zone apex.
  - affirmation: NS à l'apex, sous-zones déléguées
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: Other NS record sets in your zone (as used to delegate child zones) can be created, modified, and deleted without constraint.
  - affirmation: SOA à l'apex
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: A SOA record set gets created automatically at the apex of each zone
  - affirmation: 'SRV : service, protocole, priorité, poids, port, cible'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: '* The *priority*, *weight*, *port*, and *target* are specified as parameters of each record in the record set.'
  - affirmation: 'CAA : autorités autorisées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: CAA records allow domain owners to specify which Certificate Authorities (CAs) are authorized to issue certificates for their domain.
  - affirmation: 'TTL : durée de cache'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: The time to live, or TTL, specifies how long clients cache each record before querying it again.
  - affirmation: TTL par jeu, 1 à 2 147 483 647 s
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: You can specify any TTL value between 1 and 2,147,483,647 seconds.
  - affirmation: 'exemple : 3 600 s'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-zones-records.md
    citation: In the previous example, the TTL is 3,600 seconds or 1 hour.
  - affirmation: visible en moins de 60 s
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-faq.yml
    citation: New or updated DNS zones and DNS records appear in the Azure DNS name servers within 60 seconds.
  - affirmation: 'caches des clients et résolveurs : TTL'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-faq.yml
    citation: DNS caching by DNS clients and DNS recursive resolvers outside of Azure DNS can affect timing.
  - affirmation: 'alias : référencer une ressource Azure'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-alias.md
    citation: They can reference other Azure resources from within your DNS zone.
  - affirmation: 'Service normal : A/AAAA, ClusterIP'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: '`my-svc.my-namespace.svc.cluster-domain.example`. This resolves to the cluster IP'
  - affirmation: 'headless : IP des Pods'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: Services, this resolves to the set of IPs of all of the Pods selected by the Service.
  - affirmation: 'SRV : ports nommés'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: '`_port-name._port-protocol.my-svc.my-namespace.svc.cluster-domain.example`.'
  - affirmation: resolv.conf écrit par le kubelet ; search
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: DNS queries may be expanded using the Pod's `/etc/resolv.conf`. kubelet
  - affirmation: search et ndots:5
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: search <namespace>.svc.cluster.local svc.cluster.local cluster.local
  - affirmation: 'namespace : data.prod'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: A query for `data.prod` returns the intended result, because it specifies the
  - affirmation: 'ndots : seuil de points'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man5/resolv.conf.5
    citation: Sets a threshold for the number of dots which
  - affirmation: 'ndots : nom absolu d''abord si assez de points'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man5/resolv.conf.5
    citation: will be tried first as an absolute name before any \fIsearch list\fP
  - affirmation: 'dnsConfig : options ndots'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: options ndots:2 edns0
  - affirmation: dnsPolicy Default
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: '- "`Default`": The Pod inherits the name resolution configuration from the node'
  - affirmation: dnsPolicy ClusterFirst
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: '- "`ClusterFirst`": Any DNS query that does not match the configured cluster'
  - affirmation: ClusterFirstWithHostNet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: running with hostNetwork and `"ClusterFirst"` will fallback to the behavior
  - affirmation: dnsPolicy None
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/dns-pod-service.md
    citation: '- "`None`": It allows a Pod to ignore DNS settings from the Kubernetes'
  - affirmation: 'AKS : CoreDNS dans kube-system'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: It operates as a set of pods in the `kube-system` namespace
  - affirmation: CoreDNS répond ou transmet en amont
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: These pods process the query and return the appropriate IP address or forward the request to an upstream DNS serve
  - affirmation: 'coredns-custom : .server ou .override'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/coredns-custom.md
    citation: the names you specify in the `data` section must end in `.server` or `.override`.
  - affirmation: config principale gérée par AKS
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/coredns-custom.md
    citation: AKS is a managed service, so you can't modify the main config
  - affirmation: 'LocalDNS : systemd, cluster.local vers CoreDNS'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: LocalDNS runs as a `systemd` unit on the node, so it receives the query before CoreDNS does. `cluster.local` queries are forwarded to CoreDNS
  - affirmation: 'LocalDNS : conntrack ; Automatic préconfiguré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: AKS Automatic clusters come preconfigured with LocalDNS to improve DNS performance, reduce conntrack pressure
  - affirmation: LocalDNS Preferred par défaut à partir de 1.37
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: Starting with Kubernetes 1.37, AKS Standard applies the `Preferred` LocalDNS mode by default
  - affirmation: NodeLocal DNSCache
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/nodelocaldns.md
    citation: NodeLocal DNSCache improves Cluster DNS performance by running a DNS caching agent
  - affirmation: 'DNS en TCP : réponses tronquées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: With `PreferUDP`, LocalDNS retries over TCP when a UDP response is truncated.
  - affirmation: 'serveurs DNS : UDP et TCP'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/dns-concepts.md
    citation: must accept both UDP and TCP DNS queries
  - affirmation: zones privées partagées entre VNet
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/private-dns-overview.md
    citation: Unlike Azure-provided host names, private DNS zones can be shared between virtual networks.
  - affirmation: 'zone privée : lier le VNet'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/private-dns-overview.md
    manuel: 'citation vérifiée dans la fiche A3 (private-dns-overview : « you must link the virtual network with the zone »)'
  - affirmation: 'Private Resolver : hybride sans VM'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-overview.md
    citation: is a service that enables you to query Azure DNS private zones from an on-premises environment and vice versa without deploying VM based DNS servers.
  - affirmation: 'Private Resolver : règles de transfert'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/dns-private-resolver-overview.md
    citation: 1. If ruleset links are present, the [DNS forwarding rules](#dns-forwarding-rules) are evaluated.
  - affirmation: chaîne CNAME privatelink résoluble partout
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: The CNAME chain in the public `privatelink.<service>.<region>.<suffix>` zone is deliberately resolvable from anywhere
  - affirmation: dnsutils, nslookup
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/dns-debugging-resolution.md
    citation: kubectl apply -f https://k8s.io/examples/admin/dns/dnsutils.yaml
  - affirmation: journaux de CoreDNS
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/dns-debugging-resolution.md
    citation: kubectl logs --namespace=kube-system -l k8s-app=kube-dns
```
