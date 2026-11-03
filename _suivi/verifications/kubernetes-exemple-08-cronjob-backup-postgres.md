# Vérification — Kubernetes/exemples/08-cronjob-backup-postgres.md

Double vérification de [08-cronjob-backup-postgres.md](../../Kubernetes/exemples/08-cronjob-backup-postgres.md).

Re-vérification (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- heure d'été : « 2 h → 3 h vécue deux fois fin octobre » remplacé par le vrai retour (3 h → 2 h, l'heure de 2 h à 3 h vécue deux fois), d'après la base tz ;
- « fuseau UTC sur AKS » sans timeZone : non sourcé, retiré (la doc dit seulement : fuseau local du kube-controller-manager) ;
- rétention `find -mtime +7` : commentaire précisé (plus de 7 jours pleins).

```yaml
note: Kubernetes/exemples/08-cronjob-backup-postgres.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'managed-csi : Standard SSD'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-storage.md
    citation: '| `managed-csi` | Uses Azure Standard SSD locally redundant storage (LRS) to create a managed disk.'
  - affirmation: classes AKS en WaitForFirstConsumer
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: 'The default storage classes use `volumeBindingMode: WaitForFirstConsumer` class.'
  - affirmation: batch/v1 ; batch/v1beta1 retiré en 1.25
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/using-api/deprecation-guide.md
    citation: The **batch/v1beta1** API version of CronJob is no longer served as of v1.25.
  - affirmation: timeZone GA en 1.27
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: '{{< feature-state for_k8s_version="v1.27" state="stable" >}}'
  - affirmation: 'sans timeZone : fuseau local du kube-controller-manager'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: interprets schedules relative to its local time zone.
  - affirmation: 'concurrencyPolicy : Allow par défaut, Forbid saute l''exécution'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: previous Job run hasn't finished yet, the CronJob skips the new Job run.
  - affirmation: Allow par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: '* `Allow` (default): The CronJob allows concurrently running Jobs'
  - affirmation: 'startingDeadlineSeconds : délai de démarrage, sinon instance sautée'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: After missing the deadline, the CronJob skips that instance of the Job (future occurrences are still scheduled).
  - affirmation: successfulJobsHistoryLimit défaut 3
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: jobs to keep. The default value is `3`.
  - affirmation: failedJobsHistoryLimit défaut 1
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: The default value is `1`. Setting this field to `0` will not keep any failed jobs.
  - affirmation: suspend
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: If you do set that field to true, all subsequent executions are suspended
  - affirmation: backoffLimit défaut 6
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: The `.spec.backoffLimit` is set by default to 6
  - affirmation: 'activeDeadlineSeconds : Pods arrêtés, Job en échec'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: 'Once a Job reaches `activeDeadlineSeconds`, all of its running Pods are terminated and the Job status will become `type: Failed` with `reason: DeadlineExceeded`.'
  - affirmation: restartPolicy Never ou OnFailure seulement
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: equal to `Never` or `OnFailure` is allowed.
  - affirmation: 'ttlSecondsAfterFinished : suppression du Job et de ses Pods'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/ttlafterfinished.md
    citation: TTL-after-finished controller cleans up a job, it will delete it cascadingly
  - affirmation: UID et GID 999 dans l'image postgres
    source: https://raw.githubusercontent.com/docker-library/postgres/master/18/trixie/Dockerfile
    citation: useradd -r -g postgres --uid=999
  - affirmation: pg_dump ne lit pas un serveur plus récent que lui
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_dump.sgml
    citation: it will refuse to even try, rather than risk making an invalid dump.
  - affirmation: format custom compressé par défaut
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_dump.sgml
    citation: This format is compressed by default using <literal>gzip</literal>
  - affirmation: 'pg_restore --list : table des matières de l''archive'
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_restore.sgml
    citation: List the table of contents of the archive.
  - affirmation: --if-exists avec --clean
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_restore.sgml
    citation: in <option>--clean</option> mode.
  - affirmation: --no-owner
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_restore.sgml
    citation: "Do not output commands to set\n        ownership of objects to match the original database."
  - affirmation: '--single-transaction : tout ou rien'
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/ref/pg_restore.sgml
    citation: This ensures that either all the commands complete successfully, or no changes are applied.
  - affirmation: variables libpq PGHOST, PGUSER, PGPASSWORD, PGDATABASE
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/libpq.sgml
    citation: <envar>PGPASSWORD</envar>
  - affirmation: PGHOST
    source: https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/doc/src/sgml/libpq.sgml
    citation: <envar>PGHOST</envar> behaves the same as the
  - affirmation: NetworkPolicy additives
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: Network policies do not conflict; they are additive.
  - affirmation: kubectl create job --from=cronjob
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    manuel: syntaxe kubectl create job --from=cronjob/<nom> relue (aide kubectl create job) ; déjà utilisée dans l'exemple 12
  - affirmation: colonnes de kubectl get cronjob (dont Timezone)
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/pkg/printers/internalversion/printers.go
    citation: '{Name: "Timezone", Type: "string"'
  - affirmation: 'nom des Jobs : minutes depuis 1970'
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/pkg/controller/cronjob/utils.go
    citation: // getTimeHashInMinutes returns Unix Epoch Time in minutes
  - affirmation: format du nom
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/pkg/controller/cronjob/cronjob_controllerv2.go
    citation: return fmt.Sprintf("%s-%d", cj.Name, getTimeHashInMinutes(scheduledTime))
  - affirmation: 'HPA : cible à 0 et minReplicas > 0 → ScalingActive false jusqu''à reprise'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md
    citation: stops adjusting the target (and sets the `ScalingActive` Condition on itself to `false`) until you reactivate it by manually adjusting the target's desired replica count or HPA's minimum replica count.
  - affirmation: 'heure d''été UE : dernier dimanche de mars, 1 h UTC'
    source: https://raw.githubusercontent.com/eggert/tz/main/europe
    citation: "Rule\tEU\t1981\tmax\t-\tMar\tlastSun\t 1:00u\t1:00\tS"
  - affirmation: 'retour : dernier dimanche d''octobre, 1 h UTC'
    source: https://raw.githubusercontent.com/eggert/tz/main/europe
    citation: "Rule\tEU\t1996\tmax\t-\tOct\tlastSun\t 1:00u\t0\t-"
  - affirmation: 'find -mtime +7 : plus de 7 jours pleins'
    source: https://www.gnu.org/software/findutils/manual/html_mono/find.html
    manuel: 'manuel GNU find (non téléchargeable ici) : l''âge en jours est tronqué, +7 = strictement plus de 7 ; donc au moins 8 jours'
  - affirmation: PITR par archivage des WAL, fourni par CloudNativePG
    source: https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/main/docs/src/recovery.md
    citation: A valid WAL archive is required to perform PITR.
  - affirmation: 'CloudNativePG : PITR'
    source: https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/main/docs/src/recovery.md
    citation: feature-rich, supporting **Point-In-Time Recovery (PITR)**
  - affirmation: métrique kube_cronjob_status_last_successful_time
    source: https://raw.githubusercontent.com/kubernetes/kube-state-metrics/main/docs/metrics/workload/cronjob-metrics.md
    citation: kube_cronjob_status_last_successful_time
  - affirmation: 'créer des workloads : accès implicite à ce qu''ils montent'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: PersistentVolumes that can be mounted in Pods.
  - affirmation: 'politique de l''exemple 11 : labels et images de la sauvegarde conformes'
    source: Kubernetes/exemples/11-politique-admission.md
    manuel: 'relu : les Pods de sauvegarde et de restauration portent app.kubernetes.io/name et part-of=boutique, image docker.io/library/postgres: autorisée'
```
