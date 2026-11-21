# Vérification — Kubernetes/deploiement-iac.md

Double vérification de [deploiement-iac.md](../../Kubernetes/deploiement-iac.md).

Re-vérification R4 (note écrite avant la mise en place des fiches). Aucune correction nécessaire.

```yaml
note: Kubernetes/deploiement-iac.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'kubectl apply : patch calculé avec le fichier, l''objet vivant et last-applied-configuration'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/manage-kubernetes-objects/declarative-config.md
    citation: 'using the configuration file, the live configuration, and the

  `last-applied-configuration` annotation stored in the live configuration.'
  - affirmation: Kustomize dans kubectl depuis 1.14
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/manage-kubernetes-objects/kustomization.md
    citation: 'Since 1.14, kubectl also

  supports the management of Kubernetes objects using a kustomization file.'
  - affirmation: 'provider helm : values (liste de YAML)'
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-helm/main/docs/resources/release.md
    citation: '- `values` (List of String) List of values in raw yaml format to pass to helm.'
  - affirmation: chaîne apiserver → etcd → contrôleurs → scheduler → kubelet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/controller.md
    citation: controller(s) for that resource are responsible for making the current state come closer to that desired state.
  - affirmation: 'Terraform : state et drift'
    source: https://raw.githubusercontent.com/hashicorp/terraform-provider-helm/main/docs/resources/release.md
    manuel: comportement général de Terraform (state, plan qui détecte un écart, apply qui corrige) ; doc HashiCorp non téléchargeable en brut ici
```
