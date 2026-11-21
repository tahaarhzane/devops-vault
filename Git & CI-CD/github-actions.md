---
titre: GitHub Actions, les concepts (événements, jobs, runners, réutilisation, cache, sécurité)
domaine: Git & CI-CD
tags: [github-actions, ci-cd, workflow, runner, cache, reusable-workflow, securite, github-token]
derniere_revision: 2026-11-20
---

# GitHub Actions, les concepts

## Contexte

[pipeline-github-actions-aks.md](pipeline-github-actions-aks.md) montre **un** workflow
complet (build, push dans ACR, déploiement sur AKS par OIDC). Cette note donne les briques
générales : ce qui déclenche un workflow, comment s'enchaînent jobs et steps, où ils
tournent, comment ne pas se répéter, comment accélérer avec le cache, et surtout comment ne
pas ouvrir de faille dans le dépôt.

## Notes

### 🗺️ Vue d'ensemble

![Anatomie d'un workflow GitHub Actions](assets/github-actions-anatomie.svg)

| Brique | Sens |
|---|---|
| **workflow** | un fichier YAML dans `.github/workflows/` ; un ou plusieurs déclencheurs, un ou plusieurs jobs |
| **événement** | l'activité qui lance le workflow : push, pull request, horaire, appel d'API, lancement manuel |
| **job** | une suite de steps exécutée sur **un même runner** ; les jobs sont **parallèles** par défaut |
| **step** | un script (`run`) ou une **action** (`uses`) ; les steps d'un job s'exécutent dans l'ordre et partagent la machine |
| **action** | une extension réutilisable (`actions/checkout`, `azure/login`…) |
| **runner** | la machine qui exécute un job, un seul job à la fois |

### ⚡ Les événements courants

| Événement | Se déclenche… | À savoir |
|---|---|---|
| `push` | à chaque push (filtrable par branches, tags, chemins) | le cas du déploiement |
| `pull_request` | à l'ouverture, la mise à jour d'une PR | pour une PR venant d'un **fork** : `GITHUB_TOKEN` en lecture seule, pas de secrets |
| `pull_request_target` | pour une PR, mais dans le contexte de la **branche de base** | jeton en écriture et secrets : voir la sécurité plus bas |
| `workflow_dispatch` | à la main (onglet Actions, API, `gh workflow run`) | avec des entrées (`inputs`) |
| `schedule` | selon une expression **cron** | voir ci-dessous |
| `workflow_run` | quand un autre workflow se termine | ses artefacts peuvent venir d'un fork : données non fiables |
| `workflow_call` | quand un autre workflow l'appelle | c'est ce qui rend un workflow **réutilisable** |

**`schedule`** : syntaxe cron POSIX, sur le dernier commit de la branche par défaut.

- **UTC** par défaut ; un fuseau peut être donné (`timezone: "Europe/Paris"`) : au
  changement d'heure de printemps, une exécution tombée dans l'heure sautée passe à l'heure
  valide suivante ;
- intervalle minimal : **5 minutes** ;
- exécution **retardée** en cas de forte charge, surtout en début d'heure ; certains jobs
  peuvent même être abandonnés : éviter la minute `0` ;
- dans un dépôt **public**, désactivé après **60 jours** sans activité.

```yaml
on:
  schedule:
    - cron: "17 6 * * 1-5"        # 6 h 17 du lundi au vendredi, pas à la minute 0
      timezone: "Europe/Paris"    # sinon UTC
```

### 🔗 Jobs, matrices et concurrence

Un workflow de CI pour les pull requests de `catalogue-api` :

```yaml
name: catalogue-api — CI

on:
  pull_request:
    branches: [main]

permissions:
  contents: read                         # le jeton ne peut que lire le dépôt

concurrency:
  group: ci-${{ github.ref }}            # un groupe par PR
  cancel-in-progress: true               # un nouveau push annule l'exécution en cours

jobs:
  lint:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        values: [values.yaml, values-prod.yaml]   # deux jobs, en parallèle
    steps:
      - uses: actions/checkout@v7
      - uses: azure/setup-helm@v5
        with:
          version: v4.3.1
      - run: helm lint charts/catalogue-api -f "charts/catalogue-api/${{ matrix.values }}"

  build:
    needs: lint                          # attend que tous les jobs lint réussissent
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: docker/setup-buildx-action@v4
      - uses: docker/build-push-action@v7
        with:
          context: .
          push: false                    # en PR : on construit, on ne publie pas
```

| Mécanisme | Effet | Limite, piège |
|---|---|---|
| `needs` | un job attend la réussite des jobs nommés | sans `needs`, tous les jobs démarrent ensemble |
| `strategy.matrix` | le même job pour chaque combinaison de valeurs | **256** jobs au plus par exécution |
| `outputs` | passer une valeur d'un job à un autre | les jobs ne partagent ni fichiers ni outils : outputs, artefacts ou cache |
| `concurrency` | au plus **un** job ou workflow **en cours** par groupe | par défaut, un seul en **attente** : un nouveau remplace l'ancien |
| `cancel-in-progress: true` | annule aussi celui en cours | bien pour la CI de PR, **dangereux pour un déploiement** interrompu au milieu |
| `queue: max` | jusqu'à 100 en attente, dans l'ordre | incompatible avec `cancel-in-progress: true` |
| `background: true` (step) | le step tourne pendant que les suivants avancent (base de test, serveur) | 10 au plus par job ; se synchronise avec `wait` |

> [!TIP]
> Pour les **déploiements**, une file plutôt qu'une annulation : `concurrency` sans
> `cancel-in-progress` (comme le [pipeline de déploiement](pipeline-github-actions-aks.md)),
> ou `queue: max` pour qu'aucun déploiement demandé ne soit perdu.

### 🖥️ Les runners

| | Hébergés par GitHub | Auto-hébergés |
|---|---|---|
| Machine | Linux (`ubuntu-latest` = Ubuntu 24.04), Windows, macOS ; tailles plus grandes possibles | la vôtre (VM, conteneur, Kubernetes avec Actions Runner Controller) |
| État | **VM neuve** à chaque job, jetée ensuite | **pas de garantie** de machine propre entre deux jobs |
| Durée max d'un job | 6 heures | 5 jours |
| Réseau | Internet | votre réseau (accès à des ressources privées) |
| Usage | le cas par défaut | réseau privé, système ou matériel particulier |

> [!CAUTION]
> **Pas de runner auto-hébergé sur un dépôt public** : n'importe qui peut ouvrir une PR et
> exécuter du code sur la machine, qui peut rester compromise pour les jobs suivants. Sur un
> dépôt privé aussi, quiconque peut ouvrir une PR depuis un fork a la même possibilité. Si
> nécessaire : des runners **éphémères** (*just-in-time*), qui ne font qu'un job.

### ♻️ Ne pas se répéter

| | Workflow réutilisable | Action composite |
|---|---|---|
| Ce que c'est | un fichier de `.github/workflows/` déclenché par `workflow_call` | un dossier avec un `action.yml`, une suite de steps |
| Appelé depuis | un **job** (`jobs.<id>.uses`) | un **step** (`steps[].uses`) |
| Contient des jobs | oui, chacun avec son runner | non : des steps, dans le job appelant |
| Journaux | chaque job et step séparément | un seul step dans l'appelant |
| Secrets | oui (passés par l'appelant) | non |
| Imbrication | 10 niveaux de workflows | 10 actions composites par workflow |

```yaml
# Dans catalogue-api : appeler un workflow partagé par l'organisation, figé par SHA
jobs:
  helm-lint:
    uses: contoso/ci-partage/.github/workflows/helm-lint.yml@<sha-complet>
    with:
      chart: charts/catalogue-api
```

Un workflow réutilisable d'un autre dépôt s'exécute **comme une partie de l'appelant** :
`actions/checkout` y récupère le dépôt **appelant**. Le référencer par SHA garantit à tous
les appelants le même code ; par tag ou branche, il faut faire confiance à cette version.
Les ancres YAML (`&` et `*`) sont aussi acceptées dans un workflow pour éviter les
répétitions.

### 🚀 Le cache

`actions/cache` (v6) garde des fichiers (dépendances, compilations) d'une exécution à
l'autre :

```yaml
- uses: actions/cache@v6
  with:
    path: ~/.npm                                       # ce qu'on garde
    key: npm-${{ hashFiles('**/package-lock.json') }}  # change quand les dépendances changent
    restore-keys: |
      npm-                                             # sinon, le cache le plus récent qui commence ainsi
```

| Règle | Valeur |
|---|---|
| clé trouvée exactement | *cache hit* : les fichiers sont restaurés |
| clé absente | *cache miss* : on essaie les `restore-keys`, et un nouveau cache est enregistré si le job réussit |
| portée | la branche de l'exécution, puis la branche par défaut |
| expiration | entrées non lues depuis **7 jours** supprimées |
| taille | **10 Go** par dépôt par défaut ; au-delà, les entrées lues le moins récemment sont supprimées (la limite peut être relevée, le surplus est facturé) |
| déclencheurs « peu sûrs » (`pull_request_target`, `issue_comment`, `workflow_run`…) | **lecture seule** sur le cache de la branche par défaut, contre l'empoisonnement de cache |
| `cache-mode` (`read`, `write`, `write-only`, `none`) | règle l'accès au cache par workflow ou par job |

> [!WARNING]
> **Empoisonnement de cache** : un workflow lancé par un tiers qui écrirait dans le cache
> de `main` injecterait du contenu qu'un workflow privilégié restaurerait ensuite. Ne pas
> réactiver l'écriture (`cache-mode: write`) sur ces déclencheurs.

Les **artefacts** (fichiers produits par un job, à télécharger ou passer à un autre job)
et les journaux sont gardés **90 jours** par défaut.

### 🔐 Sécurité

**Le `GITHUB_TOKEN`** : un jeton créé pour chaque job, limité au dépôt du workflow, qui
expire à la fin du job. Ses droits par défaut dépendent du réglage du dépôt ou de
l'organisation (restreint ou permissif) ; `permissions` les ajuste.

```yaml
permissions:
  contents: read        # dès qu'une permission est donnée, toutes les autres passent à none
  pull-requests: write  # seulement si le workflow commente les PR
# permissions: {}       # aucune permission
```

| Risque | Parade |
|---|---|
| **injection de script** : `${{ github.event.pull_request.title }}` inséré dans `run:` devient du code | passer la valeur par une **variable d'environnement** intermédiaire (`env:`), jamais directement dans le script |
| **« pwn request »** : `pull_request_target` (jeton en écriture, secrets) qui récupère et **exécute** le code de la PR | préférer `pull_request` ; `actions/checkout` v7 refuse désormais le code d'une PR de fork sous `pull_request_target` et `workflow_run` (sauf `allow-unsafe-pr-checkout: true`) ; GitHub bloque `pull_request_target` par défaut dans les dépôts publics |
| **action tierce** dont le tag est déplacé vers du code malveillant | épingler sur un **SHA de commit complet**, ou un **fichier de verrouillage** (ci-dessous) ; Dependabot pour les mises à jour |
| **secrets trop larges** | toute personne avec un accès en écriture au dépôt peut lire ses secrets : droits minimaux, et secrets d'**environnement** protégés par une approbation |
| **secrets cloud longue durée** | [OIDC](pipeline-github-actions-aks.md) : jeton de courte durée, aucun secret stocké |

Provenance, SBOM et signature des images produites : [supply-chain.md](supply-chain.md).

**Fichier de verrouillage des actions** (récent ; la doc le présente pour GitHub Enterprise
Cloud) : `.github/workflows/actions.lock`,
généré par l'extension `gh actions-lock` (jamais à la main), fige chaque action utilisée,
y compris les actions appelées par d'autres actions, sur un commit vérifié, avec l'identité
du dépôt d'origine. Il rend inutile l'épinglage par SHA dans les workflows (qui restent
lisibles, `@v7`), mais ne couvre pas les workflows réutilisables appelés, à épingler par
SHA.

```bash
gh extension install github/gh-actions-lock
gh actions-lock               # analyse .github/workflows/ et écrit actions.lock
```

### ⚠️ Points de vigilance

> [!WARNING]
> - **`permissions` explicite** dans chaque workflow, au plus juste : un jeton en écriture
>   par défaut sert l'attaquant au premier step compromis.
> - **`pull_request_target` et `workflow_run`** donnent jeton et secrets : ne jamais y
>   exécuter le code d'une PR de fork, ni le contenu d'un artefact venu d'un fork.
> - **Annuler un déploiement en cours** (`cancel-in-progress`) peut laisser
>   l'environnement à moitié mis à jour : réserver l'annulation à la CI.
> - **`schedule` n'est pas une horloge** : retards, abandons possibles en début d'heure,
>   désactivation des dépôts publics inactifs. Pas de tâche critique à la minute près.
> - **Un `actions/cache` n'est pas un stockage** : 7 jours, 10 Go, évictions ; le job doit
>   fonctionner sans cache (*cache miss*).
> - **Runners auto-hébergés** : jamais pour du code non relu (dépôts publics, forks) ; des
>   runners éphémères sinon.

## Références

- [GitHub Actions : comprendre les concepts](https://docs.github.com/actions/get-started/understand-github-actions)
- [Événements qui déclenchent les workflows](https://docs.github.com/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Syntaxe des workflows](https://docs.github.com/actions/reference/workflows-and-actions/workflow-syntax)
- [Concurrence](https://docs.github.com/actions/concepts/workflows-and-actions/concurrency)
- [Réutiliser des workflows et actions composites](https://docs.github.com/actions/concepts/workflows-and-actions/reusing-workflow-configurations)
- [Cache des dépendances](https://docs.github.com/actions/reference/workflows-and-actions/dependency-caching)
- [Limites de GitHub Actions](https://docs.github.com/actions/reference/limits)
- [Runners hébergés par GitHub](https://docs.github.com/actions/reference/runners/github-hosted-runners)
- [Utilisation sûre de GitHub Actions](https://docs.github.com/actions/reference/security/secure-use)
- [Utiliser pull_request_target sans risque](https://docs.github.com/actions/reference/security/securely-using-pull_request_target)
- [Le GITHUB_TOKEN](https://docs.github.com/actions/concepts/security/github_token)
- [Fichiers de verrouillage des actions](https://docs.github.com/actions/concepts/security/workflow-dependency-lockfiles)
- [actions/checkout v7](https://github.com/actions/checkout)
