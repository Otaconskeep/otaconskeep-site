# Homework: Alerting and Actionable Notifications

**Module:** Observability
**Activity type:** Homework / independent application
**Objective:** Distinguish a raw metric, alert condition, alert instance, and notification.

## Requirements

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

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
