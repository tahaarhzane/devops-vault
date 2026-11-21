# Vérification — OpenShift/differences-kubernetes.md

Double vérification de [differences-kubernetes.md](../../OpenShift/differences-kubernetes.md).

Note nouvelle (O1). Sources : dépôt openshift/openshift-docs, branche enterprise-4.22 (lue le 2026-11-21) ; les références de la note pointent vers ces sources AsciiDoc.

Retiré ou reformulé pendant la vérification :
- « oc, sur-ensemble de kubectl » : remplacé par la formulation de la doc (mêmes capacités, plus les objets OpenShift) ;
- modèle de projet : « quotas, LimitRange » non sourcés, réduits à l'exemple de la NetworkPolicy par défaut ;
- conseils de construction d'images pour UID arbitraire : renvoyés à la note O2 (non sourcés ici) ;
- `restricted-v2` et `restricted-v3` : la doc 4.22 dit des deux qu'elles sont « utilisées par défaut pour les utilisateurs authentifiés » ; la note reprend ces formulations sans trancher.

```yaml
note: OpenShift/differences-kubernetes.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'OCP 4.22 : Kubernetes 1.35, CRI-O'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rn-ocp-about-this-release.adoc
    citation: '{product-title} {product-version} release uses Kubernetes 1.35 with CRI-O runtime.'
  - affirmation: RHCOS obligatoire
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rn-ocp-about-this-release.adoc
    citation: You must use {op-system} machines for the control plane and for the compute machines.
  - affirmation: /usr en lecture seule
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rhcos-key-features.adoc
    citation: '* `/usr` is where the operating system binaries and libraries are stored and is read-only. Red Hat does not support altering this.'
  - affirmation: rpm-ostree, images de conteneur
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rhcos-key-features.adoc
    citation: '* **rpm-ostree upgrades**: {op-system} features transactional upgrades using the `rpm-ostree` system. Updates are delivered by means of container images and are part of the {product-title} update process.'
  - affirmation: Machine Config Operator
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rhcos-key-features.adoc
    citation: In {product-title}, the Machine Config Operator handles operating system upgrades.
  - affirmation: CRI-O, crun par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rhcos-key-features.adoc
    citation: CRI-O can use either the `crun` or `runC` container runtime to start and manage containers. `crun` is the default.
  - affirmation: podman au lieu de Docker
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rhcos-key-features.adoc
    citation: '{op-system} replaces the Docker CLI tool with a compatible set of container tools.'
  - affirmation: rôles master, worker, bootstrap
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/architecture-machine-roles.adoc
    citation: The cluster contains definitions for the standard `master` and `worker` role types.
  - affirmation: bootstrap seulement à l'installation
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/architecture-machine-roles.adoc
    citation: The installation program uses the bootstrap machine only during cluster deployment.
  - affirmation: projet = namespace + annotations
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rbac-projects-namespaces.adoc
    citation: A _project_ is a Kubernetes namespace with additional annotations and is the central vehicle
  - affirmation: modèle de projet
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/about-project-creation.adoc
    citation: The project template is identified by the `projectRequestTemplate` parameter in the project configuration resource of the cluster.
  - affirmation: rôle admin au demandeur
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/about-project-creation.adoc
    citation: The API server then assigns the requesting user to the `admin` role for that project.
  - affirmation: oc new-project, noms réservés
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/creating-a-project-using-the-cli.adoc
    citation: '{product-title} does not allow you to create projects that start with `openshift-` or `kube-` by using the `oc new-project` command.'
  - affirmation: NetworkPolicy par défaut via le modèle
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/create-default-network-policy-for-projects-con.adoc
    manuel: 'module « create-default-network-policy-for-projects-con » de la doc 4.22 : NetworkPolicy par défaut des nouveaux projets via le modèle'
  - affirmation: Route edge
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-an-edge-route-with-a-custom-certificate.adoc
    citation: This configuration terminates encryption at the Ingress Controller before forwarding traffic to the destination pod.
  - affirmation: Route passthrough
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-a-passthrough-route.adoc
    citation: This configuration requires no key or certificate on the route, as the destination pod handles TLS termination.
  - affirmation: Route reencrypt
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-a-reencrypt-route-with-a-custom-certificate.adoc
    citation: This configuration enables the Ingress Controller to decrypt traffic, and then re-encrypt traffic before forwarding the traffic to the destination pod.
  - affirmation: 'reencrypt : CA de destination'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-a-reencrypt-route-with-a-custom-certificate.adoc
    citation: You must also specify a destination CA certificate to enable the Ingress Controller to trust the service's certificate.
  - affirmation: YAML d'une Route
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-an-edge-route-with-a-custom-certificate.adoc
    citation: '    termination: edge'
  - affirmation: Ingress → Route automatique
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-a-route-via-an-ingress.adoc
    citation: '{product-title} automatically manages the lifecycle of the corresponding route objects, creating and deleting them to ensure seamless connectivity.'
  - affirmation: 'SCC : ce qu''elles contrôlent'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/control-pod-privileges-with-security-context-constraints-con.adoc
    citation: Security context constraints (SCCs) control the permissions that a pod can request, such as running as a specific user, using host namespaces, or mounting host paths.
  - affirmation: SCC par RBAC
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/control-pod-privileges-with-security-context-constraints-con.adoc
    citation: By assigning SCCs through RBAC, you can block ordinary applications from running as root
  - affirmation: restricted-v2 par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: This SCC is used by default for authenticated users.
  - affirmation: 'restricted-v2 : capabilities, seccomp, escalade'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `allowPrivilegeEscalation` must be unset or set to `false` in security contexts.'
  - affirmation: 'restricted-v3 : user namespace'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `UserNamespaceLevel` is set to `RequirePodLevel`, which forces pods to be in a Linux user namespace (`hostUsers: false`).'
  - affirmation: 'restricted-v3 : la plus restrictive'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: This is the most restrictive SCC provided by a new installation and will be used by default for authenticated users.
  - affirmation: ne pas modifier les SCC par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: Do not modify the default SCCs.
  - affirmation: réinitialisées par certaines mises à jour
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: the default SCC values are reset to the defaults during some cluster upgrades
  - affirmation: label run-level interdit
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: Do not set the `openshift.io/run-level` label on any namespaces in {product-title}.
  - affirmation: 'UID : annotation uid-range'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc
    citation: Admission looks for the `openshift.io/sa.scc.uid-range` annotation to populate
  - affirmation: 'restricted : UID de la plage pré-allouée'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* Requires that a pod is run as a user in a pre-allocated range of UIDs'
  - affirmation: registre intégré
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/registry-integrated-openshift-registry.adoc
    citation: '{product-title} provides a built-in container image registry that runs as a standard workload on the cluster.'
  - affirmation: 'registre : géré par un opérateur, intégré à l''authentification'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/registry-integrated-openshift-registry.adoc
    citation: An infrastructure Operator configures and manages the registry on top of existing cluster infrastructure.
  - affirmation: 'ImageStream : vue virtuelle sans données'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-imagestream-use.adoc
    citation: Image streams do not contain actual image data, but present a single virtual view of related images, similar to an image repository.
  - affirmation: 'ImageStream : déclenche build ou déploiement'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-imagestream-use.adoc
    citation: You can configure builds and deployments to watch an image stream for notifications when new images are added and react by performing a build or deployment, respectively.
  - affirmation: BuildConfig
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/builds-about.adoc
    citation: A `BuildConfig` object is the definition of the entire build process.
  - affirmation: DeploymentConfig déprécié depuis 4.14
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/snippets/deployment-config-deprecated.adoc
    citation: As of {product-title} 4.14, `DeploymentConfig` objects are deprecated. `DeploymentConfig` objects are still supported, but are not recommended for new installations. Only security-related and critical issues will be fixed.
  - affirmation: préférer Deployment
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/deployments-comparing-deploymentconfigs.adoc
    citation: Use `Deployment` objects unless you need a capability that only `DeploymentConfig` objects provide.
  - affirmation: 'oc : capacités de kubectl et plus'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/oc-usage-oc.adoc
    citation: binary offers the same capabilities as the `kubectl` binary, but it extends to natively support additional {product-title} features.
  - affirmation: oc login, projets
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/oc-usage-oc.adoc
    citation: The `oc` binary offers a built-in `login` command for authentication and lets you work with projects
  - affirmation: 'console : Pod du plan de contrôle'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/web-console-overview.adoc
    citation: The web console runs as a pod on the control plane node.
  - affirmation: serveur OAuth intégré
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/oauth-server-overview.adoc
    citation: The {product-title} Control Plane includes a built-in OAuth server.
  - affirmation: OVN-Kubernetes par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/networking/ovn_kubernetes_network_provider/about-ovn-kubernetes.adoc
    citation: OVN-Kubernetes is the default networking solution for {product-title} and {sno} deployments.
  - affirmation: 'supervision installée : CMO, Prometheus, Alertmanager, Thanos'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/monitoring-default-monitoring-components.adoc
    citation: It deploys, manages, and automatically updates Prometheus and Alertmanager instances, Thanos Querier, Telemeter Client, and metrics targets.
  - affirmation: 4.22, dernière version
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/rn-ocp-about-this-release.adoc
    manuel: 'branches du dépôt openshift/openshift-docs le 2026-11-21 : enterprise-4.22 la plus récente ; notes de version 4.22 avec mises à jour 4.22.1 à 4.22.22'
```
