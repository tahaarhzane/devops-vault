# Azure

Notes techniques sur Azure : services, architecture, IAM, bonnes pratiques.

## Sommaire

### 🏗️ Architecture

- [aks-architecture.md](aks-architecture.md) — le cluster `aks-boutique` du fil rouge :
  AKS Standard ou Automatic, niveau et SLA, pools système et utilisateur sur trois zones,
  Azure CNI Overlay avec Cilium, identités (cluster, kubelet, workload, Entra ID), canaux de
  mise à jour, commande de création commentée

### 🌐 Réseau

- [reseau.md](reseau.md) — VNet et plages d'adresses (overlay, Services), sous-réseaux
  privés par défaut, NSG (règles, avec état, règles par défaut), endpoints privés et zones DNS
  privées (ACR, Key Vault), types de sortie d'AKS et NAT Gateway, intégration du serveur d'API

### 📦 Registre et secrets

- [acr-key-vault.md](acr-key-vault.md) — ACR (niveaux, accès, mode ABAC par dépôt, tags
  uniques, verrou, rétention, purge, cache d'artefacts) et Key Vault (autorisation RBAC,
  versions, suppression réversible, protection contre la purge, synchronisation vers le
  cluster)

### 🪪 Identités et accès

- [identites.md](identites.md) — objets Entra ID (applications, principaux de service,
  identités managées système ou utilisateur), fédération sans secret (GitHub, AKS), Azure
  RBAC (portées, plan de contrôle et de données, rôles intégrés, conditions), rôles Entra
  et PIM, identités et rôles du fil rouge

### 📈 Supervision

- [supervision.md](supervision.md) — Azure Monitor pour `aks-boutique` : espaces Log
  Analytics et Azure Monitor, Prometheus managé et Container insights, journaux du plan de
  contrôle, règles de collecte et coûts (plans de tables), alertes recommandées et groupe
  d'actions, tableaux de bord Grafana

Les autres notes Azure sont à venir ([feuille de route](../_suivi/feuille-de-route.md)).
Sujets Azure traités dans d'autres dossiers :

### 💓 Observabilité

- [Dynatrace sur Kubernetes et Azure](../Kubernetes/dynatrace.md) — Azure Native Dynatrace
  Service : métriques par identité managée, journaux par paramètres de diagnostic et règles
  de tags, OneAgent en extension sur VM, App Service, AKS
- [Observabilité du cluster](../Kubernetes/observabilite-cluster.md) — Container insights,
  Prometheus managé, journaux du plan de contrôle d'AKS

### ☸️ AKS

- [Exemples du fil rouge sur AKS](../Kubernetes/exemples/README.md) — `aks-boutique` :
  Key Vault et workload identity, montée de version, Dynatrace
