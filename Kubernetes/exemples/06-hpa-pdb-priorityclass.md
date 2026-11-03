---
titre: Exemple 6 — Tenir la charge et les maintenances (HPA, PDB, PriorityClass)
domaine: Kubernetes
tags: [kubernetes, exemple, hpa, autoscaling, pdb, priorityclass, production]
derniere_revision: 2026-11-03
---

# Exemple 6 — Tenir la charge et les maintenances (HPA, PDB, PriorityClass)

## Contexte

Sixième exemple du [fil rouge](README.md). L'application est exposée et cloisonnée
([exemple 5](05-exposition-networkpolicy.md)) ; reste à la faire survivre à trois
situations courantes en production :

| Situation | Risque | Objet |
|---|---|---|
| un pic de trafic | 3 Pods saturés, temps de réponse qui explosent | **HorizontalPodAutoscaler** : ajoute des Pods selon le CPU |
| la mise à niveau des nœuds (AKS upgrade, `kubectl drain`) | tous les Pods de l'API évincés en même temps | **PodDisruptionBudget** : limite les évictions simultanées |
| un cluster plein | la base ne trouve plus de place au redémarrage | **PriorityClass** : la base passe avant l'API, qui passe avant le reste |

Ce sont les trois objets annoncés dans la section « Scheduling » de
[l'exemple 3](03-apiversion-par-kind.md). La théorie est dans
[scheduling-avance.md](../scheduling-avance.md) et
[operations-troubleshooting.md](../operations-troubleshooting.md).

## Notes

### 🗺️ Vue d'ensemble

![Boucle de l'HPA et drain d'un nœud protégé par un PDB](../assets/exemple-hpa-pdb.svg)

### 📈 HorizontalPodAutoscaler

Prérequis : **metrics-server**, qui expose l'API `metrics.k8s.io` (fourni par AKS ;
`kubectl top pods -n boutique` doit répondre).

Fichier `catalogue-api-hpa.yaml` :

```yaml
apiVersion: autoscaling/v2           # v2 : CPU, mémoire, métriques custom et behavior (v1 = CPU seul)
kind: HorizontalPodAutoscaler
metadata:
  name: catalogue-api
  namespace: boutique
  labels:
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: boutique
spec:
  scaleTargetRef:                    # l'objet dont l'HPA pilote spec.replicas (via la sous-ressource scale)
    apiVersion: apps/v1
    kind: Deployment
    name: catalogue-api
  minReplicas: 3                     # jamais moins : c'est le plancher de disponibilité de l'exemple 1
  maxReplicas: 10                    # plafond : protège la base (10 Pods = 10 pools de connexions) et le quota
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization          # en % des REQUESTS (250m), pas des limits ni du cœur entier
          averageUtilization: 70     # moyenne visée sur tous les Pods
  behavior:
    scaleUp:                         # valeurs = défauts de Kubernetes, écrites pour la lecture
      stabilizationWindowSeconds: 0  # monter tout de suite
      selectPolicy: Max              # retenir la politique qui autorise le PLUS de Pods
      policies:
        - type: Percent
          value: 100                 # au plus doubler...
          periodSeconds: 15
        - type: Pods
          value: 4                   # ...ou +4 Pods, toutes les 15 s
          periodSeconds: 15
    scaleDown:
      stabilizationWindowSeconds: 300   # défaut : retenir la recommandation la plus haute des 5 dernières minutes
      policies:
        - type: Pods
          value: 1                   # descendre d'un Pod par minute (défaut : jusqu'à 100 % toutes les 15 s)
          periodSeconds: 60
```

Le calcul, refait toutes les 15 s :

```
désiré = ceil( replicas actuels × valeur mesurée / valeur cible )

3 Pods à 175m en moyenne : 175 / 250 = 70 %   → ceil(3 × 70 / 70)  = 3   rien ne change
3 Pods à 350m en moyenne : 350 / 250 = 140 %  → ceil(3 × 140 / 70) = 6   +3 Pods
6 Pods à 100m en moyenne : 100 / 250 = 40 %   → ceil(6 × 40 / 70)  = 4   mais un Pod par minute, après 5 min de calme
```

Un écart de moins de **10 %** autour de la cible (tolérance par défaut) ne déclenche rien,
pour éviter les oscillations.

**Ce que ça change dans le Deployment de l'exemple 1** : `replicas` doit disparaître du
manifeste, sinon chaque `kubectl apply` remet le Deployment à 3 Pods en plein pic.

```diff
 spec:
-  replicas: 3                      # nombre de Pods désiré (défaut 1) ; à omettre si un HPA pilote le scaling
   revisionHistoryLimit: 5
```

Avec le chart de [l'exemple 2](02-deployment-helm.md), c'est déjà prévu :
`--set autoscaling.enabled=true` retire `replicas` du template (le chart ne contient pas
l'HPA lui-même : c'est le fichier ci-dessus, ou un `templates/hpa.yaml` à ajouter). Le
piège ci-dessous vaut aussi pour `helm upgrade`, dont la fusion à trois voies supprime
le champ de la même façon.

> [!CAUTION]
> **Retirer `replicas` peut faire tomber l'API à 1 Pod.** Avec `kubectl apply` classique
> (client-side), un champ qui disparaît du fichier est **supprimé** de l'objet vivant, et
> `replicas` reprend sa valeur par défaut : 1. Tous les Pods sauf un sont arrêtés, le temps
> que l'HPA remonte. Procédure sans coupure :
>
> ```bash
> kubectl apply edit-last-applied deployment/catalogue-api -n boutique   # y supprimer spec.replicas, enregistrer
> kubectl apply -f catalogue-api-hpa.yaml
> # puis seulement : retirer replicas du fichier, committer, kubectl apply -f catalogue-api-deployment.yaml
> ```
>
> En server-side apply (`kubectl apply --server-side`, Argo CD, Flux), la même opération
> passe par un transfert de propriété du champ ; voir la doc *Server-Side Apply*.

### 🛡️ PodDisruptionBudget

Un PDB protège contre les perturbations **volontaires** qui passent par l'API **Eviction** :
`kubectl drain`, mise à niveau des nœuds AKS, retrait de nœud par le cluster autoscaler.
Il ne protège **pas** d'une panne de nœud, d'un `kubectl delete pod`, d'un rolling update ni
d'un scale down de l'HPA.

Fichier `catalogue-api-pdb.yaml` :

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: catalogue-api
  namespace: boutique
  labels:
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: boutique
spec:
  maxUnavailable: 1                  # au plus 1 Pod évincé à la fois, quel que soit le nombre de réplicas
  selector:                          # mêmes labels que le selector du Deployment
    matchLabels:
      app.kubernetes.io/name: catalogue-api
      app.kubernetes.io/component: api
  unhealthyPodEvictionPolicy: AlwaysAllow   # un Pod déjà non Ready peut toujours être évincé (défaut : IfHealthyBudget)
```

Pourquoi `maxUnavailable: 1` plutôt que `minAvailable: 2`, alors que les deux donnent le même
résultat à 3 réplicas : l'HPA fait varier le nombre de Pods.

| Réplicas (HPA) | `minAvailable: 2` autorise | `maxUnavailable: 1` autorise |
|---|---|---|
| 3 | 1 éviction à la fois | 1 éviction à la fois |
| 6 | **4** évictions à la fois | 1 éviction à la fois |
| 10 | **8** évictions à la fois : 80 % de la capacité en plein pic | 1 éviction à la fois |

> [!TIP]
> `unhealthyPodEvictionPolicy: AlwaysAllow` évite un blocage classique : si des Pods sont en
> `CrashLoopBackOff` (donc non Ready) au point que le budget est déjà dépassé (2 Pods cassés
> sur 3, par exemple), le défaut `IfHealthyBudget` interdit aussi d'évincer ces Pods cassés.
> Le drain reste alors bloqué sur des Pods qui ne servent à rien.

**Et `postgres` ?** Avec un seul réplica, il n'y a pas de bon PDB. La documentation
Kubernetes propose deux options :

| Option | Effet au drain du nœud de `postgres-0` | Sur AKS |
|---|---|---|
| **Pas de PDB** (choix du fil rouge) | la base est arrêtée et redémarre sur un autre nœud : coupure de quelques dizaines de secondes, l'API passe non Ready le temps de la coupure | la mise à niveau se déroule seule ; la planifier dans une fenêtre de maintenance AKS |
| PDB `maxUnavailable: 0` | le drain **n'aboutit jamais** : il faut qu'un humain supprime le PDB, accepte la coupure, puis le recrée | la mise à niveau **ne démarre pas** : AKS vérifie avant de commencer qu'aucun PDB n'est à `maxUnavailable: 0` (erreur `UnsatisfiablePDB`) |

> [!NOTE]
> Un PDB qui bloque **autrement** (par exemple `minAvailable` égal au nombre de réplicas)
> passe ce contrôle préalable : la mise à niveau démarre, puis **s'arrête** quand le délai
> de drain est écoulé (30 min par défaut) avec des Pods encore présents. Elle reprend à
> l'opération suivante, une fois le PDB corrigé ([exemple 12](12-montee-version-aks.md)).

### 🥇 PriorityClass

Quand le cluster est plein, le scheduler peut **préempter** (évincer) des Pods de priorité
plus basse pour placer un Pod plus prioritaire. La priorité compte aussi quand un nœud
manque de mémoire et que le kubelet doit choisir qui évincer.

Fichier `priorityclasses.yaml` (objets **cluster**, sans namespace) :

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: boutique-database
value: 100000                        # plus grand = plus prioritaire ; max 1 000 000 000 pour les classes utilisateur
globalDefault: false                 # true = appliquée aux Pods sans priorityClassName (une seule classe du cluster)
preemptionPolicy: PreemptLowerPriority   # défaut ; Never = passe devant dans la file, sans évincer personne
description: "Bases de données de la boutique : préemptent les Pods applicatifs si le cluster est plein."
---
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: boutique-api
value: 10000
globalDefault: false
preemptionPolicy: PreemptLowerPriority
description: "API de la boutique : passent devant les Pods sans classe (priorité 0)."
```

Les Pods s'y rattachent par leur template :

```yaml
# StatefulSet postgres (exemple 4), dans spec.template.spec
priorityClassName: boutique-database
# Deployment catalogue-api (exemple 1), dans spec.template.spec
priorityClassName: boutique-api
```

| Classe | Valeur | Qui |
|---|---|---|
| `system-node-critical` | 2 000 001 000 | composants indispensables au nœud (prédéfinie) |
| `system-cluster-critical` | 2 000 000 000 | modules critiques du cluster : DNS, metrics-server… (prédéfinie) |
| `boutique-database` | 100 000 | `postgres-0` |
| `boutique-api` | 10 000 | Pods `catalogue-api` |
| *(aucune)* | 0 | tout le reste, dont les Jobs ponctuels |

> [!WARNING]
> - **Ajouter `priorityClassName` modifie le template** : c'est un rollout. Pour l'API, un
>   rolling update sans coupure ; pour `postgres-0`, un **redémarrage de la base**. À faire
>   dans une fenêtre de maintenance.
> - **La priorité est figée à la création du Pod** : l'admission recopie la valeur dans
>   `spec.priority`. Et la `value` d'une PriorityClass ne se modifie pas (pas plus que
>   `preemptionPolicy`) : pour changer de valeur, créer une autre classe et y rattacher les
>   Pods, ce qui les recrée.
> - **La préemption respecte les PDB au mieux, sans garantie** : si aucune victime ne
>   respecte son budget, le scheduler préempte quand même.

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f priorityclasses.yaml
kubectl apply -f catalogue-api-hpa.yaml -f catalogue-api-pdb.yaml
kubectl get hpa,pdb -n boutique
kubectl get pods -n boutique \
  -o custom-columns=NAME:.metadata.name,CLASS:.spec.priorityClassName,PRIORITY:.spec.priority
```

Sortie typique :

```
NAME                                                REFERENCE                  TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
horizontalpodautoscaler.autoscaling/catalogue-api   Deployment/catalogue-api   cpu: 38%/70%   3         10        3          5m

NAME                                       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
poddisruptionbudget.policy/catalogue-api   N/A             1                 1                     5m

NAME                             CLASS               PRIORITY
catalogue-api-7c9d5f8b6c-4kz2n   boutique-api        10000
catalogue-api-7c9d5f8b6c-9xw7p   boutique-api        10000
catalogue-api-7c9d5f8b6c-qm3tj   boutique-api        10000
postgres-0                       boutique-database   100000
```

`TARGETS` à `<unknown>/70%` signifie que l'HPA ne reçoit pas de métriques : metrics-server
absent, Pods trop récents, ou conteneur **sans `requests.cpu`**.

Pour voir l'HPA réagir, générer de la charge **depuis l'extérieur** : un Pod de test dans
`boutique` serait bloqué par la NetworkPolicy de [l'exemple 5](05-exposition-networkpolicy.md),
qui n'accepte vers l'API que le namespace `edge`.

```bash
hey -z 3m -c 50 https://catalogue.example.com/products   # outil de charge HTTP (github.com/rakyll/hey)
kubectl get hpa catalogue-api -n boutique --watch
kubectl describe hpa catalogue-api -n boutique           # section Events : chaque décision et sa raison
```

### ⚠️ Points de vigilance

> [!WARNING]
> - **Sans `requests.cpu`, pas d'autoscaling** : l'utilisation se calcule en pourcentage
>   des requests. Si un seul conteneur du Pod n'en déclare pas (un sidecar ajouté plus tard,
>   par exemple), l'HPA ne prend plus aucune décision sur le CPU.
> - **Scaler sur la mémoire, rarement une bonne idée** : beaucoup de runtimes (JVM, Node.js,
>   Go) ne rendent pas la mémoire une fois la charge passée. L'HPA monte, puis ne redescend
>   jamais.
> - **L'HPA ne crée pas de nœuds** : 10 Pods à 250m demandent 2,5 cœurs. Si le cluster n'a
>   pas la place, les Pods restent `Pending` ; c'est le cluster autoscaler (AKS : node pool
>   avec autoscaling activé) qui ajoute des nœuds, en quelques minutes. Vérifier aussi qu'un
>   `ResourceQuota` du namespace ([namespaces.md](../namespaces.md)) laisse passer 10 Pods.
> - **Plus de Pods, plus de connexions** : à 10 réplicas, chaque Pod ouvre son pool de
>   connexions vers PostgreSQL. Avec un pool de 20 connexions par Pod, 10 × 20 dépassent
>   déjà le `max_connections` par défaut (100). Dimensionner `maxReplicas` avec la base, ou placer un pooler (PgBouncer)
>   entre les deux.
> - **HPA et VPA sur le même CPU** : les deux se contredisent (l'un change le nombre de Pods,
>   l'autre leurs requests). Ne jamais les faire piloter la même métrique.

## Références

- [Horizontal Pod Autoscaling (doc officielle)](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Specifying a Disruption Budget for your Application](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)
- [Disruptions (concepts)](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Pod Priority and Preemption](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/)
- [Node-pressure Eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/)
- [AKS : erreur UnsatisfiablePDB](https://learn.microsoft.com/troubleshoot/azure/azure-kubernetes/error-codes/unsatisfiablepdb-error)
- [AKS : délai de drain lors d'une montée de version](https://learn.microsoft.com/azure/aks/upgrade-aks-node-pools-rolling)
