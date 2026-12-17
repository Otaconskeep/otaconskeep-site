# Reading: Centralized Logging with Loki-Compatible Tools

**Module:** Observability
**Activity type:** Reading (Learn)
**Objective:** Explain why centralized logging separates collection, storage, labels, and querying.

## Vocabulary

| Term | Meaning |
|---|---|
| centralized logging | A design in which logs from multiple sources are transported to a shared service for storage, search, correlation, and retention. |
| log stream | A sequence of log entries that shares one exact set of Loki labels. |
| label | An indexed key-value pair used to select streams, such as lab="class89" or service="auth". |
| LogQL | Loki's query language for selecting streams, filtering log lines, parsing content, and deriving metrics from logs. |
| line filter | A LogQL operation such as |= "login" that retains entries containing a specified string. |
| range vector | The set of log entries from a selected stream within a duration such as [2h], commonly consumed by functions such as count_over_time. |
| count_over_time | A LogQL range function that counts matching log entries in each selected stream over a stated lookback duration. |
| query_range | The Loki endpoint for evaluating a LogQL expression across an explicit interval, usually with start, end, and step parameters. |
| ring | Loki's mechanism for tracking component membership and ownership of data; this lab uses one loopback instance and an in-memory key-value store. |
| cardinality | The number of distinct label sets. Unbounded values such as request IDs should usually remain in log content rather than becoming labels. |

## Instruction

Centralized logging gives operators one place to search events produced by many applications and hosts. A typical deployment has collectors or agents reading local sources, adding stable metadata, and forwarding batches to a Loki-compatible endpoint. Loki organizes entries into streams. Every unique label set creates a separate stream, so labels should describe bounded operational dimensions such as service, environment, host, or lab. Values that grow without limit, including request IDs, session IDs, timestamps, and user-generated strings, belong in the log line rather than in labels. This distinction controls index cardinality and operational cost.

A Loki query starts with a stream selector such as {lab="class89"}. A line filter can narrow the selected entries: {lab="class89"} |= "login" returns lines containing login. An HTTP 200 response does not prove that a useful match was found; an empty result is also a successful query. Verification must therefore parse the JSON and assert that expected content such as class89, login, or req-004 is present.

Time is equally important. Loki 3.x query_range requests use a default interval when start and end are omitted, and that default can exclude events created earlier in a long lesson. This lab records RFC3339 bounds and sends them explicitly with every query_range call. RFC3339 values are readable, preserve UTC through the Z suffix, and are accepted by the Loki API. Production tools may instead use Unix timestamps with nanosecond precision.

LogQL also turns logs into metrics. The expression count_over_time({lab="class89"}[2h]) counts entries per selected stream in the two hours preceding each evaluation point. Wrapping it with sum combines the per-stream counts: sum(count_over_time({lab="class89"}[2h])). The [2h] selector is a lookback window inside the LogQL expression; the query_range start and end separately control which evaluation points Loki returns. Both concepts matter.

This class uses a single Loki process, filesystem-backed TSDB storage, an in-memory ring, and loopback networking. Setting server.http_listen_address to 127.0.0.1 prevents remote access, while common.instance_addr: 127.0.0.1 prevents Loki from advertising an unintended non-loopback address to its own ring. Analytics reporting is disabled so the lab does not send usage reports. This is an instructional topology, not a high-availability or production architecture.

## Architecture

### components
### name
Synthetic producers

### role
Create JSON log entries representing auth and API services.
### name
Loki HTTP push endpoint

### role
Accept streams at 127.0.0.1:3100/loki/api/v1/push.
### name
Single-node Loki

### role
Index labels, store chunks and TSDB data beneath the class directory, and evaluate LogQL.
### name
curl and jq client

### role
Issue bounded API queries and assert meaningful JSON response content.

### flow
Synthetic producers -> loopback HTTP push API -> Loki TSDB/filesystem storage -> bounded LogQL queries -> jq assertions

### network_scope
127.0.0.1:3100 only

### storage_scope
/opt/lab-classroom/class89/loki/

### production_limitations
Single process and single replica
In-memory ring
Local filesystem object storage
No authentication or TLS
No durable collector queue
No high availability

## Required reading

- Loki documentation: https://grafana.com/docs/loki/latest/
- Loki HTTP API reference: https://grafana.com/docs/loki/latest/reference/loki-http-api/
- LogQL query documentation: https://grafana.com/docs/loki/latest/query/
- Loki storage documentation: https://grafana.com/docs/loki/latest/operations/storage/

## References

- Grafana Loki documentation: https://grafana.com/docs/loki/latest/
- Loki HTTP API: https://grafana.com/docs/loki/latest/reference/loki-http-api/
- LogQL reference: https://grafana.com/docs/loki/latest/query/
- Loki configuration reference: https://grafana.com/docs/loki/latest/configure/
- Loki storage: https://grafana.com/docs/loki/latest/operations/storage/
- Loki labels and structured metadata guidance: https://grafana.com/docs/loki/latest/get-started/labels/
- RFC 3339: https://www.rfc-editor.org/rfc/rfc3339
