---
titre: Autoscaling (HPA, KEDA, VPA, redimensionnement en place, Cluster Autoscaler, NAP)
domaine: Kubernetes
tags: [kubernetes, autoscaling, hpa, vpa, keda, cluster-autoscaler, karpenter, aks]
derniere_revision: 2026-10-30
---

# Autoscaling

## Contexte

Adapter les ressources à la charge se fait à **deux niveaux**, qui se répondent :

| Niveau | Plus de… | Plus gros… |
|---|---|---|
| **Pods** | HPA, KEDA : plus de réplicas | VPA, redimensionnement en place : plus de CPU / mémoire par Pod |
| **Nœuds** | Cluster Autoscaler, provisionnement automatique (NAP, Karpenter) : plus de nœuds | NAP : choisir des tailles de VM adaptées |

[scheduling-avance.md](scheduling-avance.md) pose les bases (requests, limits) ;
[l'exemple 6](exemples/06-hpa-pdb-priorityclass.md) détaille l'HPA de `catalogue-api`. Cette
note fait le tour des autres mécanismes et de la façon dont ils s'enchaînent.

## Notes

### 🗺️ Vue d'ensemble

![Pods (HPA, KEDA, VPA) et nœuds (Cluster Autoscaler, NAP)](assets/autoscaling.svg)

### ↔️ Plus de Pods : HPA et KEDA

L'**HPA** fait partie de l'API Kubernetes : il calcule le nombre de réplicas à partir d'une
métrique (CPU, mémoire, métrique custom ou externe) et ajuste `replicas` de la cible. Le
détail du calcul, du `behavior` et des pièges est dans
[l'exemple 6](exemples/06-hpa-pdb-priorityclass.md).

**Descendre à zéro** : avec `minReplicas: 0`, possible seulement pour des métriques
**d'objet ou externes** (une file de messages vide, par exemple), jamais sur le CPU ou la
mémoire qui ne se mesurent que sur des Pods en marche. C'est une fonctionnalité **bêta**,
active par défaut depuis Kubernetes 1.37 (`HPAScaleToZero`).

**KEDA** (*Kubernetes Event-driven Autoscaling*, projet CNCF *graduated*) part de la même
idée, piloté par des **événements** : messages d'un topic Kafka, événements d'un Event Hub,
file Azure Service Bus… Il descend les workloads **à zéro** quand il n'y a rien à traiter
et s'appuie en coulisses sur un HPA, qu'il crée lui-même. Sur AKS, c'est un module géré
(préconfiguré dans AKS Automatic) ; depuis KEDA 2.15, l'authentification Azure passe par la
**workload identity**, la *pod identity* ayant été retirée.

> [!CAUTION]
> Ne pas combiner un `ScaledObject` KEDA et un HPA écrit à la main sur le **même**
> workload : ils se disputent `replicas`. Si l'HPA existe d'abord, la création du
> `ScaledObject` échoue ; dans l'autre ordre, rien n'empêche la création de l'HPA.

### ↕️ Plus gros Pods : VPA

Le **VerticalPodAutoscaler** n'est **pas** dans le cœur de Kubernetes : c'est une CRD
(`autoscaling.k8s.io/v1`) et trois composants à installer (module géré sur AKS) :

| Composant | Rôle |
|---|---|
| *recommender* | analyse l'usage passé (CPU, mémoire, OOM) et écrit des recommandations dans `.status.recommendation` (cible, borne basse, borne haute) |
| *updater* | compare les Pods aux recommandations et les met à jour : par éviction, ou en place quand c'est possible |
| *admission controller* | webhook mutating qui applique la recommandation aux Pods créés ou recréés |

Le champ `updatePolicy.updateMode` décide de ce qui est appliqué :

| Mode | Effet |
|---|---|
| `Off` | recommandations calculées, **jamais appliquées** : on les lit dans le `status` |
| `Initial` | appliquées à la **création** des Pods seulement |
| `Recreate` | Pods **évincés** puis recréés avec les nouvelles valeurs |
| `InPlaceOrRecreate` | modification **en place** si possible, éviction sinon |
| `InPlace` | modification en place uniquement, jamais d'éviction |
| `Auto` | **déprécié** (VPA 1.4.0) : alias de `Recreate` |

Exemple sur le fil rouge : obtenir des recommandations pour la base PostgreSQL
([exemple 4](exemples/04-statefulset-postgres.md)) **sans rien changer** automatiquement,
puis ajuster ses `resources` à la main lors d'une maintenance.

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: postgres
  namespace: boutique
spec:
  targetRef:
    apiVersion: apps/v1
    kind: StatefulSet
    name: postgres
  updatePolicy:
    updateMode: "Off"                 # recommander seulement : une base ne redémarre pas sans prévenir
  resourcePolicy:
    containerPolicies:
      - containerName: postgres
        minAllowed:                   # bornes des recommandations
          cpu: 500m
          memory: 1Gi
        maxAllowed:
          cpu: "4"
          memory: 8Gi
```

```bash
kubectl get vpa postgres -n boutique -o jsonpath='{.status.recommendation.containerRecommendations}'
```

> [!WARNING]
> **VPA et HPA sur la même métrique** : l'un change la taille des Pods, l'autre leur nombre,
> chacun en réaction à l'autre. AKS déconseille de combiner VPA et un HPA qui se base sur le
> CPU ou la mémoire. Pour `catalogue-api`, piloté par un HPA sur le CPU, le VPA ne sert
> qu'en mode `Off`, pour éclairer le choix des requests.

### 🔧 Redimensionner un Pod en place

Stable depuis Kubernetes 1.35 : les `resources` d'un conteneur en marche se modifient **sans
recréer le Pod**, par la sous-ressource `resize`.

```bash
kubectl patch pod <pod> -n boutique --subresource resize --patch \
  '{"spec":{"containers":[{"name":"api","resources":{"requests":{"cpu":"500m"},"limits":{"cpu":"1"}}}]}}'
```

Le champ `resizePolicy` de chaque conteneur dit si un changement de ressource exige un
redémarrage du **conteneur** :

| `restartPolicy` | Effet | Usage |
|---|---|---|
| `NotRequired` (défaut) | appliqué au conteneur en marche | CPU, et mémoire si l'application sait l'utiliser |
| `RestartContainer` | le conteneur redémarre (pas le Pod) | mémoire d'une application qui fixe sa taille au démarrage (JVM, base de données) |

Limites : la **classe QoS** du Pod ne change pas (un Pod Guaranteed doit rester requests =
limits), pas de redimensionnement sur Windows, ni de la mémoire pour un Pod qui utilise le
swap. Un redimensionnement impossible tout de suite apparaît en condition `PodResizePending`.

### 🖥️ Plus de nœuds : Cluster Autoscaler et NAP

Les deux réagissent aux Pods **Pending** faute de place, et retirent les nœuds devenus
inutiles (**consolidation**). Ils raisonnent sur les **requests** des Pods, jamais sur la
consommation réelle.

| | Cluster Autoscaler | Provisionnement automatique de nœuds (NAP) |
|---|---|---|
| Principe | fait grandir ou rétrécir des **groupes de nœuds** existants (pools AKS, VM Scale Sets) | crée des nœuds **à la demande**, en choisissant la taille de VM adaptée aux Pods en attente |
| Projet | `kubernetes/autoscaler` | Karpenter, avec le fournisseur Azure ; géré par AKS |
| Configuration | bornes min / max par pool, profil (`scan-interval`, `scale-down-unneeded-time`…) | objets `NodePool` et `AKSNodeClass` |
| Sur AKS | option de chaque pool | inclus dans AKS Automatic ; non supporté pour Windows ni IPv6 |

Un nœud ne peut pas être retiré si l'un de ses Pods ne peut aller nulle part : Pod créé
directement sans contrôleur, PodDisruptionBudget trop strict
([exemple 6](exemples/06-hpa-pdb-priorityclass.md)), sélecteur de nœud ou anti-affinité
impossible à respecter ailleurs.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Sans `requests`, rien ne marche** : l'HPA ne calcule pas de pourcentage, et les
>   autoscalers de nœuds n'ajoutent pas de nœud pour des Pods qui ne « demandent » rien,
>   même si les nœuds sont saturés en réalité.
> - **Les recommandations du VPA peuvent dépasser le cluster** : un Pod qui demande plus que
>   n'importe quel nœud reste Pending pour toujours. Borner avec `maxAllowed` (ou un
>   LimitRange).
> - **Mémoire courte du VPA sur AKS** : le recommender ne garde que **huit jours**
>   d'historique ; un pic mensuel n'est pas vu.
> - **Ne pas modifier les nœuds d'un pool autoscalé à la main** : le Cluster Autoscaler
>   suppose des nœuds identiques dans un même pool (capacité, labels, taints).

## Références

- [Horizontal Pod Autoscaling (dont la descente à zéro)](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Vertical Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/)
- [Resize CPU and Memory Resources assigned to Containers](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)
- [Node Autoscaling](https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/)
- [AKS : Cluster Autoscaler](https://learn.microsoft.com/azure/aks/cluster-autoscaler-overview)
- [AKS : provisionnement automatique de nœuds](https://learn.microsoft.com/azure/aks/node-auto-provisioning)
- [AKS : KEDA](https://learn.microsoft.com/azure/aks/keda-about)
- [AKS : Vertical Pod Autoscaler](https://learn.microsoft.com/azure/aks/vertical-pod-autoscaler)
