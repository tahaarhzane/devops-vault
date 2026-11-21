# Vérification — Git & CI-CD/github-actions.md

Double vérification de [github-actions.md](../../Git & CI-CD/github-actions.md).

Note nouvelle (G4). Sources : docs GitHub (branche main, lues le 2026-11-20), README d'actions/checkout v7.0.1.

Retiré ou reformulé pendant la vérification :
- schéma : « état conservé entre jobs » pour un runner auto-hébergé, reformulé en « pas de garantie de machine propre » (formulation de la doc) ;
- cache au-delà de 10 Go : précisé d'après la doc (éviction par date d'accès ; limite relevable, surplus facturé) ;
- fichiers de verrouillage : disponibilité précisée (page présentée pour GitHub Enterprise Cloud).

```yaml
note: Git & CI-CD/github-actions.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'workflow : événements, jobs, runner, steps'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: Your workflow contains one or more **jobs** which can run in sequential order or in parallel.
  - affirmation: job = steps sur le même runner, dans l'ordre
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: A **job** is a set of **steps** in a workflow that is executed on the same **runner**.
  - affirmation: steps en ordre, partage de données
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: Since each step is executed on the same runner, you can share data from one step to another.
  - affirmation: jobs parallèles par défaut, needs
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: by default, jobs have no dependencies and run in parallel.
  - affirmation: 'runner : un job à la fois'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: Each runner can run a single **job** at a time.
  - affirmation: 'événements : push, PR, horaire, API, manuel'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: You can also trigger a workflow to run on a [schedule]
  - affirmation: 'workflow_dispatch : gh workflow run'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md
    citation: gh workflow run run-tests.yml -f logLevel=warning -f tags=false -f environment=staging
  - affirmation: 'pull_request de fork : jeton lecture seule, pas de secrets'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: restricts these events to a read-only `GITHUB_TOKEN`, withholds access to other secrets
  - affirmation: 'pull_request_target : contexte de la branche de base, jeton et secrets'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: 'Workflows triggered by `pull_request_target` run with elevated trust: the job receives the base repository''s `GITHUB_TOKEN` and access to repository and organization secrets.'
  - affirmation: 'pull_request_target : workflow depuis la branche par défaut'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: is taken from the **base repository's default branch**, not from the pull request.
  - affirmation: 'workflow_run : artefacts non fiables'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: A `workflow_run` workflow should treat artifacts uploaded by other workflows as untrusted data, since their contents can come from a fork.
  - affirmation: 'workflow_call : inputs d''un workflow réutilisable'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: Use `on.workflow_call` to define the inputs and outputs for a reusable workflow.
  - affirmation: 'schedule : POSIX cron, dernier commit de la branche par défaut'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/repositories/actions-scheduled-workflow-example.md
    citation: Scheduled workflows run on the latest commit on the default branch.
  - affirmation: 'schedule : UTC par défaut, fuseau IANA'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/repositories/actions-scheduled-workflow-example.md
    citation: By default, scheduled workflows run in UTC.
  - affirmation: 'schedule : changement d''heure'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/repositories/actions-scheduled-workflow-example.md
    citation: during DST spring-forward transitions, scheduled workflows in skipped hours advance to the next valid time.
  - affirmation: 'schedule : 5 minutes minimum'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/repositories/actions-scheduled-workflow-example.md
    citation: The shortest interval you can run scheduled workflows is once every 5 minutes.
  - affirmation: 'schedule : exemple timezone'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/repositories/actions-scheduled-workflow-example.md
    citation: '      timezone: "America/New_York"'
  - affirmation: 'schedule : retards, début d''heure, abandons'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/schedule-delay.md
    citation: High load times include the start of every hour. If the load is sufficiently high enough, some queued jobs may be dropped.
  - affirmation: 'schedule : désactivé après 60 jours dans un dépôt public'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md
    citation: In a public repository, scheduled workflows are automatically disabled when no repository activity has occurred in 60 days.
  - affirmation: 'matrice : 256 jobs'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/limits.md
    citation: A job matrix can generate a maximum of 256 jobs per workflow run.
  - affirmation: 'concurrency : un en cours par groupe'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/jobs/section-using-concurrency.md
    citation: Use `concurrency` to ensure that only a single job or workflow using the same concurrency group will run at a time.
  - affirmation: 'concurrency : un pending remplacé par défaut'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/actions-group-concurrency.md
    citation: By default, any existing `pending` job or workflow in the same concurrency group will be canceled and the new queued job or workflow will take its place.
  - affirmation: cancel-in-progress
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/actions-group-concurrency.md
    citation: 'To also cancel any currently running job or workflow in the same concurrency group, specify `cancel-in-progress: true`.'
  - affirmation: 'queue: max, 100'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/actions-group-concurrency.md
    citation: '* `max`: Up to 100 jobs or workflow runs can be `pending` in the concurrency group.'
  - affirmation: queue max incompatible cancel-in-progress
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/actions-group-concurrency.md
    citation: 'The combination of `queue: max` and `cancel-in-progress: true` is not allowed and will result in a workflow validation error.'
  - affirmation: 'background : steps asynchrones'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: Runs a step asynchronously so the job continues to the next step without waiting for it to finish.
  - affirmation: 'background : 10 au plus'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: A maximum of 10 background steps can run concurrently in a single job
  - affirmation: ubuntu-latest = Ubuntu 24.04
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/supported-github-runners.md
    citation: images/ubuntu/Ubuntu2404-Readme.md">ubuntu-latest</a>
  - affirmation: 'hébergés : Linux, Windows, macOS, VM neuve'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: Each workflow run executes in a fresh, newly-provisioned virtual machine.
  - affirmation: plus grandes tailles
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/get-started/understand-github-actions.md
    citation: which are available in larger configurations.
  - affirmation: Actions Runner Controller
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/runners/actions-runner-controller.md
    manuel: 'page « Actions Runner Controller » de la doc GitHub (concepts/runners), lue le 2026-11-20 : runners auto-hébergés sur Kubernetes'
  - affirmation: VM éphémère côté GitHub
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: runners execute code within ephemeral and clean isolated virtual machines
  - affirmation: 'auto-hébergé : pas de garantie de machine propre'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: runners for {% data variables.product.github %} do not have guarantees around running in ephemeral clean virtual machines, and can be persistently compromised by untrusted code in a workflow.
  - affirmation: pas de runner auto-hébergé sur dépôt public
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: self-hosted runners should almost [never be used for public repositories]
  - affirmation: 'dépôt privé : forks'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: as anyone who can fork the repository and open a pull request (generally those with read access to the repository) are able to compromise the self-hosted runner environment
  - affirmation: runners JIT éphémères
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: These self-hosted runners perform at most one job before being automatically removed from the repository, organization, or enterprise.
  - affirmation: 'durée : 6 h hébergé'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/limits.md
    citation: Each job in a workflow can run for up to 6 hours of execution time.
  - affirmation: 'durée : 5 jours auto-hébergé'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/limits.md
    citation: Each job in a workflow can run for up to 5 days of execution time.
  - affirmation: 'réutilisable vs composite : jobs'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: Composite actions contain a series of steps that are run as a single step within the caller workflow. Unlike reusable workflows, they cannot contain jobs.
  - affirmation: appelé depuis un job / un step
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: '| Called directly within a job, not from a step | Run as a step within a job |'
  - affirmation: journaux
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: '| Each step is logged in real-time | Logged as one step even if it contains multiple steps |'
  - affirmation: secrets
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: '| Can use secrets | Cannot use secrets |'
  - affirmation: imbrication
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: '| Can connect a maximum of {% ifversion fpt or ghec %}ten {% else %}four {% endif %}levels of workflows | Can be nested to have up to 10 composite actions in one workflow |'
  - affirmation: checkout récupère le dépôt appelant
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: the action checks out the contents of the repository that hosts the caller workflow, not the called workflow.
  - affirmation: 'réutilisable : SHA vs tag'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: If you use a commit SHA when referencing the reusable workflow, you can ensure that everyone who reuses that workflow will always be using the same YAML code.
  - affirmation: ancres YAML
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/workflows-and-actions/reusing-workflow-configurations.md
    citation: You can use YAML anchors and aliases to reduce repetition in your workflows.
  - affirmation: actions/cache v6
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/limits.md
    manuel: 'git ls-remote --tags https://github.com/actions/cache le 2026-11-20 : dernière version v6.1.0'
  - affirmation: cache hit / miss, nouveau cache si le job réussit
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: On a cache miss, the action automatically creates a new cache if the job completes successfully.
  - affirmation: restore-keys
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: If no cache hit occurs for `key`, these restore keys are used sequentially in the order provided to find and restore a cache.
  - affirmation: 'portée : branche puis branche par défaut'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: If there are still no hits in the current branch, the `cache` action retries the same steps on the default branch.
  - affirmation: 7 jours, 10 Go
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: will remove any cache entries that have not been accessed in over 7 days.
  - affirmation: 10 Go par dépôt, relevable, facturé
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: By default, the limit is 10 GB per repository, but this limit can be increased by enterprise owners, organization owners, or repository administrators.
  - affirmation: éviction par date d'accès
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/cache-eviction-policy.md
    citation: the cache eviction policy will create space by deleting the caches in order of last access date, from oldest to most recent.
  - affirmation: 'déclencheurs peu sûrs : lecture seule'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: Runs triggered by any other event that resolves to the default branch are given read-only access to caches in the default branch's scope.
  - affirmation: empoisonnement de cache
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/dependency-caching.md
    citation: This class of attack is known as _cache poisoning_.
  - affirmation: cache-mode
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: '| `write-only` | No | Yes |'
  - affirmation: cache-mode write réintroduit le risque
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: 'Explicitly declaring `cache-mode: write` or `cache-mode: write-only` on low-trust triggers can bypass the secure default read-only cache restriction and reintroduce cache-poisoning risk.'
  - affirmation: 'artefacts et journaux : 90 jours'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/artifact-log-retention-statement.md
    citation: stores build logs and artifacts for 90 days, and this retention period can be customized.
  - affirmation: 'GITHUB_TOKEN : limité au dépôt'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/github_token.md
    citation: The token's permissions are limited to the repository that contains your workflow.
  - affirmation: 'GITHUB_TOKEN : expire avec le job'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/github_token.md
    citation: The `GITHUB_TOKEN` expires when the job finishes or after its effective maximum lifetime.
  - affirmation: défaut restreint ou permissif
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/workflow-syntax.md
    citation: The permissions for the `GITHUB_TOKEN` are initially set to the default setting for the enterprise, organization, or repository.
  - affirmation: 'permission donnée : les autres à none'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/github-token-available-permissions.md
    citation: If you specify the access for any of these permissions, all of those that are not specified are set to `none`.
  - affirmation: 'permissions: {}'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/actions/github-token-available-permissions.md
    citation: 'You can use the following syntax to disable permissions for all of the available permissions:'
  - affirmation: 'injection : variable intermédiaire'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: For inline scripts, the preferred approach to handling untrusted input is to set the value of the expression to an intermediate environment variable.
  - affirmation: pwn request
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: This pattern is known as a "pwn request" and has been the root cause of multiple supply-chain compromises.
  - affirmation: préférer pull_request
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: If additional secret access is not needed, use `pull_request`.
  - affirmation: checkout v7 refuse le code de fork
    source: https://raw.githubusercontent.com/actions/checkout/v7.0.1/README.md
    citation: checkout now refuses to check out fork pull request code by default when the workflow is triggered by `pull_request_target` or `workflow_run`.
  - affirmation: allow-unsafe-pr-checkout
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: 'Setting `allow-unsafe-pr-checkout: true` as an `actions/checkout` input allows checking out pull request head refs from forks.'
  - affirmation: pull_request_target bloqué par défaut dans les dépôts publics
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/securely-using-pull_request_target.md
    citation: provides a default event policy that blocks the `pull_request_target` event in public repositories.
  - affirmation: épingler sur un SHA complet
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: '* **Pin actions to a full-length commit SHA**'
  - affirmation: toute personne avec écriture lit les secrets
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/reference/security/secure-use.md
    citation: Any user with write access to your repository has read access to all secrets configured in your repository.
  - affirmation: 'lockfile : actions.lock, gh actions-lock, pas à la main'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/workflow-dependency-lockfiles.md
    citation: The lockfile is defined in a repository at `.github/workflows/actions.lock`. It's generated by `gh actions-lock`, a {% data variables.product.prodname_cli %} extension, and should never be edited by hand.
  - affirmation: 'lockfile : dépendances transitives'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/workflow-dependency-lockfiles.md
    citation: A workflow dependency lockfile pins a commit SHA to every action your workflows depend on, including transitive dependencies.
  - affirmation: 'lockfile : pas les workflows réutilisables'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/workflow-dependency-lockfiles.md
    citation: It doesn't pin calls to reusable workflows (`jobs.<job_id>.uses`). To pin a reusable workflow, reference it by its full commit SHA.
  - affirmation: 'lockfile : identité du dépôt'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/workflow-dependency-lockfiles.md
    citation: '* Records the identity of the source repository'
  - affirmation: 'lockfile : épinglage SHA inutile'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/workflow-dependency-lockfiles.md
    citation: For repositories that adopt a lockfile, SHA pinning within workflow files is **no longer necessary**.
  - affirmation: 'lockfile : GitHub Enterprise Cloud'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/how-tos/secure-your-work/lock-workflow-dependencies.md
    citation: 'product: ''{% data variables.product.prodname_ghe_cloud %}'''
  - affirmation: gh extension install github/gh-actions-lock
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/how-tos/secure-your-work/lock-workflow-dependencies.md
    citation: gh extension install github/gh-actions-lock
```
