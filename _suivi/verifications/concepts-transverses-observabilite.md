# Vérification — Concepts transverses/observabilite.md

Double vérification de [observabilite.md](../../Concepts transverses/observabilite.md).

Nouvelle note C5. Sources : doc OpenTelemetry (dépôt opentelemetry.io et semantic-conventions), doc Prometheus, glossaire OpenSLO, Sloth. Le livre SRE de Google (sre.google) n'est pas téléchargeable ici : rien n'en est cité.

Point ajusté pendant la vérification : « les SLA sont en général moins exigeants que les SLO » retiré du schéma (non sourcé) ; le SLA est défini d'après OpenSLO.

```yaml
note: Concepts transverses/observabilite.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'observabilité : comprendre de l''extérieur, questions imprévues'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/observability-primer.md
    citation: 'Observability lets you understand a system from the outside by letting you ask

  questions about that system without knowing its inner workings.'
  - affirmation: l'application doit émettre traces, métriques, logs
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/observability-primer.md
    citation: the application code must emit
  - affirmation: 'métriques : agrégats numériques dans le temps'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/observability-primer.md
    citation: '**Metrics** are aggregations over a period of time of numeric data about your

  infrastructure or application.'
  - affirmation: 'logs structurés : schéma stable, préférés en production'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/signals/logs.md
    citation: Structured logs are preferred in production because their stable schema makes
  - affirmation: 'profils : signal alpha'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/signals/profiles.md
    citation: '**Status**: [Alpha](/docs/specs/otel/document-status/)'
  - affirmation: 'counter : ne fait que monter, remis à zéro au redémarrage'
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/concepts/metric_types.md
    citation: value can only increase or be reset to zero on restart.
  - affirmation: 'gauge : monte et descend'
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/concepts/metric_types.md
    citation: 'A _gauge_ is a metric that represents a single numerical value that can

  arbitrarily go up and down.'
  - affirmation: 'histogram : seaux et somme'
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/concepts/metric_types.md
    citation: 'A _histogram_ records observations (usually things like request durations or

  response sizes) by counting them in configurable buckets.'
  - affirmation: histogram_quantile côté serveur
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/concepts/metric_types.md
    citation: Use the [`histogram_quantile()`
  - affirmation: 'summary : quantiles calculés par le programme, non agrégeables'
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/practices/histograms.md
    citation: you cannot aggregate quantiles (e.g. to calculate the total 90th percentile
  - affirmation: 'OTel : API, SDK, OTLP'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/components.md
    citation: '- **API:** Defines data types and operations for generating and correlating'
  - affirmation: 'Collector : recevoir, traiter, exporter vers plusieurs outils'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/components.md
    citation: 'The OpenTelemetry Collector is a vendor-agnostic proxy that can receive,

  process, and export telemetry data.'
  - affirmation: 'Collector : receivers, processors, exporters'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/collector/architecture.md
    citation: '- A set of [receivers](#receivers) that collect the data.'
  - affirmation: 'conventions sémantiques : noms communs'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/semantic-conventions.md
    citation: 'description: Common names for different kinds of operations and data.'
  - affirmation: attribut http.request.method
    source: https://raw.githubusercontent.com/open-telemetry/semantic-conventions/main/docs/http/http-spans.md
    citation: '`{http.request.method}`'
  - affirmation: attribut k8s.pod.name stable
    source: https://raw.githubusercontent.com/open-telemetry/semantic-conventions/main/docs/registry/attributes/k8s.md
    citation: '`k8s.pod.name`'
  - affirmation: 'ressource : service.name, OTEL_SERVICE_NAME'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/resources/index.md
    citation: '`service.name`, which represents the logical name of the service.'
  - affirmation: 'instrumentation sans code : opérateur OpenTelemetry'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/platforms/kubernetes/operator/automatic.md
    citation: An implementation of auto-instrumentation using the OpenTelemetry Operator.
  - affirmation: 'propagation : traceparent, W3C Trace Context'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/context-propagation/index.md
    citation: '[W3C TraceContext](https://www.w3.org/TR/trace-context/) specification.'
  - affirmation: 'head sampling : décision au plus tôt, sans voir la trace'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: 'Head sampling is a sampling technique used to make a sampling decision as early

  as possible.'
  - affirmation: 'head : impossible de garder toutes les traces en erreur'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: The primary downside to head sampling is that it is not possible to make a
  - affirmation: 'tail sampling : décision sur la trace (presque) complète'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: 'Tail sampling is where the decision to sample a trace takes place by considering

  all or most of the spans within the trace.'
  - affirmation: 'tail sampling : processeur du Collector'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/sampling/index.md
    citation: '- [Tail Sampling Processor](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor)'
  - affirmation: 'SLI : mesure du point de vue de l''utilisateur'
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/observability-primer.md
    citation: A good SLI measures your service from the perspective of your users.
  - affirmation: 'SLI : définition OpenSLO'
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: A carefully defined quantitative measure of some aspect of the level of service that is
  - affirmation: 'SLO : cible mesurée par un SLI'
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: A target value or range of values for a service level that is measured by an SLI.
  - affirmation: 'SLA : contrat avec conséquences'
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: An explicit or implicit contract with your users that includes consequences of
  - affirmation: fenêtre de temps
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: Time in which reliability of service is measured and calculated.
  - affirmation: budget d'erreur
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: A measurement that allows us to see how much SLO can be violated in a given period of time.
  - affirmation: méthode Occurrences
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: Error budget calculation method. It is calculated by counting the number of good events in the total count
  - affirmation: méthode TimeSlices
    source: https://raw.githubusercontent.com/OpenSLO/OpenSLO/main/glossary/README.md
    citation: Error budget calculation method. This method uses ratio of good slices to total slices in budgeting
  - affirmation: 'Sloth : alertes multi-fenêtres, multi-taux'
    source: https://raw.githubusercontent.com/slok/sloth/main/README.md
    citation: Autogenerates Prometheus SLO [multi window multi burn][mwmb] alert rules (Page and warning).
  - affirmation: budget pour décider ; SLO à 100 % ; alerter sur les symptômes
    source: https://raw.githubusercontent.com/open-telemetry/opentelemetry.io/main/content/en/docs/concepts/observability-primer.md
    manuel: 'pratiques SRE (livre SRE de Google, sre.google non téléchargeable ici) : présentées comme conseils dans la note'
  - affirmation: noms de la métrique d'exemple selon la bibliothèque
    source: https://raw.githubusercontent.com/prometheus/docs/main/docs/concepts/metric_types.md
    manuel: 'exemple PromQL : noms de métriques et labels illustratifs, signalés comme dépendant de la bibliothèque'
```
