# Reading: Metrics Collection with Prometheus-Compatible Tools

**Module:** Observability
**Activity type:** Reading (Learn)
**Objective:** Explain the pull-based Prometheus collection model.

## Vocabulary

| Term | Meaning |
|---|---|
| Metric | A named numerical measurement, optionally qualified by labels. |
| Sample | A single numeric value associated with a time series at a point in time. |
| Time series | The unique combination of a metric name and its complete label set, tracked across time. |
| Label | A key-value dimension attached to a metric. Every unique label combination creates a distinct time series. |
| Exporter | A process that translates application or system state into a metrics endpoint that a collector can scrape. |
| Scrape | An HTTP request made by Prometheus to retrieve the current metrics exposed by a target. |
| Target | A network endpoint from which Prometheus attempts to collect metrics. |
| Counter | A cumulative metric that normally increases and may reset when its process restarts. |
| Gauge | A metric that may increase or decrease and represents a current value or state. |
| PromQL | The Prometheus Query Language used to select, aggregate, and calculate over time-series data. |
| Cardinality | The number of distinct time series produced by metric and label combinations. |
| Service discovery | A mechanism that dynamically supplies scrape targets instead of listing every endpoint statically. |

## Instruction

Prometheus normally collects metrics by pulling an HTTP endpoint on a schedule. An instrumented application or exporter publishes its current measurements, and Prometheus assigns a scrape timestamp when it stores each successful response. This differs from log collection: metrics are intentionally structured numerical series rather than arbitrary event text. A series is identified by its metric name and complete label set. For example, lab_up{component="exporter"} and lab_up{component="database"} are separate series even though they share a metric name.

Metric type and naming choices communicate intended behavior. A counter represents cumulative work, such as requests handled. It should not be treated as a directly comparable rate because it can reset when a process restarts. PromQL functions such as rate or increase account for ordinary counter resets. A gauge represents a current quantity or state, such as queue depth, temperature, or whether a component considers itself ready. Histograms and summaries describe distributions, but they require additional design decisions and are outside the minimal exporter in this lab.

Each scrape job defines one or more targets, a scrape interval, and a timeout. Prometheus automatically adds identifying labels such as job and instance. The generated up series is 1 when the most recent scrape succeeded and 0 when it failed. An up value of 1 proves only that the endpoint was collected successfully; it does not prove that every application dependency is healthy. Application-specific health therefore needs its own well-defined metric or a separate probing system.

Labels must be bounded. Labels such as region, method, or a small status class can be useful. Values such as user IDs, request IDs, full URLs, timestamps, or arbitrary error messages can create an unbounded number of series. Excessive cardinality increases memory, storage, query, and operational costs. Metrics must also avoid secrets and sensitive personal data because label values and samples are commonly retained, replicated, queried, and displayed.

Prometheus-compatible systems often share the exposition format, parts of the HTTP API, PromQL behavior, or remote-write protocol, but compatibility is not absolute. Query functions, tenancy, retention, rule evaluation, and operational architecture can differ. Instrumentation should follow stable conventions, while deployment-specific behavior must be validated against the selected backend. This lab uses a local Prometheus server so that scraping, target status, storage, and querying can be observed without changing any existing monitoring service.

## Architecture

### components
A Python exporter bound to 127.0.0.1:9108.
A Prometheus server bound to 127.0.0.1:9090.
A static scrape job named class87-exporter.
A dedicated Prometheus TSDB directory under /opt/lab-classroom/class87/data/.
Prometheus HTTP API queries issued locally with Python.

### data_flow
The exporter creates current metric text when /metrics is requested.
Prometheus requests the exporter every five seconds.
Prometheus parses the response, attaches job and instance labels, and stores samples in its local TSDB.
The learner queries current samples through /api/v1/query and inspects target state through /api/v1/targets.

### boundaries
All lesson-created files, logs, PID records, and time-series data remain beneath /opt/lab-classroom/class87/. Both HTTP listeners use loopback addresses so they are not intentionally exposed to other hosts.

### port_map
### 127.0.0.1:9090
Prometheus web interface and HTTP API

### 127.0.0.1:9108
Class 87 exporter metrics endpoint

## Required reading

- Prometheus overview: https://prometheus.io/docs/introduction/overview/
- Prometheus metric types: https://prometheus.io/docs/concepts/metric_types/
- Prometheus exposition formats: https://prometheus.io/docs/instrumenting/exposition_formats/
- Prometheus configuration reference: https://prometheus.io/docs/prometheus/latest/configuration/configuration/
- Prometheus querying basics: https://prometheus.io/docs/prometheus/latest/querying/basics/

## References

- Prometheus documentation: https://prometheus.io/docs/
- Prometheus data model: https://prometheus.io/docs/concepts/data_model/
- Prometheus metric and label naming: https://prometheus.io/docs/practices/naming/
- Prometheus instrumentation practices: https://prometheus.io/docs/practices/instrumentation/
- Prometheus storage documentation: https://prometheus.io/docs/prometheus/latest/storage/
- Prometheus HTTP API: https://prometheus.io/docs/prometheus/latest/querying/api/
- OpenMetrics specification: https://openmetrics.io/
- VictoriaMetrics documentation: https://docs.victoriametrics.com/
- Grafana Mimir documentation: https://grafana.com/docs/mimir/latest/
- Thanos documentation: https://thanos.io/
