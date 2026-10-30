---
titre: Pods
domaine: Kubernetes
tags: [kubernetes, pod, cycle-de-vie, init-container, sidecar, arret, debug, conteneur-ephemere]
derniere_revision: 2026-10-30
---

# Pods

## Contexte

Le Pod est la plus petite unité déployable dans Kubernetes. On ne déploie (presque)
jamais un Pod directement en production : on passe par un controller (Deployment,
StatefulSet...) qui gère leur cycle de vie. Mais comprendre le Pod isolément est
indispensable pour tout le reste.

## Notes

### 📦 Définition

Un Pod encapsule un ou plusieurs conteneurs qui :
- partagent le même **network namespace** (même IP, même espace de ports — communication
  entre conteneurs du pod via `localhost`)
- peuvent partager des **volumes**
- sont toujours schedulés ensemble sur le même nœud, démarrés/arrêtés ensemble

Multi-conteneurs dans un pod = pattern **sidecar** (ex. proxy Envoy à côté de l'app,
agent de collecte de logs, init de configuration). Depuis Kubernetes 1.33, les sidecars ont
une forme **native**, avec un ordre de démarrage et d'arrêt garanti (plus bas).

### 🔄 Cycle de vie

![Cycle de vie d'un pod](assets/pods-lifecycle.svg)
*Un pod passe de Pending à Running dès que ses conteneurs démarrent ; Running peut se
redémarrer sur lui-même (restartPolicy) avant de terminer en Succeeded ou Failed.*

| Phase (`status.phase`) | Signification |
|---|---|
| **Pending** | accepté par le cluster mais un ou plusieurs conteneurs pas encore créés (image en cours de pull, scheduling en attente...) |
| **Running** | le pod est lié à un nœud, tous les conteneurs sont créés, au moins un tourne |
| **Succeeded** / **Failed** | tous les conteneurs se sont terminés (utile pour les Jobs) |
| **Unknown** | l'état n'a pas pu être déterminé (souvent perte de communication avec le nœud) |

`restartPolicy` (Always / OnFailure / Never) détermine si kubelet redémarre les conteneurs.

### 🚀 Init containers

Conteneurs exécutés **avant** les conteneurs applicatifs, dans l'ordre, jusqu'à leur
terminaison complète. Cas d'usage typiques :
- attendre qu'une dépendance soit prête (DB, service externe)
- préparer des fichiers de config ou cloner un repo
- appliquer des permissions sur un volume avant que l'app ne démarre

Si un init container échoue, kubelet le redémarre selon `restartPolicy` du pod — les
conteneurs applicatifs ne démarrent jamais tant que tous les init containers n'ont pas
réussi.

### 🧩 Sidecars natifs

Un sidecar natif est un **init container avec `restartPolicy: Always`** : il démarre dans
l'ordre des `initContainers`, puis **reste en marche** pendant toute la vie du Pod
(fonctionnalité stable depuis Kubernetes 1.33, active par défaut depuis 1.29).

Exemple sur l'API du fil rouge : un collecteur OpenTelemetry à côté de l'application, qui
reçoit ses traces sur `localhost:4317` et les envoie vers le backend d'observabilité.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: catalogue-api-demo-sidecar
  namespace: boutique
spec:
  initContainers:
    - name: otel-collector                   # sidecar natif : déclaré dans initContainers…
      image: otel/opentelemetry-collector:0.164.0
      restartPolicy: Always                  # …avec restartPolicy Always : il ne se termine pas
      ports:
        - name: otlp-grpc
          containerPort: 4317
      startupProbe:                          # l'init suivant (ou l'app) attend que ce sidecar soit « started »
        tcpSocket:
          port: otlp-grpc
        periodSeconds: 2
        failureThreshold: 15
      readinessProbe:                        # un sidecar non prêt rend le Pod non prêt
        tcpSocket:
          port: otlp-grpc
    - name: attendre-postgres                # init classique : s'exécute jusqu'au bout, puis s'arrête
      image: docker.io/library/postgres:18.6
      command: ["sh", "-c", "until pg_isready -h postgres -p 5432; do sleep 2; done"]
  containers:
    - name: api
      image: registry.example.com/catalogue-api:2.4.1
      env:
        - name: OTEL_EXPORTER_OTLP_ENDPOINT
          value: http://localhost:4317       # même Pod = même réseau
      lifecycle:
        preStop:
          sleep:
            seconds: 5                       # action sleep, stable depuis Kubernetes 1.34
```

| | Init container classique | Sidecar natif | Deuxième conteneur dans `containers` |
|---|---|---|---|
| Durée de vie | se termine avant les conteneurs applicatifs | toute la vie du Pod | toute la vie du Pod |
| Démarrage | dans l'ordre, chacun attend la fin du précédent | dans l'ordre ; le suivant attend qu'il soit **démarré** (`startupProbe` réussie s'il y en a une) | aucun ordre garanti |
| Arrêt | — | **après** le dernier conteneur applicatif, dans l'ordre **inverse** de déclaration | ordre arbitraire |
| Sondes | aucune | `startupProbe`, `readinessProbe`, `livenessProbe` | toutes |
| Dans un Job | — | n'empêche pas le Job de se terminer | le Pod ne réussit que quand **tous** ses conteneurs sont terminés |

> [!TIP]
> Le cas qui justifie à lui seul les sidecars natifs : un **Job** avec un proxy de service
> mesh ou un collecteur de logs. Avec un conteneur ordinaire, le Job ne finit jamais (le
> proxy tourne toujours) ; avec un sidecar natif, le Job se termine quand le conteneur
> principal a fini.

### 🛑 Arrêt d'un Pod

![Arrêt d'un Pod avec un sidecar natif](assets/pod-arret-sidecar.svg)

À la suppression (rolling update, scale down, drain), dans l'ordre :

1. le Pod passe en `Terminating` ; **en parallèle**, il est retiré des EndpointSlices des
   Services (marqué `ready: false`) ;
2. le kubelet exécute le hook `preStop` s'il existe ;
3. le runtime envoie `SIGTERM` au processus 1 de chaque conteneur applicatif (les sidecars
   natifs attendent la sortie du dernier conteneur applicatif) ;
4. à la fin de `terminationGracePeriodSeconds` (30 s par défaut, **preStop compris**),
   `SIGKILL` arrête ce qui tourne encore.

> [!WARNING]
> **La course entre l'arrêt et le retrait du trafic.** Le kubelet et le contrôleur des
> endpoints sont prévenus **en même temps** : tant que tous les équilibreurs (kube-proxy,
> contrôleur Ingress, service mesh) n'ont pas pris en compte le retrait du Pod, de nouvelles
> connexions peuvent encore lui arriver. Une application qui s'arrête dès `SIGTERM` les fait
> échouer : erreurs 502 pendant un déploiement. C'est précisément pour cela que l'action
> `sleep` du `preStop` a été ajoutée : quelques secondes d'attente avant `SIGTERM` (exemple
> ci-dessus), et une application qui, sur `SIGTERM`, termine les requêtes en cours avant de
> sortir.

### 🔍 Déboguer : conteneurs éphémères et `kubectl debug`

Une image *distroless* ou minimale n'a ni shell ni outils : `kubectl exec` ne sert à rien.
Un **conteneur éphémère** (stable depuis 1.25) s'ajoute à un Pod **qui tourne**, avec
l'image de son choix, sans le redémarrer :

```bash
# Ajouter un conteneur busybox au Pod, dans l'espace de processus du conteneur api
kubectl debug -it catalogue-api-6d8f7c9b4d-2xkqp -n boutique --image=busybox:1.37 --target=api

# Pod qui plante au démarrage : en faire une COPIE avec une autre commande, l'original n'est pas touché
kubectl debug catalogue-api-6d8f7c9b4d-2xkqp -n boutique -it --copy-to=api-debug --container=api -- sh

# Déboguer un nœud : Pod privilégié sur le nœud, système de fichiers de l'hôte monté sur /host
kubectl debug node/<nœud> -it --image=ubuntu --profile=sysadmin
```

| Contrainte du conteneur éphémère | Conséquence |
|---|---|
| jamais redémarré, aucune garantie de ressources | outil de diagnostic, pas d'exploitation |
| pas de `ports`, pas de sondes, pas de `resources` | uniquement pour inspecter |
| ajouté par une API dédiée (`ephemeralcontainers`) | impossible par `kubectl edit` ; impossible à retirer ensuite (il reste listé jusqu'à la fin du Pod) |
| `--target` dépend du runtime | sans support, `ps` ne montre pas les processus de l'application |

> [!CAUTION]
> Un conteneur éphémère passe par les mêmes contrôles d'admission que le reste : dans un
> namespace en Pod Security `restricted` ([securite-pod.md](securite-pod.md)), il doit lui
> aussi être conforme : un conteneur éphémère privilégié y sera refusé. Le droit d'en
> ajouter s'accorde par RBAC, séparément des autres opérations sur les Pods, via la
> sous-ressource `pods/ephemeralcontainers` ([RBAC](../Concepts%20transverses/rbac.md)) :
> il équivaut à pouvoir exécuter du code dans n'importe quel Pod du namespace.

### ✅ Ressources et bonnes pratiques

> [!TIP]
> - Toujours définir `resources.requests` et `resources.limits` (CPU/mémoire) : sans ça,
>   le scheduler ne peut pas raisonner correctement et le nœud peut être surchargé.
> - Un pod sans owner (créé directement, pas via Deployment) n'est **pas** recréé s'il est
>   supprimé ou si le nœud tombe → toujours passer par un controller en pratique.
> - Les labels sur les pods sont ce qui permet aux Services et aux controllers de les
>   sélectionner (`selector`).

## Références

- [Pods (doc officielle)](https://kubernetes.io/docs/concepts/workloads/pods/)
- [Init Containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [Sidecar Containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [Pod Lifecycle : arrêt des Pods](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination)
- [Container Lifecycle Hooks](https://kubernetes.io/docs/concepts/containers/container-lifecycle-hooks/)
- [Ephemeral Containers](https://kubernetes.io/docs/concepts/workloads/pods/ephemeral-containers/)
- [Debug Running Pods (kubectl debug)](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/)
