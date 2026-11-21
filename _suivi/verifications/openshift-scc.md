# Vérification — OpenShift/scc.md

Double vérification de [scc.md](../../OpenShift/scc.md).

Note nouvelle (O2). Sources : dépôt openshift/openshift-docs, branche enterprise-4.22 (lue le 2026-11-21).

Retiré ou reformulé pendant la vérification :
- message d'erreur cité dans le schéma (« unable to validate… ») : non sourcé, remplacé par une description ;
- `/etc/passwd` : reformulé d'après la doc (le fichier ne doit pas exister dans l'image) ;
- `openshift.io/required-scc` : reformulé (épingler une SCC ; échec si elle n'existe pas ou n'est pas utilisable) ;
- la contradiction apparente d'O1 (restricted-v2 et v3 « par défaut ») est levée par la page d'exemples : restricted-v2 est accordée à tous les utilisateurs authentifiés et utilisée dans la plupart des cas.

```yaml
note: OpenShift/scc.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'SCC : contrôlent les permissions demandées'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/control-pod-privileges-with-security-context-constraints-con.adoc
    citation: Security context constraints (SCCs) control the permissions that a pod can request
  - affirmation: restricted-v2 accordée à tous les authentifiés, utilisée dans la plupart des cas
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-example.adoc
    citation: Because the `restricted-v2` SCC is granted to all authenticated users by default, it will be available to all users and service accounts and used in most cases.
  - affirmation: 'restricted-v2 : capabilities, NET_BIND_SERVICE, seccomp, escalade'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* The `NET_BIND_SERVICE` capability can be added explicitly.'
  - affirmation: 'restricted-v2 : seccomp runtime/default'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `seccompProfile` is set to `runtime/default` by default.'
  - affirmation: 'restricted-v3 : user namespace'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `UserNamespaceLevel` is set to `RequirePodLevel`, which forces pods to be in a Linux user namespace (`hostUsers: false`).'
  - affirmation: 'restricted-v3 : la plus restrictive'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: The `restricted-v3` SCC is the most restrictive of the SCCs that is included by default with the system.
  - affirmation: 'restricted : pas accessible sur 4.11+'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: The `restricted` SCC is no longer available to users of new {product-title} 4.11 or later installations, unless the access is explicitly granted.
  - affirmation: 'nonroot : tout UID non root, à préciser'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '|Provides all features of the `restricted` SCC, but allows users to run with any non-root UID. The user must specify the UID or it must be specified in the manifest of the container runtime.'
  - affirmation: anyuid
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '| Provides all features of the `restricted` SCC, but allows users to run with any UID and any GID.'
  - affirmation: privileged
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '|Allows access to all privileged and host features and the ability to run as any user, any group, any FSGroup, and with any SELinux context.'
  - affirmation: ne pas modifier les SCC par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: Do not modify the default SCCs.
  - affirmation: réinitialisées lors de mises à jour
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: the default SCC values are reset to the defaults during some cluster upgrades
  - affirmation: 'priorité > 0 : instabilité'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: Setting an SCC priority greater than 0 for the default {product-title} SCCs can cause critical cluster instability.
  - affirmation: SCC de l'utilisateur, des groupes, du ServiceAccount
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: The set of SCCs that admission uses to authorize a pod are determined by the
  - affirmation: 'charges : seul le ServiceAccount'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: When you create a workload resource, such as deployment, only the service account is used to find the SCCs and admit the pods when they are created.
  - affirmation: 'tri : priorité'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: . The highest priority SCCs are ordered first.
  - affirmation: 'tri : restriction'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: . If the priorities are equal, the SCCs are sorted from most restrictive to least restrictive.
  - affirmation: 'tri : nom'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: . If both the priorities and restrictions are equal, the SCCs are sorted by name.
  - affirmation: compléter puis valider
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: . Generate field values for security context settings that were not specified
  - affirmation: SCC suivante si un champ échoue
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: Otherwise, the pod is not validated by that SCC and the next SCC
  - affirmation: refus si aucune SCC
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: If the request cannot be matched to an SCC, the pod is rejected.
  - affirmation: annotation openshift.io/scc
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-requiring.adoc
    citation: View the value of the pod's `openshift.io/scc` annotation
  - affirmation: 'privileged: true ne choisit pas forcément privileged'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: 'Setting `privileged: true` in the pod specification does not necessarily select the `privileged` SCC.'
  - affirmation: anyuid en tête pour les administrateurs
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: By default, the `anyuid` SCC granted to cluster administrators is given priority
  - affirmation: annotations pré-allouées
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc
    citation: Admission looks for the `openshift.io/sa.scc.uid-range` annotation to populate
  - affirmation: annotation mcs
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc
    citation: looks for the `openshift.io/sa.scc.mcs` annotation to populate the level.
  - affirmation: annotation supplemental-groups
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc
    citation: '`openshift.io/sa.scc.supplemental-groups` annotation.'
  - affirmation: 'sans runAsUser : premier UID de la plage'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-example.adoc
    citation: In the end, a container will have `runAsUser` equal to the first value of the range that is
  - affirmation: 'runAsUser explicite : SCC qui l''autorise'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-example.adoc
    citation: A container or pod that requests a specific user ID will be accepted by
  - affirmation: MustRunAsRange
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `MustRunAsRange` - Requires minimum and maximum values to be defined if not'
  - affirmation: UID arbitraire par défaut
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: By default, {product-title} runs containers using an arbitrarily assigned user ID.
  - affirmation: groupe root, lecture-écriture pour le groupe
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: directories and files that are written to by processes in the image must be owned by the root group and be read/writable by that group.
  - affirmation: chgrp -R 0 / chmod -R g=u
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: RUN chgrp -R 0 /some/directory && \
  - affirmation: toujours membre du groupe root
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: Because the container user is always a member of the root group, the container user can read and write these files.
  - affirmation: '/etc/passwd : prudence'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: Care must be taken when altering the directories and file permissions of the sensitive areas of a container.
  - affirmation: /etc/passwd absent ; CRI-O injecte l'UID
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: Additionally, the `/etc/passwd` file should not exist in any container image.
  - affirmation: pas de port sous 1024
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-create-guide-openshift.adoc
    citation: In addition, the processes running in the container must not listen on privileged ports, ports below 1024, since they are not running as a privileged user.
  - affirmation: 'RBAC : verbe use sur scc'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-rbac.adoc
    citation: $ oc create role <role-name> --verb=use --resource=scc --resource-name=<scc-name> -n <namespace>
  - affirmation: 'RBAC : projet ou cluster'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-rbac.adoc
    citation: you to scope access to your SCCs to a certain project or to the entire
  - affirmation: 'attribution directe : portée cluster'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-rbac.adoc
    citation: SCC retains cluster-wide scope.
  - affirmation: 'required-scc : épingler'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-requiring.adoc
    citation: if you want to prevent your required SCC from being preempted by another SCC in the cluster.
  - affirmation: 'required-scc : doit exister et être utilisable'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-requiring.adoc
    citation: The SCC must exist in the cluster and must be applicable to the workload, otherwise pod admission fails.
  - affirmation: 'required-scc : ne pas changer sur le Pod'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-requiring.adoc
    citation: Do not change the `openshift.io/required-scc` annotation in the live pod's manifest, because doing so causes the pod admission to fail.
  - affirmation: PSA et SCC indépendants
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-psa-coexistence.adoc
    citation: Pod security admission and security context constraints operate as two independent mechanisms in {product-title}.
  - affirmation: SCC mute seccomp
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-psa-coexistence.adoc
    citation: . The security context constraint controller may mutate some security context fields per the pod's assigned SCC.
  - affirmation: 'PSA global : privileged appliqué, restricted en avertissement et audit'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-psa-about.adoc
    citation: Globally, the `privileged` profile is enforced, and the `restricted` profile is used for warnings and audits.
  - affirmation: synchronisation des labels PSA
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-psa-opting.adoc
    citation: To customize which namespaces have their pod security admission labels automatically updated, you can enable or disable synchronization for most namespaces.
  - affirmation: label podSecurityLabelSync
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-psa-opting.adoc
    citation: '** To disable pod security admission label synchronization in a namespace, set the value of the `security.openshift.io/scc.podSecurityLabelSync` label to `false`.'
  - affirmation: 'user namespaces : admin dedans, pas sur l''hôte'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/run-pods-in-linux-user-namespaces-con.adoc
    citation: Containers can then run with administrative privileges inside the namespace while remaining unprivileged on the host system.
  - affirmation: restricted-v3 et nested-container pour les user namespaces
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nodes-pods-user-namespaces-configuring.adoc
    citation: For extra security, you can use the `restricted-v3` or `nested-container` SCC, which are specifically designed for workloads in Linux user namespaces.
  - affirmation: 'fil rouge : UID des exemples 1 et 4'
    source: Kubernetes/exemples/01-deployment-annote.md
    manuel: 'relu : exemple 1 runAsUser: 10001, runAsGroup: 10001 ; exemple 4 runAsUser: 999, runAsGroup: 999, fsGroup: 999'
  - affirmation: oc create rolebinding --serviceaccount
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-rbac.adoc
    manuel: syntaxe de liaison standard de kubectl/oc (create rolebinding --role --serviceaccount) ; non citée dans la page
```
