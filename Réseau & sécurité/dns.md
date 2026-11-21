---
titre: DNS (résolution, enregistrements, TTL, DNS dans Kubernetes et Azure)
domaine: Réseau & sécurité
tags: [dns, coredns, ttl, enregistrements, kubernetes, aks, azure-dns, private-dns, ndots]
derniere_revision: 2026-11-21
---

# DNS

## Contexte

Le DNS traduit des **noms** en **adresses** (et en d'autres informations). Tout le fil
rouge en dépend : l'API joint sa base par le nom `postgres`
([exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md) : sans la règle DNS,
plus rien ne marche), le coffre Key Vault se joint par un nom public qui doit donner une
adresse **privée** ([réseau Azure](../Azure/reseau.md)), et les clients trouvent
`catalogue.example.com`.

Cette note couvre les notions communes (zones, enregistrements, TTL, résolution), puis le
DNS **dans** Kubernetes et **dans** Azure.

## Notes

### 🗺️ Vue d'ensemble

![Résolution DNS depuis un Pod du fil rouge](assets/dns-resolution.svg)

### 🧱 Zones et enregistrements

| Notion | Sens | Exemple |
|---|---|---|
| **zone** | un domaine géré à un endroit (par exemple chez Azure DNS) | `example.com` |
| **nom relatif / complet (FQDN)** | relatif à la zone, ou avec la zone | `www` / `www.example.com` |
| **apex** | la racine de la zone, noté `@` | `example.com` lui-même |
| **enregistrement** | un nom, un type, une valeur, un TTL | `catalogue  A  20.43.12.7` |
| **jeu d'enregistrements** (*record set*) | tous les enregistrements d'un même nom et d'un même type | deux `A` pour `www` |

| Type | Contient |
|---|---|
| `A` / `AAAA` | une adresse IPv4 / IPv6 |
| `CNAME` | un **autre nom** (alias) à résoudre à la place |
| `MX` | le serveur de messagerie du domaine |
| `NS` | les serveurs de noms de la zone (ou d'une sous-zone déléguée) |
| `SOA` | les paramètres de la zone ; un seul, à l'apex |
| `SRV` | un service : priorité, poids, **port** et cible (`_service._proto.nom`) |
| `TXT` | du texte (vérifications de domaine, SPF…) |
| `CAA` | les autorités de certification autorisées à émettre pour le domaine |

| Règle | Conséquence |
|---|---|
| un `CNAME` ne coexiste avec **aucun** autre jeu du même nom | pas de `CNAME` et de `A` sur `www` à la fois |
| l'apex porte déjà `NS` et `SOA` | **pas de `CNAME` à l'apex** : Azure DNS propose à la place des **enregistrements alias**, qui pointent vers une ressource Azure (IP publique…) |
| `SOA` et `CNAME` | un seul enregistrement par jeu |

### ⏱️ Le TTL et les caches

Le **TTL** (*time to live*) dit combien de temps un client garde une réponse en cache
avant de redemander. Sur Azure DNS, il se règle **par jeu d'enregistrements** (de 1 seconde
à 68 ans) ; l'exemple de la doc utilise 3 600 s, une heure.

| Phase | Délai |
|---|---|
| un enregistrement nouveau ou modifié apparaît sur les serveurs d'Azure DNS | moins de 60 secondes |
| les clients et résolveurs qui avaient la **réponse en cache** la voient changer | à l'expiration du **TTL** de l'ancienne réponse |

> [!TIP]
> **Avant une bascule** (changer l'adresse de `catalogue.example.com`), baisser le TTL
> quelques heures à l'avance (par exemple à 60 s), basculer, puis le remonter. Sinon, des
> clients garderont l'ancienne adresse jusqu'à une heure.

### ☸️ Le DNS dans Kubernetes

Le DNS du cluster (CoreDNS) donne un nom à chaque **Service** :

| Objet | Nom | Résout en |
|---|---|---|
| Service normal | `postgres.boutique.svc.cluster.local` | `A`/`AAAA` : la **ClusterIP** |
| Service *headless* (`clusterIP: None`) | même forme | les adresses de **tous les Pods** sélectionnés |
| port nommé d'un Service | `_http._tcp.catalogue-api.boutique.svc.cluster.local` | `SRV` : port et nom |

Le kubelet écrit le `/etc/resolv.conf` de chaque Pod :

```text
nameserver 10.0.0.10                    # le Service DNS du cluster
search boutique.svc.cluster.local svc.cluster.local cluster.local
options ndots:5
```

| Mécanisme | Effet |
|---|---|
| **search** | un nom court est complété : `postgres` → `postgres.boutique.svc.cluster.local` |
| autre namespace | `data.prod` (le namespace dans le nom) ; `data` seul ne cherche que dans le namespace du Pod |
| **ndots:5** | un nom avec **moins de 5 points** essaie d'abord **chaque** domaine de recherche, puis le nom tel quel ; avec 5 points ou plus, le nom tel quel d'abord |

Conséquence de `ndots:5` : `kv-boutique.vault.azure.net` (3 points) part d'abord en trois
requêtes inutiles (`…boutique.svc.cluster.local`, `…svc.cluster.local`,
`…cluster.local`), trois `NXDOMAIN`, avant la bonne. Pour une application qui résout
beaucoup de noms externes, `dnsConfig` permet d'abaisser `ndots` :

```yaml
spec:
  dnsConfig:
    options:
      - name: ndots
        value: "2"              # les noms à 2 points ou plus partent tels quels d'abord
```

| `dnsPolicy` | Le Pod utilise |
|---|---|
| `ClusterFirst` (défaut) | le DNS du cluster ; ce qui n'est pas du domaine du cluster part en amont |
| `Default` | la configuration DNS du **nœud** |
| `ClusterFirstWithHostNet` | le DNS du cluster pour un Pod en `hostNetwork` (sinon il retombe sur `Default`) |
| `None` | uniquement ce que fixe `dnsConfig` |

**Sur AKS** : CoreDNS tourne dans `kube-system` ; on le personnalise par la ConfigMap
`coredns-custom` (clés en `.server` ou `.override`), pas en modifiant sa configuration
principale, gérée par AKS. **LocalDNS** ajoute un cache DNS sur chaque nœud (un service
`systemd`) : il envoie `cluster.local` à CoreDNS et le reste en amont, avec moins de
pression sur la table conntrack. Préconfiguré sur AKS Automatic, il devient le mode
`Preferred` par défaut sur AKS Standard à partir de Kubernetes 1.37. Hors AKS, le même
principe s'appelle **NodeLocal DNSCache**.

### ☁️ Le DNS dans Azure

| Service | Pour |
|---|---|
| **Azure DNS** (zones publiques) | héberger `example.com` sur les serveurs de noms d'Azure, avec le contrôle d'accès d'Azure |
| **zones DNS privées** | des noms dans un ou plusieurs VNet **liés** à la zone ; partagées entre VNet |
| **Private Resolver** | relier les noms d'Azure et ceux du réseau sur site, sans VM DNS (points d'entrée et de sortie, règles de transfert) |
| **enregistrements alias** | pointer un nom (même l'apex) vers une ressource Azure ; suit ses changements d'adresse |

Pour un endpoint privé, le nom public garde sa chaîne **CNAME** vers
`…privatelink.<service>…`, résoluble depuis n'importe où ; c'est la **zone privée liée au
VNet** qui donne l'adresse privée de l'intérieur ([réseau Azure](../Azure/reseau.md)).

### 🔧 Dépanner

```bash
# Un Pod d'outils DNS (exemple de la doc Kubernetes)
kubectl apply -f https://k8s.io/examples/admin/dns/dnsutils.yaml
kubectl exec -it dnsutils -- nslookup kubernetes.default          # le DNS du cluster répond-il ?
kubectl exec -it dnsutils -- cat /etc/resolv.conf                 # search, ndots, nameserver
kubectl exec -it dnsutils -- nslookup postgres.boutique            # un Service d'un autre namespace
kubectl logs -n kube-system -l k8s-app=kube-dns                    # journaux de CoreDNS
```

| Symptôme | Piste |
|---|---|
| tout échoue, même `kubernetes.default` | NetworkPolicy qui bloque le DNS (UDP **et** TCP 53), CoreDNS en panne |
| le nom court échoue, le nom complet marche | mauvais namespace, ou `search` modifié par `dnsPolicy`/`dnsConfig` |
| un nom Azure donne l'IP **publique** | zone privée non liée au VNet, ou mauvais nom de zone |
| l'ancienne adresse persiste | cache et TTL |

### ⚠️ Points de vigilance

> [!WARNING]
> - **Le DNS passe aussi en TCP** : une NetworkPolicy ou un pare-feu qui n'ouvre que UDP 53
>   casse les réponses tronquées, renvoyées en TCP.
> - **`ndots:5` et les noms externes** : chaque nom externe à peu de points multiplie les
>   requêtes ; à surveiller pour une application très bavarde.
> - **TTL longs avant une migration** : les clients gardent l'ancienne adresse.
> - **`CNAME` à l'apex** : impossible ; utiliser un alias (Azure) ou un `A`.
> - **Le DNS du cluster est critique** : sa panne coupe tout. Plusieurs réplicas, et un
>   cache par nœud (LocalDNS, NodeLocal DNSCache).
> - **Résolution d'un nom privé depuis le réseau sur site** : elle demande un transfert
>   DNS (Private Resolver), pas seulement la zone privée.

## Références

- [Azure DNS : zones et enregistrements (types, TTL, CNAME, apex)](https://learn.microsoft.com/azure/dns/dns-zones-records)
- [Azure DNS : enregistrements alias](https://learn.microsoft.com/azure/dns/dns-alias)
- [Azure DNS : FAQ (délai de propagation)](https://learn.microsoft.com/azure/dns/dns-faq)
- [Azure : zones DNS privées](https://learn.microsoft.com/azure/dns/private-dns-overview)
- [Azure : DNS Private Resolver](https://learn.microsoft.com/azure/dns/dns-private-resolver-overview)
- [Kubernetes : DNS des Services et des Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Kubernetes : dépanner la résolution DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)
- [Kubernetes : NodeLocal DNSCache](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)
- [AKS : DNS, CoreDNS et LocalDNS](https://learn.microsoft.com/azure/aks/dns-concepts)
- [AKS : personnaliser CoreDNS](https://learn.microsoft.com/azure/aks/coredns-custom)
- [Page de manuel resolv.conf (ndots)](https://man7.org/linux/man-pages/man5/resolv.conf.5.html)
