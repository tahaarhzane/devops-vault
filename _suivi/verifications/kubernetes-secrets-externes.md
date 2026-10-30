# Vérification — Kubernetes/secrets-externes.md

Double vérification de [secrets-externes.md](../../Kubernetes/secrets-externes.md).

Corrections apportées pendant la vérification :
- rotation CSI sur AKS : « toutes les 2 min par défaut » corrigé en « à activer
  (`enableSecretRotation` vaut `false` dans la configuration fournie), intervalle de 2 min » ;
- affiliations de projets (CNCF, SIG Auth) remplacées par les dépôts, non confirmées ;
- recommandation « préférer des SecretStore par namespace » retirée : non confirmée telle
  quelle (la recommandation sourcée, monter ou référencer l'identité, est conservée) ;
- variables d'environnement figées : formulé pour les ConfigMaps, seul cas écrit dans la doc.

```yaml
note: Kubernetes/secrets-externes.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "Secrets stockés en clair dans etcd par défaut ; lisibles via l'API ou etcd"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/secret.md
    citation: "Kubernetes Secrets are, by default, stored unencrypted in the API server's underlying data store (etcd). Anyone with API access can retrieve or modify a Secret, and so can anyone with access to etcd."
  - affirmation: "qui peut créer un Pod peut lire le Secret"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: "A user who can create a Pod that uses a Secret can also see the value of that Secret."
  - affirmation: "list sur les Secrets donne leur contenu"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: "Granting `list` access to Secrets implicitly lets the subject fetch the contents of the Secrets."
  - affirmation: "séparer les namespaces"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: "Use separate namespaces to isolate access to mounted secrets."
  - affirmation: "CSI : DaemonSet, le kubelet récupère les secrets et les monte en volume"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/secrets-good-practices.md
    citation: "is a DaemonSet that lets the kubelet retrieve Secrets from external stores, and mount the Secrets as a volume into specific Pods that you authorize to access the data."
  - affirmation: "identity = aucune protection"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/encrypt-data.md
    citation: "(**the default `identity` provider does not provide any confidentiality protection.**)"
  - affirmation: "le premier fournisseur chiffre les écritures"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/encrypt-data.md
    citation: "The first provider in the list is used to encrypt resources written into the storage."
  - affirmation: "aesgcm existe (clé locale)"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/encrypt-data.md
    citation: "<td>AES-GCM with random nonce</td>"
  - affirmation: "identity : les données déjà chiffrées ne sont pas réécrites automatiquement"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/encrypt-data.md
    citation: "Existing encrypted resources are <strong>not</strong> automatically overwritten with the plaintext data."
  - affirmation: "réécrire tous les Secrets"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/encrypt-data.md
    citation: "kubectl get secrets --all-namespaces -o json | kubectl replace -f -"
  - affirmation: "KMS : chiffrement par enveloppe, DEK chiffrées par une KEK distante"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/administer-cluster/kms-provider.md
    citation: "The DEKs are encrypted with a key encryption key (KEK) that is stored and managed in a remote KMS."
  - affirmation: "AKS : chiffrement plateforme AES 256 toujours actif"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kms-data-encryption-concepts.md
    citation: "Azure Storage automatically encrypts all data at rest using 256-bit AES encryption. This encryption is always enabled and transparent to users."
  - affirmation: "AKS : KMS couche optionnelle"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kms-data-encryption-concepts.md
    citation: "An optional layer that encrypts Kubernetes secrets before they're written to etcd using keys stored in Azure Key Vault."
  - affirmation: "AKS : nouvelle expérience KMS à partir de 1.33"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kms-data-encryption-concepts.md
    citation: "experience requires **Kubernetes version 1.33 or later**."
  - affirmation: "AKS : clés gérées par la plateforme avec rotation automatique"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kms-data-encryption-concepts.md
    citation: "Key rotation is handled automatically by the platform."
  - affirmation: "ESO : crée des Secrets et les réconcilie quand la source change"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/overview.md
    citation: "If the secret from the external API changes, the controller will reconcile the state in the cluster and update the secrets accordingly."
  - affirmation: "ESO : ExternalSecret = quoi, SecretStore = comment"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/overview.md
    citation: "The ExternalSecret specifies what to fetch, the SecretStore specifies how to access."
  - affirmation: "refreshInterval à 0 : une seule création"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/api/externalsecret.md
    citation: "When `spec.refreshInterval` is set to zero, it will only create the secret once and not update it afterward"
  - affirmation: "Key Vault : authType WorkloadIdentity et serviceAccountRef"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/azkv-workload-identity.yaml
    citation: "authType: WorkloadIdentity"
  - affirmation: "ServiceAccount annoté azure.workload.identity/client-id"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/azkv-workload-identity.yaml
    citation: "azure.workload.identity/client-id:"
  - affirmation: "identité référencée : approche recommandée"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "and point to the service account you have just created. **This is usually the recommended approach**."
  - affirmation: "identité montée sur le contrôleur : déconseillée"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "That grants _everyone_ who is able to create a secret store or reference a correctly configured one the ability to read secrets. **This approach is usually not recommended**."
  - affirmation: "AKS : module azure-keyvault-secrets-provider"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-driver.md
    citation: "--addons azure-keyvault-secrets-provider \\"
  - affirmation: "AKS CSI : rotation désactivée dans la configuration fournie, intervalle 2m"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-driver.md
    citation: "\"enableSecretRotation\": \"false\", \"rotationPollInterval\": \"2m\""
  - affirmation: "AKS CSI : synchronisation optionnelle vers des Secrets"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-driver.md
    citation: "Syncs with Kubernetes secrets."
  - affirmation: "subPath ne reçoit pas la rotation"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-driver.md
    citation: "A container using a `ConfigMap` or `Secret` as a `subPath` volume mount doesn't receive automated updates when the secret is rotated, which is a Kubernetes limitation."
  - affirmation: "SecretProviderClass azure : usePodIdentity false, clientID pour la workload identity"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-identity-access.md
    citation: "clientID: \"${USER_ASSIGNED_CLIENT_ID}\" # Setting this to use workload identity"
  - affirmation: "objectType secret, key ou cert"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-identity-access.md
    citation: "objectType: secret              # object types: secret, key, or cert"
  - affirmation: "Sealed Secrets : chiffrement asymétrique, seul le contrôleur déchiffre"
    source: https://raw.githubusercontent.com/bitnami-labs/sealed-secrets/main/README.md
    citation: "The `kubeseal` utility uses asymmetric crypto to encrypt secrets that only the controller can decrypt."
  - affirmation: "SealedSecret sûr même dans un dépôt public"
    source: https://raw.githubusercontent.com/bitnami-labs/sealed-secrets/main/README.md
    citation: "Encrypt your Secret into a SealedSecret, which *is* safe to store - even inside a public repository."
  - affirmation: "sans la clé privée, aucun déchiffrement possible"
    source: https://raw.githubusercontent.com/bitnami-labs/sealed-secrets/main/README.md
    citation: "There are no backdoors - without that private key used to encrypt a given SealedSecrets, you can't decrypt it."
  - affirmation: "ConfigMap en variable d'environnement : pas de mise à jour, redémarrage"
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/configuration/configmap.md
    citation: "ConfigMaps consumed as environment variables are not updated automatically and require a pod restart."
  - affirmation: "workload identity : 20 identifiants fédérés au plus"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-overview.md
    citation: "You can have a maximum of [20 federated identity credentials][general-federated-identity-credential-considerations] per managed identity."
  - affirmation: "workload identity : quelques secondes de propagation"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-overview.md
    citation: "It takes a few seconds for the federated identity credential to propagate after being initially added."
  - affirmation: "lire AZURE_FEDERATED_TOKEN_FILE plutôt qu'un chemin en dur"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-overview.md
    citation: "Read the token path from the `AZURE_FEDERATED_TOKEN_FILE` environment variable."
  - affirmation: "versions des projets au moment de la rédaction"
    source: https://github.com/external-secrets/external-secrets
    manuel: "tags lus avec git ls-remote le 2026-10-30 : external-secrets v2.14.0, sealed-secrets v0.41.2 (API external-secrets.io/v1 confirmée par les exemples officiels)"
```
