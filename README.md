# DevOps Vault

Base de connaissances personnelle, organisée par domaine. Chaque note suit le même format :
`_templates/template-note.md` (Contexte / Notes / Références).

## Domaines

- [Kubernetes](Kubernetes/README.md) — le plus fourni : architecture, workloads, réseau,
  stockage, scheduling, observabilité (Prometheus, OpenTelemetry, Dynatrace), opérations
- [Concepts transverses](Concepts%20transverses/README.md) — notions qui recoupent plusieurs
  domaines (RBAC, Ingress, service mesh...)
- [Réseau & sécurité](Réseau%20%26%20sécurité/README.md) — DNS, load balancing, firewalling,
  hardening
- [Azure](Azure/README.md) — services, architecture (dont le cluster AKS du fil rouge), IAM
- [OpenShift](OpenShift/README.md) — spécificités vs Kubernetes vanilla, opérateurs, routes
- [Git & CI-CD](Git%20%26%20CI-CD/README.md) — Git (objets, merge vs rebase, branches),
  GitOps, pipelines CI/CD (dont le déploiement de `catalogue-api` sur AKS par GitHub Actions)

Chaque dossier a son propre `README.md` qui sert de sommaire pour ce domaine.

Les contrôles des schémas SVG et des manifestes Kubernetes sont dans [_outils](_outils/README.md).
