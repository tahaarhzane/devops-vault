---
titre: Exemple 4 — StatefulSet PostgreSQL annoté
domaine: Kubernetes
tags: [kubernetes, exemple, statefulset, postgresql, pvc, headless-service]
derniere_revision: 2026-10-30
---

# Exemple 4 — StatefulSet PostgreSQL annoté

## Contexte

Quatrième exemple du [fil rouge](README.md) : la base **PostgreSQL** que
`catalogue-api` joint via `DB_HOST=postgres`. Là où l'API de
[l'exemple 1](01-deployment-annote.md) a des Pods interchangeables, la base a besoin
d'un **nom stable** et d'un **disque qui la suit** : c'est le rôle du StatefulSet, de son
Service headless et de `volumeClaimTemplates`.

Le manifeste réutilise les objets déjà créés : le Secret `catalogue-db-credentials` (mêmes
identifiants que l'API) et le ConfigMap `catalogue-api-config` (même nom de base). La
théorie est dans [workloads-statefulset-daemonset.md](../workloads-statefulset-daemonset.md)
et [stockage.md](../stockage.md).

## Notes

### 🗺️ Vue d'ensemble

![StatefulSet postgres, Service headless et chaîne PVC → PV → Azure Disk](../assets/exemple-postgres-statefulset.svg)

Deux fichiers : le Service headless, puis le StatefulSet. Le Secret et le ConfigMap viennent
de [l'exemple 1](01-deployment-annote.md).

### 📄 Le Service headless

Fichier `postgres-service.yaml` :

```yaml
apiVersion: v1
kind: Service
metadata:
  name: postgres                   # = DB_HOST de l'API, et = spec.serviceName du StatefulSet
  namespace: boutique
  labels:
    app.kubernetes.io/name: postgres
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: boutique
spec:
  clusterIP: None                  # "headless" : pas d'IP virtuelle, le DNS renvoie directement l'IP des Pods Ready
  selector:                        # mêmes labels que les Pods du StatefulSet
    app.kubernetes.io/name: postgres
    app.kubernetes.io/component: database
  ports:
    - name: postgres
      port: 5432                   # sans proxy, le client joint le Pod sur SON port : port et containerPort doivent coïncider
      targetPort: postgres         # port nommé du conteneur ; pas de proxy, donc aucune traduction de port
```

Un Service headless fait deux choses à la fois ici :

| Nom DNS | Répond | Utilisé par |
|---|---|---|
| `postgres` (ou `postgres.boutique.svc.cluster.local`) | l'IP de **chaque** Pod Ready du StatefulSet | l'API (`DB_HOST=postgres`) |
| `postgres-0.postgres` (ou `postgres-0.postgres.boutique.svc.cluster.local`) | l'IP de **ce** Pod précis, une fois Ready (dès sa création avec `publishNotReadyAddresses: true`) | réplication, outils d'admin, sauvegardes |

> [!NOTE]
> Le StatefulSet **exige** un Service headless (`spec.serviceName`) pour donner à chaque
> Pod son nom DNS `<pod>.<service>`. Avec plusieurs réplicas, on ajoute souvent un second
> Service, en ClusterIP, pour les clients ; avec un seul réplica, le headless suffit.

### 📄 Le StatefulSet complet

Fichier `postgres-statefulset.yaml` :

```yaml
# ─── Identité de l'objet ─────────────────────────────────────────────────────
apiVersion: apps/v1                # même groupe que Deployment
kind: StatefulSet
metadata:
  name: postgres                   # préfixe des Pods : postgres-0, postgres-1...
  namespace: boutique
  labels:
    app.kubernetes.io/name: postgres
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: boutique
    app.kubernetes.io/version: "18.6"

# ─── Comportement du StatefulSet ─────────────────────────────────────────────
spec:
  serviceName: postgres            # Service headless "gouvernant" → DNS postgres-0.postgres
  replicas: 1                      # UNE base : 3 réplicas = 3 bases indépendantes, pas un cluster (voir plus bas)
  podManagementPolicy: OrderedReady   # défaut : Pods créés un par un (0, 1, 2), chacun attend que le précédent soit Ready
  revisionHistoryLimit: 5          # ControllerRevisions conservées pour revenir en arrière (défaut 10)
  minReadySeconds: 10              # Ready depuis 10 s avant de compter comme available (défaut 0)
  updateStrategy:
    type: RollingUpdate            # défaut ; OnDelete = le Pod n'est mis à jour que quand on le supprime à la main
    rollingUpdate:
      partition: 0                 # seuls les Pods d'ordinal >= partition sont mis à jour (défaut 0 = tous)
  persistentVolumeClaimRetentionPolicy:   # GA en 1.32 ; valeurs écrites = défauts, explicites pour la lecture
    whenDeleted: Retain            # kubectl delete statefulset → les PVC restent
    whenScaled: Retain             # scale down → le PVC du Pod retiré reste
  selector:                        # IMMUABLE, comme pour le Deployment
    matchLabels:
      app.kubernetes.io/name: postgres
      app.kubernetes.io/component: database

  # ─── Modèle de Pod ───────────────────────────────────────────────────────────
  template:
    metadata:
      labels:
        app.kubernetes.io/name: postgres
        app.kubernetes.io/component: database
        app.kubernetes.io/part-of: boutique
        app.kubernetes.io/version: "18.6"
    spec:
      automountServiceAccountToken: false     # la base n'appelle jamais l'apiserver (ServiceAccount "default")
      terminationGracePeriodSeconds: 60       # temps laissé à PostgreSQL pour s'arrêter proprement (défaut 30)

      securityContext:                        # niveau Pod
        runAsNonRoot: true
        runAsUser: 999                        # UID de l'utilisateur "postgres" dans l'image officielle
        runAsGroup: 999
        fsGroup: 999                          # le volume monté appartient au groupe 999 → PostgreSQL peut y écrire
        fsGroupChangePolicy: OnRootMismatch   # ne refait le chown récursif que si la racine du volume n'a pas le bon groupe
        seccompProfile:
          type: RuntimeDefault                # un profil explicite est exigé par le niveau PSA "restricted"

      containers:
        - name: postgres
          image: docker.io/library/postgres:18.6   # version mineure fixée ; jamais :latest pour une base
          imagePullPolicy: IfNotPresent
          ports:
            - name: postgres
              containerPort: 5432

          env:                                # lues par l'image UNIQUEMENT à l'initialisation d'un répertoire vide
            - name: POSTGRES_USER
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials   # même Secret que l'API : les deux côtés ont forcément les mêmes identifiants
                  key: username
            - name: POSTGRES_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials
                  key: password
            - name: POSTGRES_DB
              valueFrom:
                configMapKeyRef:
                  name: catalogue-api-config       # même ConfigMap que l'API : DB_NAME ne peut pas diverger
                  key: DB_NAME
            # PGDATA non défini : défaut de l'image 18+ = /var/lib/postgresql/18/docker, sous le point de montage

          resources:                          # requests = limits sur CPU ET mémoire → QoS Guaranteed
            requests:
              cpu: "1"
              memory: 1Gi
            limits:
              cpu: "1"
              memory: 1Gi                     # inclut le /dev/shm en mémoire monté plus bas

          startupProbe:                       # couvre l'initdb du premier démarrage et la crash recovery
            exec:
              command:
                - sh
                - -c
                - pg_isready -q -h 127.0.0.1 -p 5432 -U "$POSTGRES_USER" -d "$POSTGRES_DB"
            periodSeconds: 5
            timeoutSeconds: 5                 # défaut 1 s, trop court pour un exec sous charge
            failureThreshold: 60              # 60 × 5 s = jusqu'à 5 min avant redémarrage
          readinessProbe:                     # échec → Pod retiré du DNS du Service headless
            exec:
              command:
                - sh
                - -c
                - pg_isready -q -h 127.0.0.1 -p 5432 -U "$POSTGRES_USER" -d "$POSTGRES_DB"
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 3
          livenessProbe:                      # tolérante : redémarrer une base coûte une recovery
            exec:
              command:
                - sh
                - -c
                - pg_isready -q -h 127.0.0.1 -p 5432 -U "$POSTGRES_USER" -d "$POSTGRES_DB"
            periodSeconds: 20
            timeoutSeconds: 5
            failureThreshold: 6               # 2 min sans réponse avant redémarrage

          securityContext:                    # niveau conteneur
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true      # possible grâce aux trois emptyDir ci-dessous
            capabilities:
              drop: ["ALL"]
          volumeMounts:
            - name: data
              mountPath: /var/lib/postgresql  # point de montage attendu par l'image 18+ (avant 18 : /var/lib/postgresql/data)
            - name: run
              mountPath: /var/run/postgresql  # socket Unix et fichier de verrou
            - name: tmp
              mountPath: /tmp
            - name: shm
              mountPath: /dev/shm             # mémoire partagée des requêtes parallèles (64 Mi par défaut dans un conteneur)

      volumes:
        - name: run
          emptyDir: {}
        - name: tmp
          emptyDir: {}
        - name: shm
          emptyDir:
            medium: Memory                    # tmpfs : compté dans la limite mémoire du conteneur
            sizeLimit: 256Mi

  # ─── Un PVC par Pod, créé par le controller ──────────────────────────────────
  volumeClaimTemplates:
    - metadata:
        name: data                            # PVC nommé <template>-<pod> = data-postgres-0
      spec:
        accessModes: ["ReadWriteOnce"]        # un seul nœud à la fois : ce qu'offre un Azure Disk
        storageClassName: managed-csi-premium # AKS : Azure Disk Premium SSD ; omis → StorageClass par défaut du cluster
        resources:
          requests:
            storage: 20Gi                     # agrandissable plus tard si la StorageClass a allowVolumeExpansion: true
```

> [!IMPORTANT]
> `volumeClaimTemplates` est **immuable** comme le `selector` : changer la taille ou la
> StorageClass dans le manifeste est refusé. Pour agrandir le disque, on modifie
> directement le PVC existant (`kubectl patch pvc data-postgres-0 ...`), à condition que la
> StorageClass autorise l'expansion.

### 📋 Défauts et choix faits ici

| Champ | Défaut Kubernetes | Valeur choisie | Pourquoi |
|---|---|---|---|
| `replicas` | 1 | 1 | une base PostgreSQL = un primaire ; la haute disponibilité passe par un Operator |
| `podManagementPolicy` | `OrderedReady` | `OrderedReady` | explicite ; sans effet visible avec un seul réplica |
| `updateStrategy` | `RollingUpdate`, `partition: 0` | idem | `partition` permet de ne mettre à jour qu'une partie des Pods (canary sur `postgres-2` seul, par exemple) |
| `persistentVolumeClaimRetentionPolicy` | `Retain` / `Retain` | idem, écrit | rappeler que supprimer le StatefulSet ne supprime pas les données |
| `terminationGracePeriodSeconds` | 30 | 60 | laisser à PostgreSQL le temps d'écrire son checkpoint d'arrêt |
| `fsGroupChangePolicy` | `Always` | `OnRootMismatch` | sur un gros volume, un `chown` récursif à chaque démarrage peut prendre des minutes |
| `resources` | aucun | requests = limits | QoS **Guaranteed** : la base est la dernière candidate à l'éviction quand le nœud manque de mémoire |
| `storageClassName` | classe par défaut | `managed-csi-premium` | latence disque d'une base ; la classe par défaut d'AKS (`default`) crée du Standard SSD |
| `accessModes` | aucun (obligatoire) | `ReadWriteOnce` | `ReadWriteOncePod` serait plus strict, si le driver CSI le supporte |

### 🆚 Ce qui change par rapport au Deployment de l'exemple 1

| | `catalogue-api` (Deployment) | `postgres` (StatefulSet) |
|---|---|---|
| Nom des Pods | `catalogue-api-6d8f7c9b4d-2xkqp` (hash + aléatoire) | `postgres-0`, toujours |
| Service | ClusterIP : IP virtuelle, kube-proxy répartit | headless : le DNS renvoie l'IP du Pod |
| Stockage | `emptyDir` sur `/tmp`, perdu avec le Pod | un PVC par Pod, qui survit au Pod |
| Mise à jour | `maxSurge: 1` : le nouveau Pod démarre **avant** la suppression de l'ancien | l'ancien Pod est supprimé **puis** recréé : courte coupure inévitable avec un réplica |
| QoS | Burstable (requests < limits) | Guaranteed (requests = limits) |
| Identifiants | `DB_USER` / `DB_PASSWORD`, lus à chaque démarrage | `POSTGRES_USER` / `POSTGRES_PASSWORD`, lus **une seule fois**, à l'initialisation |

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f postgres-service.yaml -f postgres-statefulset.yaml
kubectl rollout status statefulset/postgres -n boutique
kubectl get statefulset,pods -n boutique -l app.kubernetes.io/name=postgres
kubectl get pvc data-postgres-0 -n boutique
```

Sortie typique :

```
NAME                        READY   AGE
statefulset.apps/postgres   1/1     2m10s

NAME             READY   STATUS    RESTARTS   AGE
pod/postgres-0   1/1     Running   0          2m10s

NAME              STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS          VOLUMEATTRIBUTESCLASS   AGE
data-postgres-0   Bound    pvc-3f1c2a9e-7b41-4d5c-9e0a-8c6f2b1d4e57   20Gi       RWO            managed-csi-premium   <unset>                 2m10s
```

Vérifier le nom DNS stable et la connexion, depuis le Pod lui-même (l'image Debian a
`getent` et `psql`) :

```bash
kubectl exec -n boutique postgres-0 -- getent hosts postgres-0.postgres
# 10.244.1.17     postgres-0.postgres.boutique.svc.cluster.local

kubectl exec -it -n boutique postgres-0 -- psql -U catalogue -d catalogue -c 'SELECT version();'
```

### ♻️ Ce que deviennent le Pod et le disque

| Action | Pod `postgres-0` | PVC `data-postgres-0` | Disque Azure |
|---|---|---|---|
| `kubectl delete pod postgres-0` | recréé avec le **même nom** | rattaché au nouveau Pod | conservé |
| `kubectl drain` du nœud | évincé, recréé sur un autre nœud (de la **même zone** si le disque est LRS) | rattaché | détaché puis rattaché au nouveau nœud |
| Nœud en panne (`NotReady`) | reste `Terminating`/`Unknown` : **pas** de remplacement automatique | toujours attaché à l'ancien nœud | bloqué |
| `kubectl scale statefulset postgres --replicas=0` | supprimé | conservé (`whenScaled: Retain`) | conservé |
| `kubectl delete statefulset postgres` | supprimé | conservé (`whenDeleted: Retain`) | conservé |
| `kubectl delete pvc data-postgres-0` | — | supprimé dès qu'aucun Pod ne l'utilise ; le prochain `postgres-0` en reçoit un **neuf, vide** | **détruit** (`reclaimPolicy: Delete` des classes AKS) |

> [!CAUTION]
> **Nœud en panne** : un StatefulSet garantit qu'il n'y a **jamais deux** `postgres-0` en
> même temps. Tant que l'ancien Pod existe dans l'API, le controller n'en crée pas d'autre,
> même si le nœud ne répond plus. Pour débloquer : confirmer que le nœud est vraiment
> arrêté, puis poser la taint `node.kubernetes.io/out-of-service=nodeshutdown:NoExecute`
> sur le nœud (ou supprimer le Pod avec `--force --grace-period=0`). Le faire alors que le
> nœud tourne encore, c'est risquer deux PostgreSQL écrivant sur le même disque.

### ⚠️ Points de vigilance

> [!WARNING]
> - **`POSTGRES_PASSWORD` ne sert qu'une fois** : l'image ne lit les variables `POSTGRES_*`
>   que si le répertoire de données est **vide**. Changer le mot de passe dans le Secret
>   ensuite ne change pas celui de la base, mais l'API, elle, prendra le nouveau au
>   prochain redémarrage et ne pourra plus se connecter. Changer d'abord le mot de passe
>   dans PostgreSQL (`ALTER ROLE catalogue PASSWORD '...'`), puis le Secret, puis
>   `kubectl rollout restart deployment/catalogue-api`.
> - **3 réplicas ≠ cluster PostgreSQL** : chaque Pod aurait son propre PVC, donc sa propre
>   base vide, et le Service headless répartirait les connexions entre trois bases sans
>   rapport. La réplication primaire/secondaires et le basculement automatique se font
>   avec un Operator (CloudNativePG, Zalando, Crunchy), voir
>   [crd-operators.md](../crd-operators.md), ou avec une base managée (Azure Database for
>   PostgreSQL).
> - **Chemin des données en PostgreSQL 18** : l'image officielle 18+ attend son volume sur
>   `/var/lib/postgresql` et range les données dans `/var/lib/postgresql/18/docker`. Les
>   manifestes écrits pour les versions précédentes montent `/var/lib/postgresql/data` :
>   avec une image 18, la base serait créée **hors du volume** (ou le démarrage échouerait
>   ici, sur un système de fichiers en lecture seule), et perdue au prochain redémarrage.
>   Monter un PVC existant de PostgreSQL 17 sous une image 18 ne migre rien non plus : une
>   montée de version majeure passe par `pg_dump`/`pg_restore` ou `pg_upgrade`.
> - **Rollback bloqué** : avec `OrderedReady`, si une nouvelle version ne devient jamais
>   Ready (mauvaise image, mauvaise configuration), revenir à l'ancien template ne suffit
>   pas. Le StatefulSet attend que le Pod cassé soit Ready ; il faut le supprimer à la main
>   pour qu'il soit recréé avec le bon template.
> - **Disque et zones** : un Azure Disk **LRS** n'existe que dans une zone ; si aucun nœud
>   de cette zone n'a la place, `postgres-0` reste `Pending`. Les StorageClasses AKS
>   utilisent `volumeBindingMode: WaitForFirstConsumer` : le disque est créé dans la zone
>   du nœud choisi pour le **premier** Pod. Depuis Kubernetes 1.29, sur un cluster AKS
>   déployé en zones de disponibilité (une ou plusieurs), les classes intégrées créent des
>   disques **ZRS**, répliqués entre les zones de la région. Vérifier avec `kubectl get storageclass
>   managed-csi-premium -o yaml` (paramètre `skuName`).

> [!TIP]
> - **Arrêt propre** : l'image officielle déclare `STOPSIGNAL SIGINT` (le *fast shutdown*
>   de PostgreSQL), que containerd et CRI-O utilisent à la place de SIGTERM. Rien à
>   configurer, mais un `terminationGracePeriodSeconds` trop court coupe le checkpoint
>   d'arrêt par un SIGKILL, et le prochain démarrage repasse par une crash recovery.
> - **Sauvegardes** : un PVC n'est pas une sauvegarde (une suppression ou une corruption est
>   répliquée avec le disque). Prévoir un `pg_dump` planifié dans un CronJob
>   ([exemple 8](08-cronjob-backup-postgres.md)) ou des snapshots de volume
>   (`VolumeSnapshot`).
> - **Pendant l'initdb**, l'image démarre un serveur temporaire qui n'écoute que sur le
>   socket Unix : `pg_isready -h 127.0.0.1` échoue, la `startupProbe` attend, et l'API ne
>   reçoit l'IP du Pod qu'une fois la base réellement prête.

## Références

- [StatefulSets (doc officielle)](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Headless Services](https://kubernetes.io/docs/concepts/services-networking/service/#headless-services)
- [DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Non-graceful node shutdown (taint out-of-service)](https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/#non-graceful-node-shutdown)
- [Image officielle postgres (Docker Hub)](https://hub.docker.com/_/postgres)
- [AKS : StorageClasses intégrées pour Azure Disk](https://learn.microsoft.com/azure/aks/azure-disk-csi)
