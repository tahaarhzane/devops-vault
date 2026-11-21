# Vérification — Azure/reseau.md

Double vérification de [reseau.md](../../Azure/reseau.md).

Note nouvelle (A3). Sources : MicrosoftDocs/azure-docs (réseau, Private Link, DNS, NAT Gateway), azure-aks-docs, azure-management-docs (ACR), aide d'Azure CLI 2.93.0.

Retiré ou reformulé pendant la vérification :
- `--group-id` corrigé en `--group-ids` (doc ACR) ;
- commande `dns-zone-group` non sourcée, remplacée par les enregistrements A de la doc ACR ;
- « filtrage de la sortie par nom de domaine » (userDefinedRouting) et « recréer le cluster » : non sourcés, reformulés ;
- conséquence d'un NSG trop strict reformulée d'après la doc AKS (trafic des nœuds et des Pods) ;
- schéma : « à déclarer chez les partenaires » remplacé par la formulation de la doc (IP prévisibles pour les pare-feu) ;
- A1 : le renvoi « note A3 à venir » devient un lien vers cette note.

```yaml
note: Azure/reseau.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'overlay : Pods hors du sous-réseau du cluster'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network.md
    citation: Pods are given an IP address from a private, logically separate CIDR from the Azure virtual network subnet where AKS nodes are deployed.
  - affirmation: 'Pods : pas de chevauchement avec le sous-réseau'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-azure-cni-overlay.md
    citation: '- Pod CIDR space must not overlap with the cluster subnet range.'
  - affirmation: 'Pods : pas de chevauchement avec appairage, ExpressRoute, VPN'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-azure-cni-overlay.md
    citation: '- Pod CIDR space must not overlap with directly connected networks, like virtual network peering, Azure ExpressRoute, or VPN.'
  - affirmation: 'Services : < /12, pas de chevauchement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-azure-cni-overlay.md
    citation: It must be smaller than `/12`. This range shouldn't overlap with the pod CIDR range, cluster subnet range, and IP range used in peered virtual networks and on-premises netwo
  - affirmation: SNAT avec l'IP du nœud
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network-azure-cni-overlay.md
    citation: Traffic from a pod to any destination outside the pod CIDR block uses SNAT to set the source IP to the IP of the node where the pod runs.
  - affirmation: --service-cidr exemple 10.0.0.0/16
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: 'long-summary: This range must not overlap with any Subnet IP ranges. For example, 10.0.0.0/16.'
  - affirmation: sous-réseaux privés par défaut après le 31 mars 2026
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/ip-services/default-outbound-access.md
    citation: For the API released after March 31, 2026, new virtual networks default to using private subnets.
  - affirmation: méthode de sortie explicite
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/ip-services/default-outbound-access.md
    citation: Virtual machines in those subnets need an explicit outbound method to reach public endpoints on the internet and within Microsoft.
  - affirmation: VNet existants inchangés
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/ip-services/default-outbound-access.md
    citation: This change isn't a blanket shutdown of default outbound access for existing virtual networks.
  - affirmation: 'NSG : priorité 100–4096'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '|Priority    | A number between 100 and 4096.'
  - affirmation: 'NSG : arrêt à la première règle'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: Once traffic matches a rule, processing stops.
  - affirmation: 'NSG : cinq critères'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: Security rules are evaluated and applied based on the five-tuple information of source, source port, destination, destination port, and protocol.
  - affirmation: 'NSG : avec état'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: The flow record allows a network security group to be stateful.
  - affirmation: 'NSG : nouvelles connexions seulement'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: Network security group rules only affect new connections.
  - affirmation: AllowVNetInBound 65000
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '|65000|VirtualNetwork|0-65535|VirtualNetwork|0-65535|Any|Allow|'
  - affirmation: AllowAzureLoadBalancerInBound 65001
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '|65001|AzureLoadBalancer|0-65535|0.0.0.0/0|0-65535|Any|Allow|'
  - affirmation: DenyAllInbound 65500
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '|65500|0.0.0.0/0|0-65535|0.0.0.0/0|0-65535|Any|Deny|'
  - affirmation: AllowInternetOutBound 65001
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '| 65001 | 0.0.0.0/0 | 0-65535 | Internet | 0-65535 | Any | Allow |'
  - affirmation: DenyAllOutBound
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/network-security-groups-overview.md
    citation: '##### DenyAllOutBound'
  - affirmation: étiquette AzureContainerRegistry
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/virtual-network/service-tags-overview.md
    citation: '| **AzureContainerRegistry** | Azure Container Registry. |'
  - affirmation: AKS gère les règles NSG des Services LoadBalancer
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network.md
    citation: the Azure platform automatically configures the necessary network security group rules for service traffic on resources managed by AKS.
  - affirmation: AKS ne modifie pas votre NSG
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network.md
    citation: AKS doesn't apply network security groups to its subnet or modify network security groups that you associate with a customer-provided subnet.
  - affirmation: vos règles doivent laisser passer nœuds et Pods
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-network.md
    citation: you must ensure that its rules allow the required node and pod traffic.
  - affirmation: endpoint privé = interface, IP privée du VNet
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-overview.md
    citation: A private endpoint is a network interface that uses a private IP address from your virtual network.
  - affirmation: zone DNS privée liée au VNet
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/dns/private-dns-overview.md
    citation: To resolve the records of a private DNS zone from your virtual network, you must link the virtual network with the zone.
  - affirmation: zone ACR privatelink.azurecr.io
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: '| Azure Container Registry (Microsoft.ContainerRegistry/registries) | registry | privatelink.azurecr.io </br> {regionName}.data.privatelink.azurecr.io'
  - affirmation: zone Key Vault privatelink.vaultcore.azure.net
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: '| Azure Key Vault (Microsoft.KeyVault/vaults) | vault | privatelink.vaultcore.azure.net |'
  - affirmation: une zone, pas deux services
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: Existing Private DNS Zones linked to a single Azure service should not be associated with two different Azure service Private Endpoints.
  - affirmation: résolution et accès indépendants
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: DNS resolution and access control are independent.
  - affirmation: configuration DNS générée si nom recommandé
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/private-link/private-endpoint-dns.md
    citation: Private endpoint private DNS zone configurations will only automatically generate if you use the recommended naming scheme in the following tables.
  - affirmation: 'ACR Private Link : Premium'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: This feature is available in the **Premium**
  - affirmation: --group-ids registry
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: '    --group-ids registry \'
  - affirmation: private-dns link vnet create
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: az network private-dns link vnet create \
  - affirmation: A-records manuels
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: 'command to create the A-records for the registry endpoint and data endpoint:'
  - affirmation: 'ACR : 2 IP + 1 par région'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: '| Initial private endpoint (registry endpoint + home region regional dedicated data endpoint) | 2 |'
  - affirmation: 'ACR : +1 par géoréplication'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: '| Each geo-replication region added | +1 (regional dedicated data endpoint) |'
  - affirmation: fermer l'accès public de l'ACR
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-private-endpoints.md
    citation: az acr update --name $REGISTRY_NAME --public-network-enabled false
  - affirmation: 'runners : réseau privé'
    source: https://raw.githubusercontent.com/github/docs/main/content/actions/concepts/runners/private-networking.md
    manuel: 'page « Private networking » des runners GitHub (concepts/runners), lue le 2026-11-21 : runners dans un réseau privé'
  - affirmation: types de sortie
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: 'You can configure an AKS cluster using the following outbound types: load balancer, NAT gateway, user-defined routes, `none`, or `block`.'
  - affirmation: 'loadBalancer : IP publique'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: The load balancer is used for egress through an AKS-assigned public IP.
  - affirmation: 'managedNATGateway : StandardV2 depuis 2026-06-01'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: Starting with API version `2026-06-01`, AKS defaults to `StandardV2` in regions where it's available and otherwise uses `Standard`.
  - affirmation: 'userAssignedNATGateway : VNet à soi'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: '- Select `userAssignedNATGateway` for bring-your-own virtual networks.'
  - affirmation: 'userDefinedRouting : à configurer soi-même'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: If you set `userDefinedRouting`, AKS doesn't automatically configure egress paths. You configure the egress path.
  - affirmation: 'none : clusters isolés'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/egress-outboundtype.md
    citation: The `none` outbound type is only available with [Network Isolated Cluster](concepts-network-isolated.md)
  - affirmation: 'NAT : ports SNAT dynamiques'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/nat-gateway/nat-overview.md
    citation: Azure NAT Gateway dynamically allocates source NAT (SNAT) ports to automatically scale outbound connectivity and minimize the risk of SNAT port exhaustion.
  - affirmation: 'NAT : IP prévisibles pour pare-feu'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/nat-gateway/nat-overview.md
    citation: You can configure destination firewall rules based on this predictable IP list.
  - affirmation: 'StandardV2 : zones, IPv6, journaux de flux'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/nat-gateway/nat-overview.md
    citation: '* *StandardV2* is zone redundant and provides higher throughput than the Standard SKU, IPv6 support, and flow log support.'
  - affirmation: 'StandardV2 : IP publiques StandardV2'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/nat-gateway/nat-overview.md
    citation: '* The StandardV2 SKU requires StandardV2 public IP addresses or prefixes.'
  - affirmation: 'intégration du serveur d''API : sous-réseau délégué'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/api-server-vnet-integration.md
    citation: projects the API server endpoint directly into a delegated subnet in the VNet where AKS is deployed.
  - affirmation: public ou privé, modifiable
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/api-server-vnet-integration.md
    citation: API Server VNet Integration is supported for public or private clusters. You can add or remove public access after cluster provisioning.
  - affirmation: options az aks create réseau
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --enable-apiserver-vnet-integration'
  - affirmation: --apiserver-subnet-id
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --apiserver-subnet-id'
  - affirmation: --vnet-subnet-id
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --vnet-subnet-id'
  - affirmation: --outbound-type
    source: https://raw.githubusercontent.com/Azure/azure-cli/azure-cli-2.93.0/src/azure-cli/azure/cli/command_modules/acs/_help.py
    citation: '  - name: --outbound-type'
```
