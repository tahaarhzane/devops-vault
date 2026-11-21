# Exemples concrets — fil rouge catalogue-api

Exemples complets et commentés, construits autour d'**un seul cas d'usage** pour que chaque
page reprenne exactement les mêmes objets que la précédente.

## Le cas d'usage

Une boutique en ligne expose une **API web `catalogue-api`** (stateless, 3 réplicas) qui lit
et écrit dans **sa base PostgreSQL** (stateful, un Pod `postgres-0` avec son volume
persistant). Tout vit dans le namespace `boutique`, sur le cluster AKS `aks-boutique`
([architecture du cluster](../../Azure/aks-architecture.md)). Le même fil rouge porté sur
OpenShift : [catalogue-api-sur-openshift.md](../../OpenShift/catalogue-api-sur-openshift.md).

![Fil rouge : catalogue-api et PostgreSQL dans le namespace boutique](../assets/exemple-cas-usage.svg)

| Objet | Nom | Rôle |
|---|---|---|
| Deployment | `catalogue-api` | fait tourner les 3 Pods de l'API |
| Service | `catalogue-api` | adresse stable de l'API (port 80 → port nommé `http` des Pods) |
| Ingress | `catalogue-api` | expose l'API sur `catalogue.example.com` |
| ConfigMap | `catalogue-api-config` | configuration non sensible (`DB_HOST`, `DB_PORT`, `DB_NAME`, `LOG_LEVEL`) |
| Secret | `catalogue-db-credentials` | identifiants PostgreSQL (`username`, `password`) |
| ServiceAccount | `catalogue-api` | identité des Pods de l'API |
| StatefulSet | `postgres` | la base, avec identité et stockage stables |
| Service | `postgres` | adresse de la base, utilisée par l'API via `DB_HOST=postgres` |
| PVC | `data-postgres-0` | volume de données de `postgres-0` |

## Progression

1. [01-deployment-annote.md](01-deployment-annote.md) — le Deployment de l'API en YAML brut,
   chaque champ annoté, plus les objets qu'il référence
2. [02-deployment-helm.md](02-deployment-helm.md) — **le même** Deployment sous forme de
   chart Helm : `values.yaml`, template, rendu, et la correspondance champ par champ
3. [03-apiversion-par-kind.md](03-apiversion-par-kind.md) — quelle `apiVersion` écrire pour
   chaque `kind`, avec l'objet correspondant du fil rouge
4. [04-statefulset-postgres.md](04-statefulset-postgres.md) — la base PostgreSQL : Service
   headless, StatefulSet annoté, `volumeClaimTemplates`, et ce que devient le disque à
   chaque opération
5. [05-exposition-networkpolicy.md](05-exposition-networkpolicy.md) — exposer l'API en
   HTTPS (Ingress, puis Gateway API) et ne laisser passer que les flux utiles (NetworkPolicy)
6. [06-hpa-pdb-priorityclass.md](06-hpa-pdb-priorityclass.md) — tenir la charge et les
   maintenances : autoscaling, budget de perturbation, priorités
7. [07-rbac.md](07-rbac.md) — RBAC : la CI déploie dans `boutique` sans voir les Secrets,
   l'astreinte lit tout le cluster sans rien modifier
8. [08-cronjob-backup-postgres.md](08-cronjob-backup-postgres.md) — sauvegarde nocturne de
   la base par CronJob `pg_dump`, NetworkPolicy additionnelles, restauration
9. [09-observabilite-prometheus.md](09-observabilite-prometheus.md) — métriques et alertes :
   ServiceMonitor, PrometheusRule (une alerte par risque du fil rouge), équivalent Azure
10. [10-secret-key-vault.md](10-secret-key-vault.md) — le Secret de la base tiré d'Azure
    Key Vault par External Secrets et la workload identity, sans changer ses lecteurs
11. [11-politique-admission.md](11-politique-admission.md) — ValidatingAdmissionPolicy pour
    `boutique` : registres d'images autorisés et labels obligatoires, refus sur les Pods,
    avertissement sur les gabarits
12. [12-montee-version-aks.md](12-montee-version-aks.md) — montée de version du cluster AKS :
    préparation, plan de contrôle seul, pool en surge, vérifications, retour arrière
13. [13-dynatrace-boutique.md](13-dynatrace-boutique.md) — Dynatrace sur le cluster : jeton
    dans Key Vault, opérateur et DynaKube, image injectée autorisée par la politique,
    sortie vers l'ActiveGate, injection sur demande dans `catalogue-api`

Les notes théoriques associées sont dans le [sommaire Kubernetes](../README.md).
