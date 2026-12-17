# Lab: Metrics Collection with Prometheus-Compatible Tools

**Module:** Observability
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the pull-based Prometheus collection model.

## Before you start

- Comfort using a Linux shell and editing YAML and Python files.
- Python 3 is installed and available as python3.
- Prometheus and promtool are already installed and available in PATH.
- TCP ports 9090 and 9108 are unused on the lab host.
- The learner can create and modify files under /opt/lab-classroom/class87/.
- Basic familiarity with HTTP, labels, counters, gauges, and JSON is helpful.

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

## Verification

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

## Security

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
