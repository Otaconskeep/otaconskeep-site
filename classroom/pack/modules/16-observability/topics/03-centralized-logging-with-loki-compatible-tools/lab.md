# Lab: Centralized Logging with Loki-Compatible Tools

**Module:** Observability
**Activity type:** Lab (Practice)
**Lab risk:** medium
**Objective:** Explain why centralized logging separates collection, storage, labels, and querying.

## Before you start

- Linux command-line familiarity, including processes, environment variables, pipes, and JSON.
- Write access to /opt/lab-classroom/class89/ without modifying any other lab path.
- A Loki 3.x Linux binary staged as /opt/lab-classroom/class89/bin/loki.
- curl for Loki HTTP API requests.
- jq for JSON inspection and body assertions.
- Python 3 for generating RFC3339 timestamps and nanosecond event timestamps.
- ss from the iproute2 package for checking the loopback listener.
- The install, nohup, ps, readlink, kill, and find utilities.
- No production Loki instance may use TCP port 3100 on the lab host.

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

## Verification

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

## Security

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
