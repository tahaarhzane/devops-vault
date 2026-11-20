# Vérification — Concepts transverses/gestion-secrets.md

Double vérification de [gestion-secrets.md](../../Concepts transverses/gestion-secrets.md).

Nouvelle note C6. Sources : doc AKS, Microsoft Entra (identités managées), OpenBao, External Secrets, GitHub, Kubernetes. La doc Key Vault elle-même (dépôt azure-security-docs) n'est pas lisible ici : les faits Key Vault viennent des pages AKS.

Point ajusté pendant la vérification : « suppression récupérable » de Key Vault retirée (non sourcée ici) ; la protection contre la purge est citée telle que la doc AKS la demande.

```yaml
note: Concepts transverses/gestion-secrets.md
verifie_le: 2026-11-03
verifications:
  - affirmation: coffre Key Vault en RBAC avec protection contre la purge
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: Create a key vault with purge protection and Azure RBAC authorization enabled
  - affirmation: rôle Key Vault Secrets User (lecture)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: --role "Key Vault Secrets User"
  - affirmation: rôle Key Vault Secrets Officer (écriture)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: --role "Key Vault Secrets Officer"
  - affirmation: 'Key Vault : versions des objets'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-identity-access.md
    citation: 'objectVersion: ""               # [OPTIONAL] object versions, default to latest if empty'
  - affirmation: 'OpenBao : secrets, certificats, clés'
    source: https://raw.githubusercontent.com/openbao/openbao/main/README.md
    citation: '**OpenBao is a software solution to manage, store, and distribute sensitive

  data including secrets, certificates, and keys.'
  - affirmation: 'OpenBao : licence open source, gouvernance ouverte'
    source: https://raw.githubusercontent.com/openbao/openbao/main/README.md
    citation: 'to provide this software under an OSI-approved open-source license, led by a

  community run under open-governance principles.**'
  - affirmation: secrets dynamiques de bases de données
    source: https://raw.githubusercontent.com/openbao/openbao/main/website/content/docs/secrets/databases/index.mdx
    citation: The database secrets engine generates database credentials dynamically based on
  - affirmation: bail, TTL, révocation automatique
    source: https://raw.githubusercontent.com/openbao/openbao/main/website/content/docs/concepts/lease.mdx
    citation: 'given duration, or Time To Live (TTL). Once the lease is expired, OpenBao can

  automatically revoke the data'
  - affirmation: authentification Kubernetes
    source: https://raw.githubusercontent.com/openbao/openbao/main/website/content/docs/auth/kubernetes.mdx
    citation: Kubernetes
  - affirmation: authentification JWT/OIDC
    source: https://raw.githubusercontent.com/openbao/openbao/main/website/content/docs/auth/jwt/index.mdx
    citation: OIDC
  - affirmation: injecteur et CSI pour Kubernetes
    source: https://raw.githubusercontent.com/openbao/openbao/main/website/content/docs/platform/k8s/injector/index.mdx
    citation: injector
  - affirmation: 'External Secrets : fournisseurs Vault et OpenBao'
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/openbao.md
    citation: OpenBao
  - affirmation: 'ESO : refreshInterval'
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/api/externalsecret.md
    citation: refreshInterval
  - affirmation: 'CSI AKS : autorotation, 2 minutes par défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-configuration-options.md
    citation: The default rotation poll interval is _two minutes_.
  - affirmation: 'variable d''environnement : redémarrer, Reloader'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-configuration-options.md
    citation: Restart the pod to get the latest secret as an environment variable.
  - affirmation: 'identité managée : pas d''identifiants à gérer, inaccessibles'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: '- You don''t need to manage credentials. Credentials aren’t even accessible to you.'
  - affirmation: identité système / utilisateur
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: You can create a user-assigned managed identity and assign it to one or more Azure Resources.
  - affirmation: 'Workload ID : jeton projeté, fédération OIDC'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-overview.md
    citation: '[Microsoft Entra Workload ID][azure-ad-workload-identity] uses [Service Account Token Volume Projection][service-account-token-volume-projection] to enable pods to use a Kubernetes identity.'
  - affirmation: 'GitHub OIDC : pas de secret cloud, jeton court par job'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/openid-connect.md
    citation: your cloud provider issues a short-lived access token that is only valid for a single job, and then automatically expires.
  - affirmation: 'GitHub OIDC : pas de secret long'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/security/openid-connect.md
    citation: You won't need to duplicate your cloud credentials as long-lived
  - affirmation: Secrets non chiffrés dans etcd par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: Kubernetes Secrets are, by default, stored unencrypted in the API server's underlying data store (etcd).
  - affirmation: chiffrement au repos
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: '### Configure encryption at rest'
  - affirmation: moindre privilège
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: '### Configure least-privilege access to Secrets {#least-privilege-secrets}'
  - affirmation: monter dans les seuls conteneurs utiles
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: '### Restrict Secret access to specific containers'
  - affirmation: ne pas partager de manifestes de Secret
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: '### Avoid sharing Secret manifests'
  - affirmation: magasins externes
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: '### Configure access to external Secrets'
  - affirmation: list/watch révèlent les Secrets
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: It is also important to note that `list` and `watch` access also effectively allow for users to reveal the Secret contents.
  - affirmation: 'Git : révoquer et faire tourner d''abord'
    source: https://raw.githubusercontent.com/github/docs/main/content/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository.md
    citation: then as a first step you need to revoke and/or rotate that
  - affirmation: rotation à deux identifiants ; une identité par application ; logs
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    manuel: pratiques présentées comme conseils (raisonnement), illustrées par l'exemple 13 (coffre et identité dédiés)
```
