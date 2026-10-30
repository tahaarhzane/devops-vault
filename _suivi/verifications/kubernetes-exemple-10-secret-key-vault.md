# Vérification — Kubernetes/exemples/10-secret-key-vault.md

Double vérification de [10-secret-key-vault.md](../../Kubernetes/exemples/10-secret-key-vault.md).

Corrections apportées pendant la vérification :
- « ESO demande lui-même un jeton » et « le temps de la lecture » retirés : la doc du
  fournisseur Azure dit seulement que le SecretStore désigne le ServiceAccount à utiliser ;
- diagnostic d'échec réécrit : plus de « condition Ready à False » non vérifiée, seulement
  les deux délais de propagation documentés (rôle Azure, identifiant fédéré) ;
- choix de `creationPolicy: Orphan` (au lieu du défaut `Owner`) justifié par la doc :
  `Owner` supprime le Secret avec l'ExternalSecret, `Orphan` met à jour un Secret existant.

Vérifications manuelles : les clés `username` / `password`, la base `catalogue` et les
quatre lecteurs du Secret sont ceux des exemples 1, 4 et 8 du vault.

```yaml
note: Kubernetes/exemples/10-secret-key-vault.md
verifie_le: 2026-10-30
verifications:
  - affirmation: "activer l'émetteur OIDC et la workload identity"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "with the `--enable-oidc-issuer` and the `--enable-workload-identity` parameters."
  - affirmation: "URL de l'émetteur OIDC"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: '--query "oidcIssuerProfile.issuerUrl" \'
  - affirmation: "coffre en RBAC avec protection contre la purge"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "Create a key vault with purge protection and Azure RBAC authorization enabled"
  - affirmation: "options --enable-purge-protection et --enable-rbac-authorization"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--enable-rbac-authorization"
  - affirmation: "Key Vault Secrets Officer pour créer les secrets"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--role \"Key Vault Secrets Officer\" \\"
  - affirmation: "propagation des rôles : jusqu'à 10 minutes, sinon 403"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "Azure role assignments can take up to 10 minutes to propagate. If creating the secret in the next section returns a `403` error, wait for the role assignment to propagate"
  - affirmation: "az keyvault secret set"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "az keyvault secret set \\"
  - affirmation: "identité managée"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "az identity create \\"
  - affirmation: "client ID de l'identité"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--query 'clientId' \\"
  - affirmation: "principal ID de l'identité"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--query principalId \\"
  - affirmation: "rôle Key Vault Secrets User pour l'identité"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--role \"Key Vault Secrets User\" \\"
  - affirmation: "--assignee-principal-type ServicePrincipal"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--assignee-principal-type ServicePrincipal"
  - affirmation: "Key Vault Secrets User pour lire des secrets (coffre en RBAC)"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-identity-access.md
    citation: "If your key vault is set with `--enable-rbac-authorization` and you're using `secret` type, assign the [`Key Vault Secrets User`]"
  - affirmation: "identifiant fédéré : identité, émetteur, sujet"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "Create a federated identity credential between the managed identity, the service account issuer, and the subject"
  - affirmation: "sujet system:serviceaccount:<namespace>:<nom>"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: '--subject system:serviceaccount:"${SERVICE_ACCOUNT_NAMESPACE}":"${SERVICE_ACCOUNT_NAME}" \'
  - affirmation: "audience api://AzureADTokenExchange"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "--audience api://AzureADTokenExchange"
  - affirmation: "audience par défaut recommandée, la changer peut casser"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-deploy-cluster.md
    citation: "The audience listed above is the default and recommended audience for Microsoft Entra Workload Identity."
  - affirmation: "propagation de l'identifiant fédéré : quelques secondes"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/workload-identity-overview.md
    citation: "It takes a few seconds for the federated identity credential to propagate after being initially added."
  - affirmation: "installation Helm d'ESO"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/getting-started.md
    citation: "helm repo add external-secrets https://charts.external-secrets.io"
  - affirmation: "CRD installées par le chart"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/getting-started.md
    citation: "The default install options will automatically install and manage the CRDs as part of your helm release."
  - affirmation: "workload identity : méthode recommandée pour Key Vault"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "Workload Identity is the recommended authentication method for Azure Key Vault."
  - affirmation: "mode référencé : contrôleur sans droit Azure, recommandé"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "You run the controller without service account (effectively without azure permissions)."
  - affirmation: "mode référencé recommandé"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "**This is usually the recommended approach**."
  - affirmation: "serviceAccountRef : ServiceAccount utilisé pour WorkloadIdentity"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/api/spec.md
    citation: "that should be used when authenticating with WorkloadIdentity."
  - affirmation: "annotation client-id sur le ServiceAccount"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/azkv-workload-identity.yaml
    citation: "azure.workload.identity/client-id: 7d8cdf74-xxxx-xxxx-xxxx-274d963d358b"
  - affirmation: "SecretStore authType WorkloadIdentity"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/azkv-workload-identity.yaml
    citation: "authType: WorkloadIdentity"
  - affirmation: "refreshInterval : relecture périodique"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/api/externalsecret.md
    citation: "Update the `Kind=Secret` regularly based on the `spec.refreshInterval` duration"
  - affirmation: "Owner par défaut : Secret supprimé avec l'ExternalSecret"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/full-external-secret.yaml
    citation: "Owner: (default) Creates the Secret and sets .metadata.ownerReferences. If the ExternalSecret is deleted, the Secret will also be deleted."
  - affirmation: "Orphan : pas d'ownerReference, Secret existant mis à jour"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/snippets/full-external-secret.yaml
    citation: "Orphan: Creates the Secret but does not set .metadata.ownerReferences. If the Secret already exists, it will be updated."
  - affirmation: "état SecretSynced / Ready"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/getting-started.md
    citation: "Reason:                SecretSynced"
  - affirmation: "kubectl describe externalsecret"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/introduction/getting-started.md
    citation: "kubectl describe externalsecret example"
  - affirmation: "force-sync par annotation"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/api/externalsecret.md
    citation: "kubectl annotate es my-es force-sync=$(date +%s) --overwrite"
  - affirmation: "variable d'environnement : redémarrer le Pod pour la nouvelle valeur"
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/csi-secrets-store-configuration-options.md
    citation: "Restart the pod to get the latest secret as an environment variable."
  - affirmation: "modèle « SecretStore géré par namespace »"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/guides/multi-tenancy.md
    citation: "Cluster Administrators manage one or multiple `SecretStores` per Namespace."
  - affirmation: "droits décidés côté fournisseur"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/guides/multi-tenancy.md
    citation: "**access is actually managed by the external API** which provides the roles."
  - affirmation: "monter l'identité sur le contrôleur donne la lecture à quiconque crée un SecretStore"
    source: https://raw.githubusercontent.com/external-secrets/external-secrets/main/docs/provider/azure-key-vault.md
    citation: "That grants _everyone_ who is able to create a secret store or reference a correctly configured one the ability to read secrets."
  - affirmation: "clés username/password, base catalogue, lecteurs du Secret"
    source: Kubernetes/exemples/04-statefulset-postgres.md
    manuel: "relu dans les exemples 1 (DB_USER, DB_PASSWORD), 4 (POSTGRES_USER, POSTGRES_PASSWORD, psql -U catalogue -d catalogue) et 8 (deux Jobs)"
```
