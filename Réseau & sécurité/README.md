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

### 🔐 Sécurité

- [tls-pki.md](tls-pki.md) — chaîne de confiance, durées maximales des certificats
  (200 jours depuis mars 2026, 47 en 2029), ACME et défis, cert-manager (ClusterIssuer,
  Gateway annotée, renouvellement), mTLS et PKI privée
- [pare-feu-segmentation.md](pare-feu-segmentation.md) — zero trust (trois principes),
  filtres par couche (WAF, NSG et ASG, NetworkPolicy, mTLS, Azure Firewall), sortie d'AKS
  filtrée par Azure Firewall, segmentation du fil rouge
- [durcissement.md](durcissement.md) — un conteneur pour le noyau (namespaces, cgroups),
  utilisateur non root et user namespaces, capabilities (`drop: ALL`), seccomp, AppArmor et
  SELinux, pas d'escalade ni de `privileged`, images minimales (distroless), nœuds Azure Linux
