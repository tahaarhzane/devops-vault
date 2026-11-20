# Vérification — Git & CI-CD/pipeline-github-actions-aks.md

Double vérification de [pipeline-github-actions-aks.md](../../Git & CI-CD/pipeline-github-actions-aks.md).

Re-vérification G1 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- **format du `sub` OIDC** : depuis le 15 juillet 2026, les dépôts créés (ou renommés, transférés) après cette date utilisent un `sub` immuable avec les identifiants du propriétaire et du dépôt ; encadré ajouté, avec la commande pour lire les identifiants ;
- erreur Entra : le code `AADSTS70021` et son message, non sourcés ici, retirés ; ajout du délai de propagation d'un identifiant fédéré (doc Entra) ;
- forks : « pas de jeton OIDC » reformulé d'après la doc (pas de permission en écriture en général, pas de secrets) ;
- liens GitHub mis à jour (pages déplacées).

```yaml
note: Git & CI-CD/pipeline-github-actions-aks.md
verifie_le: 2026-11-03
verifications:
  - affirmation: iss = token.actions.githubusercontent.com
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: '`https://token.actions.githubusercontent.com`'
  - affirmation: sub par environnement
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: '* Syntax: `repo:ORG-NAME/REPO-NAME:environment:ENVIRONMENT-NAME`'
  - affirmation: sub par branche
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: '* Syntax:  `repo:ORG-NAME/REPO-NAME:ref:refs/heads/BRANCH-NAME`'
  - affirmation: sub pull_request
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: '* Syntax: `repo:ORG-NAME/REPO-NAME:pull_request`'
  - affirmation: sub immuable pour les dépôts créés après le 15 juillet 2026
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: repositories created after July 15, 2026 now use an immutable default subject format that includes both the owner ID and repository ID.
  - affirmation: format immuable
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: '* Syntax: `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH`'
  - affirmation: 'dépôts anciens : ancien format sauf choix'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: Repositories created before July 15, 2026 keep the previous format unless you opt in to immutable subject claims.
  - affirmation: 'renommages et transferts : format immuable'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/oidc.md
    citation: Repository renames and transfers after July 15, 2026 also move to the immutable subject format.
  - affirmation: 'permission id-token: write'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure.md
    citation: 'id-token: write'
  - affirmation: 'OIDC : jeton court, pas de secret cloud long'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/openid-connect.md
    citation: You won't need to duplicate your cloud credentials as long-lived
  - affirmation: 'fédération : identité managée utilisateur ou application, GitHub Actions'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation.md
    citation: '- GitHub Actions. First, configure a trust relationship between your [user-assigned managed identity]'
  - affirmation: propagation de l'identifiant fédéré
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation-considerations.md
    citation: It takes time for the federated identity credential to be propagated throughout a region after being initially configured.
  - affirmation: 'Cluster User Role : kubeconfig clusterUser'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/control-kubeconfig-access.md
    citation: '     * Downloads *kubeconfig* for *clusterUser* role.'
  - affirmation: 'Cluster Admin Role : kubeconfig clusterAdmin'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/control-kubeconfig-access.md
    citation: '     * Downloads *kubeconfig* for the *clusterAdmin* role.'
  - affirmation: 'AcrPush : pousser et lire'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/control-kubeconfig-access.md
    manuel: 'rôle AcrPush (push et pull) : doc ACR non téléchargeable ici (pages déplacées) ; rôle intégré Azure connu, relu'
  - affirmation: 'environnement : required reviewers, deployment branches'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments.md
    citation: '   1. Select **Required reviewers**.'
  - affirmation: deployment branches
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments.md
    citation: '   1. Select the desired option in the **Deployment branches** dropdown.'
  - affirmation: 'azure/login : client-id, tenant-id, subscription-id'
    source: https://raw.githubusercontent.com/Azure/login/master/README.md
    citation: '      client-id: ${{ vars.AZURE_CLIENT_ID }}'
  - affirmation: kubelogin convert-kubeconfig -l azurecli
    source: https://raw.githubusercontent.com/Azure/kubelogin/main/docs/book/src/concepts/login-modes/azurecli.md
    citation: kubelogin convert-kubeconfig -l azurecli
  - affirmation: versions des actions (checkout v7, login v3, buildx v4, build-push v7, setup-helm v5, use-kubelogin v1, kubelogin v0.2.22)
    source: https://raw.githubusercontent.com/Azure/login/master/README.md
    manuel: 'tags lus par git ls-remote le 2026-11-20 : actions/checkout v7.0.1, Azure/login v3.1.0, docker/setup-buildx-action v4.4.1, docker/build-push-action v7.4.0, Azure/setup-helm v5.1.0, Azure/use-kubelogin v1.3, Azure/kubelogin v0.2.22'
  - affirmation: Helm 4 publié en novembre 2025
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/flags.go
    manuel: 'tag v4.0.0 du dépôt helm/helm : commit du 3 novembre 2025'
  - affirmation: --atomic → --rollback-on-failure
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/install.go
    citation: f.MarkDeprecated("atomic", "use --rollback-on-failure instead")
  - affirmation: --force → --force-replace
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/install.go
    citation: f.MarkDeprecated("force", "use --force-replace instead")
  - affirmation: --wait seul = watcher ; sans --wait = hookOnly
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/cmd/flags.go
    citation: 'Use ''--wait'' alone for ''watcher'' strategy, or specify one of: ''watcher'', ''hookOnly'', ''legacy''. Default when flag is omitted: ''hookOnly''.'
  - affirmation: 'forks : pas de permission en écriture en général'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/forked-write-permission.md
    citation: You can use the `permissions` key to add and remove read permissions for forked repositories, but typically you can't grant write access.
  - affirmation: 'forks : pas de secrets'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/forked-secrets.md
    citation: With the exception of `GITHUB_TOKEN`, secrets are not passed to the runner when a workflow is triggered from a forked repository.
  - affirmation: 'pull_request_target : prudence'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: Avoid using the `pull_request_target` and `workflow_run` workflow triggers with untrusted pull requests or code content.
  - affirmation: épingler les actions sur un SHA de commit
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: '* **Pin actions to a full-length commit SHA**'
  - affirmation: Dependabot pour les mises à jour des actions
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: '### Using {% data variables.product.prodname_dependabot_version_updates %} to keep actions up to date'
  - affirmation: incident tj-actions/changed-files, mars 2025
    source: https://raw.githubusercontent.com/github/advisory-database/main/advisories/github-reviewed/2025/03/GHSA-mrrh-fwg8-r2c3/GHSA-mrrh-fwg8-r2c3.json
    citation: tj-actions changed-files through 45.0.7 allows remote attackers to discover secrets by reading actions logs.
  - affirmation: 'injection : passer par une variable d''environnement intermédiaire'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: For inline scripts, the preferred approach to handling untrusted input is to set the value of the expression to an intermediate environment variable.
```
