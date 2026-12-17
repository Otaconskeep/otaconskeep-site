# Reading: Alerting and Actionable Notifications

**Module:** Observability
**Activity type:** Reading (Learn)
**Objective:** Distinguish a raw metric, alert condition, alert instance, and notification.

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

## Required reading

- Prometheus documentation: Alerting rules — https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus Alertmanager documentation — https://prometheus.io/docs/alerting/latest/alertmanager/
- Google SRE Workbook: Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/
- OpenTelemetry documentation: Signals — https://opentelemetry.io/docs/concepts/signals/

## References

- Prometheus: Alerting rules — https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus: Alertmanager overview — https://prometheus.io/docs/alerting/latest/alertmanager/
- Prometheus: Alertmanager configuration — https://prometheus.io/docs/alerting/latest/configuration/
- Google SRE Book: Monitoring Distributed Systems — https://sre.google/sre-book/monitoring-distributed-systems/
- Google SRE Workbook: Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/
- OpenTelemetry: Signals — https://opentelemetry.io/docs/concepts/signals/
- RFC 8259: The JavaScript Object Notation Data Interchange Format — https://www.rfc-editor.org/rfc/rfc8259
