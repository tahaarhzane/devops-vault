# Réseau & sécurité

Notes sur les réseaux (DNS, load balancing, firewalling) et la sécurité (RBAC, secrets, hardening).

## Sommaire

### 🌐 Réseau

- [dns.md](dns.md) — zones et enregistrements, TTL et caches, DNS dans Kubernetes (noms des
  Services, `search`, `ndots`, `dnsPolicy`, CoreDNS, LocalDNS) et dans Azure (zones publiques
  et privées, Private Resolver, alias), dépannage
- [load-balancing.md](load-balancing.md) — L4 et L7 : Azure Load Balancer (modes de
  distribution, sondes), Application Gateway (et for Containers), Front Door, Traffic
  Manager, étages dans Kubernetes, `externalTrafficPolicy` et IP du client, choisir
