---
titre: Exemple 8 — Sauvegarder PostgreSQL avec un CronJob
domaine: Kubernetes
tags: [kubernetes, exemple, cronjob, job, sauvegarde, postgresql, pg_dump]
derniere_revision: 2026-11-03
---

# Exemple 8 — Sauvegarder PostgreSQL avec un CronJob

## Contexte

Huitième exemple du [fil rouge](README.md). [L'exemple 4](04-statefulset-postgres.md)
le rappelait : un PVC **n'est pas une sauvegarde**. Une suppression accidentelle
(`DROP TABLE`), une corruption ou une suppression du PVC emportent les données avec le
disque. On ajoute donc un **`pg_dump` chaque nuit**, avec une rétention de 7 jours, sous la
forme d'un CronJob.

L'exemple réutilise tout ce qui précède : le Secret et le ConfigMap de
[l'exemple 1](01-deployment-annote.md), la même image que la base
([exemple 4](04-statefulset-postgres.md)), et il doit passer à travers les NetworkPolicy de
[l'exemple 5](05-exposition-networkpolicy.md). La théorie est dans
[workloads-job-cronjob.md](../workloads-job-cronjob.md).

## Notes

### 🗺️ Vue d'ensemble

![Sauvegarde nocturne de PostgreSQL par CronJob](../assets/exemple-backup-cronjob.svg)

La chaîne d'objets : le **CronJob** crée un **Job** à chaque échéance, le Job crée un
**Pod** et le relance en cas d'échec, le Pod exécute `pg_dump` puis s'arrête.

### 💾 Le volume des sauvegardes

Fichier `postgres-backups-pvc.yaml` : un disque **distinct** de `data-postgres-0`.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-backups
  namespace: boutique
  labels:
    app.kubernetes.io/name: postgres-backup
    app.kubernetes.io/component: backup
    app.kubernetes.io/part-of: boutique
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: managed-csi      # Standard SSD : suffisant pour écrire un fichier par nuit
  resources:
    requests:
      storage: 50Gi                  # 7 dumps compressés, avec de la marge
```

> [!NOTE]
> Avec `volumeBindingMode: WaitForFirstConsumer` (classes AKS), ce PVC reste **`Pending`**
> jusqu'à la première exécution : le disque n'est créé qu'une fois le premier Pod placé sur
> un nœud. Ce n'est pas une erreur.

### ⏰ Le CronJob complet

Fichier `postgres-backup-cronjob.yaml` :

```yaml
apiVersion: batch/v1                 # batch/v1beta1 retiré en 1.25 (exemple 3)
kind: CronJob
metadata:
  name: postgres-backup
  namespace: boutique
  labels:
    app.kubernetes.io/name: postgres-backup
    app.kubernetes.io/component: backup
    app.kubernetes.io/part-of: boutique

# ─── Planification ───────────────────────────────────────────────────────────
spec:
  schedule: "15 1 * * *"             # minute heure jour mois jour-de-semaine : tous les jours à 1 h 15
  timeZone: "Europe/Paris"           # GA en 1.27 ; sans ce champ, fuseau local du kube-controller-manager
  concurrencyPolicy: Forbid          # si la sauvegarde de la veille tourne encore, celle-ci est sautée (défaut : Allow)
  startingDeadlineSeconds: 3600      # contrôleur indisponible à 1 h 15 ? rattrapage possible jusqu'à 2 h 15, pas au-delà
  successfulJobsHistoryLimit: 3      # Jobs réussis conservés, avec leurs Pods et leurs logs (défaut 3)
  failedJobsHistoryLimit: 3          # Jobs échoués conservés pour diagnostic (défaut 1)
  suspend: false                     # true = plus aucune exécution planifiée, sans supprimer le CronJob

# ─── Modèle de Job : copié tel quel à chaque échéance ────────────────────────
  jobTemplate:
    spec:
      backoffLimit: 2                # 2 nouvelles tentatives (3 Pods au total) avant d'abandonner (défaut 6)
      activeDeadlineSeconds: 3600    # au-delà d'1 h, le Job est arrêté et marqué en échec
      template:
        metadata:
          labels:                    # ciblés par les NetworkPolicy plus bas
            app.kubernetes.io/name: postgres-backup
            app.kubernetes.io/component: backup
            app.kubernetes.io/part-of: boutique
        spec:
          restartPolicy: Never       # échec → nouveau Pod (l'ancien reste, avec ses logs) ; Always est interdit pour un Job
          automountServiceAccountToken: false
          securityContext:           # mêmes réglages que la base : conforme au niveau restricted
            runAsNonRoot: true
            runAsUser: 999
            runAsGroup: 999
            fsGroup: 999             # rend /backup inscriptible pour l'UID 999
            fsGroupChangePolicy: OnRootMismatch
            seccompProfile:
              type: RuntimeDefault
          containers:
            - name: pg-dump
              image: docker.io/library/postgres:18.6   # MÊME version que le serveur : pg_dump ne lit pas une base plus récente que lui
              env:                   # variables lues directement par libpq (pg_dump, pg_restore, psql)
                - name: PGHOST
                  value: postgres    # Service headless de l'exemple 4
                - name: PGUSER
                  valueFrom:
                    secretKeyRef:
                      name: catalogue-db-credentials
                      key: username
                - name: PGPASSWORD
                  valueFrom:
                    secretKeyRef:
                      name: catalogue-db-credentials
                      key: password
                - name: PGDATABASE
                  valueFrom:
                    configMapKeyRef:
                      name: catalogue-api-config
                      key: DB_NAME
              command: ["/bin/sh", "-c"]
              args:
                - |
                  set -eu                                         # s'arrêter à la première erreur
                  fichier="/backup/${PGDATABASE}-$(date -u +%Y%m%dT%H%MZ).dump"   # horodatage UTC, sans ambiguïté
                  pg_dump --format=custom --file="${fichier}.partiel"            # format compressé, pour pg_restore
                  pg_restore --list "${fichier}.partiel" > /dev/null             # l'archive est lisible
                  mv "${fichier}.partiel" "${fichier}"            # n'apparaît sous son nom final qu'une fois complète
                  find /backup -name '*.partiel' -delete          # restes d'exécutions échouées
                  find /backup -name '*.dump' -mtime +7 -delete   # rétention : plus de 7 jours pleins → supprimé
                  ls -lh /backup                                  # visible dans kubectl logs
              resources:
                requests:
                  cpu: 250m
                  memory: 256Mi
                limits:
                  memory: 512Mi
              securityContext:
                allowPrivilegeEscalation: false
                readOnlyRootFilesystem: true
                capabilities:
                  drop: ["ALL"]
              volumeMounts:
                - name: backups
                  mountPath: /backup
                - name: tmp
                  mountPath: /tmp
          volumes:
            - name: backups
              persistentVolumeClaim:
                claimName: postgres-backups
            - name: tmp
              emptyDir: {}
```

> [!TIP]
> **Pourquoi `.partiel` puis `mv`** : si le Pod est tué en plein dump (délai dépassé, nœud
> évincé), il reste un fichier tronqué. Avec le suffixe, un fichier `.dump` est toujours un
> dump **complet et vérifié** par `pg_restore --list`, et la purge suivante nettoie les
> restes.

### 🔒 Passer à travers les NetworkPolicy

Depuis [l'exemple 5](05-exposition-networkpolicy.md), `default-deny` bloque tout : le Pod
de sauvegarde ne joint pas `postgres`, et `postgres` n'accepte que l'API. Les NetworkPolicy
**s'additionnent** : plutôt que de modifier la policy `postgres`, on en ajoute deux, qui
vivent et disparaissent avec la sauvegarde.

Fichier `postgres-backup-networkpolicies.yaml` :

```yaml
# Le Pod de sauvegarde : rien n'entre, il ne sort que vers la base (le DNS passe par allow-dns)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: postgres-backup
  namespace: boutique
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: postgres-backup
      app.kubernetes.io/component: backup
  policyTypes:
    - Ingress
    - Egress
  egress:
    - to:
        - podSelector:
            matchLabels:
              app.kubernetes.io/name: postgres
              app.kubernetes.io/component: database
      ports:
        - protocol: TCP
          port: 5432
---
# La base : accepte AUSSI le Pod de sauvegarde (s'ajoute à la policy "postgres" de l'exemple 5)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: postgres-from-backup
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
              app.kubernetes.io/name: postgres-backup
              app.kubernetes.io/component: backup
      ports:
        - protocol: TCP
          port: 5432
```

### 🚀 Appliquer et vérifier

```bash
kubectl apply -f postgres-backups-pvc.yaml \
              -f postgres-backup-networkpolicies.yaml \
              -f postgres-backup-cronjob.yaml

# Ne pas attendre 1 h 15 : créer un Job immédiatement à partir du modèle du CronJob
kubectl create job --from=cronjob/postgres-backup backup-manuel -n boutique
kubectl wait --for=condition=complete job/backup-manuel -n boutique --timeout=15m
kubectl logs job/backup-manuel -n boutique

kubectl get cronjob postgres-backup -n boutique
kubectl get jobs -n boutique -l app.kubernetes.io/name=postgres-backup
```

Sortie typique :

```
total 36M
-rw-r--r-- 1 postgres postgres 36M Oct 29 20:41 catalogue-20261029T2041Z.dump

NAME              SCHEDULE     TIMEZONE       SUSPEND   ACTIVE   LAST SCHEDULE   AGE
postgres-backup   15 1 * * *   Europe/Paris   False     0        <none>          4m

NAME            STATUS     COMPLETIONS   DURATION   AGE
backup-manuel   Complete   1/1           38s        3m
```

Les Jobs planifiés s'appellent `postgres-backup-<nombre>` : le suffixe est l'heure
d'échéance, exprimée en minutes depuis 1970.

### ♻️ Restaurer

Une sauvegarde **jamais restaurée** n'est qu'une hypothèse. La restauration est un Job
ponctuel, lancé à la main, qui reprend les mêmes labels pour profiter des mêmes
NetworkPolicy. Fichier `postgres-restore-job.yaml` :

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: postgres-restore
  namespace: boutique
spec:
  backoffLimit: 0                    # pas de nouvelle tentative automatique sur une restauration
  ttlSecondsAfterFinished: 86400     # supprimé (avec son Pod) 24 h après la fin
  template:
    metadata:
      labels:
        app.kubernetes.io/name: postgres-backup     # mêmes labels → mêmes NetworkPolicy
        app.kubernetes.io/component: backup
        app.kubernetes.io/part-of: boutique
    spec:
      restartPolicy: Never
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 999
        runAsGroup: 999
        fsGroup: 999
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: pg-restore
          image: docker.io/library/postgres:18.6
          env:
            - name: PGHOST
              value: postgres
            - name: PGUSER
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials
                  key: username
            - name: PGPASSWORD
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials
                  key: password
            - name: PGDATABASE
              valueFrom:
                configMapKeyRef:
                  name: catalogue-api-config
                  key: DB_NAME
            - name: DUMP
              value: /backup/catalogue-20261029T0015Z.dump   # fichier choisi parmi ceux listés par la sauvegarde
          command: ["/bin/sh", "-c"]
          args:
            - pg_restore --clean --if-exists --no-owner --single-transaction --dbname="$PGDATABASE" "$DUMP"
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          volumeMounts:
            - name: backups
              mountPath: /backup
              readOnly: true         # une restauration ne doit jamais abîmer les sauvegardes
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: backups
          persistentVolumeClaim:
            claimName: postgres-backups
        - name: tmp
          emptyDir: {}
```

Déroulé, API arrêtée pour qu'aucune écriture ne se mélange à la restauration :

```bash
kubectl scale deployment catalogue-api -n boutique --replicas=0   # l'HPA se met en pause tant que replicas vaut 0
kubectl apply -f postgres-restore-job.yaml
kubectl wait --for=condition=complete job/postgres-restore -n boutique --timeout=30m
kubectl logs job/postgres-restore -n boutique
kubectl scale deployment catalogue-api -n boutique --replicas=3   # l'HPA reprend la main
```

> [!NOTE]
> **L'HPA et `replicas: 0`** : quand la cible est à 0 réplica et que `minReplicas` est
> supérieur à 0, l'HPA se désactive (`ScalingActive=False`) au lieu de remonter
> immédiatement. C'est le mode maintenance prévu par Kubernetes ; il prend fin dès que l'on
> remet un nombre de réplicas non nul.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Heure d'été** : en `Europe/Paris`, le dernier dimanche de mars, on passe de 2 h à
>   3 h (l'heure de 2 h à 3 h n'existe pas) ; le dernier dimanche d'octobre, on revient de
>   3 h à 2 h (l'heure de 2 h à 3 h est vécue deux fois). Une planification dans ce créneau
>   (`15 2 * * *`) peut être sautée ou doublée ces jours-là : d'où 1 h 15.
> - **Même cluster, même région** : ce PVC disparaît avec le cluster, le groupe de
>   ressources ou la région. Une vraie stratégie copie chaque dump **hors du cluster**
>   (Azure Blob d'une autre région, avec immutabilité), par exemple avec `azcopy` et une
>   *workload identity* : c'est l'étape grisée du schéma.
> - **Le dump contient toute la base en clair** : quiconque peut monter
>   `postgres-backups` lit les données. Or la CI de [l'exemple 7](07-rbac.md) peut créer des
>   Deployments, donc des Pods qui montent ce PVC : même limite que pour les Secrets, à
>   traiter par une politique d'admission ou en sortant les sauvegardes du namespace.
> - **`pg_dump` est une sauvegarde logique** : cohérente, mais lente sur une grosse base, et
>   elle ne permet de revenir qu'à l'heure du dump (jusqu'à 24 h de pertes ici). Pour une
>   restauration à la seconde près (*point-in-time recovery*), il faut l'archivage continu
>   des WAL : un Operator comme CloudNativePG ou une base managée le fournissent.
> - **Surveiller l'échec, pas seulement le succès** : un CronJob qui échoue toutes les nuits
>   ne prévient personne. Alerter sur l'âge de la dernière sauvegarde réussie
>   (`status.lastSuccessfulTime` du CronJob, ou la métrique kube-state-metrics
>   `kube_cronjob_status_last_successful_time`) : c'est l'alerte ④ de
>   [l'exemple 9](09-observabilite-prometheus.md).

## Références

- [CronJob (doc officielle)](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)
- [Jobs (doc officielle)](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [Automatic Cleanup for Finished Jobs (TTL)](https://kubernetes.io/docs/concepts/workloads/controllers/ttlafterfinished/)
- [PostgreSQL : pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [PostgreSQL : pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
- [Horizontal Pod Autoscaling : désactivation implicite (replicas à 0)](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#implicit-maintenance-mode-deactivation)
