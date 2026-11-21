---
titre: Services & réseau interne
domaine: Kubernetes
tags: [kubernetes, service, reseau, dns, kube-proxy]
derniere_revision: 2026-11-20
---

# Services & réseau interne

## Contexte

Les pods sont éphémères et leur IP change à chaque recréation. Le Service fournit un
point d'accès **stable** (IP virtuelle + nom DNS) vers un ensemble de pods, sélectionnés
par labels.

## Notes

### 🌐 Fonctionnement

![Service routant vers les pods backend](assets/service-endpoints.svg)

Un Service ne route pas activement le trafic lui-même : **kube-proxy**, sur chaque nœud,
maintient des règles (iptables ou nftables) qui interceptent le trafic destiné à la ClusterIP et
le redirigent directement vers l'IP d'un des pods backend (load-balancing L4).

Le choix du backend dépend du mode de kube-proxy :
- **iptables** (mode par défaut) : backend choisi **au hasard** pour chaque nouvelle
  connexion (ou selon l'affinité de session) — la répartition n'est égale qu'en moyenne.
- **nftables** (Linux, noyau 5.13 ou plus) : même choix au hasard, avec l'API qui succède
  à iptables ; plus efficace, surtout sur les très gros clusters. Une future version de
  Kubernetes en fera le mode par défaut.
- **IPVS** : round-robin et autres algorithmes, mais **déprécié depuis 1.35** (désactivé
  par défaut à partir de 1.40, retiré en 1.43) : ne plus le choisir. Détails dans
  [reseau-cluster-cni.md](reseau-cluster-cni.md).

L'objet **EndpointSlice** liste dynamiquement les IP de pods qui matchent le `selector`,
avec leur état **Ready** (readiness probe OK) — un pod non-ready est retiré de la rotation.
L'ancienne API **Endpoints** est dépréciée depuis 1.33 (pas de double pile IPv4/IPv6,
pas les champs des fonctions récentes).

### 🗂️ Types de Service

| Type | Portée | Usage |
|---|---|---|
| **ClusterIP** (défaut) | IP virtuelle interne au cluster uniquement | communication inter-services |
| **NodePort** | ouvre un port fixe (30000-32767) sur **tous** les nœuds | accès externe basique, rarement utilisé en prod directement (préférer LoadBalancer ou Ingress) |
| **LoadBalancer** | provisionne un load balancer externe via le cloud provider (Azure Load Balancer, etc.) | un LB par Service = coûteux à grande échelle → voir Ingress pour mutualiser |
| **ExternalName** | simple alias CNAME DNS vers un nom externe, pas de proxying | référencer un service hors cluster (ex. une DB managée) avec un nom interne cohérent |
| **Headless** (`clusterIP: None`) | pas d'IP virtuelle unique, le DNS retourne directement les IPs de tous les pods matchés | utilisé avec StatefulSet pour adresser chaque pod individuellement |

### 🔎 DNS interne (CoreDNS)

Chaque Service obtient un nom DNS résolvable depuis n'importe quel pod du cluster :

```
<service-name>.<namespace>.svc.cluster.local
```

Depuis le même namespace, `<service-name>` seul suffit (résolution via search domains).

> [!WARNING]
> - Un Service avec un `selector` qui ne matche aucun pod = 0 endpoint = trafic qui échoue
>   silencieusement (toujours vérifier
>   `kubectl get endpointslices -l kubernetes.io/service-name=<service>`).
> - `targetPort` (port du pod) doit correspondre au port réellement exposé par le conteneur,
>   distinct de `port` (port exposé par le Service).
> - Le load-balancing de kube-proxy est niveau **connexion TCP**, pas requête HTTP : une
>   connexion persistante (keep-alive, gRPC) reste sur le même pod backend tant qu'elle est
>   ouverte — peut créer un déséquilibre de charge.

Les répartiteurs L4 et L7 autour du cluster (Azure Load Balancer, Application Gateway, Front
Door) sont dans [load-balancing.md](../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/load-balancing.md).

## Références

- [Service (doc officielle)](https://kubernetes.io/docs/concepts/services-networking/service/)
- [DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
