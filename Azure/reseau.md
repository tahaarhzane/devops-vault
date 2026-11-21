---
titre: Réseau Azure (VNet, NSG, endpoints privés, DNS privé, sortie par NAT Gateway)
domaine: Azure
tags: [azure, reseau, vnet, nsg, private-endpoint, private-dns, nat-gateway, aks, egress]
derniere_revision: 2026-11-21
---

# Réseau Azure

## Contexte

L'[architecture AKS](aks-architecture.md) du fil rouge part d'un réseau **géré par AKS** et
d'une sortie par le load balancer : simple, mais le registre et le coffre restent joignables
depuis Internet, et l'adresse de sortie dépend du load balancer. Cette note décrit la cible
**privée** : un VNet à nous (`vnet-boutique`), une sortie maîtrisée par NAT Gateway, et un
registre et un coffre joints par **endpoints privés**, leur accès public fermé.

Les notions réseau générales (DNS, load balancing, pare-feu) sont dans
[Réseau & sécurité](../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/README.md) (dont le
[DNS](../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/dns.md)) ; le réseau des
Pods (CNI, overlay) dans [reseau-cluster-cni.md](../Kubernetes/reseau-cluster-cni.md).

## Notes

### 🗺️ Vue d'ensemble

![Réseau Azure privé du fil rouge](assets/reseau-azure.svg)

### 🧱 Le VNet et ses sous-réseaux

Un **réseau virtuel** (VNet) est un réseau privé dans une région ; il se découpe en
**sous-réseaux**. Pour `aks-boutique` en Azure CNI Overlay, seuls les **nœuds** prennent des
adresses du VNet ; les Pods et les Services vivent dans leurs propres plages.

| Plage | Contient | Règle |
|---|---|---|
| `vnet-boutique` 10.10.0.0/16 | tout le reste | ne pas chevaucher les réseaux appairés ou sur site |
| `snet-aks-nodes` 10.10.0.0/22 | les nœuds | une IP par nœud (et les nœuds temporaires des montées de version) |
| `snet-aks-apiserver` 10.10.4.0/28 | le serveur d'API, intégré au VNet | sous-réseau **délégué** à AKS |
| `snet-private-endpoints` 10.10.5.0/24 | les endpoints privés | une ou plusieurs IP par endpoint |
| Pods 10.244.0.0/16 (overlay) | hors VNet | ne chevauche ni le sous-réseau du cluster, ni les réseaux joints (appairage, ExpressRoute, VPN) |
| Services 10.0.0.0/16 | hors VNet | ne chevauche ni les Pods, ni les sous-réseaux, ni les réseaux appairés ou sur site ; plus petit que `/12` |

Les Pods sortent vers l'extérieur de la plage overlay **avec l'IP de leur nœud** (SNAT) :
vu de Key Vault ou d'un partenaire, le trafic vient du sous-réseau des nœuds.

> [!IMPORTANT]
> **Sous-réseaux privés par défaut.** Pour les API publiées après le 31 mars 2026, les
> **nouveaux** VNet créent des sous-réseaux **privés** : une VM n'y a plus d'accès sortant
> implicite vers Internet. Il faut une méthode de sortie **explicite** (NAT Gateway, load
> balancer, pare-feu). Les VNet existants ne changent pas.

### 🛡️ Les groupes de sécurité réseau (NSG)

Un **NSG** filtre le trafic d'un sous-réseau ou d'une interface, par des règles :

| Propriété | Détail |
|---|---|
| Priorité | de 100 à 4096 ; la plus **petite** l'emporte, et le traitement s'arrête à la première règle qui correspond |
| Critères | source, port source, destination, port de destination, protocole |
| **Avec état** | la réponse d'une connexion autorisée passe sans règle dans l'autre sens |
| Changement de règle | ne touche que les **nouvelles** connexions ; une session ouverte continue |
| Étiquettes de service | `VirtualNetwork`, `Internet`, `AzureLoadBalancer`, `AzureContainerRegistry`… au lieu de plages d'adresses |

Règles **par défaut** de tout NSG, en fin de liste :

| Sens | Priorité | Règle | Effet |
|---|---|---|---|
| entrée | 65000 | `AllowVNetInBound` | tout le VNet (et les réseaux joints) peut entrer |
| entrée | 65001 | `AllowAzureLoadBalancerInBound` | les sondes du load balancer passent |
| entrée | 65500 | `DenyAllInbound` | tout le reste est refusé |
| sortie | 65000 | `AllowVnetOutBound` | vers le VNet |
| sortie | 65001 | `AllowInternetOutBound` | vers Internet |
| sortie | 65500 | `DenyAllOutBound` | tout le reste est refusé |

> [!WARNING]
> **NSG et AKS** : AKS crée et gère lui-même les règles du NSG de ses nœuds pour les
> Services `LoadBalancer`. Mais il ne touche **pas** à un NSG que vous associez à votre
> propre sous-réseau : ses règles doivent laisser passer le trafic dont les nœuds et les
> Pods ont besoin.

### 🔒 Les endpoints privés et le DNS privé

Un **endpoint privé** est une **interface réseau**, avec une IP privée du VNet, qui mène à
un service Azure via Private Link (le registre, le coffre). Le service est joint sans
passer par Internet ; on peut alors **fermer son accès public**.

Le piège est le **DNS** : `acrboutique.azurecr.io` doit se résoudre vers l'IP **privée**
depuis le VNet. Une **zone DNS privée** au nom recommandé, **liée** au VNet, s'en charge :

| Service | Zone DNS privée |
|---|---|
| Azure Container Registry | `privatelink.azurecr.io` (plus une entrée par région pour le point de données) |
| Key Vault | `privatelink.vaultcore.azure.net` |

```bash
# Endpoint privé du registre (ACR Premium obligatoire)
az network private-endpoint create \
  --resource-group rg-boutique \
  --name pe-acrboutique \
  --vnet-name vnet-boutique --subnet snet-private-endpoints \
  --private-connection-resource-id "$(az acr show -n acrboutique --query id -o tsv)" \
  --group-ids registry \
  --connection-name acrboutique

# Zone DNS privée, liée au VNet
az network private-dns zone create -g rg-boutique -n privatelink.azurecr.io
az network private-dns link vnet create -g rg-boutique -n lien-boutique \
  --zone-name privatelink.azurecr.io --virtual-network vnet-boutique --registration-enabled false
# Puis les enregistrements A du registre et de son point de données, avec les IP de
# l'endpoint (az network private-dns record-set a create / add-record, voir la doc ACR)

# Puis fermer l'accès public du registre
az acr update -n acrboutique --public-network-enabled false
```

| Règle | Détail |
|---|---|
| ACR et Private Link | niveau **Premium** seulement |
| IP consommées par ACR | 2 au départ (registre et point de données de la région), +1 par région géorépliquée |
| Une zone par type de service | ne pas associer la même zone à des endpoints de **deux services** différents : un enregistrement serait écrasé |
| Résolution et accès | indépendants : le nom `privatelink.…` se résout aussi depuis Internet, c'est l'accès public fermé qui bloque |

> [!CAUTION]
> **Fermer l'accès public coupe aussi la CI** : un runner GitHub hébergé n'est pas dans le
> VNet. Le [pipeline](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md) qui pousse dans
> `acrboutique` doit alors tourner sur un runner qui voit le VNet (auto-hébergé, ou réseau
> privé des runners), ou le registre doit garder un accès public filtré.

### 🚪 La sortie du cluster

| `outboundType` | Sortie par | Quand |
|---|---|---|
| `loadBalancer` (défaut) | IP publique du load balancer d'AKS | le plus simple |
| `managedNATGateway` | NAT Gateway créée par AKS (StandardV2 par défaut depuis l'API 2026-06-01, si la région l'a) | VNet géré par AKS |
| `userAssignedNATGateway` | **votre** NAT Gateway, associée au sous-réseau des nœuds | VNet à vous : le cas de `vnet-boutique` |
| `userDefinedRouting` | une route par défaut vers un pare-feu (Azure Firewall, appliance) | faire passer la sortie par un pare-feu ; chemin à configurer soi-même |
| `none` | rien | clusters isolés du réseau seulement |

**NAT Gateway** : alloue dynamiquement les ports SNAT (moins de risque d'épuisement qu'avec
un load balancer) et sort avec **ses** IP publiques, prévisibles, qu'un partenaire peut
autoriser dans son pare-feu. Le SKU **StandardV2** est redondant en zones, gère l'IPv6 et
les journaux de flux ; il demande des IP publiques StandardV2.

### 🛠️ Le cluster dans ce réseau

```bash
NODES=$(az network vnet subnet show -g rg-boutique --vnet-name vnet-boutique -n snet-aks-nodes --query id -o tsv)
APISRV=$(az network vnet subnet show -g rg-boutique --vnet-name vnet-boutique -n snet-aks-apiserver --query id -o tsv)

# Options réseau à ajouter à la commande az aks create de l'architecture AKS
az aks create … \
  --network-plugin azure --network-plugin-mode overlay --network-dataplane cilium \
  --vnet-subnet-id "$NODES" \
  --outbound-type userAssignedNATGateway \
  --enable-apiserver-vnet-integration --apiserver-subnet-id "$APISRV"
```

Avec l'**intégration du serveur d'API au VNet**, le point de terminaison de l'API est
projeté dans le sous-réseau délégué : les nœuds lui parlent en privé, sans tunnel. Le
cluster peut rester **public** (API joignable depuis Internet, filtrable) ou devenir
**privé**, et l'on peut changer d'avis après la création.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Chevauchements d'adresses** : plage des Pods, des Services, du VNet et des réseaux
>   sur site ou appairés doivent être disjointes : à prévoir avant de créer le cluster.
> - **Sous-réseau des nœuds trop petit** : prévoir les nœuds de surplus des montées de
>   version et l'autoscaler ([exemple 12](../Kubernetes/exemples/12-montee-version-aks.md)).
> - **DNS des endpoints privés** : sans zone privée liée au VNet (ou sans transfert DNS
>   depuis le réseau sur site), le nom résout l'IP publique et l'accès, fermé, échoue.
> - **Accès public fermé** : penser à tous les clients (CI, postes d'administration,
>   autres VNet) avant de couper.
> - **NSG sur un sous-réseau AKS** : AKS ne le modifie pas ; ses règles doivent laisser
>   passer le trafic des nœuds et des Pods.
> - **Nouveaux VNet sans sortie implicite** (API après le 31 mars 2026) : une méthode de
>   sortie explicite, ou plus d'accès à Internet.

## Références

- [Azure : réseaux virtuels](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview)
- [Azure : accès sortant par défaut et sous-réseaux privés](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)
- [Azure : groupes de sécurité réseau](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
- [Azure : étiquettes de service](https://learn.microsoft.com/azure/virtual-network/service-tags-overview)
- [Azure : endpoints privés](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)
- [Azure : zones DNS des endpoints privés](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
- [Azure : zones DNS privées](https://learn.microsoft.com/azure/dns/private-dns-overview)
- [Azure : NAT Gateway](https://learn.microsoft.com/azure/nat-gateway/nat-overview)
- [ACR : endpoints privés](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
- [AKS : concepts réseau](https://learn.microsoft.com/azure/aks/concepts-network)
- [AKS : Azure CNI Overlay, plages d'adresses](https://learn.microsoft.com/azure/aks/concepts-network-azure-cni-overlay)
- [AKS : types de sortie](https://learn.microsoft.com/azure/aks/egress-outboundtype)
- [AKS : intégration du serveur d'API au VNet](https://learn.microsoft.com/azure/aks/api-server-vnet-integration)
