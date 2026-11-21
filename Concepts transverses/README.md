# Concepts transverses

Notions qui recoupent plusieurs domaines (ex. Ingress, RBAC, service mesh, observabilité).

## Sommaire

### 🔐 Accès et sécurité

- [rbac.md](rbac.md) — contrôle d'accès par rôles : chemin d'une requête, sujets, règles,
  rôles fournis, équivalences OpenShift et Azure RBAC
- [gestion-secrets.md](gestion-secrets.md) — secrets : niveaux de maturité, coffres (Key Vault,
  Vault, OpenBao), secrets dynamiques, rotation, identités sans secret (identités managées,
  Workload ID, OIDC)

### 🌐 Réseau

- [ingress-gateway-api.md](ingress-gateway-api.md) — trafic HTTP entrant : Ingress, Gateway API,
  Routes OpenShift, choix d'une implémentation après le retrait d'ingress-nginx
- [networkpolicy.md](networkpolicy.md) — pare-feu entre Pods : modèle d'isolation, sélecteurs,
  moteurs (Cilium, Calico, AKS), comparaison avec les NSG Azure
- [service-mesh.md](service-mesh.md) — trafic entre services : mTLS et identités, Istio
  (sidecar et ambient), Linkerd, Gateway API pour le mesh (GAMMA), module Istio d'AKS,
  quand s'en passer

### 🏗️ Infrastructure

- [infrastructure-as-code.md](infrastructure-as-code.md) — état, plan, dérive, idempotence ;
  comparaison Terraform / OpenTofu, Bicep (deployment stacks), Pulumi

### 💓 Observabilité

- [observabilite.md](observabilite.md) — signaux (métriques, logs, traces, profils), types de
  métriques, OpenTelemetry (Collector, conventions, propagation, échantillonnage), SLI, SLO,
  budget d'erreur et alertes de consommation

Chaque note renvoie à l'exemple concret correspondant du
[fil rouge Kubernetes](../Kubernetes/exemples/README.md).
