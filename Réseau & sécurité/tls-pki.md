---
titre: TLS et PKI (certificats, chaînes, ACME, cert-manager, mTLS)
domaine: Réseau & sécurité
tags: [tls, pki, certificat, acme, lets-encrypt, cert-manager, mtls, chaine-de-confiance, renouvellement]
derniere_revision: 2026-11-21
---

# TLS et PKI

## Contexte

TLS chiffre une connexion et prouve au client qu'il parle bien au serveur attendu, grâce à
un **certificat** signé par une **autorité de certification** (CA) en qui le client a
confiance. L'ensemble des autorités, certificats et règles de confiance forme une **PKI**
(infrastructure à clés publiques).

Pour le fil rouge, deux cas : le certificat **public** de `catalogue.example.com`, présenté
par la Gateway ([exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md)), et le
**mTLS** entre services, où chaque côté présente un certificat issu d'une PKI **privée**
([service mesh](../Concepts%20transverses/service-mesh.md)). Avec des certificats de plus
en plus courts, tout repose sur le **renouvellement automatique**.

## Notes

### 🗺️ Vue d'ensemble

![TLS et PKI pour catalogue.example.com](assets/tls-pki.svg)

### 🔗 La chaîne de confiance

| Maillon | Rôle |
|---|---|
| **autorité racine** | dans le **magasin de confiance** du client (navigateur, système) ; chez Let's Encrypt, sa clé est gardée hors ligne |
| **autorité intermédiaire** | signée par la racine ; c'est elle qui signe les certificats des abonnés |
| **certificat du serveur** (*end-entity*) | les noms couverts (`dnsNames`, SAN), la clé publique, la période de validité, la signature de l'intermédiaire |

Le serveur envoie son certificat **avec la chaîne** d'intermédiaires ; le client remonte
jusqu'à une racine qu'il connaît. Un client ACME reçoit d'ailleurs le certificat émis
« comme partie d'une chaîne » qui inclut un ou plusieurs intermédiaires.

> [!IMPORTANT]
> **Le magasin de confiance d'une application ne contient que des CA qu'on contrôle.** Pour
> authentifier des clients ou des pairs (mTLS), ne jamais y mettre une CA **publique** comme
> Let's Encrypt : n'importe qui ayant obtenu un certificat de cette CA serait accepté.

### 📅 Des certificats de plus en plus courts

Les règles du **CA/Browser Forum** fixent la durée maximale des certificats publics :

| Émis | Durée maximale |
|---|---|
| avant le 15 mars 2026 | 398 jours |
| du 15 mars 2026 au 14 mars 2027 | **200 jours** |
| du 15 mars 2027 au 14 mars 2029 | 100 jours |
| à partir du 15 mars 2029 | 47 jours |

Let's Encrypt délivre des certificats de **90 jours** (ou de **6 jours**, sur option), sans
exception. Il recommande de renouveler un certificat de 90 jours tous les 60 jours, de
suivre les indications **ARI** (*ACME Renewal Information*) du serveur, et à défaut de
renouveler quand il reste un **tiers** de la durée. Il n'envoie plus de courriels
d'expiration : la surveillance est à faire soi-même.

### 🤖 ACME : prouver qu'on contrôle le domaine

Le protocole **ACME** automatise l'émission : le client commande un certificat, l'autorité
lui pose un **défi**, puis signe.

| Défi | Preuve | Jokers (`*.example.com`) | Contrainte |
|---|---|---|---|
| **HTTP-01** | un fichier servi sur `http://<domaine>/.well-known/acme-challenge/…` | ❌ | port **80** seulement |
| **DNS-01** | un enregistrement `TXT` dans la zone | ✅ | une API sur le fournisseur DNS ; plus complexe à configurer |
| **TLS-ALPN-01** | une réponse TLS particulière sur le port 443 | ❌ | si le port 80 est indisponible |

### ☸️ cert-manager dans le cluster

**cert-manager** (v1.21) gère certificats et renouvellements comme des objets Kubernetes :

| Objet | Rôle |
|---|---|
| `Issuer` | une autorité **d'un namespace** (ACME, CA privée…) ; on ne peut pas l'utiliser depuis un autre namespace |
| `ClusterIssuer` | la même chose, pour **tout le cluster** |
| `Certificate` | le certificat voulu : noms, durée, renouvellement, Secret de destination |
| Secret `kubernetes.io/tls` | `tls.crt` (certificat et chaîne) et `tls.key` (clé privée), lus par la Gateway |

```yaml
# Une seule autorité pour le cluster : Let's Encrypt, défi HTTP-01 par la Gateway
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    privateKeySecretRef:
      name: letsencrypt-compte          # clé du compte ACME
    solvers:
      - http01:
          gatewayHTTPRoute:
            parentRefs:
              - name: passerelle        # la Gateway de l'exemple 5
                namespace: edge
                kind: Gateway
---
# La Gateway annotée : cert-manager crée le Certificate et le Secret du listener HTTPS
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: passerelle
  namespace: edge
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt
spec:
  gatewayClassName: approuting-istio
  listeners:
    - name: http                      # port 80 : nécessaire au défi HTTP-01
      protocol: HTTP
      port: 80
      allowedRoutes:
        namespaces:
          from: All                   # la route temporaire du défi est créée ailleurs
    - name: https
      hostname: catalogue.example.com
      port: 443
      protocol: HTTPS
      tls:
        mode: Terminate
        certificateRefs:
          - name: catalogue-example-com-tls   # Secret créé et renouvelé par cert-manager
```

| Renouvellement | Comportement de cert-manager |
|---|---|
| quand | par défaut aux **2/3** de la durée du certificat |
| réglage | `renewBefore` (durée) ou `renewBeforePercentage` |
| durée par défaut | 90 jours (`spec.duration`), si l'autorité ne l'impose pas |
| contraintes | `duration` > `renewBefore` ; un `renewBefore` trop proche de la durée fait **renouveler en boucle** |
| fenêtres | `spec.renewal` peut limiter le renouvellement à des créneaux, ou le désactiver |

> [!NOTE]
> La prise en charge de la Gateway API par cert-manager s'active à l'installation
> (`config.gatewayAPI.enabled=true` dans le chart Helm).

### 🔐 mTLS et PKI privée

En **mTLS**, le client présente **aussi** un certificat, que le serveur vérifie : chaque
côté prouve son identité. C'est ce que fait un service mesh entre Pods, avec des certificats
de courte durée émis par son propre plan de contrôle
([service mesh](../Concepts%20transverses/service-mesh.md)).

Pour une PKI privée gérée à la main (une CA interne pour des services hors mesh) :

| Règle | Pourquoi |
|---|---|
| distribuer la CA **à part**, dans un Secret ou une ConfigMap distincte (trust-manager peut la répandre dans les namespaces) | le client ne doit pas lire le Secret du serveur, qui contient sa clé privée |
| ne pas monter le Secret du serveur pour lire son `ca.crt` | même raison, et la rotation de la CA demande d'avoir l'ancienne **et** la nouvelle CA en confiance pendant la bascule |
| ne pas compter sur `ca.crt` | cert-manager n'y met qu'une **meilleure estimation** de la CA émettrice ; l'émetteur ACME n'en écrit pas |
| protéger les Secrets TLS par RBAC | seuls les Pods qui servent le certificat doivent lire la clé |

### ⚠️ Points de vigilance

> [!WARNING]
> - **Renouvellement manuel** : avec 200 jours aujourd'hui et 47 jours en 2029, un
>   certificat renouvelé à la main finira par expirer en production. Automatiser (ACME,
>   cert-manager), puis **surveiller** la date d'expiration.
> - **HTTP-01 et port 80** : le défi se fait seulement sur le port 80, et cert-manager a
>   besoin d'un listener HTTP sur la Gateway ; sans port 80, DNS-01 ou TLS-ALPN-01.
> - **Jokers** : seulement avec DNS-01 ; et un certificat joker partagé partout étend la
>   portée d'une fuite de clé.
> - **Terminaison TLS** : derrière la Gateway, le trafic est en clair jusqu'au Pod, sauf
>   rechiffrement ou mTLS ([load balancing](load-balancing.md)).
> - **CA publique comme magasin de confiance d'une application** : à proscrire.

## Références

- [CA/Browser Forum : exigences de base (durées de validité)](https://github.com/cabforum/servercert/blob/main/docs/BR.md)
- [Let's Encrypt : FAQ (durée de vie)](https://letsencrypt.org/docs/faq/)
- [Let's Encrypt : types de défis](https://letsencrypt.org/docs/challenge-types/)
- [Let's Encrypt : chaînes de confiance](https://letsencrypt.org/certificates/)
- [Let's Encrypt : guide d'intégration (ARI, renouvellement)](https://letsencrypt.org/docs/integration-guide/)
- [cert-manager : Issuer et ClusterIssuer](https://cert-manager.io/docs/concepts/issuer/)
- [cert-manager : Certificate et renouvellement](https://cert-manager.io/docs/usage/certificate/)
- [cert-manager : Gateway API](https://cert-manager.io/docs/usage/gateway/)
- [cert-manager : faire confiance aux certificats](https://cert-manager.io/docs/trust/)
- [cert-manager : FAQ (ca.crt)](https://cert-manager.io/docs/faq/)
