# Vérification — Réseau & sécurité/load-balancing.md

Double vérification de [load-balancing.md](../../Réseau & sécurité/load-balancing.md).

Note nouvelle (S2). Sources : azure-docs (Load Balancer, Application Gateway, Front Door, Traffic Manager), doc Kubernetes (IP virtuelles, IP source). Le guide de choix du centre d'architecture Azure n'a pas pu être lu ; le tableau « Choisir » s'appuie sur la description de chaque service.

Retiré ou reformulé pendant la vérification :
- schéma : « une connexion → un Pod, pas de répartition par requête en keep-alive » (kube-proxy), « rapide, tous protocoles », « plus coûteux » : non sourcés, retirés ou reformulés ;
- sonde TCP : reformulée d'après la doc (poignée de main TCP ; sonde HTTP : GET et code 200) ;
- lien vers la note TLS (S3) remplacé par du texte, la note n'existant pas encore.

```yaml
note: Réseau & sécurité/load-balancing.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Azure LB : couche 4'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-overview.md
    citation: Azure Load Balancer operates at layer 4 of the Open Systems Interconnection (OSI) model.
  - affirmation: 'Azure LB : TCP et UDP'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-overview.md
    citation: Use Azure Load Balancer when you need to distribute Layer 4 TCP or UDP traffic across VMs or virtual machine scale sets.
  - affirmation: 'Azure LB : point d''entrée unique, flux vers les instances saines'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-overview.md
    citation: It's the single point of contact for clients.
  - affirmation: hachage 5-tuple par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/distribution-mode-concepts.md
    citation: Azure Load Balancer uses a five-tuple hash based distribution mode by default.
  - affirmation: 'modes : 5, 2, 3 tuples'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/distribution-mode-concepts.md
    citation: '| Tuples | five-tuple | two-tuple | three-tuple |'
  - affirmation: collant dans une session de transport seulement
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/distribution-mode-concepts.md
    citation: The algorithm provides stickiness only within a transport session.
  - affirmation: 'sondes : obligatoires ; nouvelles connexions'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: Azure Load Balancer rules require a health probe to detect the endpoint status.
  - affirmation: 'une instance malade : nouvelles connexions ailleurs, établies continuent'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: '| Single instance probes down |  New TCP connections succeed to remaining healthy backend endpoint. Established TCP connections to this backend endpoint continue.'
  - affirmation: 'toutes malades : plus de nouveaux flux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: '| All instances probe down | No new flows are sent to the backend pool.'
  - affirmation: 'seuil : succès ou échecs consécutifs'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: The probe threshold value is the number of times a health probe will need to succeed or fail consecutively
  - affirmation: 'sonde TCP : poignée de main'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: TCP probes initiate a connection by performing a three-way open TCP handshake with the defined port.
  - affirmation: 'sonde HTTP : GET, 200'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/load-balancer/load-balancer-custom-probe-overview.md
    citation: For HTTP probes, explicit responses will immediately mark the probe as up or down for 200 and non-200 responses
  - affirmation: 'App Gateway : L7, routage par URL et en-têtes'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/overview.md
    citation: Application Gateway makes intelligent routing decisions based on HTTP request attributes like URL paths and host headers.
  - affirmation: 'App Gateway : couche 7, TLS, autoscaling, zones, WAF'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/overview.md
    citation: Application Gateway operates at the application layer (OSI layer 7) and provides features like SSL/TLS termination, autoscaling, zone redundancy
  - affirmation: 'App Gateway : routage, affinité par cookie'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/overview.md
    citation: '* **Traffic routing**: URL path-based routing, multiple-site hosting, redirection, rewriting HTTP headers and URLs, and cookie-based session affinity.'
  - affirmation: 'App Gateway : TLS de bout en bout, WAF'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/overview.md
    citation: '* **Security**: SSL/TLS termination at the gateway, end-to-end SSL/TLS encryption to the backend, and Web Application Firewall (WAF).'
  - affirmation: v1 retirée le 28 avril 2026
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/overview.md
    citation: The v1 SKUs, Standard and WAF, retire on April 28, 2026, and are no longer supported.
  - affirmation: 'TLS terminé : trafic en clair vers le backend'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/features.md
    citation: Application gateway supports SSL/TLS termination at the gateway, after which traffic typically flows unencrypted to the backend servers.
  - affirmation: 'AGC : L7 pour Kubernetes, Ingress et Gateway API'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/for-containers/overview.md
    citation: You configure Application Gateway for Containers from Kubernetes by using supported Ingress and Gateway API resources.
  - affirmation: 'AGC : plan de données hors du cluster'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/application-gateway/for-containers/overview.md
    citation: '- **Azure-managed ingress data plane**: Keep ingress traffic outside the AKS cluster while Azure operates the data plane that processes client requests.'
  - affirmation: 'Front Door : CDN mondial'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/frontdoor/front-door-overview.md
    citation: Azure Front Door is an advanced content delivery network (CDN) for the cloud.
  - affirmation: 'Front Door : WAF'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/frontdoor/front-door-overview.md
    citation: '[!INCLUDE [ddos-waf-recommendation](../../includes/ddos-waf-recommendation.md)]'
  - affirmation: 'Traffic Manager : DNS'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/traffic-manager/traffic-manager-overview.md
    citation: Azure Traffic Manager is a DNS-based traffic load balancer that distributes traffic to your public-facing applications across global Azure regions.
  - affirmation: 'Traffic Manager : surveillance de santé'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/traffic-manager/traffic-manager-overview.md
    citation: Traffic Manager also provides health monitoring for every endpoint.
  - affirmation: 'Traffic Manager : méthodes'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/traffic-manager/traffic-manager-routing-methods.md
    citation: '* **[Performance](#performance):** Select **Performance** routing when you have endpoints in different geographic locations'
  - affirmation: IP client réécrite par NodePort ou LB
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: through a load-balancer, though in those cases the client IP address does get altered.
  - affirmation: 'externalTrafficPolicy : Cluster ou Local'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: to `Cluster` to route external traffic to all ready endpoints and `Local` to only
  - affirmation: 'Local : IP d''origine gardée, paquets abandonnés sans Pod local'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tutorials/services/source-ip.md
    citation: This approach preserves the original
  - affirmation: 'Local : abandon sans endpoint local'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tutorials/services/source-ip.md
    citation: source IP address. If there are no local endpoints, packets sent to the
  - affirmation: L7 mesh par requête
    source: Concepts transverses/service-mesh.md
    manuel: 'relu dans service-mesh.md (vérifié en C4) : traitement L7 des requêtes par le mesh'
```
