---
titre: Scheduling avancé
domaine: Kubernetes
tags: [kubernetes, scheduling, affinity, taints, tolerations, hpa, resources]
derniere_revision: 2026-11-20
---

# Scheduling avancé

## Contexte

Le scheduler par défaut place les pods selon les ressources disponibles, mais on peut
affiner (ou forcer) ce placement, et faire varier automatiquement le nombre de pods selon
la charge.

## Notes

### 📊 Resources : requests & limits

```yaml
resources:
  requests:
    cpu: "250m"
    memory: "256Mi"
  limits:
    cpu: "500m"
    memory: "512Mi"
```

- **requests** : ce que le scheduler réserve pour choisir un nœud avec assez de capacité
  disponible. Base aussi la classe QoS du pod.
- **limits** : plafond dur appliqué par le kubelet/runtime.
  - CPU : throttling (le conteneur est ralenti, pas tué)
  - Mémoire : **OOMKilled** si dépassement (le conteneur est tué et redémarré)

**Classes QoS** (comptent dans l'ordre d'éviction quand le nœud manque de ressources ; seuls
les pods qui dépassent leurs requests sont alors candidats, et la priorité compte aussi :
[exemple 6](exemples/06-hpa-pdb-priorityclass.md)) :

| Classe | Condition | Ordre d'éviction |
|---|---|---|
| **Guaranteed** | **chaque** conteneur a des requests == limits, sur CPU **et** mémoire | jamais évincé en premier |
| **Burstable** | au moins un conteneur définit une request ou une limite (CPU ou mémoire), sans remplir les conditions de Guaranteed | évincé après les BestEffort |
| **BestEffort** | aucun conteneur ne définit de request ni de limite | évincé en premier |

> [!NOTE]
> Burstable n'est pas "requests < limits" : c'est la catégorie par défaut de tout ce qui n'est
> ni Guaranteed ni BestEffort. Un pod avec une seule request mémoire et rien d'autre est
> Burstable ; un pod dont un conteneur est parfaitement Guaranteed mais un autre n'a qu'une
> request CPU l'est aussi.

### 🎯 Affinity / Anti-affinity

Contrôle **où** un pod peut/doit être placé, par rapport aux nœuds ou aux autres pods.

- **nodeAffinity** : contraint le placement selon les labels des nœuds (ex. type de disque,
  zone). `requiredDuringScheduling` (dur) vs `preferredDuringScheduling` (soft, best-effort).
- **podAffinity** : place un pod **près** d'autres pods (ex. colocaliser une app et son
  cache pour réduire la latence réseau).
- **podAntiAffinity** : évite de placer un pod **avec** certains autres (ex. répartir les
  réplicas d'un Deployment sur des nœuds différents pour la haute disponibilité).

### 🚫 Taints & Tolerations

Mécanisme inverse de l'affinity : le **nœud** repousse les pods, sauf ceux qui tolèrent
explicitement la contrainte.

![Taint qui repousse, toleration qui accepte](assets/taint-toleration.svg)

Effets d'un taint :
- **NoSchedule** : aucun nouveau pod sans toleration n'est schedulé (les pods déjà présents
  restent)
- **PreferNoSchedule** : soft, évité si possible
- **NoExecute** : les pods déjà présents sans toleration sont **évincés**

> [!NOTE]
> **Cas d'usage typiques** : nœuds GPU dédiés, nœuds control-plane (taint par défaut), nœuds
> en maintenance, nœuds dédiés à une équipe/tenant.

### 📈 Autoscaling

- **HPA (Horizontal Pod Autoscaler)** : ajuste le nombre de réplicas d'un
  [Deployment](workloads-deployment.md)/[StatefulSet](workloads-statefulset-daemonset.md)
  selon des métriques (CPU/mémoire, ou métriques custom via Prometheus Adapter ou KEDA ;
  voir [autoscaling.md](autoscaling.md)).
  Scale horizontal = plus de pods.
- **VPA (Vertical Pod Autoscaler)** : ajuste automatiquement les requests/limits des pods
  selon leur consommation observée. Scale vertical = pods plus gros. Par défaut il recrée le
  pod pour appliquer ; le **redimensionnement en place** (stable depuis Kubernetes 1.35) lui
  permet de modifier un pod sans le redémarrer (modes `InPlaceOrRecreate` et `InPlace`).
  Détails dans [autoscaling.md](autoscaling.md).
- **Cluster Autoscaler** : ajuste le **nombre de nœuds** du cluster selon les pods en
  attente faute de capacité (complémentaire au HPA, agit au niveau infra).

> [!WARNING]
> - Sans `requests`/`limits`, le HPA basé sur %CPU ne peut pas fonctionner (il calcule un
>   pourcentage de la request).
> - `podAntiAffinity` avec `requiredDuringScheduling` trop strict peut bloquer le scheduling
>   si pas assez de nœuds disponibles → préférer `preferred` sauf besoin strict de HA.
> - Un taint `NoExecute` évince **immédiatement** les pods qui ne le tolèrent pas ; ceux qui
>   le tolèrent restent `tolerationSeconds` secondes, ou indéfiniment si la toleration n'en
>   précise pas. Puissant pour vider un nœud, dangereux si mal utilisé en prod.

## Références

- [Resource Management for Pods](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Assigning Pods to Nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
