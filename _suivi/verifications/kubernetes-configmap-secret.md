# Vérification — Kubernetes/configmap-secret.md

Double vérification de [configmap-secret.md](../../Kubernetes/configmap-secret.md).

Re-vérification R2 (note écrite avant la mise en place des fiches).

Correction : délai de mise à jour d'un volume monté (« quelques dizaines de secondes ») remplacé par ce que dit la doc (période de synchronisation du kubelet plus délai de son cache) ; lien vers secrets-externes.md.

```yaml
note: Kubernetes/configmap-secret.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'ConfigMap : env, fichiers, arguments'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: Use a ConfigMap
  - affirmation: 'ConfigMap : 1 MiB max'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: ConfigMap cannot exceed 1 MiB.
  - affirmation: 'Secret : 1 MiB max'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: Individual Secrets are limited to 1MiB in size.
  - affirmation: 'Secret : base64, non chiffré par défaut dans etcd'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: Kubernetes Secrets are, by default, stored unencrypted in the API server's underlying data store (etcd).
  - affirmation: types de Secret
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: '| `kubernetes.io/dockerconfigjson`     | serialized `~/.docker/config.json` file |'
  - affirmation: type tls
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: '| `kubernetes.io/tls`                  | data for a TLS client or server         |'
  - affirmation: Opaque
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: '| `Opaque`                             | arbitrary user-defined data             |'
  - affirmation: 'mise à jour : période de synchro du kubelet + cache'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: when new keys are projected to the Pod can be as long as the kubelet sync period + cache
  - affirmation: 'subPath : pas de mise à jour'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: A container using a ConfigMap as a [subPath](/docs/concepts/storage/volumes#using-subpath) volume mount will not receive ConfigMap updates.
  - affirmation: 'env : pas de mise à jour sans redémarrage'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: ConfigMaps consumed as environment variables are not updated automatically and require a pod restart.
  - affirmation: 'immutable : moins de charge (watches fermés)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: closing watches for ConfigMaps marked as immutable.
  - affirmation: 'variables d''environnement : exposition (/proc, enfants, dumps)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    manuel: raisonnement de la note sur l'exposition des variables d'environnement ; la doc recommande de limiter l'accès aux Secrets
```
