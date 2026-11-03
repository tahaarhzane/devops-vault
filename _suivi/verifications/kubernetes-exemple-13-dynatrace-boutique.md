# Vérification — Kubernetes/exemples/13-dynatrace-boutique.md

Double vérification de [13-dynatrace-boutique.md](../../Kubernetes/exemples/13-dynatrace-boutique.md).

Sources : le dépôt du Dynatrace Operator au tag `v1.11.1`, la doc Kubernetes, la doc d'External Secrets, le registre public.ecr.aws et les exemples précédents du fil rouge.

Corrections apportées pendant la vérification :
- jeton dans `kv-boutique` : aucune source lisible ne confirme qu'un rôle Key Vault peut être limité à **un** secret ; l'exemple passe à un coffre dédié (`kv-boutique-dynatrace`) et à une identité dédiée ;
- capacité `dynatrace-api` retirée du DynaKube : rien ne l'utilise ici ;
- `replicas: 2` complété d'une contrainte de répartition, sans quoi les deux Pods peuvent tomber sur le même nœud ;
- règle de logs : « ne stocke que les logs de boutique » remplacé par ce que fait le code (une règle d'envoi au stockage, créée une seule fois) ;
- annotation `…/reason` : présentée comme posée « quand le webhook a relevé la cause », pas dans tous les cas.

```yaml
note: Kubernetes/exemples/13-dynatrace-boutique.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'portées vérifiées par l''opérateur : DataExport, InstallerDownload, activeGateTokenManagement.create, settings.*'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/clients/dynatrace/token/client.go
    citation: "ScopeActiveGateTokenCreate    = \"activeGateTokenManagement.create\"\n\tScopeDataExport               = \"DataExport\"\n\tScopeInstallerDownload        = \"InstallerDownload\""
  - affirmation: DataExport requise (détection de disponibilité des hôtes activée par défaut dans le chart)
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: 'hostAvailabilityDetection: true'
  - affirmation: settings facultatives pour l'API Kubernetes et les logs
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/feature.go
    citation: "Name: \"Kubernetes API Monitoring\",\n\t\t\tOptionalScopes: []string{\n\t\t\t\ttokenclient.ScopeSettingsRead,\n\t\t\t\ttokenclient.ScopeSettingsWrite},"
  - affirmation: création de la règle de logs dans le tenant (API settings)
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/clients/dynatrace/settings/logmonitoring.go
    citation: logMonitoringSettingsSchemaID = "builtin:logmonitoring.log-storage-settings"
  - affirmation: rôle de l'exemple 10 donné sur tout kv-boutique
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 : `--scope "$KV_ID"` (le coffre entier) pour Key Vault Secrets User et Key Vault Secrets Officer'
  - affirmation: 'commandes Azure du coffre et de l''identité : mêmes options que l''exemple 10'
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 : az keyvault create --enable-purge-protection --enable-rbac-authorization, az identity federated-credential create avec --audience api://AzureADTokenExchange'
  - affirmation: 'ESO : authentification WorkloadIdentity par ServiceAccount référencé'
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: 'authType: WorkloadIdentity'
  - affirmation: chart 1.11.1 publié dans le registre OCI
    source: https://public.ecr.aws/v2/dynatrace/dynatrace-operator/manifests/1.11.1
    manuel: 'lu le 2026-11-03 par l''API du registre public.ecr.aws : le tag 1.11.1 est un artefact de type application/vnd.cncf.helm.config.v1+json (chart Helm) ; le tag v1.11.1 est l''image de l''opérateur'
  - affirmation: installation Helm OCI
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/README.md
    citation: helm install dynatrace-operator oci://public.ecr.aws/dynatrace/dynatrace-operator  -n dynatrace --create-namespace --atomic
  - affirmation: 'webhook : 2 réplicas par défaut'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: 'replicas: 2 # Will be ignored when `highAvailability` is false, just for migration purposes.'
  - affirmation: CSI driver activé par défaut, un par nœud
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: "csidriver:\n  enabled: true"
  - affirmation: image de l'init container = image de l'opérateur
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/handler/injection/init.go
    citation: "Name:            dtwebhook.InstallContainerName,\n\t\tImage:           h.webhookPodImage,"
  - affirmation: image par défaut public.ecr.aws/dynatrace/dynatrace-operator:v<version>
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/_helpers.tpl
    citation: '{{- printf "%s:v%s" "public.ecr.aws/dynatrace/dynatrace-operator" .Chart.AppVersion }}'
  - affirmation: validation après mutation
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/admission-controllers.md
    citation: The admission control process proceeds in two phases. In the first phase, mutating admission controllers are run. In the second phase, validating admission controllers are run.
  - affirmation: la politique de l'exemple 11 lit aussi les images des initContainers
    source: Kubernetes/exemples/11-politique-admission.md
    manuel: 'relu dans l''exemple 11 : variable images = containers + initContainers, comparées aux préfixes du ConfigMap politiques/registres-autorises'
  - affirmation: 'routing : trafic des OneAgent par l''ActiveGate'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/README.md
    citation: '`routing` routes OneAgent traffic through the ActiveGate'
  - affirmation: 'labels des Pods ActiveGate : name = activegate, created-by = DynaKube'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/activegate/internal/statefulset/statefulset.go
    citation: return k8slabel.NewAppLabels(k8slabel.ActiveGateComponentLabel, statefulSetBuilder.dynakube.Name, consts.MultiActiveGateName, version)
  - affirmation: ActiveGateComponentLabel = activegate
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/util/kubernetes/fields/k8slabel/labels.go
    citation: ActiveGateComponentLabel    = "activegate"
  - affirmation: 'labels de sélection : name, created-by, managed-by'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/util/kubernetes/fields/k8slabel/labels.go
    citation: "AppNameLabel:      labels.Name,\n\t\tAppCreatedByLabel: labels.CreatedBy,\n\t\tAppManagedByLabel: labels.ManagedBy,"
  - affirmation: 'les NetworkPolicy de Dynatrace sélectionnent l''ActiveGate par app.kubernetes.io/name: activegate'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/calico/activegate-policy.yaml
    citation: 'app.kubernetes.io/name: activegate'
  - affirmation: port de conteneur HTTPS 9999
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/doc/network.md
    citation: '`TCP 9999`: HTTPS container port'
  - affirmation: port 443 côté Service
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/activegate/consts/consts.go
    citation: "HTTPSServicePort     = 443\n\tHTTPSContainerPort   = 9999"
  - affirmation: 'NetworkPolicy d''exemple Dynatrace : toute sortie externe'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/calico/agent-policy.yaml
    citation: "# Allow external traffic for e.g. Cluster API requests\n  - to:\n    - ipBlock:\n        cidr: 0.0.0.0/0"
  - affirmation: Secret au nom du DynaKube sans spec.tokens
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_props.go
    citation: "if tkns := dk.Spec.Tokens; tkns != \"\" {\n\t\treturn tkns\n\t}\n\n\treturn dk.Name"
  - affirmation: clé apiToken
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/token/tokens.go
    citation: APIKey        = "apiToken"
  - affirmation: feature flags dans les annotations du DynaKube
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/flag.go
    citation: FFPrefix   = "feature.dynatrace.com/"
  - affirmation: 'automatic-injection false : Pods annotés seulement'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/exp/injection.go
    citation: // or if pods need to be opted-in one by one ("automatic-injection=false").
  - affirmation: l'annotation du Pod l'emporte sur le défaut
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/mutator.go
    citation: enabledOnPod := maputils.GetFieldBool(request.Pod.Annotations, AnnotationInject, request.DynaKube.FF().IsAutomaticInjection())
  - affirmation: même règle pour l'enrichissement
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/metadata/mutator.go
    citation: request.DynaKube.FF().IsAutomaticInjection())
  - affirmation: 'label-version-detection : version et produit d''après les labels'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/versionlabel.go
    citation: "ReleaseVersionEnv: \"metadata.labels['app.kubernetes.io/version']\",\n\t\tReleaseProductEnv: \"metadata.labels['app.kubernetes.io/part-of']\","
  - affirmation: noms des variables DT_RELEASE_*
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: "ReleaseVersionEnv      = \"DT_RELEASE_VERSION\"\n\tReleaseProductEnv      = \"DT_RELEASE_PRODUCT\""
  - affirmation: labels version et part-of déjà posés par le chart
    source: Kubernetes/exemples/02-deployment-helm.md
    manuel: 'relu dans l''exemple 2 : app.kubernetes.io/part-of: boutique et app.kubernetes.io/version dans le gabarit du Pod ; rendu 2.4.1'
  - affirmation: namespaceSelector pour l'enrichissement
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/metadataenrichment/spec.go
    citation: // The namespaces where you want Dynatrace Operator to inject enrichment.
  - affirmation: namespaceSelector pour le module
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/oneagent/spec.go
    citation: // Applicable only for applicationMonitoring or cloudNativeFullStack configuration types. The namespaces where you want Dynatrace Operator to inject.
  - affirmation: 'ingestRuleMatchers : attribut et valeurs'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/logmonitoring/ingestrulematchers.go
    citation: Attribute string `json:"attribute,omitempty"`
  - affirmation: règle créée avec send-to-storage
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/clients/dynatrace/settings/logmonitoring.go
    citation: 'SendToStorage:   true,'
  - affirmation: 'règle créée une seule fois : rien si elle existe'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/controllers/dynakube/logmonitoring/logmonsettings/reconciler.go
    citation: log.Info("there are already settings", "settings", logMonitoringSettings)
  - affirmation: pas de module de logs autonome avec des OneAgent sur les nœuds
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/logmonitoring/props.go
    citation: return lm.IsEnabled() && !lm.enabledDependencies.hostAgents
  - affirmation: 'replicas : un par défaut implicite (champ facultatif)'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/activegate/spec.go
    citation: // Amount of replicas for your ActiveGates
  - affirmation: topologySpreadConstraints de l'ActiveGate
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/activegate/spec.go
    citation: // Adds TopologySpreadConstraints for the ActiveGate pods
  - affirmation: ressources de l'ActiveGate dans les exemples
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/assets/samples/dynakube/v1beta6/cloudNativeFullStack.yaml
    citation: "resources:\n      requests:\n        cpu: 200m\n        memory: 6Gi\n      limits:\n        cpu: 1000m\n        memory: 6Gi"
  - affirmation: phase Running
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/status/phase.go
    citation: Running   DeploymentPhase = "Running"
  - affirmation: colonne Status = .status.phase
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/api/latest/dynakube/dynakube_types.go
    citation: // +kubebuilder:printcolumn:name="Status",type=string,JSONPath=`.status.phase`
  - affirmation: label d'instance sur le namespace
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/config.go
    citation: InjectionInstanceLabel = "dynakube.internal.dynatrace.com/instance"
  - affirmation: kubernetes.io/metadata.name posé automatiquement
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: '`kubernetes.io/metadata.name` on all namespaces.'
  - affirmation: 'ESO : condition SecretSynced'
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 (sortie de kubectl describe externalsecret : Reason SecretSynced, Type Ready)'
  - affirmation: 'webhook : créations de Pods seulement'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/templates/Common/webhook/mutatingwebhookconfiguration.yaml
    citation: "operations: [ \"CREATE\" ]\n        resources: [ \"pods\" ]"
  - affirmation: annotation injected à true
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/mutator.go
    citation: pod.Annotations[AnnotationInjected] = "true"
  - affirmation: annotation reason
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: AnnotationReason   = AnnotationPrefix + ".dynatrace.com/reason"
  - affirmation: LD_PRELOAD
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/pkg/webhook/mutation/pod/mutator/oneagent/config.go
    citation: PreloadEnv           = "LD_PRELOAD"
  - affirmation: 'webhook en Ignore : Pod créé sans injection'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/config/helm/chart/default/values.yaml
    citation: "mutatingWebhook:\n    failurePolicy: Ignore"
  - affirmation: maxUnavailable 0 dans le chart de l'exemple 2
    source: Kubernetes/exemples/02-deployment-helm.md
    manuel: 'relu dans l''exemple 2 : rollingUpdate maxSurge 1, maxUnavailable 0'
  - affirmation: 'Deployment bloqué : ReplicaFailure'
    source: Kubernetes/exemples/11-politique-admission.md
    manuel: 'relu dans l''exemple 11 : un Deployment dont les Pods sont refusés montre ReplicaFailure True FailedCreate'
  - affirmation: 'contrôleur de nœuds : nœuds retirés normalement'
    source: https://raw.githubusercontent.com/Dynatrace/dynatrace-operator/v1.11.1/ARCHITECTURE.md
    citation: Used for notifying the Dynatrace Environment if a node goes down in an expected way. So the users will not see false positives in the Dynatrace UI.
  - affirmation: ESO relit le coffre selon refreshInterval
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 : refreshInterval 1h, « relit le coffre toutes les heures »'
```
