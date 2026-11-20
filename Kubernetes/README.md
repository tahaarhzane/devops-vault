# Kubernetes

Notes techniques sur Kubernetes : concepts, manifests, opérations, dépannage.

## Sommaire

### 🏗️ Fondations

- [architecture.md](architecture.md) — control plane, worker nodes, reconciliation loop
- [pods.md](pods.md) — unité de base, cycle de vie, init containers, sidecars natifs, arrêt, `kubectl debug`
- [objets-api.md](objets-api.md) — anatomie d'un objet, labels et sélecteurs, annotations, propriétaires, finalizers, server-side apply

### 📦 Workloads

- [workloads-deployment.md](workloads-deployment.md) — Deployment, ReplicaSet, rolling update, rollback
- [workloads-statefulset-daemonset.md](workloads-statefulset-daemonset.md) — apps stateful, agents par nœud
- [workloads-job-cronjob.md](workloads-job-cronjob.md) — tâches ponctuelles et planifiées

### 🌐 Réseau & configuration

- [services-reseau.md](services-reseau.md) — Service, types, DNS interne, kube-proxy
- [reseau-cluster-cni.md](reseau-cluster-cni.md) — modèle réseau, CNI, modes de kube-proxy, EndpointSlices, modèles réseau AKS
- [configmap-secret.md](configmap-secret.md) — injection de configuration et de secrets
- [secrets-externes.md](secrets-externes.md) — chiffrement d'etcd, External Secrets, Secrets Store CSI et Key Vault, Sealed Secrets

### 🗄️ Stockage

- [stockage.md](stockage.md) — Volume, PV, PVC, StorageClass

### 📈 Scheduling & scaling

- [scheduling-avance.md](scheduling-avance.md) — requests/limits, affinity, taints/tolerations, HPA/VPA
- [autoscaling.md](autoscaling.md) — HPA et descente à zéro, KEDA, VPA, redimensionnement en place, Cluster Autoscaler, NAP (Karpenter)

### 💓 Observabilité

- [observabilite-probes.md](observabilite-probes.md) — startup/liveness/readiness, logs
- [observabilite-cluster.md](observabilite-cluster.md) — logs et leur collecte, événements, pipelines de métriques (metrics-server, Prometheus, kube-state-metrics), traces OpenTelemetry, Azure Monitor
- [dynatrace.md](dynatrace.md) — Dynatrace Operator et DynaKube, modes du OneAgent, injection dans les Pods, ActiveGate, jetons, logs et OpenTelemetry, intégration Azure

### 🏷️ Organisation

- [namespaces.md](namespaces.md) — isolation logique, ResourceQuota, LimitRange

### 🛠️ Opérations

- [operations-troubleshooting.md](operations-troubleshooting.md) — maintenance de nœuds, rollout, diagnostic d'un pod
- [cycle-de-vie-cluster.md](cycle-de-vie-cluster.md) — versions supportées, décalage autorisé entre composants, montées de version (kubeadm, AKS), sauvegarde d'etcd

### 🚀 Déploiement & Infrastructure as Code

- [helm.md](helm.md) — Chart, Release, templating, bonnes pratiques
- [deploiement-iac.md](deploiement-iac.md) — comparatif manifeste YAML / Kustomize / Helm / Terraform

### 🔐 Sécurité & extensibilité

- [securite-pod.md](securite-pod.md) — SecurityContext, Pod Security Admission, ServiceAccount
- [admission-politiques.md](admission-politiques.md) — contrôleurs d'admission, ValidatingAdmissionPolicy (CEL), webhooks, Kyverno, Gatekeeper, Azure Policy
- [securite-cluster.md](securite-cluster.md) — journal d'audit, chaîne d'approvisionnement (SBOM, signature cosign), RuntimeClass et Pod sandboxing, détection avec Falco
- [crd-operators.md](crd-operators.md) — étendre l'API Kubernetes avec des types custom

### 🧪 Exemples concrets

Fil rouge unique : une API web `catalogue-api` et sa base PostgreSQL — [présentation du cas](exemples/README.md).

- [exemples/01-deployment-annote.md](exemples/01-deployment-annote.md) — Deployment complet, chaque champ annoté
- [exemples/02-deployment-helm.md](exemples/02-deployment-helm.md) — le même Deployment en chart Helm, correspondance values → template → rendu
- [exemples/03-apiversion-par-kind.md](exemples/03-apiversion-par-kind.md) — référence des apiVersion par kind, versions retirées
- [exemples/04-statefulset-postgres.md](exemples/04-statefulset-postgres.md) — la base PostgreSQL en StatefulSet, Service headless, cycle de vie du PVC
- [exemples/05-exposition-networkpolicy.md](exemples/05-exposition-networkpolicy.md) — Ingress et Gateway API en HTTPS, NetworkPolicy default-deny
- [exemples/06-hpa-pdb-priorityclass.md](exemples/06-hpa-pdb-priorityclass.md) — HPA, PodDisruptionBudget et PriorityClass pour la production
- [exemples/07-rbac.md](exemples/07-rbac.md) — Role/RoleBinding pour la CI, ClusterRole view pour l'astreinte, groupes Entra ID
- [exemples/08-cronjob-backup-postgres.md](exemples/08-cronjob-backup-postgres.md) — sauvegarde pg_dump par CronJob, restauration par Job
- [exemples/09-observabilite-prometheus.md](exemples/09-observabilite-prometheus.md) — ServiceMonitor, PrometheusRule et Prometheus managé d'Azure
- [exemples/10-secret-key-vault.md](exemples/10-secret-key-vault.md) — le Secret de la base tiré d'Azure Key Vault (External Secrets, workload identity)
- [exemples/11-politique-admission.md](exemples/11-politique-admission.md) — politiques d'admission CEL pour `boutique` (registres, labels)
- [exemples/12-montee-version-aks.md](exemples/12-montee-version-aks.md) — montée de version AKS sans coupure de l'API
- [exemples/13-dynatrace-boutique.md](exemples/13-dynatrace-boutique.md) — Dynatrace sur `aks-boutique` : jeton depuis Key Vault, DynaKube, injection sur demande dans `catalogue-api`

## Ordre de lecture conseillé

Pour découvrir Kubernetes de zéro : **architecture → pods → objets-api → workloads-deployment →
services-reseau → stockage → configmap-secret**, puis le reste selon le besoin
(scheduling-avance, observabilite-probes, namespaces, operations-troubleshooting en
référence). Les [exemples concrets](exemples/README.md) se lisent une fois
workloads-deployment et helm connus.

Les concepts transverses à plusieurs domaines sont documentés dans
[Concepts transverses](../Concepts%20transverses/README.md) :
[RBAC](../Concepts%20transverses/rbac.md),
[Ingress et Gateway API](../Concepts%20transverses/ingress-gateway-api.md),
[NetworkPolicy](../Concepts%20transverses/networkpolicy.md),
[service mesh](../Concepts%20transverses/service-mesh.md),
[observabilité](../Concepts%20transverses/observabilite.md).
