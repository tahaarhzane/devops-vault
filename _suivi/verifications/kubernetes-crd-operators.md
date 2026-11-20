# Vérification — Kubernetes/crd-operators.md

Double vérification de [crd-operators.md](../../Kubernetes/crd-operators.md).

Re-vérification R4 (note écrite avant la mise en place des fiches).

Correction : suppression d'une CRD — les objets natifs suivent par le ramasse-miettes (`ownerReferences`), et un finalizer d'Operator arrêté peut bloquer la suppression ; la note disait « selon ses finalizers ».

```yaml
note: Kubernetes/crd-operators.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'CRD : nouveau type servi par l''apiserver'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/extend-kubernetes/api-extension/custom-resources.md
    citation: A *custom resource* is an extension of the Kubernetes API that is not necessarily available in a default
  - affirmation: 'CR seule : données structurées ; contrôleur pour le comportement'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/extend-kubernetes/api-extension/custom-resources.md
    citation: On their own, custom resources let you store and retrieve structured data.
  - affirmation: 'Operator : contrôleurs et ressources personnalisées'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/extend-kubernetes/operator.md
    citation: Operators are software extensions to Kubernetes that make use of
  - affirmation: supprimer une CRD supprime tous ses objets
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions.md
    citation: 'When you delete a CustomResourceDefinition, the server will uninstall the RESTful API endpoint

  and delete all custom objects stored in it.'
  - affirmation: 'changement de schéma : webhook de conversion'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definition-versioning.md
    citation: "If the\n   conversion involves schema changes and requires custom logic, a conversion\n   webhook should be used."
  - affirmation: ramasse-miettes et finalizers
    source: Kubernetes/objets-api.md
    manuel: règles des ownerReferences et des finalizers vérifiées dans la fiche objets-api (K1)
```
