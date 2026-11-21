---
titre: Ingress et Gateway API (trafic entrant HTTP)
domaine: Concepts transverses
tags: [ingress, gateway-api, kubernetes, openshift, aks, reseau, tls]
derniere_revision: 2026-11-20
---

# Ingress et Gateway API (trafic entrant HTTP)

## Contexte

Faire entrer du trafic **externe** (dit *nord-sud*) jusqu'aux Pods d'un cluster. Un Service
`LoadBalancer` le fait au niveau 4 (TCP), mais coûte une IP publique par Service et ne
comprend rien à HTTP. Pour partager **une** IP entre plusieurs applications et router selon
l'**hôte** et le **chemin**, il faut un point d'entrée de niveau 7. Kubernetes en propose
deux API : **Ingress**, historique et figée, et **Gateway API**, qui la remplace. OpenShift a
en plus ses **Routes**, et Azure ses propres passerelles.

Exemple concret, appliqué au fil rouge : [exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md).

## Notes

### 🚪 Trois façons d'exposer une application

| | Service `LoadBalancer` | Ingress | Gateway API |
|---|---|---|---|
| Niveau | 4 (TCP/UDP) | 7 (HTTP/HTTPS) | 7, et 4 (TLSRoute, TCPRoute, UDPRoute) |
| IP publique | une par Service | une, partagée | une par Gateway, partagée |
| Routage | aucun | hôte + chemin | hôte, chemin, en-têtes, paramètres, méthode |
| TLS | dans l'application | terminé par le contrôleur | terminé par la Gateway, ou relayé (passthrough) |
| Fonctions avancées | — | annotations propres au contrôleur | champs standard (filtres, poids) |
| Statut de l'API | GA | GA, **figée** | GA (v1.0 en octobre 2023 ; v1.5 en février 2026, v1.6 en juin 2026) |

![Ingress, un objet ; Gateway API, un objet par rôle](assets/ingress-vs-gateway-api.svg)

### 📄 Ingress

Un objet `networking.k8s.io/v1` par application, qui ne fait **rien** seul : il faut un
**contrôleur Ingress** (un proxy qui tourne dans le cluster) pour le lire et configurer le
routage.

| Élément | Rôle |
|---|---|
| `ingressClassName` | quel contrôleur traite cet Ingress (objet `IngressClass`) ; sans lui, la classe marquée `ingressclass.kubernetes.io/is-default-class: "true"` |
| `rules[].host` | hôte HTTP (et nom SNI pour le TLS) ; jokers `*.example.com` acceptés |
| `rules[].http.paths[]` | chemin + `pathType` + backend (`service.name` et `service.port`) |
| `tls[]` | hôtes couverts et Secret `kubernetes.io/tls`, dans le **namespace de l'Ingress** |
| `defaultBackend` | où envoyer ce qui ne correspond à aucune règle |

Le `pathType` décide de ce qui correspond :

| `pathType` | `path` | Correspond à | Ne correspond pas à |
|---|---|---|---|
| `Exact` | `/api` | `/api` | `/api/`, `/api/v1` |
| `Prefix` | `/api` | `/api`, `/api/`, `/api/v1` | `/apiv1` (découpage par **segment** de chemin) |
| `ImplementationSpecific` | selon le contrôleur | expressions régulières chez certains | — non portable |

Si plusieurs chemins correspondent, le plus **long** l'emporte, et `Exact` passe devant
`Prefix` à longueur égale.

> [!IMPORTANT]
> **L'API Ingress est figée** : plus aucune fonction n'y est ajoutée. Tout ce qui dépasse
> hôte + chemin + TLS (redirection HTTPS, réécriture d'URL, canary, timeouts, CORS) passe
> par des **annotations** propres à chaque contrôleur (`nginx.ingress.kubernetes.io/*`,
> `traefik.ingress.kubernetes.io/*`…). Changer de contrôleur, c'est réécrire ces annotations.

### 🧭 Gateway API

Un ensemble de CRD (`gateway.networking.k8s.io`), **installées à part** (souvent avec
l'implémentation), qui découpent le point d'entrée par **rôle** :

| Ressource | Portée | Écrite par | Contient |
|---|---|---|---|
| `GatewayClass` | cluster | fournisseur d'infrastructure | quelle implémentation (`controllerName`) |
| `Gateway` | namespace | équipe plateforme | listeners (port, protocole, hôte, certificat), `allowedRoutes` |
| `HTTPRoute` | namespace | équipe applicative | `parentRefs` (quelle Gateway), règles, filtres, `backendRefs` |
| `GRPCRoute` | namespace | équipe applicative | routage gRPC par service et méthode (GA depuis v1.1) |
| `TLSRoute` | namespace | équipe applicative | routage TLS par nom SNI, sans déchiffrer (Standard depuis v1.5) |
| `TCPRoute`, `UDPRoute` | namespace | équipe applicative | trafic TCP ou UDP brut, par protocole et port (Standard et `v1` depuis v1.6) |
| `ReferenceGrant` | namespace | propriétaire de la cible | autorise une référence **depuis un autre namespace** (route vers un Service, Gateway vers un Secret) |

**Le rattachement est à double consentement** : la route désigne la Gateway (`parentRefs`),
**et** la Gateway doit l'accepter (`allowedRoutes` : `Same` par défaut, `All`, ou un
sélecteur de namespaces). Aucune équipe ne peut se brancher seule sur l'entrée d'une autre.

Ce qu'une HTTPRoute sait faire **sans annotation** :

| Besoin | Champ standard |
|---|---|
| router selon en-tête, paramètre, méthode | `matches[].headers`, `.queryParams`, `.method` |
| redirection HTTP → HTTPS | filtre `RequestRedirect` (`scheme: https`) |
| réécriture de chemin ou d'hôte | filtre `URLRewrite` |
| ajouter, retirer des en-têtes | filtres `RequestHeaderModifier`, `ResponseHeaderModifier` |
| canary 90 / 10 | deux `backendRefs` avec `weight: 90` et `weight: 10` |
| dupliquer le trafic vers une version de test | filtre `RequestMirror` |

> [!TIP]
> Tout est dans le **statut**. `kubectl get gateway` montre `PROGRAMMED` (la Gateway a une
> adresse et est configurée) ; `kubectl describe httproute` montre, pour chaque parent,
> `Accepted` (rattachement accepté) et `ResolvedRefs` (backends trouvés). Une route qui ne
> répond pas a presque toujours une de ces conditions à `False`, avec la raison
> (`NotAllowedByListeners`, `BackendNotFound`, `RefNotPermitted`…).

> [!NOTE]
> **Deux canaux** : le canal **Standard** ne contient que des ressources et champs stables ;
> le canal **Experimental** ajoute ce qui est encore en test. Depuis v1.5, le projet sort
> au rythme d'un *release train* : ce qui est prêt à la date de gel part, le reste attend.
> Depuis v1.6, les **nouvelles** ressources expérimentales vivent dans un groupe d'API à part,
> `gateway.networking.x-k8s.io`, avec un préfixe `X` (`XBackend`, `XMesh`) : elles changent
> de groupe et perdent le `X` en passant au canal Standard.

### 🔁 Les équivalences

| Besoin | Ingress | Gateway API | OpenShift Route |
|---|---|---|---|
| choisir le proxy | `ingressClassName` | `gatewayClassName` (sur la Gateway) | `router` par défaut, ou *sharding* par labels |
| hôte | `rules[].host` | `listeners[].hostname` + `hostnames` de la route | `spec.host` |
| chemin | `paths[].path` + `pathType` | `matches[].path` (`Exact`, `PathPrefix` ; `RegularExpression` selon l'implémentation) | `spec.path` |
| TLS terminé au proxy | `tls[].secretName` | listener `HTTPS`, `tls.mode: Terminate` | `tls.termination: edge` |
| TLS relayé jusqu'au Pod | annotation | listener `TLS`, `mode: Passthrough` + `TLSRoute` | `tls.termination: passthrough` |
| TLS déchiffré puis rechiffré vers le Pod | annotation | `BackendTLSPolicy` | `tls.termination: reencrypt` |
| canary | annotation | `backendRefs[].weight` | `alternateBackends` avec poids |

> [!NOTE]
> **OpenShift** convertit automatiquement chaque Ingress en Route : un manifeste Ingress
> standard fonctionne sur OpenShift sans modification ([OpenShift](../OpenShift/README.md)).

### 🧰 Choisir une implémentation (fin 2026)

| Implémentation | Ingress | Gateway API | Remarque |
|---|---|---|---|
| ingress-nginx (communautaire) | ✅ | — | **retiré en mars 2026** : plus de correctifs, y compris de sécurité |
| Traefik, Kong | ✅ | ✅ | contrôleurs indépendants maintenus |
| Envoy Gateway, Istio, Cilium | selon le projet | ✅ | proxys Envoy ; Istio et Cilium ajoutent mesh et politiques réseau |
| AKS *application routing* | ✅ (NGINX géré) | ✅ (mode Istio, classe `approuting-istio`) | NGINX géré : correctifs de sécurité critiques seulement jusqu'en novembre 2026 ; le mode Gateway API est son successeur, par défaut sur les nouveaux clusters AKS Automatic depuis 1.36 |
| Application Gateway for Containers (Azure) | ✅ | ✅ | équilibreur géré par Azure, hors des nœuds du cluster |

### ⚠️ Points de vigilance

> [!WARNING]
> - **Deux contrôleurs, une seule classe** : un Ingress sans `ingressClassName`, dans un
>   cluster sans classe par défaut, peut être ignoré par tous les contrôleurs, ou pris par
>   plusieurs. Toujours écrire la classe.
> - **Annotation `kubernetes.io/ingress.class`** : ancienne façon de choisir le contrôleur,
>   dépréciée au profit du champ `ingressClassName`. Encore présente dans de vieux charts.
> - **Secret TLS au mauvais endroit** : l'Ingress ne lit que les Secrets de **son**
>   namespace ; la Gateway ne lit que ceux du **sien**, sauf `ReferenceGrant`.
> - **Versions des CRD Gateway API** : elles sont partagées par tout le cluster. Deux
>   implémentations qui installent chacune leur version, ou un passage du canal
>   Experimental au canal Standard, peuvent rendre des routes existantes illisibles. Une
>   seule équipe doit gérer leur installation.
> - **L'IP du client** : derrière un LoadBalancer, le proxy voit l'IP du nœud si
>   `externalTrafficPolicy` vaut `Cluster` (défaut). `Local` conserve l'IP source, au prix
>   d'une répartition moins homogène ; sinon, lire l'en-tête `X-Forwarded-For`.
> - **Migrer** : `ingress2gateway` convertit des Ingress (et une partie de leurs annotations)
>   en Gateway et HTTPRoute ; le résultat est à relire, surtout pour les annotations non
>   reconnues.

## Références

- [Ingress (doc officielle)](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Ingress Controllers](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/)
- [Gateway API (site du projet)](https://gateway-api.sigs.k8s.io/)
- [Gateway API v1.5: Moving features to Stable](https://kubernetes.io/blog/2026/04/21/gateway-api-v1-5/)
- [Gateway API v1.6: TCPRoute and UDPRoute Graduate to Standard](https://kubernetes.io/blog/2026/08/03/gateway-api-v1-6-release/)
- [Ingress NGINX Retirement: What You Need to Know](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [OpenShift : Routes](https://docs.redhat.com/en/documentation/openshift_container_platform/latest/html/networking/configuring-routes)
- [AKS : application routing](https://learn.microsoft.com/azure/aks/app-routing)
- [Application Gateway for Containers](https://learn.microsoft.com/azure/application-gateway/for-containers/overview)
