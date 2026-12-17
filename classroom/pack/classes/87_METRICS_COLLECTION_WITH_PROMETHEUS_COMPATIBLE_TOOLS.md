# Class 87: Metrics Collection with Prometheus-Compatible Tools

**Learning objective:** Explain the pull-based Prometheus collection model.; Distinguish metric names, labels, samples, timestamps, and time series.; Create a small exporter that emits valid Prometheus text exposition data.; Configure a scrape job with an explicit interval and timeout.; Validate a Prometheus configuration before starting the server.; Verify target health and query collected samples through the Prometheus HTTP API.; Identify cardinality, exposure, retention, and secret-leakage risks.; Describe which parts of the lab remain portable across Prometheus-compatible storage systems.
**Bloom level:** Understand / Apply
**Track:** Observability and Monitoring · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Build a local metrics pipeline that exposes application metrics in the Prometheus text exposition format, scrapes them with Prometheus, stores time-series samples, and verifies collection through the Prometheus HTTP API. The lesson also explains how the same instrumentation model can be used with compatible backends such as VictoriaMetrics, Grafana Mimir, and Thanos components.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_system
Linux with /proc available for controlled process identity checks.

### python
Python 3 with the standard-library http.server, threading, urllib, and json modules.

### prometheus
Uses stable Prometheus configuration, text exposition, target API, and instant-query API concepts available in modern Prometheus releases. Validate the supplied configuration with the exact installed promtool version.

### compatible_backends
The exporter emits Prometheus text format 0.0.4, which is widely accepted by Prometheus-compatible collectors. Backend-specific scrape configuration, authentication, tenancy, remote ingestion, query extensions, and retention behavior must be checked separately.

### containers
No container runtime is required. If the lesson is adapted to a container environment, preserve loopback exposure assumptions, storage isolation, and the required mutation boundary.

## Learning objective

- Explain the pull-based Prometheus collection model.
- Distinguish metric names, labels, samples, timestamps, and time series.
- Create a small exporter that emits valid Prometheus text exposition data.
- Configure a scrape job with an explicit interval and timeout.
- Validate a Prometheus configuration before starting the server.
- Verify target health and query collected samples through the Prometheus HTTP API.
- Identify cardinality, exposure, retention, and secret-leakage risks.
- Describe which parts of the lab remain portable across Prometheus-compatible storage systems.

## Why this matters

Build a local metrics pipeline that exposes application metrics in the Prometheus text exposition format, scrapes them with Prometheus, stores time-series samples, and verifies collection through the Prometheus HTTP API. The lesson also explains how the same instrumentation model can be used with compatible backends such as VictoriaMetrics, Grafana Mimir, and Thanos components.

## Prerequisites

- Comfort using a Linux shell and editing YAML and Python files.
- Python 3 is installed and available as python3.
- Prometheus and promtool are already installed and available in PATH.
- TCP ports 9090 and 9108 are unused on the lab host.
- The learner can create and modify files under /opt/lab-classroom/class87/.
- Basic familiarity with HTTP, labels, counters, gauges, and JSON is helpful.

## Required reading

- Prometheus overview: https://prometheus.io/docs/introduction/overview/
- Prometheus metric types: https://prometheus.io/docs/concepts/metric_types/
- Prometheus exposition formats: https://prometheus.io/docs/instrumenting/exposition_formats/
- Prometheus configuration reference: https://prometheus.io/docs/prometheus/latest/configuration/configuration/
- Prometheus querying basics: https://prometheus.io/docs/prometheus/latest/querying/basics/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Add a bounded label named state with one of only two allowed values to a new gauge, validate the output, and explain how many series that metric can create.
Write a PromQL expression using rate(class87_exporter_requests_total[1m]) and explain why the result may initially be absent or unstable when very few samples exist.
Modify the scrape interval to ten seconds, validate the configuration, restart the isolated lab, and observe the spacing of samples in the Prometheus graph interface.
Document how the same exporter endpoint would be integrated with one Prometheus-compatible backend used in your homelab. Identify any differences in authentication, ingestion, tenancy, retention, or query behavior.
Design three metrics for a fictional backup service. Choose a type for each metric and reject at least two unsafe or high-cardinality labels.

## Feynman teach-back

Explain the lab to another learner without using the word monitoring. Describe the exporter as a shopkeeper who posts a small numerical inventory sheet, Prometheus as a clerk who visits every five seconds and files a dated copy, labels as the headings used to separate kinds of inventory, and PromQL as the questions asked of the filed copies. Then explain why putting a customer ID on every item would create too many separate filing categories. Finally, explain why a successful visit proves that the sheet was readable but does not prove that every operation in the shop is healthy.

## Retrieval check

1. 1. What uniquely identifies a Prometheus time series?
2. 2. Why should a request counter not be interpreted as a request-per-second value directly?
3. 3. What does up{job="class87-exporter"} equal to 1 establish, and what does it not establish?
4. 4. Why are user IDs and request IDs usually unsuitable metric label values?
5. 5. Why must scrape_timeout be shorter than scrape_interval in a conventional scrape job?
6. 6. Which metric type is appropriate for the cumulative number of completed jobs?
7. 7. Which metric type is appropriate for the current number of jobs waiting in a queue?
8. 8. Where does this lab store Prometheus time-series data?
9. 9. Why is configuration validation performed before Prometheus starts?
10. 10. Does Prometheus-compatible always mean behavior is identical across storage and query systems?

## Guided lab

### workspace
/opt/lab-classroom/class87/

### mutation_scope
Create or modify files only under /opt/lab-classroom/class87/. Do not reuse an existing Prometheus data directory or modify a system monitoring configuration.

### steps
### step
1

### title
Confirm prerequisites without changing the host

### commands
command -v python3
command -v prometheus
command -v promtool
python3 --version
prometheus --version
promtool --version

### notes
Stop if any required executable is missing. Install software through the normal OtaconsKeep provisioning process rather than improvising installation during this lab.
### step
2

### title
Create the isolated workspace

### commands
umask 077; install -d -m 0750 /opt/lab-classroom/class87 /opt/lab-classroom/class87/data /opt/lab-classroom/class87/logs /opt/lab-classroom/class87/run

### notes
The restrictive umask protects subsequently created files. Prometheus needs write access to data, logs, and PID records as the account running the lab.
### step
3

### title
Create the exporter

### path
/opt/lab-classroom/class87/exporter.py

### content
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import time

START_TIME = time.time()
REQUESTS = 0
LOCK = threading.Lock()

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global REQUESTS
        if self.path != "/metrics":
            self.send_response(404)
            self.end_headers()
            return

        with LOCK:
            REQUESTS += 1
            requests = REQUESTS

        body = (
            "# HELP class87_exporter_requests_total Number of metrics requests handled.\n"
            "# TYPE class87_exporter_requests_total counter\n"
            f"class87_exporter_requests_total {requests}\n"
            "# HELP class87_exporter_start_time_seconds Unix time when the exporter started.\n"
            "# TYPE class87_exporter_start_time_seconds gauge\n"
            f"class87_exporter_start_time_seconds {START_TIME:.3f}\n"
            "# HELP class87_exporter_up Whether the demonstration exporter is running.\n"
            "# TYPE class87_exporter_up gauge\n"
            "class87_exporter_up 1\n"
        ).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print("exporter:", format % args, flush=True)

server = ThreadingHTTPServer(("127.0.0.1", 9108), MetricsHandler)
print("Exporter listening on http://127.0.0.1:9108/metrics", flush=True)
server.serve_forever()


### notes
The request counter is protected by a lock because ThreadingHTTPServer may handle simultaneous requests. The start time is a gauge because it is a current property of this process, while the request total is a counter.
### step
4

### title
Create the Prometheus scrape configuration

### path
/opt/lab-classroom/class87/prometheus.yml

### content
global:
  scrape_interval: 5s
  scrape_timeout: 2s
  evaluation_interval: 5s

scrape_configs:
  - job_name: class87-exporter
    static_configs:
      - targets:
          - 127.0.0.1:9108
        labels:
          classroom: class87


### notes
The timeout is shorter than the interval, preventing a single scrape from overlapping indefinitely with the next scheduled collection.
### step
5

### title
Create the controlled start script

### path
/opt/lab-classroom/class87/run/start.sh

### content
#!/bin/sh
set -eu
BASE=/opt/lab-classroom/class87

for program in python3 prometheus promtool; do
    command -v "$program" >/dev/null 2>&1 || {
        echo "Missing required executable: $program" >&2
        exit 1
    }
done

promtool check config "$BASE/prometheus.yml"

for pidfile in "$BASE/run/exporter.pid" "$BASE/run/prometheus.pid"; do
    if [ -s "$pidfile" ]; then
        pid=$(cat "$pidfile")
        case "$pid" in
            ''|*[!0-9]*) ;;
            *)
                if kill -0 "$pid" 2>/dev/null; then
                    echo "A recorded lab process is already running with PID $pid" >&2
                    exit 1
                fi
                ;;
        esac
    fi
done

python3 "$BASE/exporter.py" >"$BASE/logs/exporter.log" 2>&1 &
echo "$!" >"$BASE/run/exporter.pid"

prometheus \
  --config.file="$BASE/prometheus.yml" \
  --storage.tsdb.path="$BASE/data" \
  --web.listen-address=127.0.0.1:9090 \
  >"$BASE/logs/prometheus.log" 2>&1 &
echo "$!" >"$BASE/run/prometheus.pid"

sleep 2
printf 'Exporter PID: '
cat "$BASE/run/exporter.pid"
printf 'Prometheus PID: '
cat "$BASE/run/prometheus.pid"


### notes
Set this script as executable using mode 0750. It validates the configuration before launching either service.
### step
6

### title
Create the controlled stop script

### path
/opt/lab-classroom/class87/run/stop.sh

### content
#!/bin/sh
set -eu
BASE=/opt/lab-classroom/class87

stop_recorded_process() {
    name=$1
    pidfile=$2

    if [ ! -s "$pidfile" ]; then
        echo "$name has no recorded PID"
        return
    fi

    pid=$(cat "$pidfile")
    case "$pid" in
        ''|*[!0-9]*)
            echo "Refusing invalid PID in $pidfile" >&2
            return 1
            ;;
    esac

    if ! kill -0 "$pid" 2>/dev/null; then
        echo "$name is already stopped"
        : >"$pidfile"
        return
    fi

    cmdline=$(tr '\000' ' ' <"/proc/$pid/cmdline" 2>/dev/null || true)
    case "$cmdline" in
        *"$BASE"*)
            kill "$pid"
            echo "Stop requested for $name PID $pid"
            : >"$pidfile"
            ;;
        *)
            echo "Refusing to stop PID $pid because its command line does not reference $BASE" >&2
            return 1
            ;;
    esac
}

stop_recorded_process prometheus "$BASE/run/prometheus.pid"
stop_recorded_process exporter "$BASE/run/exporter.pid"


### notes
Set this script as executable using mode 0750. It validates numeric PIDs and checks each process command line before sending a termination signal.
### step
7

### title
Set script permissions and start the lab

### commands
chmod 0750 /opt/lab-classroom/class87/run/start.sh /opt/lab-classroom/class87/run/stop.sh
/opt/lab-classroom/class87/run/start.sh

### notes
If configuration validation fails, correct the file beneath the class workspace and run the start script again.
### step
8

### title
Inspect the raw exporter response

### commands
python3 -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:9108/metrics", timeout=3).read().decode())'

### notes
Observe the HELP and TYPE metadata, the metric names, and the numeric samples. Repeating the request increases class87_exporter_requests_total.
### step
9

### title
Inspect target health

### commands
python3 -c 'import json,urllib.request; d=json.load(urllib.request.urlopen("http://127.0.0.1:9090/api/v1/targets", timeout=3)); print(json.dumps(d["data"]["activeTargets"], indent=2))'

### notes
Find the class87-exporter job and confirm that its health is up. The target information also shows the most recent scrape time and any scrape error.
### step
10

### title
Query collected series

### commands
python3 -c 'import json,urllib.parse,urllib.request; q="up{job=\"class87-exporter\"}"; u="http://127.0.0.1:9090/api/v1/query?"+urllib.parse.urlencode({"query":q}); print(json.dumps(json.load(urllib.request.urlopen(u, timeout=3)), indent=2))'
python3 -c 'import json,urllib.parse,urllib.request; q="class87_exporter_requests_total"; u="http://127.0.0.1:9090/api/v1/query?"+urllib.parse.urlencode({"query":q}); print(json.dumps(json.load(urllib.request.urlopen(u, timeout=3)), indent=2))'
python3 -c 'import json,urllib.parse,urllib.request; q="class87_exporter_up{classroom=\"class87\"}"; u="http://127.0.0.1:9090/api/v1/query?"+urllib.parse.urlencode({"query":q}); print(json.dumps(json.load(urllib.request.urlopen(u, timeout=3)), indent=2))'

### notes
A successful API response has status success. Instant-vector results include the complete label set and the latest stored value.

## Expected results

- promtool reports that /opt/lab-classroom/class87/prometheus.yml is valid.
- The exporter responds on 127.0.0.1:9108 with Prometheus text exposition data.
- The raw response includes class87_exporter_requests_total, class87_exporter_start_time_seconds, and class87_exporter_up.
- Prometheus reports the class87-exporter target as healthy after at least one successful scrape.
- The query up{job="class87-exporter"} returns a sample value of 1.
- The class87_exporter_up series includes job="class87-exporter", instance="127.0.0.1:9108", and classroom="class87" labels.
- The exporter request counter increases as Prometheus and the learner request the metrics endpoint.
- Prometheus writes its time-series database only under /opt/lab-classroom/class87/data/.

## Verification checkpoints

- [ ] Run: promtool check config /opt/lab-classroom/class87/prometheus.yml
- [ ] Run: python3 -c 'import urllib.request; r=urllib.request.urlopen("http://127.0.0.1:9108/metrics", timeout=3); print(r.status, r.headers.get("Content-Type")); print(r.read().decode())'
- [ ] Run: python3 -c 'import json,urllib.request; d=json.load(urllib.request.urlopen("http://127.0.0.1:9090/api/v1/targets", timeout=3)); t=[x for x in d["data"]["activeTargets"] if x["labels"].get("job")=="class87-exporter"]; assert len(t)==1 and t[0]["health"]=="up", t; print("target healthy", t[0]["scrapeUrl"])'
- [ ] Run: python3 -c 'import json,urllib.parse,urllib.request; q="up{job=\"class87-exporter\"}"; u="http://127.0.0.1:9090/api/v1/query?"+urllib.parse.urlencode({"query":q}); d=json.load(urllib.request.urlopen(u, timeout=3)); r=d["data"]["result"]; assert d["status"]=="success" and len(r)==1 and r[0]["value"][1]=="1", d; print("verified up=1")'
- [ ] Run: python3 -c 'import json,urllib.parse,urllib.request; q="class87_exporter_up{classroom=\"class87\"}"; u="http://127.0.0.1:9090/api/v1/query?"+urllib.parse.urlencode({"query":q}); d=json.load(urllib.request.urlopen(u, timeout=3)); r=d["data"]["result"]; assert len(r)==1 and r[0]["value"][1]=="1", d; print(r[0]["metric"])'
- [ ] Run: test -s /opt/lab-classroom/class87/run/exporter.pid && test -s /opt/lab-classroom/class87/run/prometheus.pid && echo 'PID records present'
- [ ] Run: tail -n 20 /opt/lab-classroom/class87/logs/exporter.log
- [ ] Run: tail -n 30 /opt/lab-classroom/class87/logs/prometheus.log

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| promtool reports a YAML parsing error. | Indentation is inconsistent, a key is misspelled, or the file content differs from the supplied configuration. | Compare /opt/lab-classroom/class87/prometheus.yml with the lesson content, use spaces for indentation, and rerun promtool check config before starting Prometheus. |
| The exporter request returns connection refused. | The exporter did not start, exited because port 9108 is occupied, or its process has stopped. | Read /opt/lab-classroom/class87/logs/exporter.log and inspect the PID recorded in /opt/lab-classroom/class87/run/exporter.pid. Resolve the port conflict without changing unrelated services, then rerun the controlled start script. |
| The Prometheus API on port 9090 is unavailable. | Prometheus failed configuration validation, could not write its storage directory, or could not bind the loopback port. | Check /opt/lab-classroom/class87/logs/prometheus.log, confirm the class workspace is writable by the current account, and run promtool check config against the lab configuration. |
| The target appears but its health is down. | Prometheus cannot reach the exporter, the exporter returned invalid metric text, or the two-second scrape timeout was exceeded. | Request the raw metrics endpoint directly, confirm an HTTP 200 response, inspect the target's lastError field, and compare every metric line with the Prometheus text exposition syntax. |
| The up query returns an empty result immediately after startup. | The first five-second scrape has not occurred yet. | Wait at least one complete scrape interval and issue the query again. Confirm target state through /api/v1/targets if the result remains empty. |
| The request counter is higher than expected. | Prometheus scrapes every five seconds, and manual verification requests also increment the counter. | Treat the exact counter value as nondeterministic. Verify that it is present and generally increasing rather than expecting a fixed value. |
| The stop script refuses to terminate a recorded PID. | The PID record is invalid, the original process ended and the PID was reused, or the command line no longer references the class workspace. | Do not force termination based only on the stale number. Inspect the recorded PID and process identity, then clear the applicable PID file only after confirming that it no longer identifies a class process. |
| Prometheus reports out-of-order or duplicate sample errors after exporter changes. | The exporter began supplying explicit timestamps incorrectly or emitted the same series more than once in a response. | Return to the supplied exporter, which omits explicit timestamps and emits each unique metric-label combination once per response. |

## Security considerations

Both services bind to 127.0.0.1. Do not change them to an all-interface address merely for convenience.
Metrics endpoints frequently expose host names, software versions, topology, customer identifiers, or operational state. Treat them as sensitive operational interfaces.
Never put passwords, access tokens, session identifiers, full request URLs, email addresses, or other sensitive values into metric labels.
Keep label values bounded. User IDs, timestamps, random identifiers, and raw error messages can produce unbounded cardinality and resource exhaustion.
Production deployments should apply authenticated and encrypted access at an appropriate trusted proxy or platform layer when metrics cross host or trust boundaries.
Use a dedicated service identity and least-privilege directory ownership for a persistent deployment.
Set explicit retention and storage limits appropriate to the backend. This lab intentionally avoids claiming a storage benchmark or universal retention setting.
Do not point this training Prometheus instance at production endpoints or reuse production credentials.
Prometheus configuration files may contain endpoint credentials in some environments. Restrict file access and prefer the platform's supported secret-management integration.
Before adopting a compatible backend, verify its authentication, tenancy, query, retention, and protocol behavior rather than assuming complete Prometheus equivalence.

## Rollback

### goal
Stop only the two class processes and leave their isolated evidence available for review.

### commands
/opt/lab-classroom/class87/run/stop.sh

### verification
Read the exporter and Prometheus PID records; they should be empty after a successful controlled stop.
Confirm that requests to 127.0.0.1:9090 and 127.0.0.1:9108 no longer succeed.
Retain /opt/lab-classroom/class87/logs/ and /opt/lab-classroom/class87/data/ until the instructor no longer needs them.

### restoration
No pre-existing service configuration is modified, so rollback consists of stopping the isolated processes. If an authorized cleanup policy later removes the workspace, it must target only /opt/lab-classroom/class87/ and must occur after process identity and retention requirements have been checked.

## Video narration notes

Welcome to Class 87. In this lab we will build a complete but isolated metrics path: a Python exporter, a Prometheus scrape job, local time-series storage, and several API queries. Everything created by the lesson remains under /opt/lab-classroom/class87, and both HTTP services listen only on the loopback interface.

Begin by checking for Python 3, Prometheus, and promtool. We validate availability before creating anything because this lesson assumes those packages were provisioned through the normal homelab process. Next, create the class workspace, including data, logs, and run directories.

The exporter serves only the /metrics path. It exposes a counter for handled metrics requests, a gauge containing the process start time, and a gauge indicating that the demonstration exporter is running. Notice the HELP and TYPE lines. These provide useful metadata, while the sample lines carry the values. The request counter is protected by a lock because the HTTP server can use multiple request threads.

The Prometheus configuration uses a five-second scrape interval and a two-second timeout. Its static target is the exporter on port 9108. The classroom label is attached by the scrape configuration, while Prometheus automatically supplies job and instance labels. Before startup, promtool checks the YAML and Prometheus-specific configuration structure.

After starting the two processes, request the exporter directly. The text response is what Prometheus parses on every scrape. Then inspect the targets API. A healthy target reports up and includes scrape timing and error information. Finally, issue an instant query for the generated up series and for the custom metrics. The query response contains a label map, a sample timestamp, and a value encoded as text in the JSON response.

Do not depend on the exact request counter value. Prometheus increments it through periodic scrapes, and every manual request increments it again. Instead, verify that the series exists and increases over time. Also remember that up equals one only means the collection request succeeded. Application health requires application-specific signals.

The most important production design lesson is label discipline. A small bounded label set is useful. Arbitrary identifiers create a separate series for every unique combination and can overwhelm storage and query systems. Metrics must also exclude secrets and sensitive personal data. When the exercise is complete, use the controlled stop script. It checks the recorded PID and process command line before terminating either class process.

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
