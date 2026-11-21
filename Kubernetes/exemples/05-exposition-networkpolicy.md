---
titre: Exemple 5 — Exposer l'API en HTTPS et isoler la base
domaine: Kubernetes
tags: [kubernetes, exemple, ingress, gateway-api, tls, cert-manager, networkpolicy]
derniere_revision: 2026-11-03
---

# Exemple 5 — Exposer l'API en HTTPS et isoler la base

## Contexte

Cinquième exemple du [fil rouge](README.md). À ce stade, `catalogue-api`
([exemple 1](01-deployment-annote.md)) et `postgres` ([exemple 4](04-statefulset-postgres.md))
tournent, mais :

- l'API n'est joignable **que depuis le cluster** (Service ClusterIP) ;
- **n'importe quel Pod de n'importe quel namespace** peut ouvrir une connexion vers
  `postgres:5432`, et la base peut sortir vers Internet : par défaut, le réseau d'un
  cluster Kubernetes est entièrement ouvert.

On règle les deux : exposer l'API sur `https://catalogue.example.com` (Ingress, puis la même
chose en Gateway API), et ne laisser passer que les flux nécessaires (NetworkPolicy).

## Notes

### 🗺️ Vue d'ensemble

![Exposition HTTPS de catalogue-api et flux autorisés par les NetworkPolicy](../assets/exemple-exposition-networkpolicy.svg)

Le point d'entrée (contrôleur Ingress ou Gateway) appartient à l'**équipe plateforme** et vit
dans son propre namespace, `edge`. Son Service de type LoadBalancer reçoit l'IP publique
de l'Azure Load Balancer ; l'enregistrement DNS `catalogue.example.com` pointe vers cette IP.
L'équipe applicative, elle, n'écrit que des objets dans `boutique`.

> [!IMPORTANT]
> **Le paysage a changé en 2026.** Le contrôleur communautaire **ingress-nginx** n'est plus
> maintenu depuis mars 2026 (plus de versions ni de correctifs, y compris de sécurité ; les
> déploiements existants continuent de tourner). L'**API** Ingress, elle, reste GA et le
> projet Kubernetes n'a pas prévu de la retirer, mais elle est **figée** : le projet
> recommande la **Gateway API** à sa place. Sur AKS, le module *application routing* basé
> sur NGINX ne reçoit plus que des correctifs de sécurité critiques jusqu'en novembre 2026 ;
> son successeur est le mode Gateway API du même module (basé sur Istio, classe
> `approuting-istio`), par défaut sur les nouveaux clusters AKS Automatic depuis 1.36. On
> montre donc les deux écritures.

### 🚪 Option 1 : l'Ingress

Fichier `catalogue-api-ingress.yaml` :

```yaml
apiVersion: networking.k8s.io/v1   # seule version servie depuis 1.22 (voir l'exemple 3)
kind: Ingress
metadata:
  name: catalogue-api
  namespace: boutique                # même namespace que le Service visé (obligatoire)
  labels:
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: boutique
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod   # cert-manager crée le Certificate puis le Secret TLS
spec:
  ingressClassName: traefik          # quel contrôleur traite cet Ingress (kubectl get ingressclass) ; ici Traefik, un des contrôleurs listés par la doc Kubernetes
  tls:
    - hosts:
        - catalogue.example.com
      secretName: catalogue-api-tls  # Secret kubernetes.io/tls, dans le namespace de l'Ingress
  rules:
    - host: catalogue.example.com    # routage sur l'en-tête Host (SNI pour le TLS)
      http:
        paths:
          - path: /
            pathType: Prefix         # obligatoire en v1 ; Prefix découpe par segment : /api couvre /api/x, pas /apix
            backend:
              service:
                name: catalogue-api  # Service ClusterIP de l'exemple 1
                port:
                  name: http         # port NOMMÉ du Service (80), ou number: 80
```

Ce qui se passe après le `kubectl apply` :

1. le contrôleur dont la classe est `traefik` voit l'Ingress et ajoute la route
   `catalogue.example.com/ → Service catalogue-api` ;
2. cert-manager voit l'annotation, crée un objet **Certificate** `catalogue-api-tls`, fait
   valider le domaine par Let's Encrypt (challenge HTTP-01 ou DNS-01) et range le certificat
   dans le Secret `catalogue-api-tls` ;
3. le contrôleur charge ce Secret et termine le TLS : le trafic arrive **en HTTP clair** sur
   le port 8080 des Pods de l'API.

> [!NOTE]
> Une NetworkPolicy ne vise pas un Service par son nom : elle sélectionne des **Pods** et
> des **namespaces**. C'est pour ça que la règle plus bas autorise le namespace `edge` vers
> les Pods de l'API, sur le port de leur conteneur, et non « vers le Service ».

### 🧭 Option 2 : la même exposition en Gateway API

La Gateway API sépare les rôles en deux objets, gérés par deux équipes. Les CRD
`gateway.networking.k8s.io` ne sont pas incluses dans Kubernetes : ce sont des ressources
personnalisées, installées à part ou avec l'implémentation (Istio, Cilium, Envoy Gateway,
Traefik…).

**Côté plateforme**, fichier `edge-gateway.yaml`, dans le namespace `edge` :

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public
  namespace: edge
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod   # support Gateway API à activer dans cert-manager (config.gatewayAPI.enabled)
spec:
  gatewayClassName: istio            # implémentation installée : kubectl get gatewayclass (module AKS : approuting-istio)
  listeners:
    - name: http                     # port 80 : sert uniquement à rediriger vers HTTPS
      port: 80
      protocol: HTTP
      hostname: catalogue.example.com
      allowedRoutes:
        namespaces:
          from: Same                 # seule la route de redirection, posée par la plateforme
    - name: https-catalogue
      port: 443
      protocol: HTTPS
      hostname: catalogue.example.com
      tls:
        mode: Terminate              # TLS terminé par la Gateway
        certificateRefs:
          - name: catalogue-api-tls  # Secret dans le namespace edge (celui de la Gateway)
      allowedRoutes:
        namespaces:
          from: Selector             # qui a le droit de s'accrocher à ce listener
          selector:
            matchLabels:
              kubernetes.io/metadata.name: boutique   # label posé automatiquement sur chaque namespace
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: redirect-https
  namespace: edge
spec:
  parentRefs:
    - name: public
      sectionName: http              # s'accroche au seul listener HTTP
  hostnames:
    - catalogue.example.com
  rules:
    - filters:
        - type: RequestRedirect      # filtre standard : pas d'annotation propre au contrôleur
          requestRedirect:
            scheme: https
            statusCode: 301
```

**Côté application**, fichier `catalogue-api-httproute.yaml`, dans `boutique` :

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: catalogue-api
  namespace: boutique
  labels:
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: boutique
spec:
  parentRefs:
    - name: public                   # la Gateway de la plateforme...
      namespace: edge                # ...dans un autre namespace : autorisé par allowedRoutes
      sectionName: https-catalogue   # ...et seulement son listener HTTPS
  hostnames:
    - catalogue.example.com
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /
      backendRefs:
        - name: catalogue-api        # Service de l'exemple 1, même namespace que la route
          port: 80                   # numéro obligatoire : pas de port nommé dans un backendRef
```

| Besoin | Ingress | Gateway API |
|---|---|---|
| Qui écrit quoi | un seul objet, côté application | `Gateway` (plateforme) + `HTTPRoute` (application) |
| Choisir le contrôleur | `ingressClassName` | `gatewayClassName`, sur la Gateway |
| Certificat TLS | Secret dans le namespace de l'**application** | Secret dans le namespace de la **Gateway** |
| Redirection HTTPS, réécriture, répartition canary | annotations propres à chaque contrôleur | filtres et `backendRefs[].weight`, standard |
| Portabilité entre contrôleurs | faible dès la première annotation | bonne pour le cœur de l'API |
| Statut | GA, figée | GA depuis la v1.0 (octobre 2023), en évolution |

> [!TIP]
> `kubectl get httproute catalogue-api -n boutique -o yaml` : la section `status.parents`
> dit si la route a été **acceptée** par la Gateway (`Accepted`) et si son backend est résolu
> (`ResolvedRefs`). C'est le premier endroit où regarder quand une route ne répond pas.

### 🔒 Isoler les flux : NetworkPolicy

Quatre règles dans `boutique`, dans le fichier `boutique-networkpolicies.yaml`. Une
NetworkPolicy **n'interdit rien** elle-même : dès qu'un Pod est sélectionné par une
policy d'un type donné (Ingress ou Egress), tout ce qui n'est pas explicitement autorisé
dans ce sens est refusé, et les policies qui le sélectionnent **s'additionnent**.

```yaml
# ① Tout refuser par défaut, en entrée comme en sortie, pour tous les Pods du namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: boutique
spec:
  podSelector: {}                    # {} = tous les Pods du namespace
  policyTypes:
    - Ingress
    - Egress                         # aucune règle ingress/egress listée → rien n'est autorisé
---
# ② Autoriser la résolution DNS, sans quoi plus rien ne marche (DB_HOST=postgres est un nom)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: boutique
spec:
  podSelector: {}
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:         # namespaceSelector ET podSelector dans le MÊME élément = ET logique
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns      # label des Pods CoreDNS (AKS et la plupart des distributions)
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53                   # le Service kube-dns écoute en 53/UDP et 53/TCP
---
# ③ L'API : reçoit du point d'entrée, parle à la base
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: catalogue-api
  namespace: boutique
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: catalogue-api
      app.kubernetes.io/component: api
  policyTypes:
    - Ingress
    - Egress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: edge   # le contrôleur Ingress / la Gateway
      ports:
        - protocol: TCP
          port: http                 # port nommé du conteneur (8080)
  egress:
    - to:
        - podSelector:               # seul : Pods du MÊME namespace portant ces labels
            matchLabels:
              app.kubernetes.io/name: postgres
              app.kubernetes.io/component: database
      ports:
        - protocol: TCP
          port: 5432
---
# ④ La base : ne reçoit que de l'API, n'émet rien (hors DNS, via ②)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: postgres
  namespace: boutique
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: postgres
      app.kubernetes.io/component: database
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app.kubernetes.io/name: catalogue-api
              app.kubernetes.io/component: api
      ports:
        - protocol: TCP
          port: 5432
```

Résultat, flux par flux :

| Flux | Autorisé par | Résultat |
|---|---|---|
| `edge` → API :8080 | ③ ingress | ✅ |
| API → `postgres` :5432 | ③ egress **et** ④ ingress (il faut les deux côtés) | ✅ |
| API et base → CoreDNS :53 | ② | ✅ |
| Réponses aux connexions autorisées | implicite | ✅ |
| kubelet → probes des Pods | trafic depuis le nœud du Pod, toujours autorisé | ✅ |
| Pod du namespace `dev` → `postgres` :5432 | rien | ❌ |
| `postgres` → Internet | rien (① en egress) | ❌ |
| API → API externe (paiement…) | rien | ❌ à ajouter explicitement (`ipBlock`) |

> [!CAUTION]
> **Un tiret change tout.** Dans ②, `namespaceSelector` et `podSelector` sont dans le
> **même** élément de `to` : « Pods `kube-dns` **du** namespace `kube-system` ». Avec un tiret
> de plus devant `podSelector`, ce seraient **deux** éléments : « tout le namespace
> `kube-system` » **ou** « les Pods `kube-dns` du namespace `boutique` ». Le YAML reste valide,
> la règle devient beaucoup plus large que prévu.

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f catalogue-api-ingress.yaml -f boutique-networkpolicies.yaml
kubectl get ingress,certificate -n boutique
kubectl get networkpolicy -n boutique
curl -sI https://catalogue.example.com/healthz
```

Sortie typique :

```
NAME                                      CLASS     HOSTS                   ADDRESS        PORTS     AGE
ingress.networking.k8s.io/catalogue-api   traefik   catalogue.example.com   20.103.45.67   80, 443   3m

NAME                                            READY   SECRET              AGE
certificate.cert-manager.io/catalogue-api-tls   True    catalogue-api-tls   3m

NAME            POD-SELECTOR                                                           AGE
allow-dns       <none>                                                                 1m
catalogue-api   app.kubernetes.io/component=api,app.kubernetes.io/name=catalogue-api   1m
default-deny    <none>                                                                 1m
postgres        app.kubernetes.io/component=database,app.kubernetes.io/name=postgres   1m
```

Vérifier qu'un Pod étranger ne joint plus la base (avec la plupart des moteurs, le paquet
est jeté sans réponse : on attend un **délai dépassé** plutôt qu'un refus de connexion) :

```bash
kubectl run np-test -n dev --rm -it --restart=Never --image=busybox:1.37 -- \
  nc -zv -w 3 postgres.boutique.svc.cluster.local 5432
```

Et le test le plus parlant pour le flux autorisé : les Pods de l'API restent **Ready**,
puisque leur readiness `/ready` vérifie qu'ils joignent PostgreSQL
([exemple 1](01-deployment-annote.md)). Si l'API passe à `0/1` juste après l'`apply`, une
règle manque.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Sans moteur, aucun effet** : une NetworkPolicy est acceptée par l'apiserver même si
>   le plugin réseau ne l'applique pas, et elle ne fait alors **rien**, sans erreur. Sur AKS,
>   trois moteurs : **Cilium** (Azure CNI powered by Cilium, celui que Microsoft
>   recommande), Calico, et Azure NPM (plus supporté sur les nœuds Linux à partir du
>   30 septembre 2028). Calico et Azure NPM s'ajoutent aussi à un cluster existant
>   (`az aks update --network-policy`). Toujours tester un flux qui doit être bloqué,
>   comme ci-dessus.
> - **Oublier le DNS** : `default-deny` en egress sans `allow-dns` casse tout, y compris la
>   connexion à `postgres`, avec des erreurs de résolution trompeuses (`could not translate
>   host name`).
> - **Pas de refus explicite, pas d'ordre** : une policy ne peut qu'autoriser. Pour « tout
>   sauf X », il faut énumérer ce qui est permis. Les moteurs ajoutent leurs propres types
>   (avec Cilium sur AKS : filtrage par nom de domaine, FQDN, et règles de niveau 7), et des
>   projets tiers des politiques par défaut pour tous les namespaces, mais ces objets ne sont
>   pas portables d'un moteur à l'autre.
> - **Le namespace `edge` entier est autorisé** : tout Pod qui y tourne peut joindre l'API.
>   Pour resserrer, ajouter dans le **même** élément un `podSelector` sur les labels des Pods
>   du contrôleur.
> - **Pas de TLS entre le contrôleur et l'API** : le chiffrement s'arrête au point d'entrée.
>   Chiffrer jusqu'aux Pods relève d'un [service mesh](../../Concepts%20transverses/service-mesh.md)
>   (mTLS) ou d'un TLS porté par l'application.
> - **Annotations d'un contrôleur à l'autre** : migrer un Ingress d'ingress-nginx vers un
>   autre contrôleur, c'est réécrire toutes les annotations `nginx.ingress.kubernetes.io/*`,
>   qui n'ont pas de sens pour les autres. L'outil `ingress2gateway` convertit des Ingress en
>   ressources Gateway API, à relire ensuite.

Le certificat de `catalogue.example.com` émis et renouvelé par cert-manager (ACME) est
décrit dans [tls-pki.md](../../R%C3%A9seau%20%26%20s%C3%A9curit%C3%A9/tls-pki.md).

## Références

- Théorie : [Ingress et Gateway API](../../Concepts%20transverses/ingress-gateway-api.md), [NetworkPolicy](../../Concepts%20transverses/networkpolicy.md)
- [Ingress (doc officielle)](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Ingress NGINX Retirement: What You Need to Know](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [Gateway API (doc officielle)](https://gateway-api.sigs.k8s.io/)
- [Network Policies (doc officielle)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [cert-manager : sécuriser des ressources Ingress](https://cert-manager.io/docs/usage/ingress/)
- [cert-manager : Gateway API](https://cert-manager.io/docs/usage/gateway/)
- [AKS : Gateway API avec le module application routing](https://learn.microsoft.com/azure/aks/app-routing-gateway-api)
- [AKS : moteurs de NetworkPolicy](https://learn.microsoft.com/azure/aks/use-network-policies)
