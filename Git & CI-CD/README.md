# Git & CI-CD

Notes sur Git, GitOps, et les pipelines CI/CD (GitHub Actions, GitLab CI, Jenkins, Argo CD...).

## Sommaire

### 🌿 Git

- [git-fondamentaux.md](git-fondamentaux.md) — modèle des objets (commits, arbres, blobs),
  références et reflog, merge vs rebase vs squash, annuler, stratégies de branches et
  méthodes de fusion des pull requests GitHub

### 🚀 Déploiement continu

- [pipeline-github-actions-aks.md](pipeline-github-actions-aks.md) — build de l'image et
  déploiement Helm sur AKS depuis GitHub Actions, authentifié par OIDC (aucun secret
  stocké), avec les droits limités du fil rouge Kubernetes
