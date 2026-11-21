# Vérification — Kubernetes/dynatrace.md

Double vérification de [dynatrace.md](../../Kubernetes/dynatrace.md).

Sources : le dépôt du Dynatrace Operator au tag `v1.11.1` (code, chart Helm, exemples), la doc Microsoft (Azure Native Dynatrace Service, Container Apps), la doc Kubernetes et la spécification OpenTelemetry. La doc web de Dynatrace (docs.dynatrace.com) n'est pas téléchargeable depuis l'environnement de vérification : rien n'en est cité.

Corrections apportées pendant la vérification :
- `dynatrace-api` : aucune source ne la décrit ; la note ne lui prête plus de rôle (option `restInterface` de l'ActiveGate) ;
- `classicFullStack` : l'usage du CSI driver n'est pas documenté, case laissée vide ;
- `kubernetes-monitoring` : « objets et événements » remplacé par « surveillance de l'API Kubernetes » (formulation du README) ;
- logs : la collecte « par le OneAgent » réduite à ce que dit le code (pas de module autonome quand des OneAgent tournent sur les nœuds) ;
- module de code : « traces, métriques, logs, topologie » retiré du schéma, non sourcé ;
- journal d'activité Azure : envoyé **en option** (case à cocher à la création), pas par défaut ; tableau et schéma corrigés.

```yaml
note: Kubernetes/dynatrace.md
verifie_le: 2026-11-03
verifications:
  - affirmation: l'opérateur déploie un ou plusieurs composants Dynatrace à partir d'une ressource personnalisée
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: for a given `CustomResource`(CR) provided by the user, the `Operator` will deploy _one or several_ Dynatrace components into the Kubernetes Environment.
  - affirmation: l'opérateur tient les composants à jour
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: The `Operator` not only deploys the different Dynatrace components, but also keeps them up to date.
  - affirmation: namespace dynatrace pour l'opérateur
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: The Dynatrace Operator acts on its separate namespace `dynatrace`.
  - affirmation: API la plus récente v1beta6
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // +versionName=v1beta6
  - affirmation: 'webhook : modifie les Pods (injection)'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: Injects init containers, volumes, environment variables, and annotations into user pods for application monitoring
  - affirmation: 'webhook : valide les DynaKube avant leur application'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: Validates DynaKube and EdgeConnect CRs to catch misconfigurations before they're applied
  - affirmation: 'webhook : 2 réplicas par défaut'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: 'replicas: 2 # Will be ignored when `highAvailability` is false, just for migration purposes.'
  - affirmation: 'webhook : PDB minAvailable 1'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: "podDisruptionBudget:\n    minAvailable: 1"
  - affirmation: 'CSI driver : partage des binaires entre Pods d''un nœud, cache des téléchargements'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: The CSI driver optimizes disk space usage by sharing OneAgent binaries across multiple pods on the same node and improves startup performance by caching downloads.
  - affirmation: 'CSI driver : volumes host pour le OneAgent du nœud'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: These volumes are just an empty directory on the node, and are used by the host OneAgents to persist their data.
  - affirmation: 'OneAgent : un Pod par nœud (DaemonSet)'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/oneagent/spec.go
    citation: // Has a single OneAgent per node via DaemonSet.
  - affirmation: 'hostMonitoring : surveille les nœuds'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: '`hostMonitoring` is only monitoring the hosts (i.e. nodes) in the cluster without app-only injection'
  - affirmation: 'init container : prépare le module et l''enrichissement'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: After downloading the code modules, it configures the OneAgent for the specific application and sets up metadata enrichment.
  - affirmation: 'ActiveGate : StatefulSet'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: Manages ActiveGate StatefulSets
  - affirmation: ActiveGate routing
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: '`routing` routes OneAgent traffic through the ActiveGate'
  - affirmation: ActiveGate kubernetes-monitoring
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: '`kubernetes-monitoring` allows monitoring of the Kubernetes API'
  - affirmation: 'autres capacités : dynatrace-api (restInterface), metrics-ingest, debugging'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/activegate/spec.go
    citation: "DisplayName:  \"dynatrace-api\",\n\t\tArgumentName: \"restInterface\","
  - affirmation: capacité debugging
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/activegate/spec.go
    citation: 'DisplayName:  "debugging",'
  - affirmation: 'composants supplémentaires : logs, Collector OpenTelemetry, KSPM, extensions limitées'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: 'Disclaimer: Only a limited number of extensions are supported by the operator.'
  - affirmation: Collector OpenTelemetry déployé par telemetryIngest
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // When a TelemetryIngestSpec is provided, the OTEL collector is deployed by the operator.
  - affirmation: distribution Dynatrace du Collector
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/telemetryIngest.yaml
    citation: 'repository: public.ecr.aws/dynatrace/dynatrace-otel-collector'
  - affirmation: 'contrôleur de nœuds : prévient Dynatrace d''un nœud retiré normalement, pas de fausse alerte'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: Used for notifying the Dynatrace Environment if a node goes down in an expected way. So the users will not see false positives in the Dynatrace UI.
  - affirmation: un seul mode OneAgent par DynaKube
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // You can't enable more than one module (classicFullStack, cloudNativeFullStack, hostMonitoring, or applicationMonitoring).
  - affirmation: 'cloudNativeFullStack : OneAgent par nœud + injection par le webhook selon les namespaces + CSI'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/oneagent/spec.go
    citation: "// dynatrace-webhook injects into application pods based on labeled namespaces.\n\t// Has a CSI driver per node via DaemonSet to provide binaries to pods."
  - affirmation: cloudNativeFullStack combine applicationMonitoring et hostMonitoring
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: '`cloudNativeFullStack` is a combination of `applicationMonitoring` and `hostMonitoring`'
  - affirmation: 'applicationMonitoring : CSI facultatif, cache'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: CSI Driver can be enabled to cache OneAgent downloads per node
  - affirmation: 'hostMonitoring : CSI pour un volume inscriptible, OneAgent en lecture seule'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: CSI Driver is used to provide a writeable volume for the Oneagent as it's running in read-only mode
  - affirmation: hostMonitoring n'injecte pas
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/oneagent/spec.go
    citation: // Doesn't inject into application pods.
  - affirmation: 'classicFullStack : injection par le OneAgent DaemonSet'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/oneagent/spec.go
    citation: // Injection is performed via the same OneAgent DaemonSet.
  - affirmation: classicFullStack incompatible registre public / jetons plateforme ; conseil cloudNativeFullStack
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/public_registry.go
    citation: The DynaKube's specification uses classicFullStack, which is not compatible with the public registry feature or platform tokens. Consider upgrading to cloudNativeFullStack.
  - affirmation: un seul OneAgent par nœud
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/oneagent.go
    citation: Only one Agent per node is supported.
  - affirmation: 'un namespace : un seul DynaKube injecteur'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/namespace_selector.go
    citation: The DynaKube's specification tries to inject into namespaces where another Dynakube already injects into, which is not supported.
  - affirmation: label posé sur les namespaces retenus
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/config.go
    citation: "// InjectionInstanceLabel can be set in a Namespace and indicates the corresponding DynaKube object assigned to it.\n\tInjectionInstanceLabel = \"dynakube.internal.dynatrace.com/instance\""
  - affirmation: l'opérateur ajoute ce label au namespace
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/injection/namespace/mapper/mapper.go
    citation: ns.Labels[dtwebhook.InjectionInstanceLabel] = dkName
  - affirmation: 'sélecteur vide : tous les objets'
    source: https://raw.githubusercontent.com/kubernetes/apimachinery/master/pkg/apis/meta/v1/types.go
    citation: An empty label selector matches all objects.
  - affirmation: 'exclusions par défaut : namespace de l''opérateur, kube-*, openshift, gke-*, gmp-*'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/injection.go
    citation: "fmt.Sprintf(\"^%s$\", ns),\n\t\t\"^kube-.*\",\n\t\t\"^openshift(-.*)?\",\n\t\t\"^gke-.*\",\n\t\t\"^gmp-.*\","
  - affirmation: 'webhook de mutation : créations de Pods seulement, namespaces portant le label'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/Common/webhook/mutatingwebhookconfiguration.yaml
    citation: "operations: [ \"CREATE\" ]\n        resources: [ \"pods\" ]\n        scope: Namespaced\n    namespaceSelector:\n      matchExpressions:\n        - key: dynakube.internal.dynatrace.com/instance\n          operator: Exists"
  - affirmation: nom du MutatingWebhookConfiguration
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/Common/webhook/mutatingwebhookconfiguration.yaml
    citation: "kind: MutatingWebhookConfiguration\nmetadata:\n  name: dynatrace-webhook"
  - affirmation: init container nommé dynatrace-operator
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/config.go
    citation: InstallContainerName = "dynatrace-operator"
  - affirmation: image de l'init container = image du webhook
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/handler/injection/init.go
    citation: "Name:            dtwebhook.InstallContainerName,\n\t\tImage:           h.webhookPodImage,"
  - affirmation: image du webhook lue dans DT_OPERATOR_IMAGE
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/register.go
    citation: webhookImage := os.Getenv(k8senv.DTOperatorImageEnvName)
  - affirmation: DT_OPERATOR_IMAGE = image de l'opérateur (chart)
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/_helpers.tpl
    citation: "- name: DT_OPERATOR_IMAGE\n  value: {{ include \"dynatrace-operator.image\" . }}"
  - affirmation: LD_PRELOAD posé sur les conteneurs
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: PreloadEnv           = "LD_PRELOAD"
  - affirmation: chemin d'installation par défaut
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: DefaultInstallPath = "/opt/dynatrace/oneagent-paas"
  - affirmation: annotation injected à true
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/mutator.go
    citation: pod.Annotations[AnnotationInjected] = "true"
  - affirmation: module depuis le CSI ou téléchargé
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: '1. CSI-backed: Uses pre-downloaded'
  - affirmation: téléchargement direct sans CSI
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: '2. Direct download: Fetches'
  - affirmation: annotation oneagent inject au niveau du Pod
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: // AnnotationOneAgentInject can be set at pod level to enable/disable OneAgent injection.
  - affirmation: annotation metadata-enrichment inject au niveau du Pod
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/metadata/config.go
    citation: // AnnotationMetadataEnrichmentInject can be set at pod level to enable/disable metadata-enrichment injection.
  - affirmation: 'dynatrace.com/inject false : aucune injection'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/config.go
    citation: // AnnotationDynatraceInject is set to "false" on the Pod to indicate that does not want any injection.
  - affirmation: 'failure-policy fail : code 1 ; défaut silent'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/config.go
    citation: "// AnnotationFailurePolicy can be set on a Pod to control what the init container does on failures. When set to\n\t// \"fail\", the init container will exit with error code 1. Defaults to \"silent\"."
  - affirmation: 'automatic-injection false : sur demande'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/injection.go
    citation: // or if pods need to be opted-in one by one ("automatic-injection=false").
  - affirmation: préfixe des feature flags
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/flag.go
    citation: FFPrefix   = "feature.dynatrace.com/"
  - affirmation: feature flags lus dans les annotations du DynaKube
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_props.go
    citation: return exp.NewFlags(dk.Annotations,
  - affirmation: 'ignored-namespaces : liste JSON d''expressions régulières'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/injection.go
    citation: err := json.Unmarshal([]byte(raw), ignoredNamespaces)
  - affirmation: noms des namespaces comparés par expression régulière
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/injection/namespace/mapper/mapper.go
    citation: if matched, _ := regexp.MatchString(pattern, namespaceName); matched {
  - affirmation: 'label-version-detection : variables d''après les labels'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/injection.go
    citation: // IsLabelVersionDetection is a feature flag to enable injecting additional environment variables based on user labels.
  - affirmation: DT_RELEASE_VERSION / DT_RELEASE_PRODUCT d'après app.kubernetes.io/version et part-of
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/versionlabel.go
    citation: "ReleaseVersionEnv: \"metadata.labels['app.kubernetes.io/version']\",\n\t\tReleaseProductEnv: \"metadata.labels['app.kubernetes.io/part-of']\","
  - affirmation: webhook en failurePolicy Ignore, délai 10 s
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: "mutatingWebhook:\n    failurePolicy: Ignore\n    timeoutSeconds: 10"
  - affirmation: validation après mutation
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: The admission control process proceeds in two phases. In the first phase, mutating admission controllers are run. In the second phase, validating admission controllers are run.
  - affirmation: 'apiUrl avec /api ; SaaS : identifiant d''environnement'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // Dynatrace apiUrl, including the /api path at the end. For SaaS, set YOUR_ENVIRONMENT_ID to your environment ID.
  - affirmation: forme live.dynatrace.com
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/cloudNativeFullStack.yaml
    citation: 'apiUrl: https://ENVIRONMENTID.live.dynatrace.com/api'
  - affirmation: 'tenant immuable : supprimer et recréer'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/api_url.go
    citation: The DynaKube's specification mutated the tenant in the API URL although it is immutable. Please delete the CR and then apply a new one
  - affirmation: 'Secret : spec.tokens, sinon nom du DynaKube'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_props.go
    citation: "if tkns := dk.Spec.Tokens; tkns != \"\" {\n\t\treturn tkns\n\t}\n\n\treturn dk.Name"
  - affirmation: clés apiToken, dataIngestToken, paasToken
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/tokens.go
    citation: "PaaSKey       = \"paasToken\"\n\tAPIKey        = \"apiToken\"\n\tDataIngestKey = \"dataIngestToken\""
  - affirmation: apiToken obligatoire
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/reader.go
    citation: the API token is missing from the token secret
  - affirmation: 'apiToken : création du jeton ActiveGate'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name:           \"Automatic ActiveGate Token Creation\",\n\t\t\tRequiredScopes: []string{tokenclient.ScopeActiveGateTokenCreate},"
  - affirmation: 'apiToken : téléchargement de l''installeur sans paasToken'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name:           \"Download Installer\",\n\t\t\tRequiredScopes: []string{tokenclient.ScopeInstallerDownload},\n\t\t\tIsEnabled: func(_ dynakube.DynaKube) bool {\n\t\t\t\treturn !paasTokenExists"
  - affirmation: 'DataExport : problèmes, événements, métriques, topologie'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name:           \"Access problem and event feed, metrics, and topology\",\n\t\t\tRequiredScopes: []string{tokenclient.ScopeDataExport},"
  - affirmation: settings.read / settings.write facultatives pour la surveillance de l'API Kubernetes
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name: \"Kubernetes API Monitoring\",\n\t\t\tOptionalScopes: []string{\n\t\t\t\ttokenclient.ScopeSettingsRead,\n\t\t\t\ttokenclient.ScopeSettingsWrite},"
  - affirmation: settings facultatives pour les logs
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name: \"LogMonitoring\",\n\t\t\tOptionalScopes: []string{"
  - affirmation: settings.read pour les règles d'enrichissement
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name:           \"MetadataEnrichment Rules\",\n\t\t\tOptionalScopes: []string{tokenclient.ScopeSettingsRead},"
  - affirmation: noms exacts des portées
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/clients/dynatrace/token/client.go
    citation: "ScopeActiveGateTokenCreate    = \"activeGateTokenManagement.create\"\n\tScopeDataExport               = \"DataExport\"\n\tScopeInstallerDownload        = \"InstallerDownload\"\n\tScopeLogsIngest               = \"logs.ingest\"\n\tScopeMetricsIngest            = \"metrics.ingest\"\n\tScopeOpenTelemetryTraceIngest = \"openTelemetryTrace.ingest\"\n\tScopeSettingsRead             = \"settings.read\"\n\tScopeSettingsWrite            = \"settings.write\""
  - affirmation: 'dataIngestToken : metrics-ingest'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name:           \"Data Ingest\",\n\t\t\tRequiredScopes: []string{tokenclient.ScopeMetricsIngest},\n\t\t\tIsEnabled: func(dk dynakube.DynaKube) bool {\n\t\t\t\treturn dk.ActiveGate().IsMetricsIngestEnabled()"
  - affirmation: 'dataIngestToken : telemetryIngest OTLP (metrics, traces, logs)'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name: \"Telemetry Ingest OTLP\",\n\t\t\tRequiredScopes: []string{\n\t\t\t\ttokenclient.ScopeMetricsIngest,\n\t\t\t\ttokenclient.ScopeOpenTelemetryTraceIngest,\n\t\t\t\ttokenclient.ScopeLogsIngest,"
  - affirmation: paasToken déprécié, ignoré avec un jeton plateforme
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/paastoken.go
    citation: token in the spec.tokens secret is deprecated. It will be ignored because the
  - affirmation: installation Helm OCI
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/README.md
    citation: helm install dynatrace-operator oci://public.ecr.aws/dynatrace/dynatrace-operator  -n dynatrace --create-namespace --atomic
  - affirmation: CRD installées par le chart
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: 'installCRD: true'
  - affirmation: Kubernetes 1.25 minimum
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/Chart.yaml
    citation: 'kubeVersion: ''>=1.25.0-0'''
  - affirmation: 'nom du DynaKube : base du nom des objets'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/dynakube_name.go
    citation: because it is the base for the name of resources related to the DynaKube.
  - affirmation: 'metadataEnrichment : false par défaut'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/metadataenrichment/spec.go
    citation: // Enables MetadataEnrichment, `false` by default.
  - affirmation: 'capabilities : ensemble'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/activegate/spec.go
    citation: "// +listType=set\n\tCapabilities []CapabilityDisplayName"
  - affirmation: ressources de l'ActiveGate dans les exemples
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/cloudNativeFullStack.yaml
    citation: "resources:\n      requests:\n        cpu: 200m\n        memory: 6Gi\n      limits:\n        cpu: 1000m\n        memory: 6Gi"
  - affirmation: colonnes ApiUrl, Status (phase), Age ; noms courts dk, dks
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: '// +kubebuilder:resource:path=dynakubes,scope=Namespaced,categories=dynatrace,shortName={dk,dks}

  // +kubebuilder:printcolumn:name="ApiUrl",type=string,JSONPath=`.spec.apiUrl`

  // +kubebuilder:printcolumn:name="Status",type=string,JSONPath=`.status.phase`'
  - affirmation: 'AKS : installation depuis la ressource Dynatrace du portail'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/manage.md
    citation: To monitor resources for AKS, select **Dynatrace environment config** > **Azure Kubernetes Services** in the left pane.
  - affirmation: métadonnées Kubernetes (namespace, Pod, labels)
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: generates metadata files containing Kubernetes attributes (namespace, pod name, labels, etc.)
  - affirmation: enrichissement forcé avec l'injection du module
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/metadata_enrichment.go
    citation: metadataEnrichment.enabled is set to false, but OneAgent injection is enabled (applicationMonitoring/cloudNativeFullstack). Metadata enrichment will still be applied and this setting is ignored.
  - affirmation: 'resourceAttributes : appliqués à chaque composant qui les accepte'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // Global default resource attributes applied to every component that supports resource attributes.
  - affirmation: 'plus de 10 attributs : avertissement de surcoût'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/resource_attributes.go
    citation: which exceeds the recommended limit of 10. Attributes increase ingestion volume resulting in higher ingest cost.
  - affirmation: 'logs : module autonome seulement sans OneAgent sur les nœuds'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/logmonitoring/props.go
    citation: return lm.IsEnabled() && !lm.enabledDependencies.hostAgents
  - affirmation: 'module autonome : DaemonSet'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: '[`logmonitoring`](./pkg/controllers/dynakube/logmonitoring/): Handles log monitoring components'
  - affirmation: 'module autonome : image obligatoire'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/logmonitoring.go
    citation: The Dynakube's specification specifies standalone Log monitoring, but no image repository/tag is configured.
  - affirmation: gabarit ignoré avec un OneAgent
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/validation/dynakube/logmonitoring.go
    citation: section is skipped as the `spec.oneagent` section is also configured.
  - affirmation: ingestRuleMatchers par attribut k8s.namespace.name
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/logMonitoring.yaml
    citation: '#   - attribute: "k8s.namespace.name"'
  - affirmation: 'OTLP : variables d''exporteur injectées'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/otlp/exporter/env.go
    citation: OTLPExporterEndpointEnv = "OTEL_EXPORTER_OTLP_ENDPOINT"
  - affirmation: 'OTLP : en-tête d''authentification'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/otlp/exporter/env.go
    citation: OTLPAuthorizationHeader = "authorization=Api-Token $(DT_API_TOKEN)"
  - affirmation: 'OTLP : signaux metrics, traces, logs'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/otlp/spec.go
    citation: // Enables the automatic OTLP exporter configuration for Traces
  - affirmation: 'OTLP : l''application doit être instrumentée avec un SDK'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/container-apps/opentelemetry-export-dynatrace.md
    citation: Your application must also be instrumented to emit traces, metrics, and logs by using an OpenTelemetry SDK.
  - affirmation: 'telemetryIngest : protocoles otlp, zipkin, statsd, jaeger'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/telemetryIngest.yaml
    citation: "protocols:\n    - otlp\n    - zipkin\n    - statsd\n    - jaeger"
  - affirmation: Dynatrace exige la temporalité delta
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/container-apps/opentelemetry-export-dynatrace.md
    citation: Dynatrace requires `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE=DELTA` to ingest metrics.
  - affirmation: 'SDK OpenTelemetry : cumul par défaut'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/metrics/sdk_exporters/otlp.md
    citation: MUST set temporality preference to Cumulative for all instrument kinds by default.
  - affirmation: l'opérateur injecte la temporalité delta
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/otlp/exporter/injectors.go
    citation: addEnvVarLiteralValue(c, OTLPMetricsExporterTemporalityPreference, OTLPMetricsExporterAggregationTemporalityDelta)
  - affirmation: valeur delta
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/otlp/exporter/env.go
    citation: OTLPMetricsExporterAggregationTemporalityDelta = "delta"
  - affirmation: 'Azure : fournisseur Dynatrace.Observability'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: You can create and manage the Dynatrace resources using the Azure portal through a resource provider named `Dynatrace.Observability`.
  - affirmation: 'Azure : Dynatrace exploite le SaaS'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: Dynatrace owns and runs the software as a service (SaaS) application including the Dynatrace environments created through this experience.
  - affirmation: 'Azure : facture unique'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: Get a single bill for all the resources you consume on Azure, including Dynatrace.
  - affirmation: 'Azure : ressource SaaS de la Marketplace pour la facturation'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: This resource is used for billing purposes.
  - affirmation: 'Azure : SSO'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: Sign in once in the Azure portal and seamlessly transition to Dynatrace portal when needed.
  - affirmation: 'Azure : métriques de toutes les ressources par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: Metrics are collected for all Azure resources by default.
  - affirmation: 'Azure : identité managée système + Monitoring Reader'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: For metrics, the system automatically creates a system managed identity and assigns it the Monitoring Reader role, which is required for data collection. If you remove this identity or role assignment, metric collection stops.
  - affirmation: 'Azure : journaux de ressources par défaut pour toutes les ressources'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: By default, platform logs (Azure resource logs) for all resources in the subscription are enabled and sent to the partner.
  - affirmation: 'Azure : paramètres de diagnostic posés et retirés selon les tags'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: Diagnostic settings are automatically added to newly matching resources and removed from resources that no longer match.
  - affirmation: 'Azure : exclusion prioritaire'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: If there's a conflict between inclusion and exclusion rules, exclusion takes priority.
  - affirmation: 'Azure : un journal d''activité par abonnement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/metrics-logs.md
    citation: There's a single activity log for each Azure subscription.
  - affirmation: 'Azure : journal d''activité en option à la création'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/create.md
    citation: Select **Subscription activity logs** to send subscription-level logs to Dynatrace.
  - affirmation: 'Azure : OneAgent sur VM, App Service, AKS, Arc'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/manage.md
    citation: You can install Dynatrace OneAgents on virtual machines, App Service extensions, Azure Kubernetes Services (AKS), and Azure Arc Machines.
  - affirmation: 'Azure : installation et désinstallation'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: Provides a single experience to install and uninstall Dynatrace OneAgent on virtual machines and App Services.
  - affirmation: 'Azure : 20 abonnements'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/manage.md
    citation: You can link to as many as 20 subscriptions.
  - affirmation: 'Azure : données dans la région'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/overview.md
    citation: Azure Native Dynatrace Service stores and processes customer data only in the region where the service was deployed.
  - affirmation: 'AKS : kube-audit coûteux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/monitor-aks.md
    citation: You can incur substantial cost when you collect resource logs for AKS, particularly for _kube-audit_ logs.
  - affirmation: 'verrous : empêchent les paramètres de diagnostic'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/manage.md
    citation: Scope locks can prevent the addition and removal of diagnostic settings.
  - affirmation: 'tenant : Smartscape, tableaux de bord, logs'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/partner-solutions/dynatrace/manage.md
    citation: '**Get started** provides access to Dashboards, Logs, and Smartscape Topology.'
  - affirmation: 'NetworkPolicy d''exemple : toute sortie externe'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/calico/agent-policy.yaml
    citation: "# Allow external traffic for e.g. Cluster API requests\n  - to:\n    - ipBlock:\n        cidr: 0.0.0.0/0"
  - affirmation: 'ActiveGate : port de conteneur HTTPS 9999'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/doc/network.md
    citation: '`TCP 9999`: HTTPS container port'
  - affirmation: 'init container : 30m / 30Mi demandés'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/handler/injection/init.go
    citation: 'Requests: k8sresource.NewResourceList("30m", "30Mi"),'
  - affirmation: skipCertCheck désactive la vérification
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // Disable certificate check for the connection between Dynatrace Operator and the Dynatrace Cluster.
  - affirmation: 'trustedCAs : CA personnalisées'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // Adds custom RootCAs from a configmap. Put the certificate under certs within your configmap.
  - affirmation: comparatif, rôle de la CA d'un proxy, RBAC sur le DynaKube
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    manuel: 'raisonnement de la note (pas une affirmation de la doc) : le module tourne dans le processus de l''application (LD_PRELOAD), un DynaKube décide de ce qui est injecté ; comparatif Prometheus relu dans l''exemple 9 et observabilite-cluster.md'
```
