# Vérification — Réseau & sécurité/pare-feu-segmentation.md

Double vérification de [pare-feu-segmentation.md](../../Réseau & sécurité/pare-feu-segmentation.md).

Note nouvelle (S4). Sources : azure-docs (Zero Trust, bonnes pratiques réseau, Azure Firewall, WAF, ASG), azure-aks-docs (sortie par Azure Firewall, FQDN requis).

Retiré ou reformulé pendant la vérification :
- « faux positifs » du WAF : reformulé d'après la doc (blocages inattendus) ;
- UDR et entrée : reformulé d'après la doc AKS (routage asymétrique, règle DNAT, route de l'IP publique du pare-feu) ;
- schéma : « ACR, KV » retirés de la case « autorisé » (joints par endpoints privés, pas par le pare-feu).

```yaml
note: Réseau & sécurité/pare-feu-segmentation.md
verifie_le: 2026-11-03
verifications:
  - affirmation: vérifier explicitement
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/security/fundamentals/zero-trust.md
    citation: '- **Verify explicitly** - Always authenticate and authorize based on all available data points, including user identity, location, device health, and service or workload.'
  - affirmation: moindre privilège
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/security/fundamentals/zero-trust.md
    citation: '- **Use least privilege access** - Limit user access with Just-In-Time and Just-Enough-Access (JIT/JEA), risk-based adaptive policies, and data protection.'
  - affirmation: 'moindre privilège : RBAC, identités managées'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/security/fundamentals/zero-trust.md
    citation: managed identities instead of storing credentials.
  - affirmation: supposer la compromission
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/security/fundamentals/zero-trust.md
    citation: '**Assume breach** drives network segmentation to limit lateral movement, encryption for data at rest and in transit, continuous monitoring and threat detection'
  - affirmation: 'zero trust : évolution de la sécurité réseau'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/security/fundamentals/network-best-practices.md
    citation: Zero Trust is the next evolution in network security.
  - affirmation: 'WAF : OWASP CRS'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: Azure Web Application Firewall on Application Gateway is based on the [Core Rule Set (CRS)](application-gateway-crs-rulegroups-rules.md) from the Open Web Application Security Project (OWASP).
  - affirmation: 'WAF : CRS 3.2, 3.1, 3.0'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: Application Gateway supports multiple rule sets, including CRS 3.2, CRS 3.1, and CRS 3.0.
  - affirmation: 'détection : surveille et journalise'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: '- **Detection mode**: Monitors and logs all threat alerts.'
  - affirmation: 'prévention : bloque, 403'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: '- **Prevention mode**: Blocks intrusions and attacks that the rules detect. The attacker receives a "403 unauthorized access" exception, and the connection is closed.'
  - affirmation: détection d'abord en production
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: Run a newly deployed WAF in detection mode for a short period in a production environment.
  - affirmation: réduit les blocages inattendus
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/web-application-firewall/ag/ag-overview.md
    citation: It also helps reduce the occurrence of unexpected bl
  - affirmation: 'ASG : règles par structure de l''application'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/application-security-groups.md
    citation: Application security groups in Azure Virtual Network enable you to configure network security as a natural extension of an application's structure
  - affirmation: 'Azure Firewall : avec état, service géré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/overview.md
    citation: It's a fully stateful firewall as a service
  - affirmation: trois SKU
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/overview.md
    citation: 'Azure Firewall is available in three SKUs: Basic, Standard, and Premium.'
  - affirmation: 'Basic : renseignement en alerte seulement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/overview.md
    citation: '- Supports Threat Intel *alert mode* only'
  - affirmation: 'Standard : L3-L7, renseignement, alerte et blocage'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/overview.md
    citation: Azure Firewall Standard offers L3-L7 filtering and threat intelligence feeds directly from Microsoft Cyber Security.
  - affirmation: 'Premium : IDPS'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/overview.md
    citation: Azure Firewall Premium provides advanced capabilities, including signature-based IDPS
  - affirmation: refus par défaut
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/rule-processing.md
    citation: By default, Azure Firewall denies all traffic until you manually configure rules to allow traffic.
  - affirmation: DNAT, réseau, application
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/rule-processing.md
    citation: The system always processes application rules after network rules, and processes network rules after DNAT rules regardless of rule collection group or rule collection priority and policy inheritance.
  - affirmation: priorités 100 à 65 000
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/rule-processing.md
    citation: Priority is any number between 100 (highest priority) to 65,000 (lowest priority).
  - affirmation: politique parente avant l'enfant
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/firewall/rule-processing.md
    citation: rule collection groups in the parent policy always take precedence regardless of the priority of a child policy.
  - affirmation: étiquette FQDN AzureKubernetesService
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/limit-egress-traffic.md
    citation: Azure Firewall provides an Azure Kubernetes Service (`AzureKubernetesService`) FQDN tag that restricts outbound traffic from the AKS cluster.
  - affirmation: étiquette mise à jour automatiquement
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/limit-egress-traffic.md
    citation: is automatically updated.
  - affirmation: UDR 0.0.0.0/0 vers appliance virtuelle
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/limit-egress-traffic.md
    citation: '| Route parameter | Next hop type | Network virtual appliance (NVA) |'
  - affirmation: 'routage asymétrique : DNAT pour l''entrée'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/limit-egress-traffic.md
    citation: Using Azure Firewall with a UDR breaks the ingress setup due to asymmetric routing.
  - affirmation: route de l'IP publique du pare-feu vers Internet
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/limit-egress-traffic.md
    citation: a route that sends the firewall's own public IP address directly to the internet to avoid asymmetric routing.
  - affirmation: 'noms requis : mcr'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/outbound-rules-control-egress.md
    citation: '| **`mcr.microsoft.com`**          | **`HTTPS:443`** | Required to access images in Microsoft Container Registry (MCR).'
  - affirmation: 'noms requis : management.azure.com'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/outbound-rules-control-egress.md
    citation: '| **`management.azure.com`**       | **`HTTPS:443`** | Required for Kubernetes operations against the Azure API. |'
  - affirmation: 'noms requis : login.microsoftonline.com'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/outbound-rules-control-egress.md
    citation: '| **`login.microsoftonline.com`**  | **`HTTPS:443`** | Required for Microsoft Entra authentication. |'
  - affirmation: 'noms requis : packages.microsoft.com'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/outbound-rules-control-egress.md
    citation: '| **`packages.microsoft.com`**     | **`HTTPS:443`** | This address is the Microsoft packages repository used for cached *apt-get* operations.'
  - affirmation: outboundType userDefinedRouting
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    manuel: 'citation vérifiée dans la fiche A3 (userDefinedRouting : chemin de sortie à configurer soi-même)'
```
