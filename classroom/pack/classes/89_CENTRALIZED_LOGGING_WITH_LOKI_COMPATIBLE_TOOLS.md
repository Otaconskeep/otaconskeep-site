# Class 89: Centralized Logging with Loki-Compatible Tools

**Learning objective:** Explain why centralized logging separates collection, storage, labels, and querying.; Configure a single-node Loki 3.x service with an in-memory ring and an explicit loopback instance address.; Disable analytics reporting and keep all writable data beneath the class directory.; Ingest multiple synthetic log streams through Loki's HTTP push API.; Use LogQL stream selectors, line filters, and count_over_time metric queries.; Supply explicit RFC3339 start and end values to every query_range request.; Verify successful queries by asserting expected response content rather than relying only on HTTP status.; Safely identify, stop, and remove the lab without signaling unrelated processes or deleting unrelated paths.
**Bloom level:** Understand / Apply
**Track:** Observability and Operations · **Difficulty:** intermediate · **Duration:** ~105 minutes · **Lab risk:** medium
**Build output:** Build a loopback-only, single-node Loki-compatible logging lab; ingest labeled log events; query them with explicit time bounds; validate response bodies rather than HTTP status alone; and practice safe process and data cleanup.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### tested_design
Loki 3.x single-binary mode on Linux

### required_interfaces
Loki push API at /loki/api/v1/push
Loki query_range API at /loki/api/v1/query_range
Loki label values API at /loki/api/v1/label/lab/values
Loki readiness endpoint at /ready

### platform_notes
Commands assume a Linux /proc filesystem for PID-to-executable verification.
Listener verification uses ss from iproute2.
Python 3 generates portable UTC RFC3339 and nanosecond timestamps.
Configuration fields can change across major Loki releases; validate with the exact staged binary before startup.
The lab is not intended for Loki 2.x or for a distributed production topology.

## Learning objective

- Explain why centralized logging separates collection, storage, labels, and querying.
- Configure a single-node Loki 3.x service with an in-memory ring and an explicit loopback instance address.
- Disable analytics reporting and keep all writable data beneath the class directory.
- Ingest multiple synthetic log streams through Loki's HTTP push API.
- Use LogQL stream selectors, line filters, and count_over_time metric queries.
- Supply explicit RFC3339 start and end values to every query_range request.
- Verify successful queries by asserting expected response content rather than relying only on HTTP status.
- Safely identify, stop, and remove the lab without signaling unrelated processes or deleting unrelated paths.

## Why this matters

Build a loopback-only, single-node Loki-compatible logging lab; ingest labeled log events; query them with explicit time bounds; validate response bodies rather than HTTP status alone; and practice safe process and data cleanup.

## Prerequisites

- Linux command-line familiarity, including processes, environment variables, pipes, and JSON.
- Write access to /opt/lab-classroom/class89/ without modifying any other lab path.
- A Loki 3.x Linux binary staged as /opt/lab-classroom/class89/bin/loki.
- curl for Loki HTTP API requests.
- jq for JSON inspection and body assertions.
- Python 3 for generating RFC3339 timestamps and nanosecond event timestamps.
- ss from the iproute2 package for checking the loopback listener.
- The install, nohup, ps, readlink, kill, and find utilities.
- No production Loki instance may use TCP port 3100 on the lab host.

## Required reading

- Loki documentation: https://grafana.com/docs/loki/latest/
- Loki HTTP API reference: https://grafana.com/docs/loki/latest/reference/loki-http-api/
- LogQL query documentation: https://grafana.com/docs/loki/latest/query/
- Loki storage documentation: https://grafana.com/docs/loki/latest/operations/storage/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Add a third synthetic stream labeled `service="worker"` with at least three current events, keeping all generated files beneath /opt/lab-classroom/class89/.
Write and verify a bounded LogQL query that selects only worker events containing `result=retry`.
Adapt the demonstrated metric expression to calculate `sum(count_over_time({lab="class89",service="worker"} |= "result=retry" [2h]))`. Record explicit start, end, and step parameters and assert that the response contains a positive numeric sample.
Explain why a job ID with millions of possible values should remain in line content instead of becoming a label.
Document one production authentication design and one retention requirement without enabling either in this loopback-only lab.

### submission
Submit the worker payload, the bounded log query, the count_over_time query, jq assertions, and a short cardinality explanation.

## Feynman teach-back

### prompt
Explain the lab to someone who understands files but has never used Loki.

### model_explanation
Each log producer sends timestamped lines plus a small set of stable labels to one service. Loki groups lines with identical labels into streams. Queries first choose streams by labels and then optionally filter their text. Because a valid query can return no lines, checking only that the server replied successfully is insufficient; we inspect the JSON for expected content. We also tell Loki exactly what time interval to search so an older lab event is not missed by a default window. The single-node ring needs an explicit loopback instance address, and the HTTP server is also bound to loopback so this unauthenticated training service is not exposed to the network. count_over_time looks backward over a stated duration and converts matching log entries into numeric samples.

## Retrieval check

1. Why does this lab set both server.http_listen_address and common.instance_addr to 127.0.0.1?
2. Why is curl --fail alone insufficient to verify a Loki query?
3. What is the difference between the query_range start/end parameters and the [2h] selector inside count_over_time?
4. Why should req-004 remain in the log line rather than become a label?
5. What does `{lab="class89"} |= "login"` do?
6. Why does the startup script capture `$!` in the same shell that launches Loki?
7. What security control prevents this lab from sending Loki analytics reports?

## Guided lab

### workspace
/opt/lab-classroom/class89/

### steps
Create private lab directories without touching any path outside the class workspace: `umask 077; install -d -m 0700 /opt/lab-classroom/class89 /opt/lab-classroom/class89/bin /opt/lab-classroom/class89/config /opt/lab-classroom/class89/run /opt/lab-classroom/class89/logs /opt/lab-classroom/class89/queries /opt/lab-classroom/class89/loki/chunks /opt/lab-classroom/class89/loki/rules`.
Confirm that the Loki binary is staged in the lab and inspect its version: `test -x /opt/lab-classroom/class89/bin/loki && /opt/lab-classroom/class89/bin/loki -version`. Do not continue with an unknown or non-3.x binary.
Write `/opt/lab-classroom/class89/config/loki.yaml` with this content:
`auth_enabled: false
analytics:
  reporting_enabled: false
server:
  http_listen_address: 127.0.0.1
  http_listen_port: 3100
  grpc_listen_address: 127.0.0.1
  grpc_listen_port: 9096
common:
  instance_addr: 127.0.0.1
  path_prefix: /opt/lab-classroom/class89/loki
  storage:
    filesystem:
      chunks_directory: /opt/lab-classroom/class89/loki/chunks
      rules_directory: /opt/lab-classroom/class89/loki/rules
  replication_factor: 1
  ring:
    kvstore:
      store: inmemory
schema_config:
  configs:
    - from: 2024-01-01
      store: tsdb
      object_store: filesystem
      schema: v13
      index:
        prefix: class89_index_
        period: 24h
limits_config:
  allow_structured_metadata: true
`.
Validate the configuration before starting the service: `/opt/lab-classroom/class89/bin/loki -config.file=/opt/lab-classroom/class89/config/loki.yaml -verify-config`.
Write `/opt/lab-classroom/class89/run/start-loki.sh` with this content:
`#!/bin/sh
set -eu
base=/opt/lab-classroom/class89
nohup "$base/bin/loki" -config.file="$base/config/loki.yaml" >"$base/logs/loki.log" 2>&1 &
pid=$!
printf '%s\n' "$pid" >"$base/run/loki.pid"
`.
Make it executable with `install -m 0700 /opt/lab-classroom/class89/run/start-loki.sh /opt/lab-classroom/class89/run/start-loki.exec` and run `/opt/lab-classroom/class89/run/start-loki.exec`. The script performs the background launch and `$!` PID capture in the same shell, so the recorded PID is the process started by that shell rather than a value inherited from an unrelated command.
Wait for readiness without treating a mere listener as full readiness: `for attempt in $(seq 1 30); do if curl --silent --show-error --fail http://127.0.0.1:3100/ready > /opt/lab-classroom/class89/queries/ready.txt; then break; fi; sleep 1; done; grep -Fqx 'ready' /opt/lab-classroom/class89/queries/ready.txt`.
Record an RFC3339 UTC start bound five minutes before this point: `python3 - <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
p = Path('/opt/lab-classroom/class89/run/window.env')
start = datetime.now(timezone.utc) - timedelta(minutes=5)
p.write_text('START=' + start.isoformat(timespec='seconds').replace('+00:00', 'Z') + '\n')
PY`.
Generate a Loki push payload with current nanosecond timestamps: `python3 - <<'PY'
import json, time
from pathlib import Path
base = time.time_ns()
payload = {
  'streams': [
    {
      'stream': {'lab': 'class89', 'service': 'auth', 'source': 'synthetic'},
      'values': [
        [str(base), 'level=info event=login user=alice result=success'],
        [str(base + 1), 'level=warn event=login user=bob result=denied']
      ]
    },
    {
      'stream': {'lab': 'class89', 'service': 'api', 'source': 'synthetic'},
      'values': [
        [str(base + 2), 'level=info method=GET path=/health request_id=req-003 status=200'],
        [str(base + 3), 'level=error method=POST path=/orders request_id=req-004 status=503']
      ]
    }
  ]
}
Path('/opt/lab-classroom/class89/logs/push.json').write_text(json.dumps(payload))
PY`.
Push the two streams to Loki: `curl --silent --show-error --fail -H 'Content-Type: application/json' --data-binary @/opt/lab-classroom/class89/logs/push.json http://127.0.0.1:3100/loki/api/v1/push`.
Refresh the explicit end bound to five minutes in the future while preserving the original start. This remains valid even when the lesson takes longer than Loki's default query window: `python3 - <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
p = Path('/opt/lab-classroom/class89/run/window.env')
start_line = p.read_text().splitlines()[0]
end = datetime.now(timezone.utc) + timedelta(minutes=5)
p.write_text(start_line + '\nEND=' + end.isoformat(timespec='seconds').replace('+00:00', 'Z') + '\n')
PY
cat /opt/lab-classroom/class89/run/window.env`.
Query all class streams with explicit RFC3339 bounds: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89"}' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' > /opt/lab-classroom/class89/queries/all.json; jq . /opt/lab-classroom/class89/queries/all.json`.
Use a line filter to select login events, again with explicit bounds: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89"} |= "login"' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' > /opt/lab-classroom/class89/queries/login.json; jq . /opt/lab-classroom/class89/queries/login.json`.
Query the bounded label values endpoint so the response can prove that the class89 label value exists: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/label/lab/values --data-urlencode "start=$START" --data-urlencode "end=$END" > /opt/lab-classroom/class89/queries/lab-values.json; jq . /opt/lab-classroom/class89/queries/lab-values.json`.
Locate the failed API request by content instead of making its unique request ID a label: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89",service="api"} |= "req-004"' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' > /opt/lab-classroom/class89/queries/req-004.json; jq . /opt/lab-classroom/class89/queries/req-004.json`.
Demonstrate a log-derived metric. The inner `[2h]` is the lookback used at each evaluation point, while start and end bound the query_range evaluation interval: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query=sum(count_over_time({lab="class89"}[2h]))' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'step=60' > /opt/lab-classroom/class89/queries/count.json; jq . /opt/lab-classroom/class89/queries/count.json`.

## Expected results

- Loki configuration validation exits successfully.
- ss reports a listener on 127.0.0.1:3100 rather than an externally reachable wildcard address.
- The readiness endpoint body is exactly ready.
- The push request completes successfully and four entries are stored across two streams.
- The all-stream query contains the lab label value class89 and entries from both auth and API services.
- The login query contains both login records and excludes unrelated API lines.
- The lab label values response contains class89.
- The API content query returns the line containing req-004 and status=503.
- The count_over_time query returns a successful metric response with at least one numeric sample.
- Loki data, logs, configuration, PID files, and query artifacts remain beneath /opt/lab-classroom/class89/.

## Verification checkpoints

- [ ] Confirm the recorded process is alive and resolves to the lab binary: `pid=$(cat /opt/lab-classroom/class89/run/loki.pid); test -d "/proc/$pid"; test "$(readlink -f "/proc/$pid/exe")" = "$(readlink -f /opt/lab-classroom/class89/bin/loki)"`.
- [ ] Assert that Loki listens only on the expected IPv4 loopback endpoint: `ss -ltnp | grep -F '127.0.0.1:3100' | grep -F 'loki'`.
- [ ] Assert readiness body content, not merely HTTP status: `curl --silent --show-error --fail http://127.0.0.1:3100/ready | grep -Fqx 'ready'`.
- [ ] Refresh END, make a bounded all-stream query, and assert that class89 occurs in the returned stream labels: `python3 - <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
p=Path('/opt/lab-classroom/class89/run/window.env')
start=p.read_text().splitlines()[0]
end=datetime.now(timezone.utc)+timedelta(minutes=5)
p.write_text(start+'\nEND='+end.isoformat(timespec='seconds').replace('+00:00','Z')+'\n')
PY
set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89"}' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' | jq -e '.status == "success" and any(.data.result[]?; .stream.lab == "class89")'`.
- [ ] Assert that a bounded login query contains an actual login line: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89"} |= "login"' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' | jq -e '.status == "success" and ([.data.result[].values[]?[1]] | any(.[]; contains("login")))'`.
- [ ] Assert that the bounded label value response contains class89: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/label/lab/values --data-urlencode "start=$START" --data-urlencode "end=$END" | jq -e '.status == "success" and (.data | index("class89") != null)'`.
- [ ] Assert that a bounded API query contains req-004: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={lab="class89",service="api"} |= "req-004"' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'limit=100' | jq -e '.status == "success" and ([.data.result[].values[]?[1]] | any(.[]; contains("req-004")))'`.
- [ ] Assert that the metric query succeeds and returns at least one sample whose numeric value is at least 4: `set -a; . /opt/lab-classroom/class89/run/window.env; set +a; curl --silent --show-error --fail --get http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query=sum(count_over_time({lab="class89"}[2h]))' --data-urlencode "start=$START" --data-urlencode "end=$END" --data-urlencode 'step=60' | jq -e '.status == "success" and ([.data.result[].values[]?[1] | tonumber] | any(.[]; . >= 4))'`.
- [ ] Confirm analytics reporting is disabled in the effective lab configuration: `grep -A1 '^analytics:' /opt/lab-classroom/class89/config/loki.yaml | grep -F 'reporting_enabled: false'`.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Configuration verification reports that instance_addr is missing or Loki logs ring-related address errors. | The common.instance_addr setting was omitted, misplaced, or incorrectly indented. | Ensure `common.instance_addr: 127.0.0.1` is nested under `common`, rerun `-verify-config`, and restart only the lab process. |
| The readiness loop never returns ready. | Loki exited because of invalid YAML, an incompatible binary, an unavailable port, or an unwritable path. | Inspect `/opt/lab-classroom/class89/logs/loki.log`, run the configuration verification command again, check `ss -ltnp` for port 3100, and confirm the class directory is writable by the current user. |
| The HTTP query returns status 200 but `.data.result` is empty. | The time bounds exclude the pushed timestamps, the label selector is wrong, or the push did not complete. | Regenerate END while preserving START, confirm both are supplied to query_range, inspect `push.json`, and run the broad `{lab="class89"}` query before adding filters. |
| The class89 label assertion fails even though curl exits successfully. | Only the HTTP status was checked, the wrong label endpoint was used, or no matching stream exists in the requested interval. | Use `/loki/api/v1/label/lab/values` with explicit start and end parameters and inspect the JSON body with jq. |
| The login or req-004 assertion fails. | Shell quoting changed the LogQL expression, the response is empty, or the expected text differs from the generated payload. | Use single quotes around the LogQL expression, send bounds with `--data-urlencode`, inspect the corresponding query JSON, and compare it with `/opt/lab-classroom/class89/logs/push.json`. |
| Loki reports an out-of-order or too-old sample. | A stale payload was pushed after newer data or its timestamps fall outside accepted ingestion limits. | Regenerate `push.json` immediately before pushing so it contains current, monotonically increasing nanosecond timestamps. |
| The listener exists on 0.0.0.0 or another non-loopback address. | server.http_listen_address was omitted or overridden. | Stop the lab instance, restore `http_listen_address: 127.0.0.1`, verify the configuration, restart it, and check the listener again before sending logs. |
| The PID file exists but points to no process. | Loki failed after startup or the PID file is stale. | Inspect the Loki log and `/proc/<pid>` before taking action. Do not signal another PID. Correct the error and rerun the lab-local start script, which captures `$!` in the same shell as the background launch. |
| The metric response is successful but contains no sample at or above four. | Not all four entries were ingested, the two-hour lookback excludes the data, or the evaluation interval ends before ingestion. | Run the broad log query first, refresh END, preserve a sufficiently early START, and repeat the metric query with the demonstrated `[2h]` range selector. |

## Security considerations

### controls
HTTP and gRPC listeners are bound to 127.0.0.1.
common.instance_addr is explicitly set to 127.0.0.1 so the ring does not advertise another interface.
Analytics reporting is disabled with analytics.reporting_enabled: false.
The workspace and created directories use mode 0700, and umask 077 protects newly written files.
All configuration, logs, PID files, query artifacts, chunks, rules, and indexes stay beneath /opt/lab-classroom/class89/.
The lab uses synthetic events and must not receive real credentials, tokens, personal data, or production logs.
Unique request IDs remain in line content rather than labels to avoid unbounded label cardinality.
The deployment has no authentication or TLS and is therefore intentionally limited to loopback access.

### production_guidance
Place production ingestion and query endpoints behind authenticated TLS.
Use least-privilege service accounts and protected secret delivery.
Define retention and deletion policies appropriate to the data classification.
Use durable object storage and a supported highly available topology.
Apply tenant isolation, ingestion limits, query limits, monitoring, and alerting.
Review log content for secrets and regulated data before collection.

## Rollback

### stop_process
Inspect the PID, executable path, and command line before sending a signal. Use the controlled kill command documented in dangerous_commands; never trust a stale PID file without `/proc` verification.

### preserve_evidence
If diagnosis is required, inspect or copy files within /opt/lab-classroom/class89/ before deletion. Do not move artifacts to another system path as part of this lab.

### remove_data
After confirming Loki is stopped and reviewing the printed scope, use the controlled find deletion command documented in dangerous_commands.

### post_check
Confirm `ss -ltnp` no longer shows 127.0.0.1:3100 and `find /opt/lab-classroom/class89 -mindepth 1 -print` produces no output.

## Video narration notes

Begin by showing the architecture: synthetic producers send two labeled streams to a loopback-only Loki process. Emphasize that this is an isolated teaching topology and not a production deployment. Walk through the configuration, pausing at `common.instance_addr: 127.0.0.1`, the loopback HTTP and gRPC listeners, filesystem storage beneath the class directory, and `analytics.reporting_enabled: false`. Explain that the start script launches Loki and captures `$!` within the same shell. After readiness, generate current nanosecond timestamps and push four events. Show the RFC3339 window file and explain why every query_range request includes explicit start and end values. Run the broad query, the login line filter, the class89 label-value query, and the req-004 content query. For each one, contrast curl's HTTP check with jq's body assertion. Then demonstrate `sum(count_over_time({lab="class89"}[2h]))`, distinguishing the two-hour lookback from the outer query interval. Finish by inspecting the recorded PID and executable before discussing the controlled stop and deletion procedures.

## References

- Grafana Loki documentation: https://grafana.com/docs/loki/latest/
- Loki HTTP API: https://grafana.com/docs/loki/latest/reference/loki-http-api/
- LogQL reference: https://grafana.com/docs/loki/latest/query/
- Loki configuration reference: https://grafana.com/docs/loki/latest/configure/
- Loki storage: https://grafana.com/docs/loki/latest/operations/storage/
- Loki labels and structured metadata guidance: https://grafana.com/docs/loki/latest/get-started/labels/
- RFC 3339: https://www.rfc-editor.org/rfc/rfc3339

## Mastery gate

- [ ] Objectives demonstrated with evidence
- [ ] Feynman complete
- [ ] Quiz self-scored ≥80%
- [ ] Lab verification boxes checked
- [ ] Rollback understood

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Spiral hook

Return to this class whenever a later service fails for identity, process, log, remote access, update, or routing reasons covered here.
