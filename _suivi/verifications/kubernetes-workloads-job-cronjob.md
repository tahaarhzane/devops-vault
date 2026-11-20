# Vérification — Kubernetes/workloads-job-cronjob.md

Double vérification de [workloads-job-cronjob.md](../../Kubernetes/workloads-job-cronjob.md).

Re-vérification R1 (note écrite avant la mise en place des fiches).

Compléments : index d'un Indexed Job aussi en label (1.28) et en variable `JOB_COMPLETION_INDEX` ; le Job terminé reste aussi dans l'API (pas seulement ses Pods) ; lien vers l'exemple 8.

```yaml
note: Kubernetes/workloads-job-cronjob.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Job : nombre de terminaisons réussies'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: of successful completions is reached, the task (ie, Job) is complete.
  - affirmation: 'Job non parallèle : completions et parallelism non définis'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: For a _non-parallel_ Job, you can leave both `.spec.completions` and `.spec.parallelism` unset.
  - affirmation: file de travail
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: For a _work queue_ Job, you must leave `.spec.completions` unset, and set `.spec.parallelism` to
  - affirmation: 'Indexed Job : annotation'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: '  - The Pod annotation `batch.kubernetes.io/job-completion-index`.'
  - affirmation: aussi en label depuis 1.28
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: '  - The Pod label `batch.kubernetes.io/job-completion-index` (for v1.28 and later).'
  - affirmation: variable JOB_COMPLETION_INDEX
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: From the containerized task, in the environment variable `JOB_COMPLETION_INDEX`.
  - affirmation: backoffLimit 6 par défaut
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: The `.spec.backoffLimit` is set by default to 6
  - affirmation: activeDeadlineSeconds
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: The `activeDeadlineSeconds` applies to the duration of the job, no matter how many Pods are created.
  - affirmation: Pods d'un Job terminé gardés
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: When a Job completes, no more Pods are created, but the Pods are [usually](#pod-backoff-failure-policy) not deleted either.
  - affirmation: Job gardé jusqu'à suppression
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/job.md
    citation: The job object also remains after it is completed so that you can view its status.
  - affirmation: 'TTL : nettoyage automatique'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/ttlafterfinished.md
    citation: TTL-after-finished controller cleans up a job, it will delete it cascadingly
  - affirmation: concurrencyPolicy Allow par défaut, Forbid, Replace
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: '* `Allow` (default): The CronJob allows concurrently running Jobs'
  - affirmation: Replace remplace le Job en cours
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: CronJob replaces the currently running Job run with a new Job run
  - affirmation: history limits
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: The `.spec.successfulJobsHistoryLimit` and `.spec.failedJobsHistoryLimit` fields specify
  - affirmation: 'startingDeadlineSeconds : sinon instance sautée'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/cron-jobs.md
    citation: After missing the deadline, the CronJob skips that instance of the Job (future occurrences are still scheduled).
```
