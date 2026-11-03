# Feuille de route du vault

File d'attente de la boucle de travail décrite dans [CLAUDE.md](../CLAUDE.md) : on prend le
**premier sujet ⏳ ou 🔜** de la liste, on le traite de bout en bout (sources officielles →
note → schéma → contrôles → fiche de vérification → commit), on le passe à ✅, puis on
recommence. Un domaine est terminé quand toutes ses lignes sont ✅ ; on passe alors au
suivant, dans l'ordre de ce fichier.

Statuts : ✅ fait et vérifié · ⏳ en cours · 🔜 à faire · 🔍 à re-vérifier (note écrite avant
la mise en place des fiches de vérification).

## 1. Kubernetes

Référence de couverture : programmes CKA, CKAD et CKS, plus le fil rouge `catalogue-api`.

### Notes de fond

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| K1 | Objets et API : labels, sélecteurs, annotations, propriétaires et ramasse-miettes, finalizers, server-side apply | `Kubernetes/objets-api.md` | ✅ |
| K2 | Conteneurs du Pod : sidecars natifs, conteneurs éphémères (`kubectl debug`), cycle d'arrêt | `Kubernetes/pods.md` (enrichir) | ✅ |
| K3 | Réseau du cluster : modèle IP-par-Pod, CNI, modes de kube-proxy, EndpointSlices, modèles réseau AKS | `Kubernetes/reseau-cluster-cni.md` | ✅ |
| K4 | Secrets externes : chiffrement au repos, External Secrets, Secrets Store CSI + Key Vault, Sealed Secrets | `Kubernetes/secrets-externes.md` | ✅ |
| K5 | Admission et politiques : contrôleurs d'admission, ValidatingAdmissionPolicy, webhooks, Kyverno / Gatekeeper | `Kubernetes/admission-politiques.md` | ✅ |
| K6 | Autoscaling complet : HPA, VPA et redimensionnement en place, Cluster Autoscaler, provisionnement de nœuds, KEDA | `Kubernetes/autoscaling.md` | ✅ |
| K7 | Cycle de vie du cluster : versions et décalage autorisé, montées de version (AKS), etcd, kubeadm | `Kubernetes/cycle-de-vie-cluster.md` | ✅ |
| K8 | Observabilité : architecture des logs, pipeline de métriques, traces (OpenTelemetry) | `Kubernetes/observabilite-cluster.md` | ✅ |
| K9 | Sécurité du cluster : audit, chaîne d'approvisionnement (signature, SBOM), sécurité à l'exécution, RuntimeClass | `Kubernetes/securite-cluster.md` | ✅ |
| K10 | Dynatrace : opérateur et DynaKube, modes du OneAgent, injection, ActiveGate, jetons, logs et OpenTelemetry, intégration Azure | `Kubernetes/dynatrace.md` | ✅ |

### Fil rouge `catalogue-api`

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| E1 | Deployment annoté | `Kubernetes/exemples/01-deployment-annote.md` | ✅ |
| E2 | Deployment en chart Helm | `Kubernetes/exemples/02-deployment-helm.md` | ✅ |
| E3 | apiVersion par kind | `Kubernetes/exemples/03-apiversion-par-kind.md` | ✅ |
| E4 | StatefulSet PostgreSQL | `Kubernetes/exemples/04-statefulset-postgres.md` | ✅ |
| E5 | Exposition et NetworkPolicy | `Kubernetes/exemples/05-exposition-networkpolicy.md` | 🔍 |
| E6 | HPA, PDB, PriorityClass (délai de drain AKS : la montée s'arrête, pas d'échec `UnsatisfiablePDB`) | `Kubernetes/exemples/06-hpa-pdb-priorityclass.md` | 🔍 |
| E7 | RBAC | `Kubernetes/exemples/07-rbac.md` | 🔍 |
| E8 | CronJob de sauvegarde | `Kubernetes/exemples/08-cronjob-backup-postgres.md` | 🔍 |
| E9 | Métriques et alertes Prometheus | `Kubernetes/exemples/09-observabilite-prometheus.md` | 🔍 |
| E10 | Le Secret de la base tiré d'Azure Key Vault (External Secrets + workload identity) | `Kubernetes/exemples/10-secret-key-vault.md` | ✅ |
| E11 | Une politique d'admission pour le namespace `boutique` (images du registre, labels obligatoires) | `Kubernetes/exemples/11-politique-admission.md` | ✅ |
| E12 | Montée de version du cluster AKS sans coupure (surge, PDB, ordre des opérations) | `Kubernetes/exemples/12-montee-version-aks.md` | ✅ |
| E13 | Dynatrace sur `aks-boutique` (jeton dans Key Vault, DynaKube, injection sur demande, politique et NetworkPolicy adaptées) | `Kubernetes/exemples/13-dynatrace-boutique.md` | ✅ |

### Re-vérification des notes historiques

| # | Notes | Statut |
|---|---|---|
| R1 | architecture, pods, workloads-* (3) | 🔍 |
| R2 | services-reseau (IPVS déprécié depuis 1.35 : à corriger), configmap-secret, stockage, namespaces | 🔍 |
| R3 | scheduling-avance (redimensionnement en place stable depuis 1.35 : à corriger ; lier autoscaling.md), observabilite-probes, operations-troubleshooting | 🔍 |
| R4 | helm, deploiement-iac, securite-pod (seccomp : `restricted` accepte `RuntimeDefault` ou `Localhost`), crd-operators | 🔍 |

## 2. Concepts transverses

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| C1 | RBAC | `Concepts transverses/rbac.md` | 🔍 |
| C2 | Ingress et Gateway API | `Concepts transverses/ingress-gateway-api.md` | 🔍 |
| C3 | NetworkPolicy | `Concepts transverses/networkpolicy.md` | 🔍 |
| C4 | Service mesh : mTLS, Istio (sidecar et ambient), Linkerd, quand s'en passer | `Concepts transverses/service-mesh.md` | 🔜 |
| C5 | Observabilité : métriques, logs, traces, OpenTelemetry, SLO | `Concepts transverses/observabilite.md` | 🔜 |
| C6 | Gestion des secrets : coffres (Key Vault, Vault), rotation, identités sans secret | `Concepts transverses/gestion-secrets.md` | 🔜 |
| C7 | Infrastructure as Code : état, dérive, idempotence, Terraform / Bicep / Pulumi | `Concepts transverses/infrastructure-as-code.md` | 🔜 |

## 3. Git & CI-CD

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| G1 | Pipeline GitHub Actions vers AKS (OIDC) | `Git & CI-CD/pipeline-github-actions-aks.md` | 🔍 |
| G2 | Git : modèle des objets, merge vs rebase, stratégies de branches | `Git & CI-CD/git-fondamentaux.md` | 🔜 |
| G3 | GitOps avec Argo CD : le fil rouge déployé depuis Git | `Git & CI-CD/gitops-argocd.md` | 🔜 |
| G4 | GitHub Actions : concepts (événements, jobs, runners, réutilisation, cache, sécurité) | `Git & CI-CD/github-actions.md` | 🔜 |
| G5 | Sécurité de la chaîne d'approvisionnement : SLSA, signature d'images, SBOM, dépendances | `Git & CI-CD/supply-chain.md` | 🔜 |

## 4. Azure

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| A1 | Architecture AKS du fil rouge : plan de contrôle, pools de nœuds, réseau, identités | `Azure/aks-architecture.md` | 🔜 |
| A2 | Identités : Entra ID, identités managées, workload identity, Azure RBAC | `Azure/identites.md` | 🔜 |
| A3 | Réseau Azure : VNet, NSG, endpoints privés, DNS privé, sortie (NAT Gateway) | `Azure/reseau.md` | 🔜 |
| A4 | Registre et secrets : ACR, Key Vault | `Azure/acr-key-vault.md` | 🔜 |
| A5 | Supervision : Azure Monitor, Container Insights, Prometheus et Grafana managés | `Azure/supervision.md` | 🔜 |
| A6 | IaC Azure : Bicep et Terraform pour le cluster du fil rouge | `Azure/iac-bicep-terraform.md` | 🔜 |

## 5. OpenShift

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| O1 | OpenShift face à Kubernetes : ce qui change (projets, Routes, SCC, registre, console) | `OpenShift/differences-kubernetes.md` | 🔜 |
| O2 | Security Context Constraints et Pods non-root par défaut | `OpenShift/scc.md` | 🔜 |
| O3 | Operators et OLM | `OpenShift/operators-olm.md` | 🔜 |
| O4 | Le fil rouge `catalogue-api` porté sur OpenShift | `OpenShift/catalogue-api-sur-openshift.md` | 🔜 |

## 6. Réseau & sécurité

| # | Sujet | Fichier | Statut |
|---|---|---|---|
| S1 | DNS : résolution, enregistrements, TTL, DNS dans Kubernetes et Azure | `Réseau & sécurité/dns.md` | 🔜 |
| S2 | Load balancing L4 / L7 | `Réseau & sécurité/load-balancing.md` | 🔜 |
| S3 | TLS et PKI : certificats, chaînes, ACME, mTLS | `Réseau & sécurité/tls-pki.md` | 🔜 |
| S4 | Pare-feu et segmentation : NSG, pare-feu applicatif, zero trust | `Réseau & sécurité/pare-feu-segmentation.md` | 🔜 |
| S5 | Durcissement Linux et conteneurs : capabilities, seccomp, utilisateurs, images minimales | `Réseau & sécurité/durcissement.md` | 🔜 |
