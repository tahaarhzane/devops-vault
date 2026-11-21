---
titre: Load balancing L4 et L7 (Azure Load Balancer, Application Gateway, Front Door, Kubernetes)
domaine: Réseau & sécurité
tags: [load-balancing, l4, l7, azure-load-balancer, application-gateway, front-door, traffic-manager, kubernetes, sondes]
derniere_revision: 2026-11-21
---

# Load balancing L4 et L7

## Contexte

Une requête vers `catalogue.example.com` traverse plusieurs **répartiteurs de charge**
avant d'atteindre un Pod de `catalogue-api`. Chacun travaille à une **couche** différente :
la couche 4 (transport : adresses, ports, connexions) ou la couche 7 (application : la
requête HTTP elle-même). Savoir qui fait quoi explique pourquoi un en-tête est perdu, pourquoi
l'IP du client disparaît, ou pourquoi un backend malade reçoit encore du trafic.

Les objets Kubernetes d'exposition sont dans [services-reseau.md](../Kubernetes/services-reseau.md)
et [ingress-gateway-api.md](../Concepts%20transverses/ingress-gateway-api.md) ; le réseau Azure
autour du cluster dans [reseau.md](../Azure/reseau.md).

## Notes

### 🗺️ Vue d'ensemble

![Load balancing L4 et L7 sur le chemin d'une requête](assets/load-balancing.svg)

### 🧭 L4 ou L7

| | L4 (transport) | L7 (application) |
|---|---|---|
| Voit | adresses IP, ports, protocole (TCP, UDP) | la requête HTTP : hôte, chemin, en-têtes, cookies |
| Répartit | des **flux**, par hachage | des **requêtes**, selon leur contenu |
| TLS | le laisse passer | peut le **terminer** (certificat au répartiteur) |
| Fonctions | répartition, sondes de santé | routage par chemin ou par hôte, réécritures, redirections, affinité par cookie, WAF |
| Exemples | Azure Load Balancer, Service Kubernetes | Application Gateway, Front Door, Gateway API (Envoy, Istio) |

### ⚖️ Azure Load Balancer (L4)

Le point d'entrée unique des clients : il répartit les flux qui arrivent sur son adresse
frontale entre les instances **saines** du pool de backends. C'est lui qu'AKS crée pour un
Service `type: LoadBalancer`.

| Mode de distribution | Tuple haché | Effet |
|---|---|---|
| **par hachage** (défaut) | 5-tuple : IP source, port source, IP destination, port destination, protocole | « collant » seulement dans une même session de transport ; une nouvelle connexion du même client peut aller ailleurs |
| affinité **IP du client** | 2-tuple : IP source, IP destination | le même client va à la même instance |
| affinité **IP et protocole** | 3-tuple : IP source, IP destination, protocole | idem, par protocole |

**Sondes de santé** (obligatoires pour une règle) : elles décident quelles instances
reçoivent les **nouvelles** connexions.

| Situation | Comportement |
|---|---|
| une instance échoue sa sonde | les nouvelles connexions TCP vont aux instances saines ; les connexions **établies** vers elle continuent |
| toutes les instances échouent | plus aucun nouveau flux n'est envoyé au pool |
| intervalle et seuil | la sonde passe saine ou malade après un nombre d'échecs ou de succès **consécutifs** |

### 🌐 Les répartiteurs L7 et mondiaux d'Azure

| Service | Portée | Couche | Pour |
|---|---|---|---|
| **Application Gateway** (v2 : Standard_v2, WAF_v2) | région | L7 | routage par chemin et par hôte, terminaison TLS, chiffrement de bout en bout, WAF, affinité par cookie, mise à l'échelle automatique, redondance de zone |
| **Application Gateway for Containers** | région | L7 | une entrée gérée par Azure pour AKS, configurée par des objets **Ingress** ou **Gateway API** ; le plan de données reste hors du cluster |
| **Front Door** | mondiale | L7 | CDN et entrée mondiale en bordure du réseau Microsoft, avec WAF |
| **Traffic Manager** | mondiale | **DNS** | choisit un point de terminaison par le DNS (priorité, poids, performance, géographie…) et surveille sa santé ; le trafic ne le traverse pas |

> [!WARNING]
> Les SKU **v1** d'Application Gateway (Standard et WAF) sont **retirés depuis le 28 avril
> 2026** et ne sont plus pris en charge : migrer vers v2.

### ☸️ Dans Kubernetes

| Étage | Objet | Couche |
|---|---|---|
| entrée du cluster | Service `type: LoadBalancer` → Azure Load Balancer | L4 |
| routage HTTP | Gateway API / Ingress (Envoy, Istio, Application Gateway for Containers) | L7 |
| vers les Pods | Service `ClusterIP` (kube-proxy ou Cilium) | L4 |
| entre services, par requête | service mesh ([service-mesh.md](../Concepts%20transverses/service-mesh.md)) | L7 |

**L'IP du client.** Par un NodePort ou un load balancer, l'adresse source peut être
**réécrite** en route. Avec `externalTrafficPolicy: Local`, le nœud n'envoie le trafic
qu'à ses **propres** Pods, sans le relayer à d'autres nœuds : l'IP d'origine est gardée,
mais un nœud sans Pod de ce Service **abandonne** le trafic. Il faut alors que les sondes
du load balancer écartent ces nœuds.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: passerelle
  namespace: edge
spec:
  type: LoadBalancer
  externalTrafficPolicy: Local    # garde l'IP du client ; seuls les nœuds avec un Pod reçoivent du trafic
  selector:
    app.kubernetes.io/name: passerelle
  ports:
    - name: https
      port: 443
      targetPort: 8443
```

### 🧭 Choisir

| Besoin | Choix |
|---|---|
| exposer un service TCP ou UDP quelconque | L4 : Azure Load Balancer (Service `LoadBalancer`) |
| router HTTP par hôte ou chemin, terminer TLS, dans le cluster | L7 : Gateway API ([exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md)) |
| même chose, plan de données géré par Azure hors du cluster | Application Gateway for Containers |
| filtrer les attaques web (WAF) au niveau régional | Application Gateway WAF_v2 |
| plusieurs régions, utilisateurs partout dans le monde | Front Door (L7) ; Traffic Manager si un aiguillage DNS suffit |

### ⚠️ Points de vigilance

> [!WARNING]
> - **L4 ne voit pas l'URL** : routage par chemin, réécritures et WAF demandent un
>   répartiteur L7.
> - **Une sonde TCP ne teste que la connexion** (poignée de main TCP sur le port) : une
>   application en panne qui écoute encore paraît saine. Une sonde HTTP fait un `GET` sur un
>   chemin et attend un `200` : la viser sur un vrai point de santé
>   ([sondes](../Kubernetes/observabilite-probes.md)).
> - **`externalTrafficPolicy: Local`** sans sondes adaptées envoie du trafic vers des nœuds
>   qui l'abandonnent.
> - **Traffic Manager et les caches DNS** : la bascule dépend du TTL ; les clients gardent
>   l'ancienne réponse jusqu'à son expiration ([DNS](dns.md)).
> - **Terminaison TLS** : là où TLS s'arrête, le trafic suivant est en clair, sauf
>   rechiffrement vers le backend (note S3 sur TLS et PKI, à venir).

## Références

- [Azure Load Balancer : vue d'ensemble](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview)
- [Azure Load Balancer : modes de distribution](https://learn.microsoft.com/azure/load-balancer/distribution-mode-concepts)
- [Azure Load Balancer : sondes de santé](https://learn.microsoft.com/azure/load-balancer/load-balancer-custom-probe-overview)
- [Application Gateway : vue d'ensemble](https://learn.microsoft.com/azure/application-gateway/overview)
- [Application Gateway for Containers](https://learn.microsoft.com/azure/application-gateway/for-containers/overview)
- [Front Door](https://learn.microsoft.com/azure/frontdoor/front-door-overview)
- [Traffic Manager](https://learn.microsoft.com/azure/traffic-manager/traffic-manager-overview)
- [Traffic Manager : méthodes de routage](https://learn.microsoft.com/azure/traffic-manager/traffic-manager-routing-methods)
- [Kubernetes : IP virtuelles et politique de trafic externe](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [Kubernetes : IP source des Services](https://kubernetes.io/docs/tutorials/services/source-ip/)
