---
titre: Service mesh (mTLS, Istio sidecar et ambient, Linkerd, quand s'en passer)
domaine: Concepts transverses
tags: [service-mesh, istio, ambient, linkerd, mtls, gateway-api, aks, kubernetes, securite]
derniere_revision: 2026-11-20
---

# Service mesh

## Contexte

L'[Ingress ou la Gateway API](ingress-gateway-api.md) gèrent le trafic qui **entre** dans le
cluster (nord-sud). Un **service mesh** s'occupe du trafic **entre** les services du cluster
(est-ouest) : il le chiffre et l'authentifie (**mTLS**), peut l'autoriser selon l'identité
de l'appelant, le router finement (nouvelles tentatives, délais, canary) et en tirer des
métriques, sans changer le code des applications.

Le fil rouge en montre le besoin : dans [l'exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md),
le TLS s'arrête au point d'entrée, et le trafic de l'API vers PostgreSQL circule en clair ;
la [NetworkPolicy](networkpolicy.md) filtre par adresses et ports, mais ne sait pas **qui**
appelle. Un mesh ajoute cette couche, au prix d'un composant de plus à exploiter.

## Notes

### 🗺️ Vue d'ensemble

![Service mesh : mode sidecar et mode ambient](assets/service-mesh-modes.svg)

Un mesh a deux parties : un **plan de données**, les proxys qui voient passer tout le
trafic, et un **plan de contrôle** (`istiod` pour Istio), qui les configure et leur délivre
leurs certificats.

### 🧩 Ce qu'apporte un mesh

| Domaine | Fonction | Couche |
|---|---|---|
| Sécurité | **mTLS** entre Pods : chiffrement et authentification des deux côtés | L4 |
| Identité | chaque workload reçoit un certificat X.509 **de courte durée** qui encode son ServiceAccount (format SPIFFE) | L4 |
| Autorisation | « A peut appeler B » (identité, namespace, plage d'adresses) | L4 |
| | « A peut faire `GET /foo` sur B avec un jeton valide » (méthode, chemin, JWT) | L7 |
| Trafic | nouvelles tentatives, délais, répartition pondérée (canary), détection des instances défaillantes | L7 |
| Observabilité | métriques L4 (connexions, octets) ; métriques et traces de requêtes en L7 | L4 / L7 |

> [!NOTE]
> Le traitement **L7** (lire chaque requête HTTP) coûte nettement plus que le **L4** (relayer
> des connexions chiffrées). Beaucoup d'équipes commencent par le seul mTLS, puis ajoutent
> le L7 là où il sert.

### 🔐 mTLS et identités (Istio)

Le mode mTLS se règle par **PeerAuthentication** :

| Mode | Le workload accepte | Usage |
|---|---|---|
| `PERMISSIVE` | mTLS **et** texte clair | migration : les clients hors mesh continuent de marcher ; c'est le mode par défaut d'une politique sans mode |
| `STRICT` | mTLS seulement | cible une fois tous les clients dans le mesh |
| `DISABLE` | texte clair | à éviter, sauf autre solution de chiffrement |

```yaml
# Namespace boutique : mTLS obligatoire une fois tous les clients dans le mesh
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: boutique
spec:
  mtls:
    mode: STRICT
---
# Seule l'identité de l'API joint la base (règle L4 : le port, pas la requête)
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: postgres
  namespace: boutique
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: postgres
  action: ALLOW
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/boutique/sa/catalogue-api"]   # identité = ServiceAccount
      to:
        - operation:
            ports: ["5432"]
```

La NetworkPolicy de l'exemple 5 reste utile : elle filtre au niveau du réseau, même pour un
Pod hors du mesh ; l'AuthorizationPolicy vérifie l'**identité cryptographique** de
l'appelant. Les deux se complètent.

### ⚖️ Istio : sidecar ou ambient ?

Istio propose deux **modes de plan de données**, au choix par namespace ou par workload :

- **sidecar** : un proxy Envoy injecté dans **chaque Pod**, qui traite L4 et L7 ;
- **ambient** : un proxy **par nœud**, le **ztunnel** (L4 seulement, écrit en Rust), et, en
  option, un **waypoint** (Envoy, par namespace) pour les fonctions L7. GA depuis Istio 1.24.

| | Sidecar | Ambient |
|---|---|---|
| Ajouter un workload au mesh | label sur le namespace **et redémarrage** des Pods | label `istio.io/dataplane-mode: ambient` sur le namespace, **sans redémarrage** |
| Adoption progressive | tout ou rien : le sidecar est là ou pas | L4 toujours actif, L7 ajouté par configuration |
| Ressources | dimensionnées pour le pire cas de chaque Pod | un waypoint partagé, mis à l'échelle comme un Deployment |
| Latence moyenne (p90/p99, mesures du projet) | 0,63 à 0,88 ms | 0,16 à 0,20 ms (ztunnel seul), 0,40 à 0,50 ms avec waypoint |
| Jobs | compliqué par la durée de vie du sidecar | transparent |
| Sécurité | chaque workload a ses propres clés | chaque ztunnel n'a que les clés des workloads de son nœud ; un Pod compromis n'accède pas aux clés du mesh |
| `EnvoyFilter` | ✅ | ❌ (extensions WebAssembly sur le waypoint) |
| Support | stable, y compris multi-cluster | stable en mono-cluster |

> [!TIP]
> **Sidecars natifs** : depuis Istio 1.27, le sidecar est injecté par défaut comme un
> [sidecar natif Kubernetes](../Kubernetes/pods.md) (init container `restartPolicy: Always`),
> ce qui règle l'ordre de démarrage et d'arrêt, notamment pour les Jobs.

### 🪶 Linkerd

Linkerd suit le modèle sidecar avec des **micro-proxys** légers, écrits en Rust et dédiés au
mesh. Il active le **mTLS automatiquement** pour tout le trafic TCP entre Pods du mesh,
sans configuration. L'injection se demande par l'annotation `linkerd.io/inject: enabled`
sur un namespace ou un Pod. Pour le routage, Linkerd s'appuie sur les types de la Gateway
API (`HTTPRoute`…).

### 🧭 La Gateway API pour le mesh (GAMMA)

L'initiative **GAMMA** réutilise la Gateway API pour le trafic est-ouest : une `HTTPRoute`
dont le `parentRefs` désigne un **Service** (et non une Gateway) s'applique au trafic qui
vise ce Service à l'intérieur du mesh. Le même objet sert alors à l'entrée du cluster et
entre services, et une configuration écrite pour un mesh passe plus facilement à un autre.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: catalogue-api-canary
  namespace: boutique
spec:
  parentRefs:
    - group: core                    # groupe des objets Kubernetes de base
      kind: Service                  # le Service lui-même : trafic interne au mesh
      name: catalogue-api
      port: 80
  rules:
    - backendRefs:
        - name: catalogue-api        # version stable
          port: 80
          weight: 90
        - name: catalogue-api-v2     # Service de la nouvelle version
          port: 80
          weight: 10
```

### ☁️ Sur AKS

AKS propose un **module Istio** géré (*Istio-based service mesh add-on*), supporté par
Microsoft :

| Point | Détail |
|---|---|
| Mode | **sidecar** seulement : le mode ambient n'est pas encore supporté (sur la feuille de route) |
| Multi-cluster | pas encore supporté |
| Montée de version mineure | par **révision canary** : la nouvelle révision du plan de contrôle tourne à côté de l'ancienne, on y bascule les workloads, puis on termine |
| Montées automatiques | **non** : une révision trop ancienne peut bloquer la montée automatique du cluster |
| `EnvoyFilter` | permis, mais les problèmes qu'ils causent sont hors du support |

Le module *application routing* en mode Gateway API utilise lui aussi un plan de contrôle
Istio, mais **seulement pour l'entrée** du cluster, sans sidecars
([ingress-gateway-api.md](ingress-gateway-api.md)).

### 🤔 Quand s'en passer

| Besoin | Sans mesh |
|---|---|
| cloisonner le réseau entre Pods | [NetworkPolicy](networkpolicy.md) |
| chiffrer un seul flux (API → base) | TLS porté par l'application et la base |
| nouvelles tentatives, délais | bibliothèques clientes, ou la Gateway pour l'entrée |
| canary sur le trafic entrant | Gateway API (`backendRefs[].weight`) |
| traces et métriques | instrumentation OpenTelemetry, ou un agent comme [Dynatrace](../Kubernetes/dynatrace.md) |

Un mesh se justifie quand il faut **à la fois** chiffrer et authentifier tout le trafic
interne (exigence de conformité, *zero trust*) et piloter finement le trafic entre de
nombreux services. Pour une poignée de services, son coût d'exploitation (montées de
version, ressources, nouveau domaine de pannes) dépasse souvent son apport.

### ⚠️ Points de vigilance

> [!WARNING]
> - **`PERMISSIVE` n'est pas une protection** : tant qu'un workload accepte le texte clair,
>   un client hors mesh le joint sans chiffrement. Viser `STRICT` une fois la migration finie.
> - **`STRICT` casse les clients hors mesh** : un scraper Prometheus, un Job ou un outil
>   d'un autre namespace qui n'est pas dans le mesh ne joint plus le service.
> - **Le sidecar se paie partout** : CPU et mémoire réservés dans chaque Pod, et un
>   redémarrage de tous les Pods pour l'ajouter ou le mettre à jour.
> - **Le mesh est un composant critique** : une erreur de configuration ou une montée de
>   version ratée touche tous les services à la fois. Monter par révisions (canary) et
>   suivre les versions supportées.
> - **Deux meshs ou deux API ne se mélangent pas** : choisir un mesh, et une façon de le
>   configurer (API propres ou Gateway API), et s'y tenir.

## Références

- [Istio : sidecar ou ambient ?](https://istio.io/latest/docs/overview/dataplane-modes/)
- [Istio : mode ambient](https://istio.io/latest/docs/ambient/overview/)
- [Istio : sécurité (mTLS, PeerAuthentication, AuthorizationPolicy)](https://istio.io/latest/docs/concepts/security/)
- [Istio 1.24 : ambient en GA](https://istio.io/latest/news/releases/1.24.x/announcing-1.24/)
- [Linkerd : mTLS automatique](https://linkerd.io/2-edge/features/automatic-mtls/)
- [Gateway API : GAMMA, la Gateway API pour le mesh](https://gateway-api.sigs.k8s.io/docs/mesh/)
- [AKS : module Istio](https://learn.microsoft.com/azure/aks/istio-about)
- [AKS : montée de version du module Istio](https://learn.microsoft.com/azure/aks/istio-upgrade)
