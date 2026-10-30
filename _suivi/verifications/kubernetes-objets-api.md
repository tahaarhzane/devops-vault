# Vérification — Kubernetes/objets-api.md

Double vérification de la note [objets-api.md](../../Kubernetes/objets-api.md) : chaque
affirmation factuelle importante, adossée à une citation exacte de la documentation
officielle. Contrôle : `python3 _outils/check-sources.py`.

Corrections apportées pendant la vérification :
- nom du finalizer de Namespace (`kubernetes`) retiré : non confirmé par la doc, remplacé par
  `spec.finalizers` et le blocage en `Terminating`, documenté ;
- « orphan retire l'ownerReference » retiré : non confirmé ;
- noms des gestionnaires de champs de Helm et Argo CD retirés : non confirmés ;
- conditions d'un namespace bloqué et cas de l'API agrégée retirés : non confirmés ;
- **erreur corrigée** : la note disait que le server-side apply n'utilise pas l'annotation
  `last-applied-configuration` ; la doc dit l'inverse pour `kubectl apply --server-side`.

```yaml
note: Kubernetes/objets-api.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "status = état observé, écrit par le système"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/_index.md
    citation: "The `status` describes the _current state_ of the object, supplied and updated by the Kubernetes system and its components."
  - affirmation: "observedGeneration = génération traitée par le composant responsable"
    source: https://raw.githubusercontent.com/kubernetes/community/master/contributors/devel/sig-architecture/api-conventions.md
    citation: "Some resources report the `observedGeneration`, which is the `generation` most recently observed by the component responsible for acting upon changes to the desired state of the resource."
  - affirmation: "kubectl valide les champs côté serveur, --validate=true par défaut (= strict)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/_index.md
    citation: "The default validation setting for `kubectl` is `--validate=true`."
  - affirmation: "true équivaut à strict, warn existe"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/_index.md
    citation: "accepts the values `ignore`, `warn`, and `strict` while also accepting the values `true` (equivalent to `strict`)"
  - affirmation: "nom unique pour un type, toutes versions d'API confondues"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/names.md
    citation: "Names must be unique across all [API versions](/docs/concepts/overview/kubernetes-api/#api-groups-and-versioning) of the same resource."
  - affirmation: "UID unique dans tout le cluster"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/names.md
    citation: "Every Kubernetes object also has a [_UID_](#uids) that is unique across your whole cluster."
  - affirmation: "un Pod et un Deployment peuvent porter le même nom"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/names.md
    citation: "but you can have one Pod and one Deployment that are each named `myapp-1234`."
  - affirmation: "generateName = préfixe complété par un suffixe généré"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/names.md
    citation: "When `generateName` is used, the provided value is used as a name prefix, which server appends a generated suffix"
  - affirmation: "nom de clé de label ≤ 63 caractères, alphanumérique au début et à la fin"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "The name segment is required and must be 63 characters or less, beginning and ending with an alphanumeric character"
  - affirmation: "préfixe = sous-domaine DNS ≤ 253 caractères"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "not longer than 253 characters in total, followed by a slash (`/`)."
  - affirmation: "préfixes kubernetes.io/ et k8s.io/ réservés"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "The `kubernetes.io/` and `k8s.io/` prefixes are"
  - affirmation: "les outils qui étiquettent les objets des utilisateurs doivent utiliser un préfixe"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "to end-user objects must specify a prefix."
  - affirmation: "valeur ≤ 63 caractères, peut être vide"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "must be 63 characters or less (can be empty),"
  - affirmation: "virgule = ET"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "In the case of multiple requirements, all must be satisfied so the comma separator acts as a logical _AND_ (`&&`) operator."
  - affirmation: "pas de OU"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "For both equality-based and set-based conditions there is no logical _OR_ (`||`) operator."
  - affirmation: "!= retient aussi les objets sans la clé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "and all resources with no labels with the `tier` key."
  - affirmation: "les Services n'acceptent que des sélecteurs d'égalité"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "and only _equality-based_ requirement selectors are supported:"
  - affirmation: "Job, Deployment, ReplicaSet, DaemonSet acceptent les sélecteurs d'ensemble"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "support _set-based_ requirements as well."
  - affirmation: "matchLabels et matchExpressions combinés en ET"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "All of the requirements, from both `matchLabels` and `matchExpressions` are ANDed together -- they must all be satisfied in order to match."
  - affirmation: "les sélecteurs de deux ReplicaSets ne doivent pas se chevaucher"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/labels.md
    citation: "For some API types, such as ReplicaSets, the label selectors of two instances must not overlap within a namespace"
  - affirmation: "labels recommandés app.kubernetes.io/* (dont managed-by)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/common-labels.md
    citation: "| `app.kubernetes.io/managed-by`      | The tool being used to manage the operation of an application | `Helm` | string |"
  - affirmation: "annotations non sélectionnables"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/annotations.md
    citation: "In contrast, annotations are not used to identify and select objects."
  - affirmation: "clés et valeurs d'annotations = chaînes"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/annotations.md
    citation: "The keys and the values in the map must be strings."
  - affirmation: "256 Kio pour l'ensemble des annotations d'un objet"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/annotations.md
    citation: "However, the total size of **all** annotations on a single object (keys and values combined) must not exceed 256 KiB."
  - affirmation: "annotation kubernetes.io/change-cause"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/labels-annotations-taints/_index.md
    citation: "### kubernetes.io/change-cause {#change-cause}"
  - affirmation: "kubectl rollout restart pose kubectl.kubernetes.io/restartedAt sur le template"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/labels-annotations-taints/_index.md
    citation: "The command `kubectl rollout restart <RESOURCE>` triggers a restart by patching the template metadata of all the pods of resource with this annotation."
  - affirmation: "pod-template-hash ajouté par le contrôleur de Deployment"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "The `pod-template-hash` label is added by the Deployment controller to every ReplicaSet that a Deployment creates or adopts."
  - affirmation: "selector d'un Deployment immuable"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "A Deployment's label selector is **immutable** after creation;"
  - affirmation: "ownerReferences posées automatiquement par les contrôleurs"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/owners-dependents.md
    citation: "Kubernetes sets the value of this field automatically for objects that are dependents of other objects like ReplicaSets, DaemonSets, Deployments, Jobs and CronJobs, and ReplicationControllers."
  - affirmation: "blockOwnerDeletion mis à true par le contrôleur"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/owners-dependents.md
    citation: "Kubernetes automatically sets this field to `true` if a"
  - affirmation: "références de propriétaire entre namespaces interdites"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/owners-dependents.md
    citation: "Cross-namespace owner references are disallowed by design."
  - affirmation: "EndpointSlices d'un Service : owner reference"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/owners-dependents.md
    citation: "each `EndpointSlice` that is managed on behalf of a Service has an owner reference."
  - affirmation: "suppression décidée par les ownerReferences, pas par les labels"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "Kubernetes uses the owner references (not labels) to determine which Pods in the cluster need cleanup."
  - affirmation: "cascade en arrière-plan par défaut"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/garbage-collection.md
    citation: "By default, Kubernetes uses background cascading deletion unless you manually use foreground deletion or choose to orphan the dependent objects."
  - affirmation: "arrière-plan : propriétaire supprimé tout de suite, dépendants ensuite"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/garbage-collection.md
    citation: "the Kubernetes API server deletes the owner object immediately and the garbage collector controller (custom or default) cleans up the dependent objects in the background."
  - affirmation: "premier plan : finalizer foregroundDeletion"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/garbage-collection.md
    citation: "The Kubernetes API server also sets the `metadata.finalizers` field to `foregroundDeletion`."
  - affirmation: "premier plan : seuls les dépendants blockOwnerDeletion=true bloquent"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/garbage-collection.md
    citation: "the only dependents that block owner deletion are those that have the `ownerReference.blockOwnerDeletion=true` field"
  - affirmation: "kubectl delete --cascade=orphan"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/use-cascading-deletion.md
    citation: "kubectl delete deployment nginx-deployment --cascade=orphan"
  - affirmation: "un nouveau Deployment peut adopter les ressources d'un Deployment supprimé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/deployment.md
    citation: "or to remove existing Deployments and adopt all their resources with new Deployments."
  - affirmation: "finalizer : deletionTimestamp posé"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "Modifies the object to add a `metadata.deletionTimestamp` field with the time you started the deletion."
  - affirmation: "finalizer : objet gardé tant que la liste n'est pas vide"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "Prevents the object from being removed until all items are removed from its `metadata.finalizers` field"
  - affirmation: "finalizer : réponse 202"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "Returns a `202` status code (HTTP \"Accepted\")"
  - affirmation: "kubernetes.io/pv-protection"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "A common example of a finalizer is `kubernetes.io/pv-protection`, which prevents accidental deletion of `PersistentVolume` objects."
  - affirmation: "kubernetes.io/pvc-protection tant qu'un Pod utilise le PVC"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: "PVC removal is postponed until the PVC is no longer actively used by any Pods."
  - affirmation: "nom du finalizer de PVC"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: "`Finalizers` list includes `kubernetes.io/pvc-protection`:"
  - affirmation: "finalizer de Namespace inexistant → bloqué en Terminating"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/namespaces.md
    citation: "Keep in mind that if you specify a nonexistent finalizer, the namespace will be created but will get stuck in the `Terminating` state if the user tries to delete it."
  - affirmation: "après suppression : retirer oui, ajouter non"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "You can remove existing finalizers (deleting an entry from the `finalizers` list) but you cannot add a new finalizer."
  - affirmation: "objet impossible à ressusciter"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "After the deletion is requested, you can not resurrect this object."
  - affirmation: "finalizers personnalisés : nom qualifié obligatoire"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "Custom finalizer names **must** be publicly qualified finalizer names, such as `example.com/finalizer-name`."
  - affirmation: "éviter de retirer les finalizers à la main"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/working-with-objects/finalizers.md
    citation: "avoid manually removing finalizers to allow deletion to continue."
  - affirmation: "retirer un label d'un Pod le sort du ReplicaSet, qui le remplace"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/replicaset.md
    citation: "Pods that are removed in this way will be replaced automatically"
  - affirmation: "SSA : managedFields dans metadata"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "Field management details are stored in a `managedFields` field that is part of an object's"
  - affirmation: "SSA : conflit si le champ est géré par un autre"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "When trying to apply an object, fields that have a different value and are owned by another [manager](#managers) will result in a [conflict](#conflicts)."
  - affirmation: "SSA : champ retiré supprimé seulement si personne d'autre ne le gère"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "If the field is not owned by any other field managers, it is either deleted from the live object or reset to its default value, if it has one."
  - affirmation: "--force-conflicts"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "(for `kubectl apply`, you use the `--force-conflicts` command line parameter)"
  - affirmation: "renoncer au champ"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "This leaves the value unchanged, and causes the field to be removed from the applier's entry in `managedFields`."
  - affirmation: "partager la gestion"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "and causes that field's management to be shared by the applier along with all other field managers that already claimed to manage it."
  - affirmation: "gestionnaire par défaut : kubectl"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "The default field manager for kubectl server-side apply is `kubectl`."
  - affirmation: "kubectl --server-side tient aussi l'annotation last-applied à jour"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "Downgrading works because kubectl Server-Side Apply keeps the `last-applied-configuration` annotation up-to-date if you use `kubectl apply`."
  - affirmation: "last-applied-configuration : mécanisme historique de kubectl"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/labels-annotations-taints/_index.md
    citation: "The kubectl command line tool uses this annotation as a legacy mechanism to track changes."
  - affirmation: "replicas retiré avant que l'HPA en soit gestionnaire → 1"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "then the API server would set `.spec.replicas` to 1 (the default replica count for Deployment)."
  - affirmation: "--show-managed-fields"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/server-side-apply.md
    citation: "Add `--show-managed-fields` to show `managedFields` when the output format is either `json` or `yaml`."
```
