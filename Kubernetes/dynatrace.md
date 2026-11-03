---
titre: Dynatrace sur Kubernetes et Azure (Dynatrace Operator, DynaKube, OneAgent, ActiveGate, intégration Azure)
domaine: Kubernetes
tags: [kubernetes, observabilite, dynatrace, oneagent, activegate, operator, dynakube, aks, azure, opentelemetry]
derniere_revision: 2026-11-03
---

# Dynatrace sur Kubernetes et Azure

## Contexte

[observabilite-cluster.md](observabilite-cluster.md) montre la voie « boîte à outils » :
Prometheus, kube-state-metrics, un Collector OpenTelemetry, chacun installé et exploité
dans le cluster. **Dynatrace** prend l'autre voie : une plateforme d'observabilité en
**SaaS**, l'*environnement* Dynatrace (le *tenant*), qui stocke, corrèle et affiche ; dans le
cluster, on n'installe que ce qui **collecte** et envoie.

Sur Kubernetes, tout passe par le **Dynatrace Operator** et sa ressource personnalisée,
le **DynaKube** ([crd-operators.md](crd-operators.md)) : on y décrit ce qu'on veut
surveiller, l'opérateur déploie les composants et les tient à jour. Le point fort est
l'**injection** : un module est ajouté aux Pods à leur création et instrumente les
applications sans toucher à leur code ni à leur image.

Sur Azure, un service natif, **Azure Native Dynatrace Service**, ajoute ce qui ne vient pas
du cluster : métriques et journaux des ressources Azure, installation du OneAgent sur les
machines virtuelles, facturation et connexion unifiées.

Cette note suit le Dynatrace Operator **v1.11.1**, dont l'API la plus récente est
`dynatrace.com/v1beta6`. Application au fil rouge : [exemple 13](exemples/13-dynatrace-boutique.md).

## Notes

### 🗺️ Vue d'ensemble

![Dynatrace dans un cluster Kubernetes](assets/dynatrace-architecture.svg)

### 🧩 Les composants

| Composant | Objet Kubernetes | Rôle |
|---|---|---|
| **Operator** | Deployment, namespace `dynatrace` | réconcilie les DynaKube : déploie les composants et les met à jour |
| **Webhook** | Deployment, 2 réplicas et un PDB `minAvailable: 1` par défaut | modifie les Pods à leur création (injection) ; valide les DynaKube avant leur enregistrement |
| **CSI driver** | DaemonSet | télécharge les modules de code **une fois par nœud** et les partage entre les Pods ; fournit au OneAgent du nœud un répertoire où écrire |
| **OneAgent** | DaemonSet, un Pod par nœud | surveille le nœud lui-même |
| **Module de code** (*code module*) | rien : chargé dans les conteneurs des Pods | instrumente le processus de l'application |
| **Init container `dynatrace-operator`** | ajouté par le webhook à chaque Pod injecté | prépare le module de code et l'enrichissement des métadonnées, puis s'arrête |
| **ActiveGate** | StatefulSet | relaie le trafic des OneAgent (`routing`), surveille l'API Kubernetes (`kubernetes-monitoring`) ; d'autres capacités : `dynatrace-api`, `metrics-ingest`, `debugging` |

S'y ajoutent, selon le DynaKube : un module de logs autonome, un Collector OpenTelemetry
(distribution Dynatrace), la gestion de la posture de sécurité (KSPM) et certaines
extensions.

L'opérateur surveille aussi les nœuds : quand un nœud disparaît **normalement** (montée de
version, réduction par l'autoscaler), il prévient Dynatrace, pour ne pas lever d'alerte à
tort ([exemple 12](exemples/12-montee-version-aks.md)).

### 🎛️ Quatre modes pour le OneAgent

Un DynaKube choisit **un seul** mode, dans `spec.oneAgent` :

| Mode | OneAgent sur chaque nœud | Injection dans les Pods | CSI driver | Pour |
|---|---|---|---|---|
| `cloudNativeFullStack` | ✅ | ✅ par le webhook, selon les namespaces | utilisé | nœuds **et** applications : le mode complet |
| `applicationMonitoring` | ❌ | ✅ par le webhook | facultatif (cache des téléchargements) | les applications seulement |
| `hostMonitoring` | ✅ | ❌ | utilisé (OneAgent en lecture seule) | les nœuds seulement |
| `classicFullStack` | ✅ | ✅ par le OneAgent du nœud lui-même | — | l'ancien mode : incompatible avec le registre public et les jetons de plateforme, la validation conseille alors `cloudNativeFullStack` |

> [!NOTE]
> **Un seul OneAgent par nœud** : deux DynaKube dont les OneAgent viseraient les mêmes nœuds
> sont refusés par le webhook de validation. Même règle pour l'injection : un namespace ne
> peut être choisi que par **un** DynaKube.

### 💉 L'injection dans les Pods

![Injection de Dynatrace dans un Pod](assets/dynatrace-injection.svg)

1. **Choix des namespaces.** L'opérateur pose le label
   `dynakube.internal.dynatrace.com/instance: <dynakube>` sur chaque namespace que retient le
   `namespaceSelector` du DynaKube. Un sélecteur **vide** les retient tous, sauf ceux de la
   liste d'exclusion par défaut : le namespace de l'opérateur, `kube-*`, `openshift*`,
   `gke-*`, `gmp-*`.
2. **Admission.** Le `MutatingWebhookConfiguration` `dynatrace-webhook` ne reçoit que les
   **créations** (`CREATE`) de Pods, et seulement dans les namespaces qui portent ce label.
3. **Mutation.** Le webhook ajoute l'init container `dynatrace-operator` (même image que
   l'opérateur), des volumes, la variable `LD_PRELOAD` qui charge la bibliothèque du module
   (installée par défaut sous `/opt/dynatrace/oneagent-paas`), et l'annotation
   `oneagent.dynatrace.com/injected: "true"`.
4. **Démarrage.** L'init container prépare le module, depuis le volume du CSI driver ou en le
   téléchargeant quand le CSI driver est absent, puis l'application démarre instrumentée.

Pour régler l'injection Pod par Pod, des **annotations sur le Pod** (donc dans le gabarit du
Deployment) :

| Annotation du Pod | Effet |
|---|---|
| `oneagent.dynatrace.com/inject: "false"` | pas de module de code |
| `metadata-enrichment.dynatrace.com/inject: "false"` | pas d'enrichissement des métadonnées |
| `dynatrace.com/inject: "false"` | aucune injection |
| `oneagent.dynatrace.com/failure-policy: fail` | l'init container échoue si l'injection rate (défaut `silent` : l'application démarre sans module) |

Et des **annotations sur le DynaKube** (*feature flags*) pour changer les règles :

| Annotation du DynaKube | Effet |
|---|---|
| `feature.dynatrace.com/automatic-injection: "false"` | injection **sur demande** : seuls les Pods annotés `…/inject: "true"` sont instrumentés |
| `feature.dynatrace.com/ignored-namespaces` | remplace la liste des namespaces exclus (liste JSON d'expressions régulières) |
| `feature.dynatrace.com/label-version-detection: "true"` | renseigne `DT_RELEASE_VERSION` et `DT_RELEASE_PRODUCT` d'après les labels `app.kubernetes.io/version` et `app.kubernetes.io/part-of` du Pod |

> [!IMPORTANT]
> - **Seuls les Pods créés ensuite** sont injectés : après l'installation, redémarrer les
>   workloads (`kubectl rollout restart deployment/<nom>`).
> - **Le webhook est en `failurePolicy: Ignore`** (délai 10 s) : s'il ne répond pas, le Pod
>   est créé **sans** module, sans aucune erreur. Le vérifier par l'annotation
>   `oneagent.dynatrace.com/injected` des Pods.
> - **La validation vient après la mutation** : ValidatingAdmissionPolicy et Pod Security
>   jugent le Pod **avec** l'init container. Une liste de registres autorisés doit donc
>   inclure l'image de l'opérateur ([exemple 13](exemples/13-dynatrace-boutique.md)).

### 🔑 Connexion au tenant et jetons

Le DynaKube porte l'adresse de l'API de l'environnement, `apiUrl`, **avec** `/api` à la fin :
`https://<id-environnement>.live.dynatrace.com/api` en SaaS. Le tenant y est **immuable** :
pour en changer, supprimer le DynaKube et en créer un autre.

Les jetons sont dans un Secret du namespace de l'opérateur, nommé comme le DynaKube (ou
désigné par `spec.tokens`) :

| Clé du Secret | Rôle |
|---|---|
| `apiToken` | **obligatoire** : l'opérateur interroge l'API Dynatrace, télécharge les modules, crée le jeton de l'ActiveGate |
| `dataIngestToken` | ingestion de données : capacité `metrics-ingest`, Collector OpenTelemetry (`telemetryIngest`) |
| `paasToken` | déprécié, ignoré si `apiToken` est un jeton de plateforme |

Les **portées** que l'opérateur vérifie sur `apiToken` dépendent des fonctions activées :

| Portée | Pour |
|---|---|
| `DataExport` | flux des problèmes et des événements, métriques, topologie |
| `InstallerDownload` | télécharger OneAgent et modules de code (sans `paasToken`) |
| `activeGateTokenManagement.create` | créer le jeton de l'ActiveGate |
| `settings.read`, `settings.write` | facultatives : surveillance de l'API Kubernetes, logs, règles d'enrichissement |

Les jetons d'ingestion demandent `metrics.ingest`, `openTelemetryTrace.ingest` et
`logs.ingest` selon les protocoles reçus.

### 📦 Installer

L'opérateur s'installe par un chart Helm publié en registre OCI (CRD comprises,
Kubernetes 1.25 ou plus récent) :

```bash
helm install dynatrace-operator oci://public.ecr.aws/dynatrace/dynatrace-operator \
  -n dynatrace --create-namespace --atomic
```

Puis le Secret des jetons et le DynaKube :

```yaml
apiVersion: dynatrace.com/v1beta6
kind: DynaKube
metadata:
  name: dynakube                     # nom aussi du Secret des jetons ; base du nom des objets créés
  namespace: dynatrace
spec:
  apiUrl: https://ENVIRONMENTID.live.dynatrace.com/api   # obligatoire, /api compris
  metadataEnrichment:
    enabled: true                    # attributs Kubernetes ajoutés aux données (défaut : false)
  oneAgent:
    cloudNativeFullStack: {}         # un seul mode ; {} = tous les namespaces non exclus
  activeGate:
    capabilities:                    # ensemble, pas de doublon
      - routing                      # trafic des OneAgent vers le tenant
      - kubernetes-monitoring        # surveillance de l'API Kubernetes
      - dynatrace-api                # option restInterface de l'ActiveGate (comme dans les exemples de l'opérateur)
    resources:                       # valeurs des exemples de l'opérateur
      requests:
        cpu: 200m
        memory: 6Gi
      limits:
        cpu: 1000m
        memory: 6Gi
```

```bash
kubectl get dynakube -n dynatrace    # colonnes APIURL, STATUS (phase), AGE ; nom court : dk
```

Sur AKS, une autre voie existe : installer depuis la ressource Dynatrace du portail Azure
(onglet *Azure Kubernetes Services*). Helm reste la voie déclarative, versionnée dans Git
comme le reste du cluster.

### 🏷️ Métadonnées, logs, OpenTelemetry

| Bloc du DynaKube | Ce qu'il fait |
|---|---|
| `metadataEnrichment` | ajoute aux données des attributs Kubernetes (namespace, Pod, labels…) ; forcé dès que le module de code est injecté |
| `resourceAttributes` | attributs par défaut, appliqués à chaque composant qui en accepte ; au-delà de **10**, la validation avertit d'un surcoût d'ingestion |
| `logMonitoring` | collecte des logs : sans OneAgent sur les nœuds, par un module de logs **autonome** (DaemonSet, image à fournir) ; avec un OneAgent sur les nœuds, pas de module autonome (son gabarit est ignoré) ; `ingestRuleMatchers` filtre par attribut (par exemple `k8s.namespace.name`) |
| `otlpExporterConfiguration` | pour les applications **déjà** instrumentées avec un SDK OpenTelemetry : le webhook injecte les variables `OTEL_EXPORTER_OTLP_*` (adresse, en-tête d'authentification) pour les signaux choisis |
| `telemetryIngest` | déploie un Collector OpenTelemetry (distribution Dynatrace) qui reçoit `otlp`, `zipkin`, `statsd`, `jaeger` |

> [!WARNING]
> **Métriques OTLP en delta.** Dynatrace demande des métriques en temporalité **delta**,
> alors que les SDK OpenTelemetry envoient par défaut des cumuls. La configuration injectée
> par l'opérateur pose `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE=delta` ; en
> configuration manuelle, ne pas l'oublier.

Le code instrumenté en OpenTelemetry de [observabilite-cluster.md](observabilite-cluster.md)
reste valable : on change la **destination**, pas l'instrumentation.

### ☁️ Sur Azure

![Dynatrace et Azure](assets/dynatrace-azure.svg)

**Azure Native Dynatrace Service** crée (ou relie) un environnement Dynatrace SaaS depuis le
portail, sous la forme d'une ressource Azure du fournisseur `Dynatrace.Observability`.

| Fonction | Fonctionnement |
|---|---|
| **Facturation** | une ressource SaaS de la Marketplace : Dynatrace sur la facture Azure |
| **Connexion** | authentification unique Microsoft Entra ID, depuis le portail |
| **Métriques** | métriques de plateforme de toutes les ressources, lues par une **identité managée système** qui a le rôle **Monitoring Reader** ; les retirer coupe la collecte |
| **Journaux** | journaux de ressources, par des **paramètres de diagnostic** posés et retirés automatiquement selon des **règles de tags** ; journal d'activité de l'abonnement en option |
| **OneAgent** | installation et désinstallation en **extension** sur les machines virtuelles, App Service, AKS et les machines Azure Arc |
| **Abonnements** | jusqu'à 20 abonnements suivis par une ressource |
| **Données** | stockées et traitées dans la région de la ressource seulement |

> [!CAUTION]
> **Par défaut, les journaux de toutes les ressources partent.** Sans règle de tags, chaque
> ressource de l'abonnement envoie ses journaux, y compris le plan de contrôle d'AKS : le
> coûteux `kube-audit` ([observabilite-cluster.md](observabilite-cluster.md)). Écrire des
> règles d'inclusion avant d'activer les journaux ; en cas de conflit, l'exclusion gagne.

> [!WARNING]
> Un verrou (lecture seule ou suppression) sur un abonnement empêche de poser ou retirer
> les paramètres de diagnostic : vérifier les verrous avant de lier l'abonnement.

### ⚖️ Dynatrace ou la pile Prometheus ?

| | Prometheus + Grafana + OpenTelemetry (ou leurs versions managées Azure) | Dynatrace |
|---|---|---|
| Stockage, alertes, tableaux de bord | à exploiter soi-même (ou services managés) | dans le tenant SaaS |
| Instrumentation des applications | SDK ou agent OpenTelemetry, ajoutés par l'équipe | module de code injecté à la création du Pod |
| Topologie (qui appelle qui, sur quel nœud) | à reconstituer à partir des labels | carte *Smartscape* du tenant |
| Configuration | objets de l'opérateur Prometheus (`ServiceMonitor`, `PrometheusRule`) | un DynaKube, plus les réglages du tenant |
| Données OpenTelemetry | natives | reçues en OTLP (export direct ou Collector) |

Les deux cohabitent : une équipe peut garder ses alertes Prometheus
([exemple 9](exemples/09-observabilite-prometheus.md)) et ajouter Dynatrace pour les traces
et la topologie.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Sorties réseau** : avec une NetworkPolicy *default-deny* en sortie
>   ([networkpolicy.md](../Concepts%20transverses/networkpolicy.md)), les Pods instrumentés ne
>   joignent plus rien. Les NetworkPolicy d'exemple de Dynatrace ouvrent toute sortie
>   externe ; la voie stricte est d'ouvrir seulement l'ActiveGate (port de conteneur
>   **9999**, HTTPS) et de vérifier que les données arrivent.
> - **Taille de l'ActiveGate** : 6 Gi de mémoire dans les exemples de l'opérateur. Prévoir la
>   place sur le pool de nœuds.
> - **Le module tourne dans l'application** : il partage le CPU et la mémoire du conteneur.
>   L'init container a ses propres ressources (30m / 30 Mi demandés par défaut).
> - **Ne pas sauter `skipCertCheck`** : `true` désactive la vérification du certificat du
>   tenant ; pour un proxy d'entreprise, donner plutôt sa CA (`trustedCAs`).
> - **Un DynaKube est un objet sensible** : qui peut le modifier choisit ce qui est injecté
>   dans les Pods des namespaces sélectionnés. RBAC en conséquence
>   ([exemple 7](exemples/07-rbac.md)).

## Références

- [Dynatrace Operator : README](https://github.com/Dynatrace/dynatrace-operator/blob/v1.11.1/README.md)
- [Dynatrace Operator : architecture](https://github.com/Dynatrace/dynatrace-operator/blob/v1.11.1/ARCHITECTURE.md)
- [Exemples de DynaKube (v1beta6)](https://github.com/Dynatrace/dynatrace-operator/tree/v1.11.1/assets/samples/dynakube/v1beta6)
- [Chart Helm de l'opérateur](https://github.com/Dynatrace/dynatrace-operator/blob/v1.11.1/config/helm/chart/default/README.md)
- [Ports et NetworkPolicy de l'opérateur](https://github.com/Dynatrace/dynatrace-operator/blob/v1.11.1/doc/network.md)
- [Documentation Dynatrace : Kubernetes](https://docs.dynatrace.com/docs/ingest-from/setup-on-k8s)
- [Azure Native Dynatrace Service](https://learn.microsoft.com/azure/partner-solutions/dynatrace/overview)
- [Gérer une ressource Dynatrace dans Azure](https://learn.microsoft.com/azure/partner-solutions/dynatrace/manage)
- [Métriques et journaux des intégrations natives Azure](https://learn.microsoft.com/azure/partner-solutions/metrics-logs)
- [Exporter OpenTelemetry vers Dynatrace (Azure Container Apps)](https://learn.microsoft.com/azure/container-apps/opentelemetry-export-dynatrace)
