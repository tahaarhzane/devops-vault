---
titre: NetworkPolicy (pare-feu entre Pods)
domaine: Concepts transverses
tags: [networkpolicy, kubernetes, openshift, aks, reseau, securite, cilium, calico]
derniere_revision: 2026-11-20
---

# NetworkPolicy (pare-feu entre Pods)

## Contexte

Par défaut, le réseau d'un cluster Kubernetes est **plat et ouvert** : n'importe quel Pod
peut joindre n'importe quel autre Pod, dans n'importe quel namespace, et sortir vers
Internet. Une **NetworkPolicy** est un pare-feu de niveau 3/4 (IP, port) qui s'exprime en
**labels** plutôt qu'en adresses : « les Pods `app=api` acceptent le port 8080 depuis les
Pods `app=front` ». Les IP des Pods changent sans cesse ; les labels, non.

Le même besoin existe hors de Kubernetes (NSG Azure, pare-feu classique), mais avec des
adresses IP ; la comparaison est en fin de note.

Exemple concret, appliqué au fil rouge : [exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md)
(et [exemple 8](../Kubernetes/exemples/08-cronjob-backup-postgres.md) pour l'ajout d'un flux).

## Notes

### 🧱 Le modèle d'isolation

![Qui est filtré, et le piège ET / OU des sélecteurs](assets/networkpolicy-modele.svg)

| Règle | Conséquence |
|---|---|
| Un Pod sélectionné par **aucune** policy | tout entre, tout sort |
| Un Pod sélectionné par une policy de type `Ingress` | **isolé en entrée** : seul ce que liste une policy entre |
| Un Pod sélectionné par une policy de type `Egress` | **isolé en sortie** : seul ce que liste une policy sort |
| Plusieurs policies sélectionnent le même Pod | leurs autorisations **s'additionnent** ; l'ordre ne compte pas |
| Un flux entre deux Pods isolés | il faut l'autoriser **des deux côtés** : egress chez l'émetteur **et** ingress chez le destinataire |
| Réponse à une connexion autorisée | toujours autorisée (le filtrage suit les connexions) |
| Trafic depuis ou vers le **nœud** du Pod (sondes du kubelet) | toujours autorisé |

Il n'existe **pas de règle de refus** : on isole (en sélectionnant le Pod), puis on autorise.

### 🎯 Les sélecteurs de pairs

Dans `ingress[].from` et `egress[].to` :

| Pair | Désigne |
|---|---|
| `podSelector` seul | les Pods portant ces labels **dans le namespace de la policy** |
| `namespaceSelector` seul | **tous** les Pods des namespaces portant ces labels |
| `namespaceSelector` + `podSelector` **dans le même élément** | les Pods portant ces labels **dans** ces namespaces (ET) |
| `ipBlock` (`cidr`, `except`) | une plage d'adresses, pour ce qui est **hors du cluster** |

Pour viser un namespace par son nom : le label `kubernetes.io/metadata.name`, posé
automatiquement sur chaque namespace (`kubernetes.io/metadata.name: kube-system`).

| Écriture | Sens |
|---|---|
| `podSelector: {}` (en tête de policy) | tous les Pods du namespace sont sélectionnés |
| `ingress:` absent, avec `policyTypes: [Ingress]` | rien n'entre |
| `ingress: [{}]` (une règle vide) | tout entre |
| `ports` absent dans une règle | tous les ports |

Ports : `protocol` (`TCP` par défaut, `UDP`, `SCTP`), `port` en numéro **ou en nom** de
port du conteneur (`http`), et `endPort` pour une plage (`port: 30000`, `endPort: 32767`).

### 📋 Recettes courantes

Les quatre politiques de base (refus par défaut, DNS, entrée depuis le contrôleur Ingress,
flux applicatif) sont dans [l'exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md).
Deux autres cas fréquents :

```yaml
# Tout le namespace se parle librement, rien n'entre de l'extérieur du namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-same-namespace
  namespace: boutique
spec:
  podSelector: {}
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector: {}            # tous les Pods... du namespace de la policy
---
# Sortie vers un service externe (API de paiement), en HTTPS seulement
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-to-payment
  namespace: boutique
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: catalogue-api
  policyTypes:
    - Egress
  egress:
    - to:
        - ipBlock:
            cidr: 203.0.113.0/24     # plage publiée par le prestataire
            except:
              - 203.0.113.128/25     # moitié exclue
      ports:
        - protocol: TCP
          port: 443
```

### 🧰 Qui applique les policies

L'objet NetworkPolicy est stocké par l'apiserver, mais c'est le **plugin réseau** (CNI) qui
le traduit en règles de filtrage sur les nœuds. Sans plugin compatible, les policies sont
acceptées et **n'ont aucun effet**.

| Moteur | NetworkPolicy standard | Au-delà (objets propres, non portables) |
|---|---|---|
| **Cilium** (eBPF) | ✅ | `CiliumNetworkPolicy` : règles HTTP, noms de domaine (`toFQDNs`) ; `CiliumClusterwideNetworkPolicy` à l'échelle du cluster |
| **Calico** | ✅ | `GlobalNetworkPolicy` : ordre, actions `Deny` / `Log`, portée cluster |
| **OVN-Kubernetes** (OpenShift) | ✅ | côté OpenShift : NetworkPolicy posées d'office dans chaque nouveau projet, via le modèle de projet |
| **AKS** | ✅ | trois moteurs : Cilium (*Azure CNI powered by Cilium*, recommandé, avec FQDN et niveau 7), Calico, Azure NPM (plus supporté sur les nœuds Linux après le 30 septembre 2028) ; Calico et NPM s'ajoutent aussi à un cluster existant |

> [!NOTE]
> **Des politiques à l'échelle du cluster, en standard ?** Le groupe SIG Network développe,
> hors du cœur de Kubernetes, la CRD **ClusterNetworkPolicy** (`policy.networking.k8s.io`,
> qui remplace AdminNetworkPolicy et BaselineAdminNetworkPolicy) : des règles posées par
> les administrateurs, au-dessus (`tier: Admin`) ou en dessous (`tier: Baseline`) des
> NetworkPolicy des équipes, avec de vraies actions `Deny`, `Accept` et `Pass`. Passée en
> **bêta** (`v1beta1`) avec la version v0.3.0 du projet (novembre 2026) ; implémentée par
> kube-network-policies, Calico (support standard depuis la v3.32) et Kube-OVN (expérimental).
> Toujours hors du cœur de Kubernetes et peu d'implémentations : à suivre de près.

### 🔁 Le même besoin ailleurs

| | NetworkPolicy | NSG Azure | Pare-feu réseau classique |
|---|---|---|---|
| S'applique à | des Pods choisis par **labels** | un sous-réseau ou une carte réseau | des interfaces, des zones |
| Exprimé en | labels, namespaces, plages d'IP | IP, plages, *service tags*, groupes de sécurité d'application | IP, ports, zones |
| Refus explicite | non (isolation + autorisations) | oui, avec priorités | oui, règles ordonnées |
| Suit le Pod qui change d'IP | oui | non | non |

> [!WARNING]
> **Un NSG ne remplace pas une NetworkPolicy.** Il filtre au niveau des nœuds du cluster :
> il ne voit ni labels ni namespaces. Avec *Azure CNI Overlay*, les Pods n'ont même pas
> d'adresse dans le VNet, et leur trafic sortant prend l'IP du nœud. Les deux se complètent :
> le NSG protège les frontières du VNet, la NetworkPolicy cloisonne l'intérieur du cluster.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Tester un flux qui doit être bloqué** : c'est la seule preuve que le moteur applique
>   bien les policies (voir la commande `nc` de l'exemple 5).
> - **Isoler en sortie casse le DNS** : toute policy `Egress` doit s'accompagner d'une
>   autorisation vers CoreDNS (UDP et TCP 53).
> - **Le piège du tiret** : `namespaceSelector` et `podSelector` dans deux éléments de liste
>   au lieu d'un donnent un OU beaucoup plus large qu'un ET (schéma ci-dessus).
> - **`ipBlock` vers des IP internes** : les IP de Pods et de Services changent, et la
>   traduction d'adresses (Service, LoadBalancer) peut se faire avant ou après le filtrage
>   selon le moteur. Réserver `ipBlock` aux adresses **hors du cluster**, et viser les Pods
>   par labels.
> - **Les Pods `hostNetwork`** partagent l'adresse du nœud : la plupart des moteurs ne
>   peuvent pas les distinguer, et leur comportement face aux policies n'est pas défini.
> - **Les Operators parlent à l'apiserver** : un Pod isolé en sortie qui doit appeler l'API
>   Kubernetes a besoin d'une règle vers l'adresse de l'apiserver, souvent hors des plages du
>   cluster (sur AKS, le plan de contrôle est géré par Azure).
> - **Identité de l'appelant** : une NetworkPolicy filtre par adresses et labels, pas par
>   identité cryptographique ; pour authentifier et chiffrer le trafic entre services, voir
>   le [service mesh](service-mesh.md).
> - **Pas de journalisation en standard** : savoir qu'un flux a été refusé dépend du moteur
>   (Hubble pour Cilium, journaux de flux de Calico ou du réseau Azure).

La NetworkPolicy n'est qu'un filtre parmi d'autres (WAF, NSG, pare-feu de sortie) :
[pare-feu-segmentation.md](../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/pare-feu-segmentation.md).

## Références

- [Network Policies (doc officielle)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Declare Network Policy (tutoriel)](https://kubernetes.io/docs/tasks/administer-cluster/declare-network-policy/)
- [Network Policy API : ClusterNetworkPolicy](https://network-policy-api.sigs.k8s.io/)
- [Cilium : Network Policy](https://docs.cilium.io/en/stable/security/policy/)
- [AKS : sécuriser le trafic avec les network policies](https://learn.microsoft.com/azure/aks/use-network-policies)
- [Azure : groupes de sécurité réseau](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
