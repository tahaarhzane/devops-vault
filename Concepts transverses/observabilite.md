---
titre: Observabilité (métriques, logs, traces, OpenTelemetry, SLO)
domaine: Concepts transverses
tags: [observabilite, opentelemetry, metriques, logs, traces, slo, sli, budget-erreur, prometheus]
derniere_revision: 2026-11-20
---

# Observabilité

## Contexte

La **supervision** répond aux questions qu'on avait prévues (« le CPU dépasse-t-il 80 % ? »).
L'**observabilité** permet de comprendre un système **de l'extérieur**, en lui posant des
questions qu'on n'avait pas prévues : « pourquoi ces requêtes-là sont-elles lentes depuis
10 h ? ». Pour cela, l'application doit émettre des **signaux** suffisamment riches :
traces, métriques et logs.

Cette note donne les concepts communs à tous les outils. Leur mise en œuvre est ailleurs :
dans le cluster ([observabilite-cluster.md](../Kubernetes/observabilite-cluster.md)), avec
Prometheus sur le fil rouge ([exemple 9](../Kubernetes/exemples/09-observabilite-prometheus.md)),
avec une plateforme SaaS ([dynatrace.md](../Kubernetes/dynatrace.md)).

## Notes

### 🗺️ Vue d'ensemble

![Observabilité : des signaux aux SLO](assets/observabilite-signaux-slo.svg)

### 📶 Les signaux

| Signal | Ce que c'est | Répond à | Coût |
|---|---|---|---|
| **Métriques** | agrégats numériques dans le temps (taux d'erreur, CPU, requêtes par seconde) | combien, à quelle vitesse, depuis quand ? | faible, si peu de combinaisons de labels |
| **Logs** | enregistrements horodatés, de préférence **structurés** (schéma stable : noms et types des champs) | que s'est-il passé, ligne par ligne ? | volume élevé |
| **Traces** | le parcours d'**une** requête à travers les services, découpé en **spans** (une opération chacun) | par où est-elle passée, où a-t-elle perdu son temps ? | souvent échantillonnées |
| **Profils** | où le code consomme CPU et mémoire, fonction par fonction | quelle fonction coûte ? | signal OpenTelemetry encore **alpha** |

Les signaux valent surtout **ensemble** : un log qui porte l'identifiant de la trace mène à
la requête complète ; une métrique d'erreurs qui grimpe mène aux traces en erreur.

### 📈 Les types de métriques

| Type (Prometheus) | Comportement | Exemple |
|---|---|---|
| **Counter** | ne fait que monter (remis à zéro au redémarrage) ; on en lit le **taux** | requêtes servies, erreurs |
| **Gauge** | monte et descend | mémoire utilisée, connexions ouvertes |
| **Histogram** | compte les observations par **seaux** (*buckets*), plus leur somme | durées de requêtes : percentiles calculés côté serveur |
| **Summary** | calcule des quantiles côté client | durées, quand l'agrégation entre instances n'est pas nécessaire |

> [!WARNING]
> **Cardinalité** : chaque combinaison de valeurs de labels est une série à stocker. Un label
> qui contient un identifiant client ou une URL complète crée des millions de séries. Ces
> détails vont dans les logs ou les traces, pas dans les labels de métriques.

### 🧰 OpenTelemetry

**OpenTelemetry** (OTel) est le standard ouvert pour produire et transporter ces signaux,
indépendamment de l'outil qui les stocke.

| Composant | Rôle |
|---|---|
| **API** | types et opérations pour produire et relier les signaux |
| **SDK** | l'implémentation par langage : configuration, traitement, export |
| **OTLP** | le protocole de transport des signaux, commun à tous les outils |
| **Collector** | intermédiaire neutre : **receivers** (OTLP, Prometheus, Jaeger…), **processors** (enrichir, filtrer, échantillonner), **exporters** (vers un ou plusieurs outils) |
| **Conventions sémantiques** | noms communs des attributs (`http.request.method`, `k8s.pod.name`…), pour que les données se comparent d'un service à l'autre |
| **Ressource** | ce qui produit les données ; `service.name` (variable `OTEL_SERVICE_NAME`) en est l'attribut principal |

Deux façons d'instrumenter : **dans le code** (SDK et bibliothèques instrumentées), ou
**sans code** (agent ou injection, par exemple l'opérateur OpenTelemetry ou un
[module de code Dynatrace](../Kubernetes/dynatrace.md)).

**Propagation du contexte** : pour qu'une trace suive une requête d'un service à l'autre,
chaque appel transmet l'identifiant de trace, dans l'en-tête `traceparent` défini par la
recommandation **W3C Trace Context**.

**Échantillonnage des traces** :

| | Head sampling | Tail sampling |
|---|---|---|
| Décision | au début de la trace, sans la voir en entier | une fois la trace complète (ou presque) |
| Où | dans le SDK | dans le Collector |
| Garde toutes les traces en erreur ? | non, impossible à prévoir au début | oui, c'est son intérêt |
| Coût | faible | il faut garder les spans en mémoire le temps de décider |

### 🎯 SLI, SLO, SLA et budget d'erreur

| Terme | Définition | Fil rouge |
|---|---|---|
| **SLI** (*Service Level Indicator*) | mesure d'un aspect du service, idéalement **du point de vue de l'utilisateur** | part des requêtes `catalogue-api` servies sans erreur en moins de 300 ms |
| **SLO** (*Service Level Objective*) | valeur cible du SLI sur une **fenêtre de temps** | 99,5 % sur 28 jours glissants |
| **SLA** (*Service Level Agreement*) | contrat avec les utilisateurs, qui contient des SLO et prévoit des conséquences s'ils ne sont pas tenus | contrat du client de la boutique |
| **Budget d'erreur** | ce que le SLO autorise à rater sur la fenêtre | 0,5 % des requêtes de la période |

Deux façons de compter le budget (vocabulaire OpenSLO) :

| Méthode | Compte | Exemple |
|---|---|---|
| **Occurrences** | les **événements** bons sur le total | 99,5 % des requêtes de 28 jours sous 300 ms |
| **Time slices** | les **tranches de temps** bonnes sur le total | 99,5 % des minutes de 28 jours où la latence est restée sous 300 ms |

Le SLI en PromQL, avec un histogramme de durées (les noms dépendent de la bibliothèque
d'instrumentation) :

```promql
# part des requêtes réussies servies en moins de 300 ms, sur 5 minutes
sum(rate(http_server_request_duration_seconds_bucket{service="catalogue-api", code!~"5..", le="0.3"}[5m]))
  /
sum(rate(http_server_request_duration_seconds_count{service="catalogue-api"}[5m]))
```

**Alerter sur le budget** : plutôt qu'une alerte par cause (CPU, mémoire…), on alerte
quand le budget est consommé **trop vite** (taux de consommation, *burn rate*), en
regardant **deux fenêtres** à la fois (une longue, pour la tendance, une courte, pour savoir
si le problème dure encore). Des outils comme **Sloth** génèrent ces règles d'alerte
Prometheus à partir d'une simple définition de SLO.

> [!TIP]
> Le budget d'erreur sert aussi à **décider** : tant qu'il en reste, l'équipe livre ; quand
> il est épuisé, elle priorise la fiabilité. Un SLO à 100 % ne laisse aucune marge pour
> livrer ni pour les pannes inévitables des dépendances.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Instrumenter d'abord ce que voit l'utilisateur** : latence, erreurs et débit des
>   requêtes. Les métriques d'infrastructure expliquent ; elles ne disent pas si les
>   utilisateurs souffrent.
> - **Logs non structurés** : impossibles à filtrer de façon fiable. Écrire des logs
>   structurés (JSON), avec l'identifiant de trace.
> - **Échantillonnage et coûts** : sans échantillonnage, les traces coûtent vite plus que
>   tout le reste ; avec un échantillonnage *head* seul, des traces en erreur manquent.
> - **Un format, un outil de corrélation** : mélanger des noms d'attributs maison et les
>   conventions OpenTelemetry empêche de relier les signaux. Suivre les conventions.
> - **Des SLO que personne ne regarde** : un SLO n'a de valeur que s'il décide de quelque
>   chose (alerte, priorité de l'équipe). Peu de SLO, revus régulièrement.

## Références

- [OpenTelemetry : notions d'observabilité](https://opentelemetry.io/docs/concepts/observability-primer/)
- [OpenTelemetry : signaux](https://opentelemetry.io/docs/concepts/signals/)
- [OpenTelemetry : composants](https://opentelemetry.io/docs/concepts/components/)
- [OpenTelemetry : échantillonnage](https://opentelemetry.io/docs/concepts/sampling/)
- [OpenTelemetry : propagation du contexte](https://opentelemetry.io/docs/concepts/context-propagation/)
- [Prometheus : types de métriques](https://prometheus.io/docs/concepts/metric_types/)
- [OpenSLO : glossaire](https://github.com/OpenSLO/OpenSLO/blob/main/glossary/README.md)
- [Sloth : SLO Prometheus et alertes multi-fenêtres](https://github.com/slok/sloth)
