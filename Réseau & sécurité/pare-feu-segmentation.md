---
titre: Pare-feu et segmentation (NSG, Azure Firewall, WAF, NetworkPolicy, zero trust)
domaine: Réseau & sécurité
tags: [pare-feu, segmentation, zero-trust, nsg, azure-firewall, waf, networkpolicy, egress, aks]
derniere_revision: 2026-11-21
---

# Pare-feu et segmentation

## Contexte

La sécurité réseau du fil rouge ne repose pas sur un seul pare-feu, mais sur **plusieurs
filtres indépendants**, chacun à sa couche : un WAF pour les attaques web, des NSG sur les
sous-réseaux, des NetworkPolicy entre Pods, un pare-feu pour la **sortie** vers Internet.
L'idée directrice est le **zero trust** : ne faire confiance à aucun flux du seul fait de
sa position dans le réseau.

Les briques sont détaillées ailleurs : NSG dans [réseau Azure](../Azure/reseau.md),
NetworkPolicy dans [networkpolicy.md](../Concepts%20transverses/networkpolicy.md) et
[l'exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md), mTLS dans
[service-mesh.md](../Concepts%20transverses/service-mesh.md). Cette note les assemble.

## Notes

### 🗺️ Vue d'ensemble

![Filtrer à chaque couche : défense en profondeur du fil rouge](assets/pare-feu-segmentation.svg)

### 🧭 Zero trust : trois principes

| Principe | Ce que ça veut dire | Sur le fil rouge |
|---|---|---|
| **vérifier explicitement** | authentifier et autoriser chaque accès d'après toutes les données disponibles (identité, emplacement, état de l'appareil, charge de travail) | Entra ID partout, comptes locaux d'AKS désactivés ([identités](../Azure/identites.md)) |
| **moindre privilège** | accès juste à temps et juste suffisant, RBAC minimal, identités managées plutôt que des identifiants stockés | rôles par ressource, PIM, workload identity |
| **supposer la compromission** | segmenter pour limiter les déplacements latéraux, chiffrer en transit et au repos, surveiller | NetworkPolicy, mTLS, pare-feu de sortie, journaux |

### 🧱 Les filtres et ce qu'ils voient

| Filtre | Où | Voit | Décide sur |
|---|---|---|---|
| **WAF** (Application Gateway, Front Door) | devant l'application | la requête HTTP | règles OWASP (*Core Rule Set*) : injections, scripts… |
| **NSG** | sous-réseau ou interface | adresses, ports, protocole | règles avec état, étiquettes de service, **groupes de sécurité d'application** |
| **NetworkPolicy** | entre Pods | adresses, ports, labels Kubernetes | quels Pods se parlent (est-ouest) |
| **mTLS / AuthorizationPolicy** | entre Pods, dans un mesh | identité cryptographique de l'appelant (et requête en L7) | qui appelle, pas seulement d'où |
| **Azure Firewall** | sortie (et entrée par DNAT) | adresses, ports, **noms de domaine** | règles réseau et d'application, renseignement sur les menaces |

> [!TIP]
> **Groupes de sécurité d'application** (ASG) : au lieu d'écrire des règles NSG par adresse,
> on regroupe des machines par rôle (« web », « base ») et on écrit les règles entre groupes.
> Les règles suivent la structure de l'application, pas son plan d'adressage.

### 🛡️ Le WAF

Le WAF d'Application Gateway s'appuie sur le **Core Rule Set** de l'OWASP (versions 3.0 à
3.2 notamment).

| Mode | Effet |
|---|---|
| **détection** | surveille et journalise les menaces, sans bloquer |
| **prévention** | bloque les attaques détectées : l'attaquant reçoit un **403** et la connexion est fermée |

> [!NOTE]
> Microsoft conseille de faire tourner un WAF nouvellement déployé **en détection** un
> moment en production, pour lire ses journaux et ajuster les règles avant de passer en
> prévention, ce qui réduit les blocages inattendus.

### 🚪 Contrôler la sortie du cluster

Par défaut, un cluster peut joindre tout Internet : un Pod compromis aussi. Pour filtrer la
sortie d'`aks-boutique` :

1. une **route définie par l'utilisateur** (UDR) sur le sous-réseau des nœuds envoie
   `0.0.0.0/0` vers l'adresse privée d'**Azure Firewall** (type de prochain saut :
   appliance virtuelle) ; le cluster utilise `outboundType: userDefinedRouting`
   ([réseau Azure](../Azure/reseau.md)) ;
2. le pare-feu autorise ce dont AKS a besoin, grâce à l'**étiquette FQDN
   `AzureKubernetesService`**, qui contient tous les noms requis et se met à jour seule ;
3. il autorise ensuite, par **règles d'application**, les noms dont `catalogue-api` a
   besoin, et **refuse tout le reste**.

| Nom (extrait des règles requises par AKS) | Pour |
|---|---|
| `mcr.microsoft.com`, `*.data.mcr.microsoft.com` | les images de Microsoft (CoreDNS…) |
| `management.azure.com` | les opérations Kubernetes sur l'API d'Azure |
| `login.microsoftonline.com` | l'authentification Entra ID |
| `packages.microsoft.com` | les paquets (`apt`) de Microsoft |

**Azure Firewall** est un pare-feu **avec état**, en service géré, en trois SKU :

| SKU | Pour |
|---|---|
| Basic | PME ; renseignement sur les menaces en **alerte** seulement |
| Standard | filtrage de L3 à L7, renseignement sur les menaces (alerte et blocage) |
| Premium | en plus : détection d'intrusion par signatures (IDPS)… |

**Ordre des règles** : refus par défaut ; les règles **DNAT**, puis **réseau**, puis
**application**, quelle que soit la priorité des collections ; à l'intérieur, les groupes
et collections par priorité (100 la plus haute, 65 000 la plus basse) ; les groupes d'une
politique parente passent avant ceux de la politique enfant.

### 🧩 Segmenter le fil rouge

| Frontière | Filtre |
|---|---|
| Internet → boutique | WAF, puis Gateway (seul `catalogue.example.com`) |
| Gateway → API → base | NetworkPolicy ([exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md)), mTLS si mesh |
| boutique → services Azure | endpoints privés, accès public fermé ([réseau Azure](../Azure/reseau.md)) |
| boutique → Internet | Azure Firewall, noms autorisés seulement |
| administrateurs → cluster | Entra ID, RBAC, PIM ; serveur d'API privé ou restreint |

### ⚠️ Points de vigilance

> [!WARNING]
> - **Un seul filtre** : le WAF n'arrête pas un Pod compromis qui scanne le réseau
>   interne ; seules la segmentation (NetworkPolicy, NSG) et le pare-feu de sortie le
>   limitent.
> - **WAF directement en prévention** : des blocages inattendus d'utilisateurs légitimes.
>   Détection d'abord, journaux lus, exceptions ajustées, puis prévention.
> - **Sortie filtrée sans l'étiquette `AzureKubernetesService`** : le cluster perd des
>   dépendances (images, API, authentification) et se dégrade, parfois longtemps après.
> - **UDR et entrée** : une route `0.0.0.0/0` vers le pare-feu casse l'entrée par le load
>   balancer public (**routage asymétrique**) ; créer une règle DNAT sur le pare-feu pour
>   l'entrée, et une route qui envoie l'IP publique du pare-feu directement vers Internet.
> - **Règles « tout permis » temporaires** : elles restent. Les dater, les revoir.

## Références

- [Azure : Zero Trust (principes)](https://learn.microsoft.com/azure/security/fundamentals/zero-trust)
- [Azure : bonnes pratiques de sécurité réseau](https://learn.microsoft.com/azure/security/fundamentals/network-best-practices)
- [Azure Firewall : vue d'ensemble (SKU)](https://learn.microsoft.com/azure/firewall/overview)
- [Azure Firewall : traitement des règles](https://learn.microsoft.com/azure/firewall/rule-processing)
- [WAF sur Application Gateway](https://learn.microsoft.com/azure/web-application-firewall/ag/ag-overview)
- [Groupes de sécurité d'application](https://learn.microsoft.com/azure/virtual-network/application-security-groups)
- [AKS : limiter la sortie avec Azure Firewall](https://learn.microsoft.com/azure/aks/limit-egress-traffic)
- [AKS : règles réseau et FQDN de sortie requises](https://learn.microsoft.com/azure/aks/outbound-rules-control-egress)
