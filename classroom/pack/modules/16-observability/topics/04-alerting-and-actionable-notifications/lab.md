# Lab: Alerting and Actionable Notifications

**Module:** Observability
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Distinguish a raw metric, alert condition, alert instance, and notification.

## Before you start

- Comfort using a Linux shell and Python 3.
- Basic understanding of metrics, thresholds, JSON, and service health.
- Permission to create files under /opt/lab-classroom/class90/.
- Completion of introductory monitoring and observability lessons is recommended.

## Guided lab

### name
Build and test a stateful local alert pipeline

### workspace
/opt/lab-classroom/class90/

### constraints
All lab-created or lab-modified files must remain under /opt/lab-classroom/class90/.
Do not replace the local outbox with a real messaging or paging destination during this exercise.
Use only nonnegative integer values for the simulated --now timestamp.
Run the scenarios in order unless state.json and outbox.jsonl have been reset.

### steps
### step
1

### title
Create the isolated workspace

### command
mkdir -p /opt/lab-classroom/class90

### explanation
This directory is the only location mutated by the lab.
### step
2

### title
Create the actionable alert configuration

### command
cat > /opt/lab-classroom/class90/alert-config.json <<'EOF'
{
  "name": "HostCpuSustainedHigh",
  "metric": "cpu_percent",
  "threshold": 80,
  "for_seconds": 120,
  "repeat_seconds": 300,
  "severity": "warning",
  "owner": "homelab-operations",
  "service": "class90-demo-host",
  "environment": "training",
  "summary": "CPU utilization is sustained above the training threshold",
  "impact": "Sustained CPU contention may increase response latency and delay scheduled work.",
  "runbook": "/opt/lab-classroom/class90/runbook.txt"
}
EOF

### explanation
The configuration separates detection timing from notification context and includes fields needed by a responder.
### step
3

### title
Create the runbook

### command
cat > /opt/lab-classroom/class90/runbook.txt <<'EOF'
Alert: HostCpuSustainedHigh
Owner: homelab-operations

1. Confirm that the observed CPU value and affected service match the notification.
2. Compare the current observation with recent values to distinguish a spike from sustained load.
3. Identify expected scheduled work before stopping or restarting any process.
4. If service latency is affected, reduce optional workload or move it to a maintenance window.
5. Escalate when the cause is unknown, the service is unavailable, or mitigation would risk data loss.
6. Verify recovery by confirming the metric is below the threshold and the alert has resolved.
EOF

### explanation
A runbook must offer concrete checks and boundaries rather than merely restating the alert.
### step
4

### title
Create an initial high metric sample

### command
cat > /opt/lab-classroom/class90/metrics.json <<'EOF'
{
  "cpu_percent": 95
}
EOF

### explanation
The high value will first create a pending alert rather than immediately creating a firing notification.
### step
5

### title
Create the deterministic evaluator

### command
cat > /opt/lab-classroom/class90/evaluate.py <<'PY'
import argparse
import json
from pathlib import Path

BASE = Path('/opt/lab-classroom/class90')
CONFIG_PATH = BASE / 'alert-config.json'
METRICS_PATH = BASE / 'metrics.json'
STATE_PATH = BASE / 'state.json'
OUTBOX_PATH = BASE / 'outbox.jsonl'

parser = argparse.ArgumentParser()
parser.add_argument('--now', required=True, type=int)
args = parser.parse_args()
if args.now < 0:
    raise SystemExit('--now must be a nonnegative integer')

config = json.loads(CONFIG_PATH.read_text())
metrics = json.loads(METRICS_PATH.read_text())
metric_name = config['metric']
value = float(metrics[metric_name])
threshold = float(config['threshold'])

if STATE_PATH.exists():
    state = json.loads(STATE_PATH.read_text())
else:
    state = {'status': 'inactive', 'since': None, 'last_sent': None}

old_status = state['status']
breached = value > threshold

if breached:
    if old_status == 'inactive':
        state['status'] = 'pending'
        state['since'] = args.now
    elif old_status == 'pending':
        if args.now - int(state['since']) >= int(config['for_seconds']):
            state['status'] = 'firing'
    elif old_status == 'firing':
        state['status'] = 'firing'
else:
    state['status'] = 'inactive'
    state['since'] = None

notification_type = None
if state['status'] == 'firing' and old_status != 'firing':
    notification_type = 'firing'
elif state['status'] == 'firing' and state['last_sent'] is not None:
    if args.now - int(state['last_sent']) >= int(config['repeat_seconds']):
        notification_type = 'repeat'
elif old_status == 'firing' and state['status'] == 'inactive':
    notification_type = 'resolved'

if notification_type is not None:
    notification = {
        'type': notification_type,
        'alert': config['name'],
        'status': state['status'],
        'severity': config['severity'],
        'owner': config['owner'],
        'service': config['service'],
        'environment': config['environment'],
        'summary': config['summary'],
        'impact': config['impact'],
        'metric': metric_name,
        'observed': value,
        'threshold': threshold,
        'runbook': config['runbook'],
        'event_time': args.now
    }
    with OUTBOX_PATH.open('a') as outbox:
        outbox.write(json.dumps(notification, sort_keys=True) + '\n')
    if notification_type in ('firing', 'repeat'):
        state['last_sent'] = args.now
    else:
        state['last_sent'] = None

STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + '\n')
print(json.dumps({'now': args.now, 'observed': value, 'previous': old_status, 'current': state['status'], 'notification': notification_type}, sort_keys=True))
PY

### explanation
The evaluator persists alert state and emits notifications only on an eligible transition or repeat interval.
### step
6

### title
Start the breach and observe pending state

### command
python3 /opt/lab-classroom/class90/evaluate.py --now 0
python3 /opt/lab-classroom/class90/evaluate.py --now 60

### explanation
Both evaluations remain pending because the configured 120-second hold duration has not elapsed.
### step
7

### title
Cross the hold duration

### command
python3 /opt/lab-classroom/class90/evaluate.py --now 121

### explanation
The condition has remained true for at least 120 simulated seconds, so the alert becomes firing and one notification is written.
### step
8

### title
Verify deduplication before the repeat interval

### command
python3 /opt/lab-classroom/class90/evaluate.py --now 200

### explanation
The alert remains firing, but no additional notification is eligible because only 79 seconds have elapsed since the firing notification.
### step
9

### title
Trigger a controlled reminder

### command
python3 /opt/lab-classroom/class90/evaluate.py --now 422

### explanation
At least 300 seconds have elapsed since the firing notification, so one repeat notification is appended.
### step
10

### title
Simulate recovery

### command
cat > /opt/lab-classroom/class90/metrics.json <<'EOF'
{
  "cpu_percent": 30
}
EOF
python3 /opt/lab-classroom/class90/evaluate.py --now 430

### explanation
The condition becomes false, the alert returns to inactive, and a resolved notification is appended.
### step
11

### title
Inspect final state and notifications

### command
python3 - <<'PY'
import json
from pathlib import Path
base = Path('/opt/lab-classroom/class90')
state = json.loads((base / 'state.json').read_text())
messages = [json.loads(line) for line in (base / 'outbox.jsonl').read_text().splitlines() if line.strip()]
print('state:', json.dumps(state, sort_keys=True))
print('notification_count:', len(messages))
print('types:', [message['type'] for message in messages])
print('owners:', [message['owner'] for message in messages])
print('runbooks:', [message['runbook'] for message in messages])
PY

### explanation
The final inspection checks lifecycle, count, ownership, and runbook context without requiring additional software.

## Expected results

- The evaluation at simulated time 0 transitions the alert from inactive to pending and emits no notification.
- The evaluation at simulated time 60 leaves the alert pending and emits no notification.
- The evaluation at simulated time 121 transitions the alert from pending to firing and emits one firing notification.
- The evaluation at simulated time 200 leaves the alert firing and emits no notification because the repeat interval has not elapsed.
- The evaluation at simulated time 422 emits one repeat notification.
- The low observation evaluated at simulated time 430 transitions the alert to inactive and emits one resolved notification.
- The local outbox contains exactly three records in the order firing, repeat, resolved.
- Each notification contains owner, service, severity, impact, observed value, threshold, and runbook fields.
- The final state is inactive with a null breach start time and a null last-sent time.

## Verification

- [ ] Run: python3 -m json.tool /opt/lab-classroom/class90/alert-config.json
- [ ] Run: python3 -m json.tool /opt/lab-classroom/class90/metrics.json
- [ ] Run: python3 -m json.tool /opt/lab-classroom/class90/state.json
- [ ] Run: python3 -c "import json,pathlib; p=pathlib.Path('/opt/lab-classroom/class90/outbox.jsonl'); rows=[json.loads(x) for x in p.read_text().splitlines() if x.strip()]; assert [x['type'] for x in rows]==['firing','repeat','resolved']; print('notification lifecycle verified')"
- [ ] Run: python3 -c "import json,pathlib; s=json.loads(pathlib.Path('/opt/lab-classroom/class90/state.json').read_text()); assert s=={'last_sent':None,'since':None,'status':'inactive'}; print('final state verified')"
- [ ] Run: python3 -c "import json,pathlib; rows=[json.loads(x) for x in pathlib.Path('/opt/lab-classroom/class90/outbox.jsonl').read_text().splitlines()]; required={'owner','service','severity','impact','observed','threshold','runbook'}; assert all(required <= set(x) for x in rows); print('actionability fields verified')"
- [ ] Confirm that every path created by the exercise is beneath /opt/lab-classroom/class90/.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The first evaluation immediately produces a firing notification. | A state file from an earlier run already records a pending breach with an old simulated start time. | Reset state.json and outbox.jsonl using the reset procedure, restore the high metric sample, and rerun the timestamps in order. |
| The evaluation at time 121 remains pending. | The initial pending state was created with a timestamp later than 1, or the configured hold duration is greater than 120 seconds. | Inspect state.json and alert-config.json. Confirm that since is 0 and for_seconds is 120 before repeating the evaluation. |
| Every firing evaluation produces another message. | Persistent state is being removed between evaluations or last_sent is not being saved. | Confirm that state.json remains present, is writable, and contains last_sent after the firing transition. |
| No repeat notification appears at time 422. | The initial firing notification occurred later than time 122, the repeat interval was changed, or the scenarios were run out of order. | Inspect the event_time of the firing record and repeat_seconds in the configuration. The elapsed simulated time must be at least the configured repeat interval. |
| A resolved notification is not generated. | The prior state was not firing, or metrics.json still contains a value above the threshold. | Verify that state.json says firing before recovery and that cpu_percent is at or below 80 before evaluating time 430. |
| The evaluator reports a missing file or JSON parsing error. | A required file was not created, was written to a different path, or contains invalid JSON. | Recreate the affected file from the lab step and validate JSON files with the Python json.tool module. |
| The outbox contains more than three records. | The scenario was executed multiple times without clearing the previous outbox. | Perform the documented reset, then execute the timestamp sequence exactly once. |
| Python reports a permission error. | The current account cannot write to the classroom directory or files were created by another account. | Use the classroom account or have the lab administrator restore appropriate ownership for /opt/lab-classroom/class90/ without changing unrelated paths. |

## Security

### principles
Notification destinations are security boundaries because messages may expose hostnames, internal paths, customer identifiers, or incident details.
Provider credentials should be stored in a dedicated secret mechanism and never embedded in alert rules, scripts, repositories, or notification bodies.
Notification senders should receive only the permissions needed to publish to approved destinations.
Runbook links must be accessible to intended responders but should not expose privileged procedures publicly.
Alert labels and annotations derived from untrusted input must be validated to prevent misleading messages or unsafe rendering.
Production alert configuration should be reviewed because a malicious or accidental route change can suppress pages or redirect sensitive operational data.
Logs should record routing and delivery outcomes without recording secret tokens.
Testing must use a nonproduction receiver or local sink unless an approved notification test is scheduled.

### lab_controls
No external endpoint or credential is used.
All notifications are written to a local JSON Lines file.
All mutable artifacts are confined to /opt/lab-classroom/class90/.
Deterministic timestamps avoid waiting and make duplicate behavior reproducible.
The example runbook avoids destructive remediation instructions.

## Rollback

### scope
The lab creates only the class90 workspace and does not install software, modify a service, or contact an external receiver.

### reset_command
python3 - <<'PY'
from pathlib import Path
base = Path('/opt/lab-classroom/class90')
for name in ('state.json', 'outbox.jsonl'):
    path = base / name
    if path.exists():
        path.unlink()
(base / 'metrics.json').write_text('{\n  "cpu_percent": 95\n}\n')
print('lab state reset')
PY

### full_removal_command
python3 -c "import shutil; shutil.rmtree('/opt/lab-classroom/class90')"

### post_rollback_check
Confirm that /opt/lab-classroom/class90/ is absent after full removal, or confirm that state.json and outbox.jsonl are absent after a reset.
