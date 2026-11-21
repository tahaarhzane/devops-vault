# Vérification — Kubernetes/namespaces.md

Double vérification de [namespaces.md](../../Kubernetes/namespaces.md).

Re-vérification R2 (note écrite avant la mise en place des fiches). Aucune correction nécessaire.

```yaml
note: Kubernetes/namespaces.md
verifie_le: 2026-11-03
verifications:
  - affirmation: noms uniques dans un namespace
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: Names of resources need to be unique within a namespace, but not across namespaces.
  - affirmation: objets cluster hors namespace (nœuds, PV, StorageClass)
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: '[PersistentVolumes](/docs/concepts/storage/persistent-volumes/), are not in any namespace.'
  - affirmation: 'namespaces initiaux : default, kube-node-lease, kube-public, kube-system'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: '`kube-node-lease`'
  - affirmation: 'kube-public : lisible par tous'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    citation: This namespace is readable by *all* clients (including those not authenticated).
  - affirmation: 'ResourceQuota : plafond par namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/policy/resource-quotas.md
    citation: aggregate resource consumption per {{< glossary_tooltip text="namespace" term_id="namespace" >}}.
  - affirmation: 'LimitRange : défauts et bornes par conteneur ou Pod'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/policy/limit-range.md
    citation: A LimitRange is a policy to constrain the resource allocations (limits and requests) that you can specify for
  - affirmation: supprimer un namespace supprime tout ce qu'il contient
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/namespaces.md
    manuel: comportement de la suppression d'un namespace (tous ses objets supprimés) ; doc namespaces et API, relu
  - affirmation: sans NetworkPolicy, tout est ouvert
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: By default, a pod is non-isolated for egress; all outbound connections are allowed.
```
