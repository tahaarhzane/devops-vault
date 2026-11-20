# Vérification — Kubernetes/securite-pod.md

Double vérification de [securite-pod.md](../../Kubernetes/securite-pod.md).

Re-vérification R4 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- seccomp au niveau `restricted` : `RuntimeDefault` **ou** `Localhost` (la note ne citait que `RuntimeDefault`) ; `Unconfined` et l'absence de profil sont refusés ;
- `runAsNonRoot` : précision (le kubelet refuse de démarrer le conteneur ; `runAsUser` non nul règle le cas) ;
- `NET_RAW` : rattaché à la liste par défaut de containerd.

```yaml
note: Kubernetes/securite-pod.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'restricted : seccomp RuntimeDefault ou Localhost, ni Unconfined ni absence'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: Seccomp profile must be explicitly set to one of the allowed values. Both the <code>Unconfined</code> profile and the <em>absence</em> of a profile are prohibited.
  - affirmation: 'runAsNonRoot : le kubelet refuse de démarrer un conteneur en UID 0'
    source: https://raw.githubusercontent.com/kubernetes/api/master/core/v1/types.go
    citation: "// If true, the Kubelet will validate the image at runtime to ensure that it\n\t// does not run as UID 0 (root) and fail to start the container if it does."
  - affirmation: PodSecurityPolicy retirée en 1.25
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: PodSecurityPolicy in the **policy/v1beta1** API version is no longer served as of v1.25,
  - affirmation: PSA stable en 1.25
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-admission.md
    citation: '{{< feature-state for_k8s_version="v1.25" state="stable" >}}'
  - affirmation: labels pod-security.kubernetes.io/<mode>
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-admission.md
    citation: 'pod-security.kubernetes.io/<MODE>: <LEVEL>'
  - affirmation: modes enforce, audit, warn
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-admission.md
    citation: Policy violations will cause the pod to be rejected.
  - affirmation: niveaux privileged, baseline, restricted
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md
    citation: The Pod Security Standards define three different _policies_ to broadly cover the security spectrum.
  - affirmation: 'capabilities par défaut de containerd : NET_RAW'
    source: https://raw.githubusercontent.com/containerd/containerd/main/pkg/oci/spec.go
    citation: '"CAP_NET_RAW",'
  - affirmation: fsGroup au niveau du Pod
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: Since `fsGroup` field is specified, all processes of the container are also part of the
  - affirmation: readOnlyRootFilesystem, allowPrivilegeEscalation, privileged
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/security-context.md
    citation: '* `allowPrivilegeEscalation`: Controls whether a process can gain more privileges than'
  - affirmation: 'automountServiceAccountToken: false'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/configure-service-account.md
    citation: 'automountServiceAccountToken: false'
```
