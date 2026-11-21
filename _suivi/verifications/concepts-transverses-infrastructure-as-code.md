# Vérification — Concepts transverses/infrastructure-as-code.md

Double vérification de [infrastructure-as-code.md](../../Concepts transverses/infrastructure-as-code.md).

Nouvelle note C7. Sources : doc Terraform (dépôt web-unified-docs, v1.17), doc Azure Resource Manager et Bicep, doc Pulumi, dépôt OpenTofu.

Points ajustés pendant la vérification :
- Pulumi : `preview` et `up` comparent le programme à l'**état enregistré**, sans relire le cloud ; la dérive se voit par `pulumi refresh` ;
- OpenTofu : « compatible avec la configuration Terraform » remplacé par ce que dit sa doc (guide de migration depuis Terraform).

```yaml
note: Concepts transverses/infrastructure-as-code.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'état : lien entre code et objets réels'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/state/index.mdx
    citation: The primary purpose of Terraform state is to store bindings between objects in a
  - affirmation: Terraform crée, enregistre, détruit et retire le lien
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/state/index.mdx
    citation: 'Terraform expects a one-to-one mapping between configured resource instances

  and remote objects.'
  - affirmation: état et plan contiennent des valeurs sensibles
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/manage-sensitive-data/index.mdx
    citation: Terraform state and plan files contain detailed information about your infrastructure
  - affirmation: verrou automatique sur toute écriture de l'état
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/state/locking.mdx
    citation: 'State locking happens automatically on all operations that could write

  state.'
  - affirmation: 'backend azurerm : blob, verrou natif'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/backend/azurerm.mdx
    citation: This backend supports state locking and consistency checking with Azure Blob Storage native capabilities.
  - affirmation: 'use_azuread_auth : Entra ID'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/backend/azurerm.mdx
    citation: '- `use_azuread_auth` - Set to `true` to use Microsoft Entra ID authentication to the storage account data plane.'
  - affirmation: paramètres storage_account_name, container_name, key
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/backend/azurerm.mdx
    citation: '- `key` - The name of the blob within the storage account container to write the state file to.'
  - affirmation: plan -refresh-only
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/cli/commands/plan.mdx
    citation: Activate refresh-only mode using the `-refresh-only` command line option.
  - affirmation: terraform refresh déprécié
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/cli/commands/refresh.mdx
    citation: This command is deprecated. Instead, add the `-refresh-only` flag to [`terraform apply`]
  - affirmation: import de l'existant
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/import/index.mdx
    citation: If you have existing infrastructure resources, you can import them to your Terraform workspace so that you can begin managing the resources as code.
  - affirmation: bloc moved
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/modules/develop/refactoring.mdx
    citation: moved {
  - affirmation: 'Bicep : DSL déclaratif pour Azure'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: Bicep is a domain-specific language that uses declarative syntax to deploy Azure resources.
  - affirmation: 'Bicep : idempotent'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: Bicep files are idempotent
  - affirmation: 'Bicep : pas d''état à gérer'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: '**No state or state files to manage**: Azure stores all states.'
  - affirmation: 'Bicep : nouvelles API dès leur sortie'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/overview.md
    citation: Bicep immediately supports all preview and GA versions for Azure services.
  - affirmation: 'what-if : aperçu sans rien changer'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deploy-what-if.md
    citation: Azure Resource Manager provides the what-if operation to let you see how resources will change if you deploy the Bicep file.
  - affirmation: 'mode incrémental par défaut : laisse le reste'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/templates/deployment-modes.md
    citation: In incremental mode, Resource Manager **leaves unchanged** resources that exist in the resource group but aren't specified in the template.
  - affirmation: 'défaut : incrémental'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/templates/deployment-modes.md
    citation: The default mode is incremental.
  - affirmation: mode complet progressivement déprécié, deployment stacks
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/templates/deployment-modes.md
    citation: as the [complete mode](#complete-mode) will be gradually deprecated.
  - affirmation: 'deployment stack : un ensemble géré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: An Azure deployment stack is a resource that enables you to manage a group of Azure resources as a single, cohesive unit.
  - affirmation: deny settings
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: '- Prevention of undesired modifications to managed resources via [deny settings](#protect-managed-resources).'
  - affirmation: action-on-unmanage (detach, delete)
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/azure-resource-manager/bicep/deployment-stacks.md
    citation: --action-on-unmanage 'detachAll'
  - affirmation: 'Pulumi : état par stack'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: Each [stack](/docs/iac/concepts/stacks/) has its own state
  - affirmation: 'Pulumi : Pulumi Cloud par défaut, ou stockage'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: The default experience is to use the hosted Pulumi Cloud
  - affirmation: 'Pulumi : identifiants non stockés dans l''état'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: Pulumi state does not include your cloud credentials.
  - affirmation: 'Pulumi : preview compare à l''état enregistré, pas au cloud'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: Pulumi compares this recorded state against the configuration declared in your program to determine which changes need to be made.
  - affirmation: 'Pulumi : refresh'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: how to use pulumi refresh to synchronize state with your cloud provider.
  - affirmation: 'Pulumi : import'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/state-and-backends.md
    citation: Pulumi supports importing resources that were already created outside of Pulumi
  - affirmation: 'Pulumi : aliases pour renommer'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/resources/options/aliases.md
    citation: If you’re changing the name, type, or parent path of a resource or component resource
  - affirmation: 'Pulumi : langages généralistes'
    source: https://raw.githubusercontent.com/pulumi/docs/master/content/docs/iac/concepts/_index.md
    citation: It uses existing programming languages
  - affirmation: 'OpenTofu : outil open source'
    source: https://raw.githubusercontent.com/opentofu/opentofu/main/README.md
    citation: OpenTofu is an OSS tool for building, changing, and versioning infrastructure safely and efficiently.
  - affirmation: 'OpenTofu : migration depuis Terraform'
    source: https://raw.githubusercontent.com/opentofu/opentofu/main/website/docs/intro/migration/index.mdx
    citation: '# Migrating to OpenTofu from Terraform'
  - affirmation: 'ressource retirée : détruite (Terraform, Pulumi) ; un seul maître ; versions du blob'
    source: https://raw.githubusercontent.com/hashicorp/web-unified-docs/main/content/terraform/v1.17.x/docs/language/state/index.mdx
    manuel: 'raisonnement de la note : un bloc retiré n''a plus de lien → plan de destruction ; conseils d''exploitation'
```
