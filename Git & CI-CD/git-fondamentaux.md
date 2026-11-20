---
titre: Git, les fondamentaux (objets, références, merge vs rebase, branches)
domaine: Git & CI-CD
tags: [git, objets, commit, branche, reflog, merge, rebase, squash, github, pull-request]
derniere_revision: 2026-11-20
---

# Git, les fondamentaux

## Contexte

Git s'utilise tous les jours avec une poignée de commandes, mais ses erreurs (« detached
HEAD », push refusé, rebase qui « perd » des commits) ne se comprennent qu'avec son
**modèle de données** : des objets immuables, et des références qui bougent. Une fois ce
modèle en tête, `merge`, `rebase`, `reset` ou `revert` deviennent des opérations simples
sur un graphe.

Cette note décrit ce modèle, les façons d'intégrer une branche, puis les stratégies de
branches, sur le dépôt `catalogue-api` du fil rouge. Le pipeline qui le construit et le
déploie est dans [pipeline-github-actions-aks.md](pipeline-github-actions-aks.md).

## Notes

### 🗺️ Vue d'ensemble

![Le modèle de données de Git](assets/git-objets.svg)

Git manipule quatre sortes de données : les **objets** (commits, arbres, blobs, tags
annotés), les **références** (branches, tags, branches de suivi distantes), l'**index** et
les **reflogs**.

### 🧱 Les objets

Un objet ne change **jamais** après sa création. Son identifiant est un hash
cryptographique de son type et de son contenu (40 caractères hexadécimaux en SHA-1).

| Type | Contient | Remarque |
|---|---|---|
| **commit** | l'ID de l'**arbre** racine, le ou les **parents**, l'auteur, le *committer* (avec leurs dates), le message | 0 parent pour le premier commit, 1 pour un commit normal, 2 ou plus pour un commit de fusion |
| **tree** (arbre) | pour chaque entrée : nom, type (fichier, exécutable, lien symbolique, répertoire, *gitlink* de sous-module), ID de l'objet | l'équivalent d'un répertoire |
| **blob** | le contenu d'un fichier | un fichier inchangé garde le même blob : un commit qui modifie 2 fichiers sur 1000 ne crée que 2 blobs |
| **tag** (annoté) | l'objet désigné et son type, l'auteur du tag, sa date, un message (et une signature éventuelle) | un tag *léger* n'a pas d'objet : c'est une simple référence |

```console
$ git cat-file -p HEAD              # le commit courant
tree d2e0495...
parent 1b61de4...
author Maya <maya@example.com> 1759173425 -0400
committer Maya <maya@example.com> 1759173425 -0400

Ajoute la pagination
$ git cat-file -p 'HEAD^{tree}'     # son arbre
100644 blob a87f...    README.md
100644 blob 665c...    app.py
```

> [!IMPORTANT]
> **Un commit est un instantané, pas un diff** : il pointe vers l'arbre complet du projet.
> `git show` calcule le diff avec le parent à la volée. Et comme rien ne change,
> `git commit --amend` ne modifie pas un commit : il en **crée un nouveau**, avec le même
> parent.

### 🏷️ Les références

Une référence donne un nom à un commit (ou à une autre référence : c'est alors une
référence **symbolique**).

| Référence | Emplacement | Pointe vers | Bouge… |
|---|---|---|---|
| **branche** | `refs/heads/<nom>` | le dernier commit de la branche | à chaque commit sur la branche |
| **tag** | `refs/tags/<nom>` | un objet tag (annoté) ou directement un commit (léger) | normalement jamais |
| **branche de suivi distante** | `refs/remotes/<remote>/<branche>` | le dernier état **connu** de la branche distante | à chaque `git fetch` |
| **`HEAD`** | `HEAD` | la branche courante (`ref: refs/heads/main`) | quand on change de branche |

**HEAD détaché** (*detached HEAD*) : `HEAD` pointe directement vers un commit, sans
branche courante (par exemple après `git switch --detach <commit>`). Les commits
faits dans cet état ne sont sur **aucune branche** : les garder demande de créer une
branche (`git switch -c <nom>`).

> [!NOTE]
> `git status` qui annonce « à jour avec origin/main » compare avec la branche de suivi
> `origin/main`, telle qu'elle était au dernier `fetch`, pas avec le serveur.

### 📋 L'index (zone de préparation)

L'**index** (*staging area*) est la liste **plate** des fichiers du prochain commit, chacun
avec son type, l'ID de son blob, un numéro de **stage** et son chemin. `git add` y place
un fichier ; `git commit` transforme cette liste en arbres, puis crée le commit.

Le stage vaut normalement 0 ; pendant un **conflit** de fusion, un même chemin peut y
figurer en plusieurs versions (stages 1, 2 et 3). `git ls-files --stage` l'affiche.

### 🕰️ Reflog et objets perdus

À chaque mise à jour d'une branche, d'une branche de suivi ou de `HEAD`, Git ajoute une
ligne à son **reflog** : un commit « perdu » (après un `reset`, un `rebase`, un
`--amend`) se retrouve avec `git reflog <référence>`.

```console
$ git reflog main
4ccb6d7 main@{0}: commit: Ajoute la pagination
1b61de4 main@{1}: commit (initial): Initial commit
$ git switch -c sauvetage 1b61de4   # recréer une branche sur un commit retrouvé
```

| Règle | Valeur par défaut |
|---|---|
| un objet **accessible** depuis une référence ou un reflog | n'est jamais supprimé |
| entrées de reflog | expirent après **90 jours** (`gc.reflogExpire`) |
| entrées de reflog inaccessibles depuis la pointe actuelle | expirent après **30 jours** (`gc.reflogExpireUnreachable`) |
| objets isolés (*loose*) inaccessibles | supprimés par `git gc` après **2 semaines** |

> [!WARNING]
> Le reflog est **local** : il n'est jamais partagé avec le dépôt distant. Il sauve vos
> erreurs, pas celles d'un collègue, et pas après un nouveau clone.

### 🔀 Intégrer une branche

![Intégrer une branche : merge, rebase, squash](assets/git-integration.svg)

| Opération | Ce qu'elle fait | Historique |
|---|---|---|
| **avance rapide** (*fast-forward*) | si `main` n'a pas bougé, la branche est déplacée sur le dernier commit, sans nouveau commit | linéaire |
| `git merge --no-ff` | crée toujours un **commit de fusion**, même quand l'avance rapide était possible | complet, avec la trace de la branche |
| `git merge --ff-only` | avance rapide, ou **échec** si les branches ont divergé | linéaire |
| `git rebase main` | **rejoue** les commits de la branche sur la pointe de `main` | linéaire, mais les commits rejoués sont **nouveaux** (autres IDs) |
| `git merge --squash` | applique tous les changements de la branche en un seul commit, à faire soi-même | un commit par branche |

La stratégie de fusion par défaut est **`ort`** : une fusion à trois points (les deux
pointes et leur ancêtre commun), qui détecte les renommages. Depuis Git 2.50, `recursive`
n'est plus qu'un synonyme de `ort`.

**`git pull`** = `git fetch` puis intégration de la branche amont. Par défaut, il ne fait
qu'une **avance rapide** et échoue si la branche locale a divergé ; on choisit alors
explicitement :

```bash
git pull --rebase                  # rejouer ses commits locaux sur la branche distante
git pull --no-rebase               # fusionner (commit de fusion)
git config --global pull.rebase true   # rendre le choix permanent
```

### ⚖️ Merge ou rebase ?

| | Merge | Rebase |
|---|---|---|
| Commits existants | conservés tels quels | **remplacés** par des copies |
| Historique | fidèle (on voit quand et d'où la branche a été intégrée) | linéaire, plus lisible |
| Conflits | résolus une fois, dans le commit de fusion | résolus commit par commit |
| Sans danger sur une branche partagée | ✅ | ❌ : quiconque a basé son travail dessus doit réparer son historique |

> [!CAUTION]
> **Ne pas rebaser ce qui a été publié et repris par d'autres.** La doc de Git le dit
> sans détour : rebaser une branche sur laquelle d'autres ont construit force chacun
> d'eux à réparer son historique à la main. Le rebase sert à **nettoyer sa propre branche
> avant de la publier** (ou avant de la fusionner, si elle n'est qu'à soi).

### 🧹 Nettoyer sa branche avant la revue

```bash
# corriger le commit « Ajoute la pagination » sans créer de commit de plus dans l'historique
git commit --fixup=<commit>          # crée un commit "fixup! Ajoute la pagination"
git rebase -i --autosquash main      # le range et le fusionne automatiquement à sa cible

# transplanter une branche partie de la mauvaise base
git rebase --onto main ancienne-base ma-branche

# branches empilées : mettre à jour aussi les branches qui pointent dans la série rejouée
git rebase --update-refs main
```

Après un rebase de sa propre branche déjà poussée, le push est refusé (ce n'est plus une
avance rapide). Le forcer **sans écraser le travail d'un autre** :

```bash
git push --force-with-lease --force-if-includes origin ma-branche
```

| Option | Protège contre |
|---|---|
| `--force` | rien : écrase la branche distante, même si un collègue y a poussé entre-temps |
| `--force-with-lease` | refuse si la branche distante n'est plus là où la branche de suivi locale la croit |
| `--force-if-includes` | refuse si la pointe distante n'a pas été **intégrée** localement (un `fetch` en arrière-plan, par un éditeur, met à jour la branche de suivi et désarme `--force-with-lease` seul) |

### ↩️ Annuler

| Besoin | Commande | Réécrit l'historique ? |
|---|---|---|
| annuler un commit **déjà publié** | `git revert <commit>` : un **nouveau** commit qui inverse ses changements | non |
| refaire les derniers commits locaux (garder les changements indexés) | `git reset --soft HEAD~3` | oui |
| désindexer, garder les fichiers | `git reset` (mode `--mixed`, le défaut) | non si `HEAD` ne bouge pas |
| tout jeter, fichiers compris | `git reset --hard <commit>` | oui ; **perd** les modifications non commitées |
| restaurer un fichier | `git restore <fichier>` (ou `--source=<commit>`) | non |

> [!TIP]
> Avant un `reset --hard` ou un rebase délicat, `ORIG_HEAD` (posé par `reset`) et le
> reflog permettent de revenir en arrière. Un `revert` reste la seule annulation propre
> sur `main` une fois publiée.

### 🌿 Stratégies de branches

**GitHub flow** : le modèle simple décrit par GitHub, une branche courte par changement,
qui suffit au dépôt `catalogue-api`.

1. créer une **branche** courte et descriptive depuis la branche par défaut
   (`ajoute-pagination`) ;
2. y faire des commits **isolés et complets** (un renommage et des tests dans deux commits,
   pour pouvoir annuler l'un sans l'autre), et les pousser ;
3. ouvrir une **pull request**, où tournent les vérifications du
   [pipeline](pipeline-github-actions-aks.md) ;
4. traiter les retours de revue ;
5. **fusionner**, puis **supprimer la branche**.

**Branches de sujet** (*topic branches*) : c'est le modèle du projet Git lui-même, pour
des versions maintenues en parallèle. Une branche par sujet, partie de la branche
d'intégration la **plus ancienne** où elle devra entrer ; les correctifs vont sur la plus
ancienne branche maintenue, puis les branches d'intégration sont fusionnées **vers le
haut** (`maint` → `master` → `next`). Fusionner régulièrement l'amont dans sa branche
« par habitude » est déconseillé : seulement quand c'est nécessaire.

#### Méthodes de fusion des pull requests GitHub

| Méthode | Résultat | Quand |
|---|---|---|
| **Merge commit** (par défaut, `--no-ff`) | tous les commits de la branche, plus un commit de fusion | l'historique complet compte, les commits ont un sens seuls |
| **Squash and merge** | un seul commit sur la branche de base | une PR = un changement logique, avec beaucoup de petits commits de correction |
| **Rebase and merge** | chaque commit ajouté sur la base, sans commit de fusion | historique linéaire voulu, commits déjà bien découpés |

> [!WARNING]
> - **Squash** : on perd le détail des commits (dates, auteurs des commits d'origine) ; et
>   continuer à travailler sur la branche après un squash fait **réapparaître** les anciens
>   commits dans la PR suivante, avec des conflits répétés. Une branche par PR, supprimée
>   après fusion.
> - **Rebase and merge** de GitHub crée toujours de nouveaux SHA et met à jour le
>   *committer*, contrairement à un `git rebase` sur un ancêtre ; il retire aussi les
>   commits vides.

Côté protection de `main` (*rulesets* GitHub) :

| Règle | Effet |
|---|---|
| **Require linear history** | interdit les commits de fusion : PR fusionnées par squash ou rebase |
| **Block force pushes** | interdit le push forcé (activée par défaut dans un ruleset) |
| **Require merge queue** | les PR passent par une file qui teste leur combinaison avant fusion ; c'est elle qui fixe la méthode de fusion |

### 🔮 Ce qui vient : Git 3.0

Git 3.0 n'a **pas encore de date de sortie** (la version courante est la 2.56). Ses
changements prévus pour les **nouveaux** dépôts :

| Changement | Aujourd'hui | Avec Git 3.0 | Le choisir dès maintenant |
|---|---|---|---|
| Hash des objets | SHA-1 | **SHA-256** (SHA-1 n'est pas déprécié pour autant) | `init.defaultObjectFormat` |
| Stockage des références | fichiers (`refs/…`, `packed-refs`) | **reftable** | `init.defaultRefFormat` |
| Branche par défaut | `master` (avec un avertissement) | **`main`** | `init.defaultBranch` |

Le passage à SHA-256 attend que l'écosystème suive (bibliothèques, applications,
forges).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Rebaser une branche partagée** : chaque collègue doit réparer son historique.
>   Rebaser sa branche personnelle, fusionner les branches partagées.
> - **`git push --force` nu** : il écrase le travail poussé entre-temps. Toujours
>   `--force-with-lease --force-if-includes`, et bloquer le push forcé sur `main`.
> - **`git reset --hard`** jette les modifications non commitées, définitivement (le
>   reflog ne connaît que les commits). Faire un commit ou un `git stash` avant.
> - **HEAD détaché** : un commit fait dans cet état n'est sur aucune branche ; il devient
>   inaccessible dès qu'on change de branche, et finit supprimé après expiration du
>   reflog.
> - **Un secret commité** reste dans l'historique, et dans les clones et forks qu'on ne
>   peut pas nettoyer : d'abord le **révoquer** ou le faire tourner
>   ([gestion des secrets](../Concepts%20transverses/gestion-secrets.md)) ; réécrire
>   l'historique ne vient qu'après, et demande de coordonner tous les clones.

## Références

- [Git : modèle de données (gitdatamodel)](https://git-scm.com/docs/gitdatamodel)
- [Git : glossaire](https://git-scm.com/docs/gitglossary)
- [Git : git merge et stratégies de fusion](https://git-scm.com/docs/git-merge)
- [Git : git rebase](https://git-scm.com/docs/git-rebase)
- [Git : git pull](https://git-scm.com/docs/git-pull)
- [Git : git push (--force-with-lease, --force-if-includes)](https://git-scm.com/docs/git-push)
- [Git : git reset](https://git-scm.com/docs/git-reset) et [git revert](https://git-scm.com/docs/git-revert)
- [Git : workflows recommandés (gitworkflows)](https://git-scm.com/docs/gitworkflows)
- [Git : changements prévus pour Git 3.0](https://git-scm.com/docs/BreakingChanges)
- [GitHub flow](https://docs.github.com/get-started/using-github/github-flow)
- [GitHub : méthodes de fusion des pull requests](https://docs.github.com/pull-requests/reference/pull-request-merges)
- [GitHub : retirer des données sensibles d'un dépôt](https://docs.github.com/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [GitHub : règles des rulesets](https://docs.github.com/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
