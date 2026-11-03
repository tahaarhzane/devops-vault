---
titre: Exemple 13 — Dynatrace sur aks-boutique (opérateur, DynaKube, injection dans catalogue-api)
domaine: Kubernetes
tags: [kubernetes, exemple, dynatrace, observabilite, oneagent, activegate, aks, external-secrets, networkpolicy]
derniere_revision: 2026-11-03
---

# Exemple 13 — Dynatrace sur aks-boutique

## Contexte

Treizième exemple du [fil rouge](README.md). Les alertes Prometheus de
[l'exemple 9](09-observabilite-prometheus.md) disent **que** quelque chose va mal ; elles ne
disent pas **où** une requête lente de `catalogue-api` perd son temps. On ajoute Dynatrace
au cluster `aks-boutique` pour les traces de l'API, la topologie du cluster et les logs de
`boutique`. Le fonctionnement général (composants, modes, injection, jetons) est dans
[dynatrace.md](../dynatrace.md) ; ici, on l'applique en respectant ce qui est déjà en place :

| Déjà en place | Conséquence pour Dynatrace |
|---|---|
| NetworkPolicy *default-deny* en sortie dans `boutique` ([exemple 5](05-exposition-networkpolicy.md)) | sans règle de plus, l'API instrumentée ne joint pas l'ActiveGate : NetworkPolicy `allow-dynatrace` |
| Role `deployer` de la CI limité à `boutique` ([exemple 7](07-rbac.md)) | la CI ne touche ni au namespace `dynatrace` ni au DynaKube : seul l'administrateur décide de ce qui est injecté |
| les secrets viennent de Key Vault par External Secrets ([exemple 10](10-secret-key-vault.md)) | le jeton Dynatrace aussi, dans un coffre à part |
| politique d'admission : images des seuls registres autorisés ([exemple 11](11-politique-admission.md)) | l'init container injecté vient de `public.ecr.aws` : à **autoriser avant** la première injection |
| montées de version AKS par surge et drain ([exemple 12](12-montee-version-aks.md)) | l'opérateur signale à Dynatrace les nœuds retirés normalement, sans alerte à tort |

Choix de départ : **injection sur demande**. Seuls les Pods de `catalogue-api` reçoivent le
module de code ; `postgres-0` et les Jobs de sauvegarde ([exemple 8](08-cronjob-backup-postgres.md))
ne changent pas, et la base n'est pas redémarrée pour l'occasion.

## Notes

### 🗺️ Vue d'ensemble

![Dynatrace sur aks-boutique](../assets/exemple-dynatrace-boutique.svg)

### ① Le jeton, dans Key Vault

Dans Dynatrace, créer un jeton d'accès avec les portées que l'opérateur vérifie pour ce
DynaKube ([dynatrace.md](../dynatrace.md), section « Connexion au tenant et jetons ») :
`DataExport`, `InstallerDownload`, `activeGateTokenManagement.create`, plus
`settings.read` et `settings.write` (surveillance de l'API Kubernetes, règle de logs).

Le rôle de l'exemple 10 est donné sur **tout** `kv-boutique` : une identité qui le reçoit lit
aussi le mot de passe de la base. Le jeton Dynatrace va donc dans **son propre coffre**, lu
par **sa propre identité** :

```bash
RG=rg-boutique
CLUSTER=aks-boutique
LOCATION=francecentral
AKS_OIDC_ISSUER=$(az aks show --resource-group $RG --name $CLUSTER \
  --query "oidcIssuerProfile.issuerUrl" --output tsv)

az keyvault create --name kv-boutique-dynatrace --resource-group $RG --location $LOCATION \
  --enable-purge-protection --enable-rbac-authorization
KV_DT_ID=$(az keyvault show --name kv-boutique-dynatrace --resource-group $RG --query id -o tsv)

# Écrire le secret demande un rôle d'écriture sur ce coffre (comme pour kv-boutique)
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" \
  --role "Key Vault Secrets Officer" --scope "$KV_DT_ID"
az keyvault secret set --vault-name kv-boutique-dynatrace --name dynatrace-api-token \
  --value '<jeton>'

az identity create --name id-eso-dynatrace --resource-group $RG
DT_CLIENT_ID=$(az identity show --name id-eso-dynatrace --resource-group $RG --query clientId -o tsv)
DT_PRINCIPAL_ID=$(az identity show --name id-eso-dynatrace --resource-group $RG --query principalId -o tsv)

az role assignment create --assignee-object-id "$DT_PRINCIPAL_ID" \
  --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" --scope "$KV_DT_ID"

az identity federated-credential create --name eso-dynatrace \
  --identity-name id-eso-dynatrace --resource-group $RG \
  --issuer "$AKS_OIDC_ISSUER" \
  --subject system:serviceaccount:dynatrace:lecteur-key-vault \
  --audience api://AzureADTokenExchange
```

### ② Installer l'opérateur

Version épinglée, comme tout ce qui est installé sur le cluster :

```bash
helm install dynatrace-operator oci://public.ecr.aws/dynatrace/dynatrace-operator \
  --version 1.11.1 -n dynatrace --create-namespace --atomic

kubectl get pods -n dynatrace     # l'opérateur, le webhook (2 Pods), le CSI driver (un Pod par nœud)
```

### ③ Autoriser l'image injectée

Le webhook ajoute à chaque Pod injecté un init container dont l'image est **celle de
l'opérateur**, `public.ecr.aws/dynatrace/dynatrace-operator:v1.11.1`. L'admission en
validation passe **après** la mutation : la politique `boutique-pods` de l'exemple 11
verrait cette image et refuserait le Pod. On ajoute donc son préfixe au paramètre de la
politique, **avant** toute injection :

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: registres-autorises
  namespace: politiques
data:
  # préfixes séparés par des virgules ; le ":" final limite au seul dépôt de l'opérateur
  prefixes: "registry.example.com/,docker.io/library/postgres:,public.ecr.aws/dynatrace/dynatrace-operator:"
```

> [!NOTE]
> Le préfixe ne porte que le **dépôt** : la prochaine version de l'opérateur passera sans
> retoucher la politique. Pour n'admettre qu'une version, écrire le tag complet ; il faudra
> alors le changer à chaque montée de l'opérateur.

### ④ Laisser sortir l'API vers l'ActiveGate

Le trafic des modules de code passe par l'ActiveGate (capacité `routing`). Ses Pods portent
`app.kubernetes.io/name: activegate` et `app.kubernetes.io/created-by: <dynakube>` ; ils
écoutent en HTTPS sur le port de conteneur **9999** (443 côté Service). Une policy de plus,
qui s'ajoute à celles de l'exemple 5 :

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dynatrace
  namespace: boutique
spec:
  podSelector:                       # les Pods instrumentés : l'API seulement
    matchLabels:
      app.kubernetes.io/name: catalogue-api
      app.kubernetes.io/component: api
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:         # ET : les Pods ActiveGate du DynaKube aks-boutique
            matchLabels:
              kubernetes.io/metadata.name: dynatrace
          podSelector:
            matchLabels:
              app.kubernetes.io/name: activegate
              app.kubernetes.io/created-by: aks-boutique
      ports:
        - protocol: TCP
          port: 9999                 # port du conteneur, pas celui du Service (comme à l'exemple 5)
```

La résolution DNS reste couverte par `allow-dns` de l'exemple 5. Le namespace `dynatrace`
n'a pas de *default-deny* : l'ActiveGate accepte la connexion et sort vers le tenant.

> [!WARNING]
> Les NetworkPolicy d'exemple de Dynatrace ouvrent **toute** sortie externe aux Pods
> instrumentés. On fait ici le choix strict ; après la mise en place, vérifier dans Dynatrace
> que les traces de l'API arrivent bien. Si ce n'est pas le cas, regarder d'abord les
> connexions refusées en sortie des Pods de l'API.

### ⑤ Le Secret et le DynaKube

Fichier `dynatrace-aks-boutique.yaml` :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lecteur-key-vault
  namespace: dynatrace
  annotations:
    azure.workload.identity/client-id: 00000000-0000-0000-0000-000000000000   # $DT_CLIENT_ID
automountServiceAccountToken: false   # aucun Pod ne s'en sert : seul ESO l'emprunte
---
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: key-vault-dynatrace
  namespace: dynatrace
spec:
  provider:
    azurekv:
      authType: WorkloadIdentity
      vaultUrl: "https://kv-boutique-dynatrace.vault.azure.net"
      serviceAccountRef:
        name: lecteur-key-vault
---
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: aks-boutique
  namespace: dynatrace
spec:
  refreshInterval: 1h
  secretStoreRef:
    kind: SecretStore
    name: key-vault-dynatrace
  target:
    name: aks-boutique               # même nom que le DynaKube : l'opérateur le trouve sans spec.tokens
  data:
    - secretKey: apiToken            # clé attendue par l'opérateur
      remoteRef:
        key: dynatrace-api-token
---
apiVersion: dynatrace.com/v1beta6
kind: DynaKube
metadata:
  name: aks-boutique
  namespace: dynatrace
  annotations:
    feature.dynatrace.com/automatic-injection: "false"       # seuls les Pods annotés …/inject: "true"
    feature.dynatrace.com/label-version-detection: "true"    # version et produit lus dans les labels du Pod
spec:
  apiUrl: https://ENVIRONMENTID.live.dynatrace.com/api        # l'identifiant de l'environnement
  metadataEnrichment:
    enabled: true
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: boutique                 # label posé automatiquement sur chaque namespace
  logMonitoring:
    ingestRuleMatchers:                                       # règle de stockage créée dans le tenant
      - attribute: k8s.namespace.name
        values:
          - boutique
  oneAgent:
    cloudNativeFullStack:
      namespaceSelector:                                      # l'injection ne vise que boutique
        matchLabels:
          kubernetes.io/metadata.name: boutique
  activeGate:
    replicas: 2                      # le relais reste joignable quand un nœud est drainé (exemple 12)
    topologySpreadConstraints:       # ... à condition que les deux Pods soient sur deux nœuds
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: activegate
            app.kubernetes.io/created-by: aks-boutique
    capabilities:
      - routing                      # trafic des modules et des OneAgent
      - kubernetes-monitoring        # surveillance de l'API Kubernetes
    resources:
      requests:
        cpu: 200m
        memory: 6Gi
      limits:
        cpu: 1000m
        memory: 6Gi
```

```bash
kubectl apply -f dynatrace-aks-boutique.yaml
kubectl describe externalsecret aks-boutique -n dynatrace # condition Ready, raison SecretSynced
kubectl wait dynakube/aks-boutique -n dynatrace --for=jsonpath='{.status.phase}'=Running --timeout=10m
kubectl get ns boutique --show-labels                      # dynakube.internal.dynatrace.com/instance=aks-boutique
```

| Champ | Pourquoi cette valeur |
|---|---|
| `automatic-injection: "false"` | rien n'est injecté sans annotation : `postgres-0` et les sauvegardes restent tels quels |
| `label-version-detection` | les Pods de l'API portent déjà `app.kubernetes.io/version` et `app.kubernetes.io/part-of: boutique` ([exemple 2](02-deployment-helm.md)) : Dynatrace reçoit `DT_RELEASE_VERSION` et `DT_RELEASE_PRODUCT` sans configuration de plus |
| `namespaceSelector` | un seul namespace : les autres équipes du cluster décideront pour les leurs |
| `logMonitoring` | avec un OneAgent sur chaque nœud, pas de module de logs à part ; la règle créée dans le tenant envoie au stockage les logs de `boutique` |
| `replicas: 2` et la répartition | un seul réplica par défaut ; deux, sur deux nœuds différents, pour qu'un drain n'arrête pas le relais |

### ⑥ Activer l'injection pour l'API

Le chart de l'exemple 2 reçoit des annotations de Pod en valeur. Dans
`templates/deployment.yaml` :

```yaml
  template:
    metadata:
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
        {{- with .Values.podAnnotations }}
        {{- toYaml . | nindent 8 }}
        {{- end }}
```

Dans `values-prod.yaml` :

```yaml
podAnnotations:
  oneagent.dynatrace.com/inject: "true"                # module de code
  metadata-enrichment.dynatrace.com/inject: "true"     # attributs Kubernetes
```

```bash
helm upgrade --install catalogue-api ./catalogue-api -n boutique -f values-prod.yaml
kubectl rollout status deployment/catalogue-api -n boutique
```

Le gabarit change, donc un rollout : chaque nouveau Pod passe par le webhook. Avec
`maxUnavailable: 0` (exemple 2), l'API reste servie pendant le remplacement.

### ✅ Vérifier

```bash
# Annotation posée par le webhook sur les Pods injectés
kubectl get pods -n boutique \
  -o custom-columns='POD:.metadata.name,INJECTE:.metadata.annotations.oneagent\.dynatrace\.com/injected'
# POD                              INJECTE
# catalogue-api-7c9f8d6b5d-2xkqp   true
# catalogue-api-7c9f8d6b5d-9tfwz   true
# catalogue-api-7c9f8d6b5d-lq4mn   true
# postgres-0                       <none>

# L'init container et la variable LD_PRELOAD
kubectl get pod <pod-catalogue-api> -n boutique \
  -o jsonpath='{.spec.initContainers[*].name}{"\n"}{.spec.containers[0].env[?(@.name=="LD_PRELOAD")].value}{"\n"}'
```

Puis, dans Dynatrace : le cluster `aks-boutique` et ses nœuds, les Pods de `catalogue-api`
et leurs traces, la version `2.4.1` (reçue par `DT_RELEASE_VERSION`), les logs de `boutique`.

Si un Pod de l'API n'est pas injecté, regarder ses annotations :
`oneagent.dynatrace.com/reason` donne la cause quand le webhook l'a relevée. Sans
`…/injected` ni `…/reason`, le webhook n'a sans doute pas répondu (`failurePolicy: Ignore`)
et le Pod a été créé tel quel : le recréer une fois le webhook disponible.

### ⚠️ Points de vigilance

> [!WARNING]
> - **L'ordre compte** : politique d'admission (③) et NetworkPolicy (④) **avant** le
>   rollout de l'API (⑥). Dans l'autre sens, les nouveaux Pods sont refusés par la
>   politique, et le Deployment reste bloqué à mi-chemin (`ReplicaFailure`).
> - **La règle de logs n'est créée qu'une fois** : si une règle existe déjà pour ce cluster
>   dans le tenant, l'opérateur ne la modifie pas. Changer `ingestRuleMatchers` ensuite
>   ne suffit pas : corriger la règle dans Dynatrace.
> - **Place sur les nœuds** : deux ActiveGate à 6 Gi de mémoire, un OneAgent et un CSI
>   driver par nœud. Vérifier la marge du pool avant d'appliquer, et la place laissée au
>   nœud de surplus lors des montées de version.
> - **Étendre plus tard** : ajouter l'annotation à un autre workload de `boutique`, ou
>   retirer `automatic-injection: "false"` pour tout injecter. Dans les deux cas, un Pod
>   n'est injecté qu'à sa **prochaine création** : prévoir le redémarrage de chaque workload
>   concerné (pour `postgres-0`, une coupure courte, comme à l'exemple 12).
> - **Jeton** : le faire tourner dans Key Vault ; External Secrets met le Secret à jour dans
>   l'heure (`refreshInterval`).

## Références

- [Dynatrace Operator v1.11.1](https://github.com/Dynatrace/dynatrace-operator/tree/v1.11.1)
- [Exemples de DynaKube (v1beta6)](https://github.com/Dynatrace/dynatrace-operator/tree/v1.11.1/assets/samples/dynakube/v1beta6)
- [Ports et NetworkPolicy de l'opérateur](https://github.com/Dynatrace/dynatrace-operator/blob/v1.11.1/doc/network.md)
- [Documentation Dynatrace : Kubernetes](https://docs.dynatrace.com/docs/ingest-from/setup-on-k8s)
- [External Secrets : Azure Key Vault](https://external-secrets.io/latest/provider/azure-key-vault/)
- [Admission control : mutation puis validation](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
