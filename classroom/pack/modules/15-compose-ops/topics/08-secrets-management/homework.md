# Homework: Secrets Management

**Module:** Compose Operations & IaC
**Activity type:** Homework / independent application
**Objective:** Distinguish a secret from ordinary configuration data.

## Requirements

Draw a lifecycle diagram for one real homelab integration, including generation, authorized consumers, retrieval, use, rotation, revocation, audit, backup treatment, and retirement.
List every place that the integration could accidentally expose sensitive material, including source control, process arguments, environment inspection, container layers, logs, monitoring labels, backups, and support bundles.
Design a rotation procedure that allows an old and new value to overlap briefly, validates the new value, updates all consumers, and then revokes the old value.
Compare the local-file lab with a dedicated secret manager across authentication, policy granularity, audit quality, availability, disaster recovery, and secret-zero handling.
Propose a workload identity method for one service in your homelab and explain how it reduces reliance on long-lived static credentials.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
