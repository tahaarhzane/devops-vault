# Git & CI-CD

Notes sur Git, GitOps, et les pipelines CI/CD (GitHub Actions, GitLab CI, Jenkins, Argo CD...).

## Sommaire

### 🌿 Git

- [git-fondamentaux.md](git-fondamentaux.md) — modèle des objets (commits, arbres, blobs),
  références et reflog, merge vs rebase vs squash, annuler, stratégies de branches et
  méthodes de fusion des pull requests GitHub

### ⚙️ Intégration continue

- [github-actions.md](github-actions.md) — GitHub Actions : événements, jobs, matrices,
  concurrence, runners, workflows réutilisables, cache, sécurité (`GITHUB_TOKEN`,
  `pull_request_target`, épinglage et verrouillage des actions)

### 🚀 Déploiement continu

- [pipeline-github-actions-aks.md](pipeline-github-actions-aks.md) — build de l'image et
  déploiement Helm sur AKS depuis GitHub Actions, authentifié par OIDC (aucun secret
  stocké), avec les droits limités du fil rouge Kubernetes
- [gitops-argocd.md](gitops-argocd.md) — GitOps avec Argo CD (extension AKS) : dépôt de
  configuration séparé, chart OCI dans ACR, synchronisation automatique, self-heal, retour
  arrière par `git revert`

### 🔐 Sécurité de la chaîne

- [supply-chain.md](supply-chain.md) — SLSA (pistes Build et Source), dépendances
  (Dependabot, revue), SBOM, attestations de provenance GitHub, signature Notation dans ACR,
  vérification avant ou au déploiement sur AKS
