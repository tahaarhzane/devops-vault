# Vérification — Git & CI-CD/gitops-argocd.md

Double vérification de [gitops-argocd.md](../../Git & CI-CD/gitops-argocd.md).

Note nouvelle (G3). Sources : documentation d'Argo CD au tag v3.6.2, OpenGitOps, Microsoft (extension Argo CD et Flux pour AKS), docs GitHub et Helm.

Retiré ou reformulé pendant la vérification :
- « values-prod.yaml active l'HPA » : faux (l'exemple 2 fixe `replicaCount: 6`), reformulé en condition ;
- valeur par défaut de `retry` : non sourcée, remplacée par « à configurer » ;
- justification du refus du rollback : non sourcée, retirée ;
- « une PVC comprise » : sans objet pour ce chart, retiré.

```yaml
note: Git & CI-CD/gitops-argocd.md
verifie_le: 2026-11-03
verifications:
  - affirmation: principe déclaratif
    source: https://raw.githubusercontent.com/open-gitops/documents/main/PRINCIPLES.md
    citation: A [system](./GLOSSARY.md#software-system) managed by GitOps must have its desired state expressed [declaratively](./GLOSSARY.md#declarative-description).
  - affirmation: versionné et immuable
    source: https://raw.githubusercontent.com/open-gitops/documents/main/PRINCIPLES.md
    citation: Desired state is [stored](./GLOSSARY.md#state-store) in a way that enforces immutability, versioning and retains a complete version history.
  - affirmation: tiré automatiquement
    source: https://raw.githubusercontent.com/open-gitops/documents/main/PRINCIPLES.md
    citation: Software agents automatically [pull](./GLOSSARY.md#pull) the desired state declarations from the source.
  - affirmation: réconcilié en continu
    source: https://raw.githubusercontent.com/open-gitops/documents/main/PRINCIPLES.md
    citation: Software agents [continuously](./GLOSSARY.md#continuous) observe actual system state and [attempt to apply](./GLOSSARY.md#reconciliation) the desired state.
  - affirmation: Application = CRD
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Application** A group of Kubernetes resources as defined by a manifest. This is a Custom Resource Definition (CRD).'
  - affirmation: target state
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Target state** The desired state of an application, as represented by files in a Git repository.'
  - affirmation: sync status
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Sync status** Whether or not the live state matches the target state.'
  - affirmation: sync
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Sync** The process of making an application move to its target state.'
  - affirmation: refresh
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Refresh** Compare the latest code in Git with the live state.'
  - affirmation: health
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    citation: '* **Health** The health of the application, is it running correctly? Can it serve requests?'
  - affirmation: 'Application : source et destination'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/declarative-setup.md
    citation: '* `source` reference to the desired state in Git (repository, revision, path, environment)'
  - affirmation: Application dans le namespace d'Argo CD
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/declarative-setup.md
    citation: '> The namespace must match the namespace of your Argo CD instance - typically this is `argocd`.'
  - affirmation: chart au lieu de path pour un dépôt Helm
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/declarative-setup.md
    citation: '> When creating an application from a Helm repository, the `chart` attribute must be specified instead of the `path` attribute within `spec.source`.'
  - affirmation: Secret de type repository
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/declarative-setup.md
    citation: '    argocd.argoproj.io/secret-type: repository'
  - affirmation: 'dépôt privé : SSH ou GitHub App'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/declarative-setup.md
    citation: Each repository must have a `url` field and, depending on whether you connect using HTTPS, SSH, GitHub App or Azure Service Principal,
  - affirmation: 'AppProject : sources, destinations, types d''objets'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/projects.md
    citation: '* restrict what kinds of objects may or may not be deployed (e.g. RBAC, CRDs, DaemonSets, NetworkPolicy etc...)'
  - affirmation: 'projet default : tout permis'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/projects.md
    citation: which is created automatically and by default, permits deployments from any source repo, to any cluster, and all resource Kinds.
  - affirmation: projets dédiés recommandés
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/projects.md
    citation: The project is useful for initial testing, but it is recommended to create dedicated projects with explicit source, destination, and resource permissions.
  - affirmation: 'objets de portée cluster : liste d''autorisation'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/projects.md
    citation: Note that namespaced-scoped resources are restricted via a deny list, whereas cluster-scoped resources are restricted via allow list.
  - affirmation: séparer config et code
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: Using a separate Git repository to hold your Kubernetes manifests, keeping the config separate
  - affirmation: pas de build pour changer les réplicas
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: you likely do _not_ want to trigger a build if you simply wish to bump the number of replicas in
  - affirmation: historique d'audit propre
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: 2. Cleaner audit log. For auditing purposes, a repo which only holds configuration will have a much
  - affirmation: droits séparés
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: unintentionally. By having separate repos, commit access can be given to the source code repo,
  - affirmation: boucle infinie
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: trigger an infinite loop of build jobs and Git commit triggers. Having a separate repo to push
  - affirmation: replicas hors de Git avec un HPA
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: then you would not want to track `replicas` in Git.
  - affirmation: 'références mobiles : figer'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/best_practices.md
    citation: 'A better version would be to use a Git tag or commit SHA. For example:'
  - affirmation: 'ex. 2 : replicas omis si autoscaling'
    source: Kubernetes/exemples/02-deployment-helm.md
    manuel: 'relu dans l''exemple 2 : {{- if not .Values.autoscaling.enabled }} autour de replicas ; values-prod.yaml fixe replicaCount: 6'
  - affirmation: la CI n'a plus besoin d'accéder à Argo CD ; elle pousse dans Git
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: CI/CD pipelines no longer need direct access to the Argo CD API server to perform the deployment.
  - affirmation: prune désactivé par défaut
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: By default (and as a safety mechanism), automated sync will not delete resources when Argo CD detects
  - affirmation: self-heal désactivé par défaut
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: By default, changes that are made to the live cluster will not trigger automated sync.
  - affirmation: retry exponentiel
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: Argo CD can automatically retry a failed sync operation using exponential backoff.
  - affirmation: sync auto si OutOfSync
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: '* An automated sync will only be performed if the application is OutOfSync.'
  - affirmation: une fois par commit et paramètres
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: '* Automated sync will only attempt one synchronization per unique combination of commit SHA1 and'
  - affirmation: rollback impossible avec sync auto
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: '* Rollback cannot be performed against an application with automated sync enabled.'
  - affirmation: 120 s + 60 s, 3 min
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/auto_sync.md
    citation: which defaults to `120s` with added jitter of `60s` for a maximum period of 3 minutes.
  - affirmation: webhook
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/argocd-cm.yaml
    citation: '# When multiple webhook events are received simultaneously (e.g., after a bulk merge), this jitter helps spread out the'
  - affirmation: 'sync-wave : entier'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: These are sync waves. They are defined by the argocd.argoproj.io/sync-wave annotation.
  - affirmation: vague 0 par défaut, négatif permis
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: Hooks and resources are assigned to wave 0 by default. The wave can be negative, so you can create a wave that runs before all other resources.
  - affirmation: hooks PreSync
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: '| `PreSync`    | Executes prior to the application of the manifests.'
  - affirmation: 'hooks : souvent des Jobs'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: Hooks can be any type of Kubernetes resource kind, but tend to be Pod, Job, or Argo Workflows.
  - affirmation: migration en PreSync
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: 'The following example runs a db initialization/migration command before the main sync operation (also in wave -1):'
  - affirmation: smoke tests en PostSync
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/sync-waves.md
    citation: In a similar manner you can run smoke tests as PostSync hooks.
  - affirmation: Helm ne sert qu'à rendre (helm template)
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/helm.md
    citation: The lifecycle of the application is handled by Argo CD instead of Helm.
  - affirmation: helm template
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/helm.md
    citation: Helm is [only used to inflate charts with `helm template`]
  - affirmation: 'chart OCI : repoURL sans oci://'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/helm.md
    citation: '    repoURL: registry-1.docker.io/bitnamicharts  # note: the oci:// syntax is not included.'
  - affirmation: 'sources multiples : $values et ref'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/multiple_sources.md
    citation: 'In the above example, the parameter `ref: values` maps to the variable `$values`, which resolves'
  - affirmation: 'source ref sans path : valeurs seulement'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/multiple_sources.md
    citation: If the `path` field is not set, Argo CD will use the repository solely as a source of value files.
  - affirmation: 'finalizer : suppression en cascade'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/app_deletion.md
    citation: When deleting an Application with this finalizer, the Argo CD application controller will perform a cascading delete of the Application's resources.
  - affirmation: ACR avec workload identity
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/private-repositories.md
    citation: '  useAzureWorkloadIdentity: "true"'
  - affirmation: 'ACR : enableOCI'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/private-repositories.md
    citation: '  enableOCI: "true"'
  - affirmation: 'secrets : sur le cluster de destination, fortement recommandé'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/secret-management.md
    citation: We strongly recommend this style of secret management.
  - affirmation: 'secrets : External Secrets, CSI, Sealed Secrets'
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/secret-management.md
    citation: and [Kubernetes Secrets Store CSI Driver](https://github.com/kubernetes-sigs/secrets-store-csi-driver) are examples of
  - affirmation: cache Redis en clair
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/secret-management.md
    citation: Argo CD stores generated
  - affirmation: manifests in plaintext in its Redis cache
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/operator-manual/secret-management.md
    citation: manifests in plaintext in its Redis cache, so injecting secrets into the manifests increases risk.
  - affirmation: ignoreDifferences
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/user-guide/diffing.md
    citation: '  ignoreDifferences:'
  - affirmation: GA sur AKS, préversion Arc
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: '> GitOps with Argo CD is currently generally available for AKS and in preview for Azure Arc-enabled Kubernetes clusters.'
  - affirmation: chart communautaire
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: the Argo CD extension uses the [community Helm chart](https://github.com/argoproj/argo-helm/tree/main/charts/argo-cd).
  - affirmation: HA par défaut, 4 nœuds
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: The HA mode is the default configuration and requires four nodes in the cluster to install.
  - affirmation: commande az k8s-extension create Microsoft.ArgoCD
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: '  --extension-type Microsoft.ArgoCD \'
  - affirmation: redis-ha.enabled=false
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: '  --config "redis-ha.enabled=false" \'
  - affirmation: workload identity recommandée en production
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: An alternative installation method recommended for production usage is [workload identity]
  - affirmation: AcrPull ou Repository Reader
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/tutorial-use-gitops-argocd.md
    citation: ensure either `Container Registry Repository Reader` (for [ABAC-enabled registries](../../container-registry/container-registry-rbac-abac-repository-permissions.md)) or `AcrPull` (for non-ABAC registries) is applied.
  - affirmation: 'Flux : extension microsoft.flux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/conceptual-gitops-flux2.md
    citation: The `microsoft.flux` extension must be installed in the cluster before one or more `fluxConfigurations` can be created.
  - affirmation: 'Flux : Kustomization, HelmRelease'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/azure-arc/kubernetes/conceptual-gitops-flux2.md
    citation: Creates the `HelmChart` custom resource and applies the `HelmRelease` with given version, name, and customer-defined values to the cluster.
  - affirmation: GITHUB_TOKEN limité à son dépôt
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/github_token.md
    citation: The token's permissions are limited to the repository that contains your workflow.
  - affirmation: 'autre dépôt : GitHub App'
    source: https://raw.githubusercontent.com/github/docs/main/content/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow.md
    citation: If you need to access additional resources, such as resources in an organization or in another repository, you can use a {% data variables.product.prodname_github_app %}.
  - affirmation: helm push vers OCI
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/registries.mdx
    citation: $ helm push mychart-0.1.0.tgz oci://localhost:5000/helm-charts
  - affirmation: version Argo CD v3.6
    source: https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.2/docs/core_concepts.md
    manuel: 'git ls-remote --tags https://github.com/argoproj/argo-cd le 2026-11-20 : dernière version publiée v3.6.2'
```
