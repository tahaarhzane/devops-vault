# Vérification — Réseau & sécurité/durcissement.md

Double vérification de [durcissement.md](../../Réseau & sécurité/durcissement.md).

Note nouvelle (S5). Sources : pages de manuel Linux (miroir GitHub de man-pages), doc Kubernetes (contraintes du noyau, contexte de sécurité, seccomp, Pod Security Standards, porte UserNamespacesSupport), README des images distroless, doc AKS (Azure Linux), doc OpenShift 4.22 (capabilities de CRI-O, restricted-v3).

Retiré ou reformulé pendant la vérification :
- « pas de connexion SSH de routine » aux nœuds : non sourcé, retiré ;
- `CAP_SYS_ADMIN` : reformulé avec le terme de la page de manuel (« surchargée ») ;
- schéma : « moins de CVE » remplacé par « scanners plus lisibles » (formulation du README distroless) ; exigences du niveau Restricted précisées ; cadre du nœud limité à Azure Linux (RHCOS retiré), « par profil » remplacé par « profils ou labels » pour SELinux.

```yaml
note: Réseau & sécurité/durcissement.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'namespaces : vue isolée'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/namespaces.7
    citation: A namespace wraps a global system resource in an abstraction that
  - affirmation: 'cgroups : limiter et mesurer'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/cgroups.7
    citation: be organized into hierarchical groups whose usage of
  - affirmation: root contourne les vérifications
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/capabilities.7
    citation: Privileged processes bypass all kernel permission checks,
  - affirmation: capabilities depuis Linux 2.2
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/capabilities.7
    citation: Starting with kernel 2.2, Linux divides the privileges traditionally
  - affirmation: CAP_SYS_ADMIN surchargée
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/capabilities.7
    citation: BPF functionality from the overloaded
  - affirmation: 'CAP_NET_ADMIN : opérations réseau'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/capabilities.7
    citation: 'Perform various network-related operations:'
  - affirmation: 'CAP_NET_RAW : RAW et PACKET'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/capabilities.7
    citation: Use RAW and PACKET sockets;
  - affirmation: 'user namespace : UID 0 dedans, ordinaire dehors'
    source: https://raw.githubusercontent.com/mkerrisk/man-pages/master/man7/user_namespaces.7
    citation: while at the same time having a user ID of 0 inside the namespace;
  - affirmation: manifeste prioritaire sur l'image
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: Setting
  - affirmation: manifeste prioritaire (suite)
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: these values in the Pod manifest takes precedence over similar values in the
  - affirmation: 'user namespaces : root dedans, non-root sur le nœud'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: This lets you run containers as root
  - affirmation: user namespaces stables en 1.36
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/UserNamespacesSupport.md
    citation: '    fromVersion: "1.36"'
  - affirmation: restricted-v3 impose les user namespaces
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: 'which forces pods to be in a Linux user namespace (`hostUsers: false`).'
  - affirmation: 'runtime : sous-ensemble de capabilities'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: allows only a subset of Linux capabilities by default.
  - affirmation: liste par défaut de CRI-O
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: 'CRI-O has the following default list of capabilities that are allowed for each container of a pod:'
  - affirmation: 'seccomp : restreindre les appels système'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: lets you restrict these individual syscalls.
  - affirmation: 'seccomp : bac à sable'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: It can be used to sandbox the privileges of a process, restricting the calls it
  - affirmation: RuntimeDefault par défaut via le kubelet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tutorials/security/seccomp.md
    citation: '[enable the use of `RuntimeDefault` as the default seccomp profile for all workloads]'
  - affirmation: 'AppArmor : MAC par profils'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: supplements the standard Linux user and group based permissions to confine
  - affirmation: 'AppArmor et SELinux : contrôle d''accès obligatoire'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: You can use Linux policy-based mandatory access control (MAC) mechanisms, such
  - affirmation: 'allowPrivilegeEscalation : no_new_privs ; vrai par défaut'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: If `allowPrivilegeEscalation` is not defined in the `securityContext` field of a container specification, then it will default to true.
  - affirmation: allowPrivilegeEscalation pilote no_new_privs
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: 'inverted: if `allowPrivilegeEscalation` is true, then `no_new_privs` will be'
  - affirmation: readOnlyRootFilesystem
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: '* `readOnlyRootFilesystem`: Mounts the container''s root filesystem as read-only.'
  - affirmation: 'privileged : toutes les capabilities, annule seccomp/AppArmor/SELinux'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: Privileged containers override or undo many other hardening settings such as the applied seccomp profile, AppArmor profile, or
  - affirmation: 'privileged : à éviter'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/linux-kernel-security-constraints.md
    citation: In most cases, you should avoid using privileged containers
  - affirmation: 'Restricted : non-root'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: Containers must be required to run as non-root users.
  - affirmation: 'Restricted : drop ALL, NET_BIND_SERVICE'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: Containers must drop <code>ALL</code> capabilities, and are only permitted to add back
  - affirmation: 'Restricted : pas d''escalade'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: Privilege escalation (such as via set-user-ID or set-group-ID file mode) should not be allowed.
  - affirmation: 'Restricted : seccomp explicite'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: Both the <code>Unconfined</code> profile and the <em>absence</em> of a profile are prohibited.
  - affirmation: 'distroless : application et dépendances seulement'
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: '"Distroless" images contain only your application and its runtime dependencies.'
  - affirmation: 'distroless : ni shell ni paquets'
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: They do not contain package managers, shells or any other programs you would expect to find in a standard Linux distribution.
  - affirmation: 'tailles : 2 Mio, alpine 5, debian 124'
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: That's about 50% of the size of `alpine` (~5 MiB), and less than 2% of the size of `debian` (124 MiB).
  - affirmation: scanners CVE plus lisibles, provenance
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: It improves the signal to noise of scanners (e.g. CVE) and reduces the burden of establishing provenance to just what you need.
  - affirmation: variantes nonroot et debug
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: '| gcr.io/distroless/static-debian13     | latest, nonroot, debug, debug-nonroot |'
  - affirmation: 'debug : shell busybox'
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: The `:debug` image set for each language provides a busybox shell to enter.
  - affirmation: ENTRYPOINT en forme tableau
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    citation: That means the Dockerfile `ENTRYPOINT` command, when defined, must be specified in `vector` form
  - affirmation: 'Azure Linux : paquets nécessaires, surface réduite'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-azure-linux.md
    citation: Azure Linux provides a reduced attack surface and eliminates patching and maintenance of unnecessary packages.
  - affirmation: 'Azure Linux : noyau durci'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/use-azure-linux.md
    citation: it has a Microsoft hardened kernel tuned for Azu
  - affirmation: golang:1.25 dans l'exemple
    source: https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
    manuel: image de build d'exemple ; version de Go récente, non vérifiée ici (la construction en deux étapes est l'objet de l'exemple)
```
