---
titre: Réseau du cluster (modèle réseau, CNI, kube-proxy, EndpointSlices, AKS)
domaine: Kubernetes
tags: [kubernetes, reseau, cni, kube-proxy, nftables, endpointslice, aks, azure-cni, cilium]
derniere_revision: 2026-10-30
---

# Réseau du cluster

## Contexte

[services-reseau.md](services-reseau.md) décrit ce qu'on **utilise** : des Services, un nom
DNS, une IP stable. Cette note décrit ce qu'il y a **dessous** : comment chaque Pod reçoit
une IP, comment un paquet passe d'un Pod à un autre, et qui transforme l'IP virtuelle d'un
Service en IP de Pod. C'est ce qu'il faut comprendre pour dimensionner les plages
d'adresses d'un cluster AKS, choisir son modèle réseau, et diagnostiquer un Service qui
« ne répond pas ».

## Notes

### 🗺️ Vue d'ensemble

![IP de Service, kube-proxy, CNI](assets/reseau-cluster.svg)

### 📐 Le modèle réseau de Kubernetes

Kubernetes ne fournit pas le réseau ; il impose des **règles** que l'implémentation doit
respecter :

| Règle | Conséquence |
|---|---|
| chaque Pod a sa **propre IP**, unique dans le cluster | pas de partage de ports entre Pods ; les conteneurs d'un même Pod partagent l'IP et se parlent sur `localhost` |
| tous les Pods se joignent **directement, sans NAT**, sur le même nœud ou non | l'IP vue par le Pod destinataire est la vraie IP du Pod source |
| les agents d'un nœud (kubelet…) joignent tous les Pods de ce nœud | les sondes du kubelet fonctionnent sans règle particulière |
| un **Service** donne une IP ou un nom stable devant des Pods qui changent | les EndpointSlices listent les Pods ; un proxy programme la redirection |

Trois composants se partagent le travail :

| Composant | Rôle | Exemples |
|---|---|---|
| **plugin CNI** (*Container Network Interface*) | donner une IP à chaque Pod, créer son interface, router entre nœuds | Azure CNI, Cilium, Calico, Flannel |
| **proxy de Services** | traduire l'IP virtuelle d'un Service en IP d'un Pod | kube-proxy, ou le remplaçant intégré au CNI (Cilium) |
| **CoreDNS** | traduire `catalogue-api.boutique.svc.cluster.local` en IP de Service | déployé dans `kube-system` |

Le plugin CNI est **obligatoire** : c'est lui qui met en œuvre le modèle réseau. C'est le
**runtime de conteneurs** (containerd) qui le charge et l'appelle pour les Pods du nœud.

### 🔀 kube-proxy : de l'IP de Service à l'IP de Pod

Une IP de Service (*ClusterIP*) n'existe sur **aucune** interface réseau. kube-proxy, sur
chaque nœud, surveille les Services et les EndpointSlices et installe des règles du noyau
qui réécrivent la destination (DNAT) vers l'un des Pods. Trois modes :

| Mode | Statut | Particularités |
|---|---|---|
| `iptables` | mode par défaut actuel | backend tiré **au hasard** ; des milliers de règles dans les grands clusters, mises à jour plus lentes |
| `nftables` | stable depuis Kubernetes 1.33, futur mode par défaut | successeur d'iptables, plus rapide à mettre à jour ; noyau Linux 5.13+ ; NodePort seulement sur l'IP principale du nœud par défaut |
| `ipvs` | **déprécié depuis 1.35** : désactivé par défaut en 1.40, retiré en 1.43 | n'a jamais couvert correctement tous les cas des Services ; migrer vers `nftables` |

```bash
# Mode utilisé par kube-proxy, depuis un nœud (par exemple avec kubectl debug node/…)
curl http://localhost:10249/proxyMode
```

> [!NOTE]
> Comme le backend est choisi **par connexion**, une connexion longue (HTTP keep-alive,
> gRPC, pool de connexions vers PostgreSQL) reste sur le même Pod. Ajouter des Pods (HPA,
> [exemple 6](exemples/06-hpa-pdb-priorityclass.md)) ne rééquilibre pas les connexions
> déjà ouvertes.

### 📇 EndpointSlices

Le contrôleur des EndpointSlices tient à jour, pour chaque Service à `selector`, la liste
des Pods correspondants : jusqu'à **100 endpoints par EndpointSlice** par défaut (1000 au
maximum), avec trois conditions par endpoint :

| Condition | Sens | Utilisée par |
|---|---|---|
| `ready` | le Pod passe sa readiness ; toujours `false` pendant l'arrêt | proxys, pour le trafic normal |
| `serving` | le Pod répond encore, même s'il s'arrête | proxys, seulement si tous les endpoints sont en arrêt |
| `terminating` | le Pod est en cours d'arrêt ([pods.md](pods.md)) | drainage des connexions |

```bash
kubectl get endpointslices -n boutique -l kubernetes.io/service-name=catalogue-api
```

> [!WARNING]
> L'ancienne ressource **Endpoints** est dépréciée depuis 1.33 au profit des
> EndpointSlices. Elle reste servie, mais un script ou un outil qui lit encore
> `kubectl get endpoints` doit migrer. Diagnostic d'un Service « qui ne répond pas » : une
> EndpointSlice **vide** signifie que le `selector` ne correspond à aucun Pod prêt.

### 🎛️ Politiques de trafic

| Champ du Service | Valeurs | Effet |
|---|---|---|
| `externalTrafficPolicy` | `Cluster` (défaut), `Local` | `Local` : le trafic externe ne va qu'aux Pods du nœud qui l'a reçu, ce qui **préserve l'IP source du client** ; un nœud sans Pod ne transmet rien |
| `internalTrafficPolicy` | `Cluster` (défaut), `Local` | `Local` : le trafic interne ne va qu'aux Pods du même nœud ; sans Pod local, le Service paraît vide pour ce nœud |
| `trafficDistribution` | `PreferSameZone`, `PreferSameNode` (`PreferClose`, déprécié, = `PreferSameZone`) | une **préférence**, pas une garantie : rester dans la même zone (latence, coût) quand c'est possible |

### ☁️ Les modèles réseau d'AKS

| Option | Modèle | IP des Pods | Statut |
|---|---|---|---|
| **Azure CNI Overlay** | overlay | plage privée **hors du VNet** (`10.244.0.0/16` par défaut) | **option par défaut** d'AKS ; jusqu'à 250 Pods par nœud |
| Azure CNI Pod Subnet | plat | sous-réseau dédié **dans le VNet** | recommandé quand des machines du réseau doivent joindre les Pods directement |
| Azure CNI Node Subnet | plat | même sous-réseau que les nœuds | historique : consomme beaucoup d'adresses du VNet |
| kubenet | overlay | plage privée, routes manuelles | **retiré le 31 mars 2028** : migrer vers Azure CNI Overlay |

Indépendamment de l'attribution des IP, le **plan de données** peut être *Azure CNI
Powered by Cilium* (programmes eBPF dans le noyau), compatible avec les trois options
Azure CNI : il applique aussi les NetworkPolicy, sans moteur séparé
([NetworkPolicy](../Concepts%20transverses/networkpolicy.md)).

| | Overlay | Plat (Pod Subnet) |
|---|---|---|
| Adresses du VNet consommées | une par **nœud** | une par **Pod** |
| Une VM du VNet joint un Pod directement | non (passer par un Service / LoadBalancer) | oui |
| IP vue à la sortie du cluster | celle du **nœud** (SNAT) | pour le trafic privé, dépend de l'option choisie |

> [!TIP]
> Dans le fil rouge, le cluster `aks-boutique` utilise le défaut : Azure CNI Overlay, Pods
> en `10.244.0.0/16`, Services en `10.0.0.0/16`. Conséquence vue à
> [l'exemple 5](exemples/05-exposition-networkpolicy.md) : un NSG Azure ne voit que les IP des
> nœuds, d'où les NetworkPolicy pour filtrer entre Pods.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Plages qui se chevauchent** : la plage des Pods, celle des Services et celles du VNet,
>   des VNets appairés et du réseau de l'entreprise (VPN, ExpressRoute) ne doivent pas se
>   recouvrir. AKS refuse en plus quelques plages réservées (`169.254.0.0/16`,
>   `172.30.0.0/16`, `172.31.0.0/16`, `192.0.2.0/24`). Ces choix se font à la création du
>   cluster : les corriger ensuite est lourd.
> - **IPVS dans de vieilles notes ou configurations** : beaucoup de tutoriels présentent
>   encore IPVS comme le mode « performant ». Il est déprécié ; la cible est `nftables`.
> - **`externalTrafficPolicy: Local` et répartition** : la charge se répartit par nœud, pas
>   par Pod. Un nœud avec 1 Pod reçoit autant qu'un nœud avec 5 Pods.
> - **NetworkPolicy et IP de Pods** : avec Cilium, une policy ne peut pas utiliser
>   `ipBlock` pour viser des IP de nœuds ou de Pods ; les viser par labels.

Le réseau Azure autour du cluster (VNet, NSG, endpoints privés, sortie) est dans
[reseau.md](../Azure/reseau.md).
Le DNS du cluster (CoreDNS, `ndots`, LocalDNS) est dans
[dns.md](../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/dns.md).

## Références

- [Services, Load Balancing, and Networking (modèle réseau)](https://kubernetes.io/docs/concepts/services-networking/)
- [Network Plugins (CNI)](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
- [Virtual IPs and Service Proxies (modes de kube-proxy)](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Using Source IP](https://kubernetes.io/docs/tutorials/services/source-ip/)
- [AKS : vue d'ensemble du réseau CNI](https://learn.microsoft.com/azure/aks/concepts-network-cni-overview)
- [AKS : Azure CNI Overlay](https://learn.microsoft.com/azure/aks/azure-cni-overlay)
- [AKS : Azure CNI Powered by Cilium](https://learn.microsoft.com/azure/aks/azure-cni-powered-by-cilium)
