# Vérification — OpenShift/operators-olm.md

Double vérification de [operators-olm.md](../../OpenShift/operators-olm.md).

Note nouvelle (O3). Sources : dépôt openshift/openshift-docs, branche enterprise-4.22 (lue le 2026-11-21).

Retiré ou reformulé pendant la vérification :
- conditions `Available`, `Progressing`, `Degraded` des ClusterOperators : non trouvées dans les pages lues, retirées (reste `oc get co`, documenté) ;
- schéma : `oc get clusteroperators` remplacé par `oc get co`, la forme documentée.

```yaml
note: OpenShift/operators-olm.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'opérateur : empaqueter, déployer, gérer'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: Operators are a method of packaging, deploying, and managing a Kubernetes application.
  - affirmation: 'opérateurs du cluster : CVO, installés d''office'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/operators/index.adoc
    citation: 'Cluster Operators:: Managed by the Cluster Version Operator (CVO) and installed by default to perform cluster functions.'
  - affirmation: 'opérateurs add-on : OLM'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/operators/index.adoc
    citation: 'Optional add-on Operators:: Managed by Operator Lifecycle Manager (OLM) and can be made accessible for users to run in their applications.'
  - affirmation: opérateurs du cluster hors OLM
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/operators/operator-reference.adoc
    citation: Cluster Operators are not managed by Operator Lifecycle Manager (OLM) and the software catalog.
  - affirmation: certains désactivables avant installation
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/operators/operator-reference.adoc
    citation: Some of the following cluster Operators can be disabled before installation.
  - affirmation: ClusterOperator, page Cluster Settings
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/arch-cluster-operators.adoc
    citation: Cluster Operators are represented by a `ClusterOperator` object, which
  - affirmation: 'chaque opérateur du cluster : une fonction'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/arch-cluster-operators.adoc
    citation: In {product-title}, all cluster functions are divided into a series of default _cluster Operators_.
  - affirmation: oc get co
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/troubleshooting-clusters-check-cluster-operators.adoc
    citation: $ oc get co
  - affirmation: OLM v1 GA dans cette version
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/extensions/index.adoc
    citation: includes components for a next-generation iteration of {olm} as a Generally Available (GA) feature, known during this phase as _{olmv1}_.
  - affirmation: OLM classique depuis OpenShift 4
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/extensions/index.adoc
    citation: '{olm-first} has been included with {product-title} 4 since its initial release.'
  - affirmation: CatalogSource
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: A _catalog source_ represents a store of metadata that OLM can query to discover and install Operators and their dependencies.
  - affirmation: Subscription
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: A _subscription_ keeps CSVs up to date by tracking a channel in a package.
  - affirmation: InstallPlan
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: An _install plan_ is a calculated list of resources to be created to automatically install or upgrade a CSV.
  - affirmation: 'CSV : métadonnées'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: metadata that accompanies an Operator container image, used to populate user
  - affirmation: 'CSV : RBAC et CR gérées'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: It is also a source of technical information that is required to run the Operator, like the RBAC rules it requires and which custom resources (CRs) it manages or depends on.
  - affirmation: OperatorGroup
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/of-terms-snippet.adoc
    citation: An _Operator group_ configures all Operators deployed in the same namespace as the `OperatorGroup` object to watch for their CR in a list of namespaces or cluster-wide.
  - affirmation: 'Subscription YAML : operators.coreos.com/v1alpha1, sourceNamespace'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olm-installing-from-software-catalog-using-cli.adoc
    citation: '  sourceNamespace: openshift-marketplace'
  - affirmation: redhat-operators
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olm-rh-catalogs.adoc
    citation: '|`redhat-operators`'
  - affirmation: installPlanApproval Manual, startingCSV
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olm-installing-from-software-catalog-using-cli.adoc
    citation: This plan prevents an automatic upgrade to a later version and requires manual approval before the starting CSV can complete the installation.
  - affirmation: 'console : crée OperatorGroup et Subscription'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olm-installing-from-software-catalog-using-cli.adoc
    citation: such as handling the creation of `OperatorGroup` and `Subscription` objects automatically
  - affirmation: 'OLM v1 : déclaratif, GitOps'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-highlights.adoc
    citation: 'Fully declarative model that supports GitOps workflows::'
  - affirmation: 'ClusterExtension : Operator Controller'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-highlights.adoc
    citation: '* A new `ClusterExtension` API streamlines management of installed extensions'
  - affirmation: 'Catalog : catalogd'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-highlights.adoc
    citation: '* The `Catalog` API, provided by the new catalogd component, serves as the foundation for {olmv1}'
  - affirmation: 'Cluster : portée cluster'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-highlights.adoc
    citation: '* `Cluster` prefix clearly indicates that `ClusterExtension` objects are cluster-scoped, a change from {olmv0} where Operators could be either namespace-scoped or cluster-scoped'
  - affirmation: catalogues Red Hat par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-red-hat-catalogs.adoc
    citation: '{olmv1-first} includes several Red{nbsp}Hat-provided Operator catalogs on the cluster by default.'
  - affirmation: ClusterExtension YAML
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-installing-an-operator.adoc
    citation: '      packageName: openshift-pipelines-operator-rh'
  - affirmation: 'version : exacte ou plage'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-installing-an-operator.adoc
    citation: '`spec.source.catalog.version`:: Specifies the version or version range, such as `1.14.0`, `1.14.x`, or `>=1.16`'
  - affirmation: 'SelfCertified : forcer une mise à jour ou un retour'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-installing-an-operator.adoc
    citation: To force an update or rollback, set the field to `SelfCertified`.
  - affirmation: 'v0 : compte administrateur ; v1 : ServiceAccount'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-cluster-extension-permissions.adoc
    citation: In {olmv0-first}, a single service account with cluster administrator privileges manages all cluster extensions.
  - affirmation: 'v1 : ServiceAccount de l''extension'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-cluster-extension-permissions.adoc
    citation: '{olmv1} manages a cluster extension by using the service account specified in an extension''s custom resource (CR).'
  - affirmation: 'v1 : mise à jour bloquée si plus de droits'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-cluster-extension-permissions.adoc
    citation: If a new version of an installed extension requires additional permissions, {olmv1} halts the update process until a cluster administrator grants those permissions.
  - affirmation: 'v1 : registry+v1 sans dépendances'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-about-supported-bundle-formats.adoc
    citation: '{olmv1} does not support Operators that declare dependencies by using file-based catalog properties.'
  - affirmation: 'v1 : propriétés interdites'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/olmv1-about-supported-bundle-formats.adoc
    citation: '** `olm.constraint`'
  - affirmation: 'v1 : procédures en ligne de commande'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/olmv1-cli-only.adoc
    citation: documented procedures for {olmv1} are CLI-based only.
```
