# Vérification — Azure/acr-key-vault.md

Double vérification de [acr-key-vault.md](../../Azure/acr-key-vault.md).

Note nouvelle (A4). Sources : MicrosoftDocs/azure-management-docs (ACR), azure-aks-docs, azure-docs (rôles intégrés), aide d'Azure CLI 2.93.0 (keyvault), README du SDK Python Key Vault. La documentation Key Vault de Microsoft Learn n'est plus publiée sur GitHub : les affirmations Key Vault s'appuient sur l'aide de la CLI, les rôles intégrés et le SDK.

Retiré ou reformulé pendant la vérification :
- « un nom de coffre supprimé reste pris pendant la rétention » : non sourcé ici, encadré retiré ;
- « anciennes versions lisibles par leur identifiant » : reformulé (dernière version par défaut, sauf version demandée).

```yaml
note: Azure/acr-key-vault.md
verifie_le: 2026-11-03
verifications:
  - affirmation: trois niveaux Basic, Standard, Premium
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-skus.md
    citation: 'Azure Container Registry offers three **Pricing Plan** options: Basic, Standard, and Premium.'
  - affirmation: 'Standard : beaucoup de cas de production'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-skus.md
    citation: Standard registries satisfy the needs of many production scenarios.
  - affirmation: 'Premium : géoréplication, endpoints privés, débit'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-skus.md
    citation: Premium adds features such as [geo-replication][container-registry-geo-replication]
  - affirmation: mêmes API
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-skus.md
    citation: The Basic, Standard, and Premium SKUs all provide the same programmatic capabilities and data plane APIs.
  - affirmation: changement de niveau sans interruption
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-skus.md
    citation: When you change a registry's SKU, there's no downtime or impact on registry operations.
  - affirmation: az acr login, jeton 3 h
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-authentication.md
    citation: For registry access, the token that `az acr login` uses is valid for **3 hours**
  - affirmation: compte admin désactivé par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-authentication.md
    citation: Each container registry includes an admin user account, which is disabled by default.
  - affirmation: 'admin : un seul utilisateur, tests'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-authentication.md
    citation: The admin account is designed for a single user to access the registry, mainly for testing purposes.
  - affirmation: 'ABAC : deviendra le défaut'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-rbac-abac-repository-permissions.md
    citation: '**ABAC-enabled mode (`rbac-abac`) will become the default role assignment permissions mode for Azure Container Registry in the future.**'
  - affirmation: 'ABAC : anciens rôles ignorés'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-rbac-abac-repository-permissions.md
    citation: Legacy ACR roles such as `AcrPull`, `AcrPush`, and `AcrDelete` are not honored in ABAC-enabled registries.
  - affirmation: 'ABAC : risque de couper l''accès'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-rbac-abac-repository-permissions.md
    citation: '**Switching an existing registry to ABAC-enabled mode without first assigning equivalent ABAC-enabled roles risks cutting off access for existing identities.**'
  - affirmation: rôles Repository Reader, Writer
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-rbac-abac-repository-permissions.md
    citation: Container Registry Repository Writer
  - affirmation: --attach-acr non pris en charge en ABAC
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/cluster-container-registry-integration.md
    citation: The AKS-ACR integration through `az aks --attach-acr` isn't supported for ABAC-enabled ACR registries
  - affirmation: tags stables pour les images de base
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-image-tag-version.md
    citation: '**Recommendation**: Use stable tags to maintain **base images** for your container builds.'
  - affirmation: tags uniques pour les déploiements
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-image-tag-version.md
    citation: '**Recommendation**: Use unique tags for **deployments**'
  - affirmation: 'verrou : ni suppression ni mise à jour'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-image-lock.md
    citation: you can lock an image version or a repository so that it can't be deleted or updated.
  - affirmation: --write-enabled false
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-image-lock.md
    citation: '    --write-enabled false'
  - affirmation: 'rétention : manifestes sans tag, préversion, Premium'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-retention-policy.md
    citation: A retention policy for untagged manifests is currently a preview feature of container registries with the **Premium** pricing plan.
  - affirmation: 'rétention : irrécupérable, digest'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-retention-policy.md
    citation: deleted image data is **unrecoverable**.
  - affirmation: 'acr purge : préversion'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: '> `acr purge` is currently in PREVIEW.'
  - affirmation: 'acr purge : ACR Task, à la demande ou planifiée'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: You can run `acr purge` as an on-demand or [scheduled](container-registry-tasks-scheduled.md) ACR Task.
  - affirmation: 'acr purge : --filter, --ago'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: 'When you delete tags with `acr purge`, specify `--filter` and either `--ago` or `--max-tags`:'
  - affirmation: 'acr purge : --keep'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: '* `--keep` - Specifies the latest number of to-be-deleted tags or manifests per repository that are retained.'
  - affirmation: az acr run --cmd
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: The standard command to execute the `acr purge` command is `az acr run --registry <YOUR_REGISTRY> --cmd 'acr purge --optional parameter' /dev/null`.
  - affirmation: purge et digest
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: If you have systems that pull images by manifest digest (as opposed to image name), don't purge untagged images
  - affirmation: images verrouillées non purgées
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-auto-purge.md
    citation: By default, `acr purge` doesn't delete an image tag or manifest if the `write-enabled` or `delete-enabled` attribute is set to `false`.
  - affirmation: 'suppression réversible ACR : préversion'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-soft-delete-policy.md
    citation: '> The soft delete policy is currently in PREVIEW.'
  - affirmation: 'cache d''artefacts : limites des registres publics'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/artifact-cache-overview.md
    citation: Artifact cache addresses the challenge of pull limits imposed by public registries.
  - affirmation: 'cache d''artefacts : tous niveaux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/artifact-cache-overview.md
    citation: The artifact cache feature is available in *Basic*, *Standard*, and *Premium*
  - affirmation: géoréplication
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-geo-replication.md
    citation: Enabling geo-replication for an Azure Container Registry (ACR) creates geo-replica resources in Azure regions of your choosing.
  - affirmation: Defender for Cloud
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/scan-images-defender.md
    citation: '# Scan registry images with Microsoft Defender for Cloud'
  - affirmation: gestion toujours en RBAC ; RBAC par défaut ; policies ignorées
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: If null or not specified, the vault is created with the default value of true.
  - affirmation: 'mode RBAC : access policies ignorées'
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: Role Based Access Control (RBAC) for authorization of data actions, and the access policies '
  - affirmation: gestion toujours RBAC
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: '''Note that management actions are always authorized with RBAC.'''
  - affirmation: 'rôles de données : mode RBAC seulement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: Read secret contents. Only works for key vaults that use the 'Azure role-ba
  - affirmation: Secrets Officer
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: Perform any action on the secrets of a key vault, except manage permissions.
  - affirmation: Certificates Officer
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: '[Key Vault Certificates Officer](./built-in-roles/security.md#key-vault-certificates-officer)'
  - affirmation: Crypto User
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: Perform cryptographic operations using keys.
  - affirmation: 'Key Vault Reader : métadonnées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: Read metadata of key vaults and its certificates, keys, and secrets. Cannot read sensitive values such as secret
  - affirmation: nouvelle version à l'écriture
    source: https://raw.githubusercontent.com/Azure/azure-sdk-for-python/main/sdk/keyvault/azure-keyvault-secrets/README.md
    citation: If the given name is in use, `set_secret` creates a new version
  - affirmation: dernière version par défaut (CSI)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-identity-access.md
    manuel: 'citation déjà vérifiée dans la fiche C6 : objectVersion "default to latest if empty"'
  - affirmation: rétention 7 à 90 jours, 90 par défaut
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: '''Soft delete data retention days. It accepts >=7 and <=90. '''
  - affirmation: 90 par défaut à la création
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: '''Defaults to 90 for keyvault creation. Required for MHSM creation'')'
  - affirmation: coffres supprimés récupérables / purge
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_help.py
    citation: 'short-summary: Get information about the deleted Vaults or HSMs in a subscription.'
  - affirmation: 'purge protection : seul le service supprime ; irréversible'
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: '''Enabling this functionality is irreversible.'')'
  - affirmation: 'purge protection : effet'
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: HSM pool and its content - only the Key Vault/Managed HSM service may initiate a hard, '
  - affirmation: --public-network-access
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/keyvault/_params.py
    citation: help='Control permission for data plane traffic coming from public networks '
  - affirmation: External Secrets refreshInterval
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 (vérifié en E10) : refreshInterval de l''ExternalSecret'
  - affirmation: CSI autorotation 2 min
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-configuration-options.md
    manuel: 'citation déjà vérifiée dans la fiche C6 : rotation poll interval de 2 minutes par défaut'
```
