# Vérification — Git & CI-CD/git-fondamentaux.md

Double vérification de [git-fondamentaux.md](../../Git & CI-CD/git-fondamentaux.md).

Note nouvelle (G2). Sources : documentation de Git au tag v2.56.1 (dernière version publiée), docs GitHub.

Retiré ou reformulé pendant la vérification :
- « HEAD détaché pendant un rebase » : non sourcé, retiré ;
- « GitHub flow adapté au déploiement continu » : jugement non sourcé, reformulé ;
- secret commité : aligné sur la doc GitHub (révoquer d'abord ; clones et forks hors de portée).

```yaml
note: Git & CI-CD/git-fondamentaux.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'quatre sortes de données : objets, références, index, reflogs'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: '1. <<objects,Objects>>: commits, trees, blobs, and tag objects'
  - affirmation: index et reflogs
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: '4. <<reflogs,Reflogs>>: logs of changes to references ("ref log")'
  - affirmation: un objet ne change jamais
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: Git objects never change after they're created, and every object has an ID,
  - affirmation: ID = hash cryptographique du type et du contenu
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 1. an *ID* (aka "object name"), which is a cryptographic hash of its
  - affirmation: 40 caractères hexadécimaux
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/glossary-content.adoc
    citation: object name is usually represented by a 40 character
  - affirmation: 'commit : arbre, parents, auteur, committer, message'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 2. Its *parent commit ID(s)*. The first commit in a repository has 0 parents,
  - affirmation: 'commit : 1 parent, fusion 2 ou plus'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: regular commits have 1 parent, merge commits have 2 or more parents
  - affirmation: 'commit : auteur et committer'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 4. A *committer* and the time the commit was committed
  - affirmation: amend crée un nouveau commit avec le même parent
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: commit with the same parent.
  - affirmation: pas de diff stocké, calculé par git show
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 'Git does not store the diff for a commit: when you ask Git to show'
  - affirmation: arbre = répertoire
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: A tree is how Git represents a directory.
  - affirmation: types d'entrée d'arbre (dont gitlink)
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: '  - *gitlink* (for use with submodules)'
  - affirmation: blob = contenu d'un fichier
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: A blob object contains a file's contents.
  - affirmation: '2 fichiers modifiés sur 1000 : 2 nouveaux blobs'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: with 1000 files, that commit will create 2 new blobs, and use the
  - affirmation: 'tag annoté : objet, type, tagger, message'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 3. The *tagger* and tag date
  - affirmation: tag annoté peut être signé
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/glossary-content.adoc
    citation: signature, in which case it is called a "signed tag object".
  - affirmation: 'tag léger : référence directe'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 2. "Lightweight tags", which reference a commit, blob, or tree ID
  - affirmation: 'référence : nom d''un commit, ou référence symbolique'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 2. Another reference. This is called a "symbolic reference"
  - affirmation: branche refs/heads/<nom>
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 'branches: `refs/heads/<name>`::'
  - affirmation: tags rarement modifiés, branches mises à jour à chaque commit
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: Tags are usually not changed after they're created.
  - affirmation: HEAD symbolique ou détaché
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 2. A direct reference to a commit ID. In this case there is no current branch.
  - affirmation: 'HEAD : ref: refs/heads/main'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: '1. A symbolic reference to your current branch, for example `ref:'
  - affirmation: git switch --detach / -c
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-switch.adoc
    citation: git switch [<options>] --detach [<start-point>]
  - affirmation: 'commits en HEAD détaché : aucune branche mise à jour'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/glossary-content.adoc
    citation: of the updated history without affecting any branch.
  - affirmation: branches de suivi distantes, mises à jour par fetch ; git status
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: '`git fetch` updates remote-tracking branches. When'
  - affirmation: 'index : liste plate, git add, commit convertit en arbre'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: Unlike a <<tree,tree>>, the index is a flat list of files.
  - affirmation: 'index : stage 0 à 3 lors d''un conflit'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 3. The *stage number*, either 0, 1, 2, or 3. This is normally 0, but if
  - affirmation: git ls-files --stage
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: But you can use `git ls-files --stage` to see the index.
  - affirmation: 'reflog : mis à jour à chaque changement de branche ou HEAD ; récupération'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: generally recover the commit ID by running `git reflog <reference>`.
  - affirmation: reflog local, non partagé
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: They are not shared with remotes.
  - affirmation: entrée de reflog = commit ID
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 1. The *commit ID*
  - affirmation: objets accessibles jamais supprimés
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: Reachable objects will never be deleted.
  - affirmation: objets inaccessibles peuvent être supprimés
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitdatamodel.adoc
    citation: 'NOTE: Git may delete objects that aren''t "reachable" from any reference'
  - affirmation: 'reflog : 90 jours'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/config/gc.adoc
    citation: this time; defaults to 90 days.
  - affirmation: 'reflog inaccessible : 30 jours'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/config/gc.adoc
    citation: defaults to 30 days.
  - affirmation: prune 2 semaines
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/config/gc.adoc
    citation: When 'git gc' is run, it will call 'prune --expire 2.weeks.ago'
  - affirmation: 'avance rapide : pas de commit de fusion'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/glossary-content.adoc
    citation: you have. In such a case, you do not make a new <<def_merge,merge>>
  - affirmation: '--no-ff : toujours un commit de fusion'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-options.adoc
    citation: With `--no-ff`, create a merge commit in all cases, even when the merge
  - affirmation: --ff-only
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-options.adoc
    citation: With `--ff-only`, resolve the merge as a fast-forward when possible.
  - affirmation: --squash
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-options.adoc
    citation: '`--squash`::'
  - affirmation: ort stratégie par défaut, 3-way
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-strategies.adoc
    citation: This is the default merge strategy when pulling or merging one
  - affirmation: 'ort : renommages'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-strategies.adoc
    citation: and handle merges involving renames.
  - affirmation: recursive synonyme de ort depuis 2.50
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/merge-strategies.adoc
    citation: in v2.50.0.  The previous recursive strategy was the default
  - affirmation: 'rebase : rejouer sur une autre base'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/glossary-content.adoc
    citation: To reapply a series of changes from a <<def_branch,branch>> to a
  - affirmation: pull = fetch puis intégration
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-pull.adoc
    citation: First, `git pull` runs `git fetch` with the same arguments
  - affirmation: 'pull : avance rapide par défaut, échec si divergence'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-pull.adoc
    citation: fails if your local branch has diverged from the remote branch.
  - affirmation: pull --rebase / --no-rebase
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-pull.adoc
    citation: 3. `git pull --no-rebase` runs `git merge`.
  - affirmation: pull.rebase
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-pull.adoc
    citation: You can also set the configuration options `pull.rebase`, `pull.squash`,
  - affirmation: ne pas rebaser une branche sur laquelle d'autres ont construit
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-rebase.adoc
    citation: Rebasing (or any other form of rewriting) a branch that others have
  - affirmation: 'rebase d''une branche publiée : chacun doit réparer'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-rebase.adoc
    citation: 'based work on is a bad idea: anyone downstream of it is forced to'
  - affirmation: commit --fixup crée un commit fixup!
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-commit.adoc
    citation: The commit created by plain `--fixup=<commit>` has a title
  - affirmation: --autosquash
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-rebase.adoc
    citation: '"squash! ", "fixup! " or "amend! ", the remainder of the title'
  - affirmation: --onto
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-rebase.adoc
    citation: '    git rebase --onto master next topic'
  - affirmation: --update-refs
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-rebase.adoc
    citation: Automatically force-update any branches that point to commits that
  - affirmation: '--force-with-lease : refuse si la référence distante a changé'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-push.adoc
    citation: This option overrides this restriction if the current value of the
  - affirmation: --force écrase le travail des autres
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-push.adoc
    citation: commit, and blindly pushing with `--force` will lose their work.
  - affirmation: --force-with-lease compare à la branche de suivi
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-push.adoc
    citation: current value to be the same as the remote-tracking branch we have
  - affirmation: fetch en arrière-plan désarme --force-with-lease
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-push.adoc
    citation: If your editor or some other system is running `git fetch` in the
  - affirmation: --force-if-includes
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-push.adoc
    citation: Force an update only if the tip of the remote-tracking ref
  - affirmation: 'revert : nouveaux commits qui inversent'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-revert.adoc
    citation: 'Note: ''git revert'' is used to record some new commits to reverse the'
  - affirmation: restore --source
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-revert.adoc
    citation: should see linkgit:git-restore[1], specifically the `--source`
  - affirmation: 'reset : mode par défaut --mixed'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-reset.adoc
    citation: 'The _<mode>_ must be one of the following (default `--mixed`):'
  - affirmation: reset --soft
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-reset.adoc
    citation: Leave your working tree files and the index unchanged.
  - affirmation: reset --hard
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-reset.adoc
    citation: Overwrite all files and directories with the version from _<commit>_,
  - affirmation: ORIG_HEAD
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/git-reset.adoc
    citation: Before the operation, `ORIG_HEAD` is set to the tip of the current branch.
  - affirmation: 'GitHub flow : branche courte et descriptive'
    source: https://raw.githubusercontent.com/github/docs/main/content/get-started/using-github/github-flow.md
    citation: Create a branch in your repository. A short, descriptive branch name enables your collaborators to see ongoing work at a glance.
  - affirmation: commits isolés et complets (renommage et tests séparés)
    source: https://raw.githubusercontent.com/github/docs/main/content/get-started/using-github/github-flow.md
    citation: Ideally, each commit contains an isolated, complete change.
  - affirmation: pull request, vérifications
    source: https://raw.githubusercontent.com/github/docs/main/content/get-started/using-github/github-flow.md
    citation: If your repository has checks configured to run on pull requests, you will see any checks that failed on your pull request.
  - affirmation: fusionner puis supprimer la branche
    source: https://raw.githubusercontent.com/github/docs/main/content/get-started/using-github/github-flow.md
    citation: After you merge your pull request, delete your branch.
  - affirmation: branches de sujet depuis la branche d'intégration la plus ancienne
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitworkflows.adoc
    citation: Make a side branch for every topic (feature, bugfix, ...). Fork it off
  - affirmation: merge upwards
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitworkflows.adoc
    citation: Always commit your fixes to the oldest supported branch that requires
  - affirmation: branches maint, master, next
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitworkflows.adoc
    citation: '* ''master'' tracks the commits that should go into the next release;'
  - affirmation: pas de fusion de l'amont par habitude
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/gitworkflows.adoc
    citation: 'Do not merge to downstream except with a good reason: upstream API'
  - affirmation: 'GitHub : merge commit par défaut, --no-ff'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/pull_requests/default_merge_option.md
    citation: The pull request is merged using [the `--no-ff` option]
  - affirmation: 'méthodes : merge commit'
    source: https://raw.githubusercontent.com/github/docs/main/content/pull-requests/reference/pull-request-merges.md
    citation: '| Merge commit | Preserves every commit from the pull request branch and adds an explicit merge point. | Your team values complete history, or the individual commits are meaningful on their own. |'
  - affirmation: 'méthodes : squash'
    source: https://raw.githubusercontent.com/github/docs/main/content/pull-requests/reference/pull-request-merges.md
    citation: '| Squash and merge | Combines all commits in the pull request into a single commit on the base branch. | A pull request represents one logical change, especially with many small fixup commits. |'
  - affirmation: 'méthodes : rebase'
    source: https://raw.githubusercontent.com/github/docs/main/content/pull-requests/reference/pull-request-merges.md
    citation: '| Rebase and merge | Adds each commit onto the base branch without a merge commit, for a linear history. | Your team wants a linear history and the commits are already organized clearly. |'
  - affirmation: 'squash : perte des dates et auteurs'
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github.md
    citation: '* You lose information about when specific changes were originally made and who authored the squashed commits.'
  - affirmation: 'squash : la branche continuée fait réapparaître les commits'
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github.md
    citation: commits that you previously squashed and merged will be listed in the new pull request.
  - affirmation: 'rebase and merge GitHub : nouveaux SHA, committer'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/pull_requests/rebase_and_merge_summary.md
    citation: '* Always updates the committer information and creates new commit SHAs'
  - affirmation: 'rebase and merge GitHub : commits vides retirés'
    source: https://raw.githubusercontent.com/github/docs/main/data/reusables/pull_requests/rebase_and_merge_summary.md
    citation: '* Drops commits that were empty to begin with'
  - affirmation: require linear history
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets.md
    citation: This means that any pull requests merged into the branch or tag must use a squash merge or a rebase merge.
  - affirmation: block force pushes activée par défaut
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets.md
    citation: You can prevent users from force pushing to the targeted branches or tags. This rule is enabled by default.
  - affirmation: 'merge queue : groupes testés ensemble'
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets.md
    citation: '* **Minimum/maximum group size:** The number of pull requests that will be merged together in a group.'
  - affirmation: merge queue fixe la méthode
    source: https://raw.githubusercontent.com/github/docs/main/content/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github.md
    citation: When using the merge queue, you no longer get to choose the merge method, as this is controlled by the queue.
  - affirmation: Git 3.0 sans date
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: There is no planned release date for this breaking version yet.
  - affirmation: 'Git 3.0 : SHA-256 par défaut'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: '* The default hash function for new repositories will be changed from "sha1"'
  - affirmation: SHA-1 pas déprécié
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: There is no plan to deprecate the "sha1" object format at this point in time.
  - affirmation: écosystème prêt
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: An important requirement for this change is that the ecosystem is ready to
  - affirmation: 'Git 3.0 : reftable'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: '* The default storage format for references in newly created repositories will'
  - affirmation: 'Git 3.0 : main'
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    citation: '* In new repositories, the default branch name will be `main`. We have been'
  - affirmation: init.defaultBranch, defaultObjectFormat, defaultRefFormat
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/config/init.adoc
    citation: '`init.defaultRefFormat`::'
  - affirmation: version courante 2.56
    source: https://raw.githubusercontent.com/git/git/v2.56.1/Documentation/BreakingChanges.adoc
    manuel: 'git ls-remote --tags https://github.com/git/git le 2026-11-20 : dernière version publiée v2.56.1'
  - affirmation: 'secret : révoquer d''abord'
    source: https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository.md
    citation: then as a first step you need to revoke and/or rotate that secret.
  - affirmation: 'secret : clones des autres non nettoyables'
    source: https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository.md
    citation: You cannot remove sensitive data from other users' clones of your repository;
```
