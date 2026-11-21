# Vérification — Azure/identites.md

Double vérification de [identites.md](../../Azure/identites.md).

Note nouvelle (A2). Sources : MicrosoftDocs/entra-docs et MicrosoftDocs/azure-docs (role-based-access-control), branche main, lues le 2026-11-21 ; aide d'Azure CLI 2.93.0.

Retiré ou reformulé pendant la vérification :
- sujet fédéré de l'exemple 10 : corrigé (`system:serviceaccount:boutique:lecteur-key-vault`) ;
- « Owner ou Contributor ne permettent pas de lire les secrets » : reformulé d'après la doc (les jokers des rôles de gestion ne couvrent pas les données) ;
- élévation du Global Administrator : « à la racine » remplacé par la formulation de la doc (tous les abonnements du tenant) ;
- PIM : « demande une licence » réduit à « prérequis de licence » (détail dans un include non lisible ici) ;
- note A1 corrigée au passage : l'identité de l'exemple 10 est `id-eso-boutique`, pas `id-catalogue-api` (schéma).

```yaml
note: Azure/identites.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'application object : modèle dans le tenant d''origine'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity-platform/app-objects-and-service-principals.md
    citation: An application object is used as a template or blueprint to create one or more service prin
  - affirmation: 'inscription : client ID, secrets ou certificats'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity-platform/app-objects-and-service-principals.md
    citation: You can add secrets or certificates and scopes to make your app
  - affirmation: 'principal de service : instance locale'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity-platform/app-objects-and-service-principals.md
    citation: This type of service principal is the local representation, or application instance, of a global application object in a single tenant or directory.
  - affirmation: 'identité managée : principal de service spécial'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: A service principal of a special type is created in Microsoft Entra ID for the identity.
  - affirmation: identifiants inaccessibles
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: '- You don''t need to manage credentials. Credentials aren’t even accessible to you.'
  - affirmation: 'système : cycle de vie lié'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: '| Life cycle | Shared life cycle with the Azure resource that the managed identity is created with.'
  - affirmation: 'utilisateur : indépendant, à supprimer'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: Independent life cycle. <br/> Must be explicitly deleted. |
  - affirmation: partage
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: '| Sharing across Azure resources | Can’t be shared.'
  - affirmation: utilisateur recommandée (services Microsoft)
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/overview.md
    citation: are the recommended managed identity type for Microsoft services.
  - affirmation: 'recommandations : création rapide, répliquées, accès avant déploiement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations.md
    citation: '| Access required before a resource is deployed |User-assigned identity |'
  - affirmation: 'système : journaux, droits retirés avec la ressource'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations.md
    citation: '| Permissions Lifecycle Management | System-assigned identity|If you require that the permissions for a resource be removed along with the resource, use a system-assigned identity. |'
  - affirmation: 'système : audit'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations.md
    citation: '| Audit Logging|System-assigned identity | If you need to log which specific resource carried out an action, rather than which identity, use a system-assigned identity. |'
  - affirmation: 'fédération : identité managée utilisateur ou application'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation.md
    citation: You use workload identity federation to configure a [user-assigned managed identity]
  - affirmation: 'fédération : GitHub Actions, Kubernetes, hors Azure'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation.md
    citation: You can use workload identity federation in scenarios such as GitHub Actions, workloads running on Kubernetes, or workloads running in compute platforms outside of Azure.
  - affirmation: 'fédération : tout Kubernetes (AKS, EKS, GKE)'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation.md
    citation: '- Workloads running on any Kubernetes cluster (Azure Kubernetes Service (AKS), Amazon Web Services EKS, Google Kubernetes Engine (GKE), or on-premises).'
  - affirmation: 'fédération : échange du jeton externe'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation.md
    citation: 1. The external workload (such as a GitHub Actions workflow) requests a token from the external IdP (such as GitHub).
  - affirmation: propagation de l'identifiant fédéré
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/workload-id/workload-identity-federation-considerations.md
    citation: It takes time for the federated identity credential to be propagated throughout a region after being initially configured.
  - affirmation: sujet de l'exemple 10
    source: Kubernetes/exemples/10-secret-key-vault.md
    manuel: 'relu dans l''exemple 10 : --subject system:serviceaccount:boutique:lecteur-key-vault'
  - affirmation: attribution = principal, définition, portée
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/overview.md
    citation: So what happens if you have multiple overlapping role assignments? Azure RBAC is an additive model, so your effective permissions are the sum of your role assignments.
  - affirmation: quatre niveaux de portée
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/scope-overview.md
    citation: 'In Azure, you can specify a scope at four levels: [management group](../governance/management-groups/overview.md), subscription, [resource group](../azure-resource-manager/management/overview.md#resource-groups), and resource.'
  - affirmation: héritage vers les portées enfants
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-assignments-steps.md
    citation: When you assign a role at a parent scope, those permissions are inherited to the child scopes.
  - affirmation: 'refus : bloque l''accès'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/overview.md
    citation: 1. If a deny assignment applies, access is blocked. Otherwise, evaluation continues.
  - affirmation: deny assignments créées par Azure
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/deny-assignments.md
    citation: '> You can''t directly create your own deny assignments. Deny assignments are created and managed by Azure.'
  - affirmation: deployment stack crée un deny assignment
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/deny-assignments.md
    citation: You can specify deny settings when creating a deployment stack, which creates a deny assignment that the deployment stack resources own.
  - affirmation: champs de la définition
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-definitions.md
    citation: '| `DataActions`</br>`dataActions` | Array of strings that specifies the data plane actions that the role allows to be performed to your data within that object. |'
  - affirmation: 'Actions : plan de contrôle'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-definitions.md
    citation: '| `Actions`</br>`actions` | Array of strings that specifies the control plane actions that the role allows to be performed. |'
  - affirmation: 'Key Vault Secrets User : getSecret, readMetadata'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles/security.md
    citation: '        "Microsoft.KeyVault/vaults/secrets/getSecret/action",'
  - affirmation: readMetadata
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles/security.md
    citation: '        "Microsoft.KeyVault/vaults/secrets/readMetadata/action"'
  - affirmation: plan de contrôle ≠ données ; Reader voit le compte pas les données
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-definitions.md
    citation: For example, if a user has a [Reader](built-in-roles.md#reader) role on a subscription, then they can view the storage account, but by default they can't view the underlying data.
  - affirmation: jokers sans accès aux données
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-definitions.md
    citation: This separation prevents roles with wildcards (`*`) from having unrestricted access to your data.
  - affirmation: 'Secrets User : coffres en mode Azure RBAC'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: Read secret contents. Only works for key vaults that use the 'Azure role-ba
  - affirmation: Owner
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-assignments-steps.md
    citation: '| [Owner](built-in-roles.md#owner) | <ul><li>Grants full access to manage all resources</li><li>Assign roles in Azure RBAC</li></ul> |'
  - affirmation: Contributor
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-assignments-steps.md
    citation: <li>Can't assign roles in Azure RBAC</li>
  - affirmation: UAA et RBAC Admin peuvent s'attribuer Owner
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-assignments-steps.md
    citation: <li>Assign themselves or others the Owner role</li>
  - affirmation: rôles privilégiés
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-assignments-steps.md
    citation: Privileged administrator roles are roles that grant privileged administrator access, such as the ability to manage Azure resources or assign roles to other users.
  - affirmation: Reader
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/rbac-and-directory-admin-roles.md
    citation: '| [Reader](built-in-roles.md#reader) | <ul><li>View Azure resources</li></ul> | Applies to all resource types. |'
  - affirmation: AcrPull
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: '| Pull artifacts from a container registry. |'
  - affirmation: AcrPush
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: '| Push artifacts to or pull artifacts from a container registry. |'
  - affirmation: AKS Cluster User Role
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/built-in-roles.md
    citation: '[Azure Kubernetes Service Cluster User Role](./built-in-roles/containers.md#azure-kubernetes-service-cluster-user-role)'
  - affirmation: délégation avec conditions
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/delegate-role-assignments-overview.md
    citation: Delegating role assignment management with conditions is a way to restrict the role assignments a user can create or delete.
  - affirmation: rôles Entra et Azure séparés ; élévation
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/rbac-and-directory-admin-roles.md
    citation: By default, Azure roles and Microsoft Entra roles don't span Azure and Microsoft Entra ID.
  - affirmation: 'élévation : UAA sur tous les abonnements'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/rbac-and-directory-admin-roles.md
    citation: role (an Azure role) on all subscriptions for a particular tenant.
  - affirmation: 'élévation : la retirer ensuite'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/elevate-access-global-admin.md
    citation: You should remove this elevated access once you have made the changes you need to make at root scope.
  - affirmation: Global Administrator, User Administrator
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/rbac-and-directory-admin-roles.md
    citation: Several Microsoft Entra roles span Microsoft Entra ID and Microsoft 365, such as the Global Administrator and User Administrator roles.
  - affirmation: 'PIM : juste à temps'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/id-governance/privileged-identity-management/pim-configure.md
    citation: '- Provide **just-in-time** privileged access to Microsoft Entra ID and Azure resources'
  - affirmation: 'PIM : durée limitée'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/id-governance/privileged-identity-management/pim-configure.md
    citation: '- Assign **time-bound** access to resources using start and end dates'
  - affirmation: 'PIM : activation avec approbation'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/id-governance/privileged-identity-management/pim-configure.md
    citation: Privileged Identity Management provides time-based and approval-based role activation
  - affirmation: 'PIM : licence'
    source: https://raw.githubusercontent.com/MicrosoftDocs/entra-docs/main/docs/id-governance/privileged-identity-management/pim-configure.md
    citation: '## License requirements'
  - affirmation: 'délai : 10 minutes'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/troubleshooting.md
    citation: When you assign roles or remove role assignments, it can take up to 10 minutes for changes to take effect.
  - affirmation: 'nouveau groupe : attendre'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/troubleshooting.md
    citation: If you're creating a new group, wait a few minutes before creating the role assignment.
  - affirmation: 'identités managées dans un groupe : cache 24 h'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/troubleshooting.md
    citation: The back-end services for managed identities maintain a cache per resource URI for around 24 hours.
  - affirmation: éviter les rôles privilégiés, portée étroite
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/best-practices.md
    citation: '- If you must assign a privileged administrator role, use a narrow scope, such as resource group or resource, instead of a broader scope, such as management group or subscription.'
  - affirmation: préférer un rôle de fonction
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/best-practices.md
    citation: '- Avoid assigning a privileged administrator role when a [job function role](./role-assignments-steps.md#job-function-roles) can be used instead.'
  - affirmation: az role assignment list --all
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/role/_help.py
    citation: To view assignments scoped by resource or group, use `--all`.
```
