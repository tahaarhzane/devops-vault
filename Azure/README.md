# Azure

Notes techniques sur Azure : services, architecture, IAM, bonnes pratiques.

## Sommaire

Les notes Azure de ce dossier restent à écrire ([feuille de route](../_suivi/feuille-de-route.md)).
En attendant, les sujets Azure déjà traités ailleurs :

### 💓 Observabilité

- [Dynatrace sur Kubernetes et Azure](../Kubernetes/dynatrace.md) — Azure Native Dynatrace
  Service : métriques par identité managée, journaux par paramètres de diagnostic et règles
  de tags, OneAgent en extension sur VM, App Service, AKS
- [Observabilité du cluster](../Kubernetes/observabilite-cluster.md) — Container insights,
  Prometheus managé, journaux du plan de contrôle d'AKS

### ☸️ AKS

- [Exemples du fil rouge sur AKS](../Kubernetes/exemples/README.md) — `aks-boutique` :
  Key Vault et workload identity, montée de version, Dynatrace
