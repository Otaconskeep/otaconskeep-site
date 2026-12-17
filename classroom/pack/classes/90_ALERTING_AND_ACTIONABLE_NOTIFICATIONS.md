# Class 90: Alerting and Actionable Notifications

**Learning objective:** Distinguish a raw metric, alert condition, alert instance, and notification.; Implement pending, firing, repeated, and resolved alert states.; Use a hold duration to prevent brief threshold violations from paging an operator.; Add ownership, severity, impact, observed value, and runbook context to notifications.; Explain grouping, deduplication, inhibition, routing, and notification rate control.; Test alert lifecycle behavior deterministically without waiting for wall-clock time.; Verify that an alert resolves and produces a recovery notification.
**Bloom level:** Understand / Apply
**Track:** Observability and Operations · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach students to turn monitored conditions into stateful, actionable alerts while controlling noise, preserving context, documenting ownership, and validating notification behavior without contacting an external notification service.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux distributions providing Python 3 and a POSIX-compatible shell

### required_software
Python 3.8 or newer
A shell supporting here-documents

### external_services
None

### network_required_for_lab
False

### notes
The evaluator uses only the Python standard library.
The lab uses simulated integer timestamps rather than the host clock.
The lesson models alert lifecycle and notification policy; it is not a production notification transport.
All lab mutations are confined to /opt/lab-classroom/class90/.

## Learning objective

- Distinguish a raw metric, alert condition, alert instance, and notification.
- Implement pending, firing, repeated, and resolved alert states.
- Use a hold duration to prevent brief threshold violations from paging an operator.
- Add ownership, severity, impact, observed value, and runbook context to notifications.
- Explain grouping, deduplication, inhibition, routing, and notification rate control.
- Test alert lifecycle behavior deterministically without waiting for wall-clock time.
- Verify that an alert resolves and produces a recovery notification.

## Why this matters

Teach students to turn monitored conditions into stateful, actionable alerts while controlling noise, preserving context, documenting ownership, and validating notification behavior without contacting an external notification service.

## Prerequisites

- Comfort using a Linux shell and Python 3.
- Basic understanding of metrics, thresholds, JSON, and service health.
- Permission to create files under /opt/lab-classroom/class90/.
- Completion of introductory monitoring and observability lessons is recommended.

## Required reading

- Prometheus documentation: Alerting rules — https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus Alertmanager documentation — https://prometheus.io/docs/alerting/latest/alertmanager/
- Google SRE Workbook: Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/
- OpenTelemetry documentation: Signals — https://opentelemetry.io/docs/concepts/signals/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Alert condition | A Boolean test over observations, such as CPU utilization remaining above a defined threshold. |
| Alert instance | One evaluated occurrence of an alert rule for a particular label set, service, host, or other monitored entity. |
| Pending | The state entered after a condition first becomes true but before it has remained true for the configured hold duration. |
| Firing | The state reached when an alert condition has remained true long enough to require a notification or operational response. |
| Resolved | A transition indicating that a previously firing condition is no longer true. |
| Deduplication | Suppressing additional notifications for the same alert identity until a meaningful state change or repeat interval occurs. |
| Grouping | Combining related alerts into one notification so an operator receives incident context rather than many isolated messages. |
| Inhibition | Suppressing a lower-level alert when another active alert explains the same failure, such as suppressing application checks when the host is unavailable. |
| Routing | Selecting a notification destination and policy based on labels such as team, service, environment, and severity. |
| Runbook | A maintained operational procedure that helps a responder investigate, mitigate, escalate, and verify an alert. |
| Repeat interval | The minimum time between reminder notifications while the same alert remains firing. |
| Alert fatigue | Reduced operator attention caused by excessive, redundant, low-value, or unactionable notifications. |

## Instruction

Monitoring collects evidence; alerting decides when that evidence requires human or automated attention. A metric crossing a threshold is not automatically a useful page. An actionable alert identifies what is wrong, which service or resource is affected, why the condition matters, who owns the response, how urgent it is, and where the responder can find the next diagnostic steps. It should also expose the observed value and threshold so that the recipient can quickly validate the claim.

Alert evaluation should be stateful. A condition normally begins as inactive. When the expression first becomes true, it enters a pending state. It becomes firing only if the condition remains true for the configured hold duration. This duration filters transient spikes, but it must not be used to conceal a poorly chosen signal. When the condition becomes false after firing, the alert resolves. A resolved notification is operationally important because it closes the feedback loop and tells responders whether mitigation or natural recovery restored the service.

Notification policy is separate from detection. Detection asks whether a condition exists. Notification policy decides when, where, and how often to tell someone. Deduplication prevents every evaluation from creating another message. A repeat interval can remind responders about a long-running incident without producing a message on every evaluation. Grouping combines related symptoms, while inhibition suppresses secondary alerts when a broader failure already explains them. Routing uses stable labels such as owner, service, environment, and severity. Avoid routing on rapidly changing values because doing so fragments one incident into many identities.

Severity must describe response expectations rather than emotional wording. A page-level alert should correspond to a condition that requires prompt action and has an available response. Ticket-level or informational alerts may be appropriate for capacity planning, maintenance, or nonurgent degradation. If nobody can take a useful action, the condition may belong on a dashboard or in a report instead of in an interrupting notification channel.

This lab implements a deterministic alert state machine. Simulated timestamps let the student verify hold and repeat intervals immediately. Notifications are written to a local JSON Lines outbox rather than sent to a real chat, mail, or paging provider. This isolates the lesson from credentials and prevents accidental external messages. The important result is not the transport mechanism; it is the verified lifecycle: inactive to pending, pending to firing, controlled repetition, and firing to resolved.

## Architecture

### overview
A local metric sample is evaluated against a JSON rule. Persistent state records the current lifecycle phase, the time the breach began, and the most recent firing notification. Eligible notifications are appended to a local outbox.

### components
### name
metrics.json

### role
Provides the simulated observed CPU utilization.
### name
alert-config.json

### role
Defines the threshold, hold duration, repeat interval, labels, ownership, impact, and runbook.
### name
evaluate.py

### role
Evaluates the condition and performs deterministic alert state transitions.
### name
state.json

### role
Persists the current alert status, breach start time, and most recent notification time.
### name
outbox.jsonl

### role
Stores locally generated firing, repeat, and resolved notifications.
### name
runbook.txt

### role
Documents investigation, mitigation, escalation, and recovery checks.

### data_flow
The evaluator reads alert-config.json and metrics.json.
The evaluator loads state.json when prior state exists.
The observed value is compared with the configured threshold.
The state machine calculates inactive, pending, or firing status.
Eligible firing, repeat, or resolved events are appended to outbox.jsonl.
The updated state is written to state.json.

### trust_boundaries
The lab does not contact an external notification provider.
All generated state and messages remain under /opt/lab-classroom/class90/.
The simulated timestamp is test input and must not be treated as authoritative production time.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Extend the local design on paper or in a separate copy beneath /opt/lab-classroom/class90/ to support a second service and a critical severity. Define stable labels, routing policy, grouping policy, inhibition behavior, repeat timing, and a runbook outline. Include one test case for a transient breach, one sustained breach, one reminder, and one recovery.

### deliverables
A short alert specification identifying signal, threshold or expression, hold duration, owner, severity, impact, and response.
A routing table that maps owner and severity to a hypothetical destination without including credentials.
An explanation of which related alerts should be grouped.
An inhibition rule with a concrete parent and child alert example.
A deterministic test sequence with expected states and notification counts.
A paragraph explaining when the proposed condition should be displayed on a dashboard instead of generating an interrupting notification.

### evaluation_criteria
The signal corresponds to a meaningful service or resource risk.
The response expectation matches the selected severity.
Labels used for identity and routing are stable.
The test sequence covers pending, firing, repeated, and resolved behavior.
The notification contains enough context for an operator to begin investigation.

## Feynman teach-back

### prompt
Explain the alert pipeline to a new homelab operator without using the words deduplication or state machine.

### model_explanation
The system repeatedly checks a measurement. A high reading starts a timer instead of immediately bothering someone. If the reading stays high long enough, the system sends one message containing the owner, impact, measured value, threshold, and recovery instructions. Continued high readings do not create a message every time; a later reminder is allowed only after a chosen waiting period. When the reading returns to normal, the system sends a recovery message and clears its remembered incident state.

### self_check_questions
Can you explain why a threshold crossing and a notification are different events?
Can you explain what operational problem the hold duration solves?
Can you explain why a resolved message matters?
Can you identify at least four fields that make a notification actionable?
Can you explain why the notification destination should be tested separately from the alert condition?

## Retrieval check

1. 1. What is the operational difference between an alert condition and a notification?
2. 2. Why does an alert use a hold duration before entering the firing state?
3. 3. What transition should produce a resolved notification?
4. 4. What is the purpose of a repeat interval?
5. 5. Name four fields that help make an alert notification actionable.
6. 6. How does grouping differ from inhibition?
7. 7. Why should rapidly changing observed values not normally be part of an alert's identity labels?
8. 8. When is a dashboard more appropriate than an interrupting notification?
9. 9. In the lab, why does the evaluation at simulated time 200 not append a message?
10. 10. What notification sequence should exist after the complete lab scenario?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Begin by separating collection from interruption: a monitoring system can collect thousands of observations without asking a person to respond to each one. Introduce the alert lifecycle as inactive, pending, firing, and resolved. Emphasize that the pending duration filters short-lived breaches, while the repeat interval controls reminders after an alert is already firing. Walk through the configuration and point out the ownership, impact, severity, service, environment, observed value, threshold, and runbook fields. Explain that these fields let a responder understand the issue and choose a first action without searching multiple systems.

Next, show the evaluator reading the metric and existing state. At simulated time zero, the high value begins a pending condition. At time sixty, the alert remains pending. At time one hundred twenty-one, the configured hold duration has elapsed and the first firing notification is written. Show that another evaluation at time two hundred does not generate a duplicate. At time four hundred twenty-two, the repeat interval has elapsed and one reminder is allowed. Finally, lower the metric and evaluate at time four hundred thirty. The alert becomes inactive and the outbox records a resolved event.

Conclude by connecting the local example to production design. Detection, routing, grouping, inhibition, and delivery are separate concerns and should be tested separately. A successful HTTP response from a notification provider would not prove that the alert condition is correct, just as a correct alert expression would not prove that a message reaches the right operator. Reliable alerting requires lifecycle tests, destination tests, credential controls, maintained runbooks, clear ownership, and periodic review of whether each interrupting alert still demands a useful action.

## References

- Prometheus: Alerting rules — https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus: Alertmanager overview — https://prometheus.io/docs/alerting/latest/alertmanager/
- Prometheus: Alertmanager configuration — https://prometheus.io/docs/alerting/latest/configuration/
- Google SRE Book: Monitoring Distributed Systems — https://sre.google/sre-book/monitoring-distributed-systems/
- Google SRE Workbook: Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/
- OpenTelemetry: Signals — https://opentelemetry.io/docs/concepts/signals/
- RFC 8259: The JavaScript Object Notation Data Interchange Format — https://www.rfc-editor.org/rfc/rfc8259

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
