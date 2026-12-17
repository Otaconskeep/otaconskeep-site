# Reading: Safe Container Update Automation

**Module:** Compose Operations & IaC
**Activity type:** Reading (Learn)
**Objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.

## Vocabulary

| Term | Meaning |
|---|---|
| Immutable digest | A content-derived identifier such as sha256 followed by exactly 64 lowercase hexadecimal characters. Unlike a tag, it identifies one specific image manifest. |
| Fail closed | A policy behavior in which missing, malformed, stale, or contradictory evidence causes rejection rather than implicit approval. |
| Scan evidence | A structured record produced by a vulnerability scanner that identifies the scanner, scanned digest, generation time, and severity counts. |
| Digest binding | A check proving that supplied evidence describes the exact image digest proposed for deployment. |
| Known-good checkpoint | A captured pre-update state accompanied by metadata and hashes proving what was saved and that the saved copy still matches the source state. |
| Canary | A deliberately limited first deployment used to observe the candidate under health and compatibility checks before wider promotion. |
| Observation window | A measured period during which the canary must remain healthy before promotion is permitted. |
| Promotion | The explicit stage that expands an observed, healthy canary release to additional instances. |
| Automatic rollback | Restoration initiated by automation after a failure occurs following the first state mutation. |
| Operator rollback | A deliberate restoration initiated by a human operator, normally after reviewing deployment and audit evidence. |
| Audit event | An append-only JSON record describing a planning, application, observation, promotion, rejection, or rollback action. |

## Instruction

Safe update automation is not merely a scheduler that periodically pulls newer images. A safe updater is a policy engine and state machine. It must distinguish planning from mutation, require trustworthy evidence, limit blast radius, observe the first changed instance, and retain enough history to explain every decision. Mutable tags such as latest are unsuitable as approval identities because a registry can move a tag after review. Approval should therefore name an immutable digest and all security evidence must be bound to that same digest.

Fail-closed behavior is essential. A missing vulnerabilities object is not equivalent to zero findings. Missing critical or high keys are also not zero. The lab accepts only an evidence object containing a syntactically valid scanned digest, scanner identity, generation time, and explicit nonnegative integer counts for critical and high findings. The scanned digest must equal the proposed deployment digest. The digest parser requires the literal sha256 prefix and 64 lowercase hexadecimal characters, rejecting strings that merely have the correct length.

A backup is meaningful only when it was actually captured and can be verified. A nonempty current state is not a backup. This lesson requires an explicit checkpoint operation that writes backup-state.json and checkpoint.json. The checkpoint records the source-state hash, the saved-backup hash, a timestamp, and a known-good declaration. Planning verifies that the current state and saved copy still match those hashes. If state changed after checkpointing, approval fails and a fresh checkpoint is required.

Planning and applying are separate phases. Planning validates policy and writes an approved plan without changing state.json. Applying verifies that state still matches the plan baseline, deploys only the first API instance as a canary, measures an observation interval, performs health and compatibility gates, and then records a separate promotion event before updating the remaining API instance. The worker service is not part of the target and must remain pinned throughout the exercise.

Rollback triggers must correspond to real behavior. Evidence bound to another digest, malformed digests, and catalog-declared dependency or schema incompatibility are pre-mutation gates, so they reject planning without requiring rollback. Digest drift detected after canary mutation, runtime dependency failure, runtime schema failure, unhealthy canary status, and observation timeout occur after mutation and automatically restore the captured checkpoint. Operator rollback uses the same checkpoint restoration mechanism but records a distinct event. In a production system, equivalent checks would integrate registry verification, signed provenance, an external scanner, workload health telemetry, migration compatibility tests, deployment-controller status, and protected audit storage.

Audit history must survive repeated planning and application. Replacing a single audit document destroys the chain of events and makes incident review unreliable. The lab writes newline-delimited JSON events to audit.jsonl in append mode. Each event includes a UTC timestamp, event name, and relevant context. An explicit lab initialization resets the simulation, but ordinary plan, apply, and rollback operations append rather than overwrite history.

## Architecture

### components
### name
Update controller simulator

### role
Implements initialization, checkpoint capture, planning, canary application, promotion, automatic rollback, and operator rollback.

### interface
Python command-line program at /opt/lab-classroom/class82/updater.py.
### name
Desired-image catalog

### role
Provides the proposed API digest, required scan evidence, compatibility declarations, health expectation, and canary timing policy.

### interface
JSON file at /opt/lab-classroom/class82/catalog.json.
### name
Running-state model

### role
Represents two API instances and two worker instances with independently pinned image digests.

### interface
JSON file at /opt/lab-classroom/class82/state.json.
### name
Checkpoint store

### role
Holds a captured known-good state and metadata binding the current source hash to the saved backup hash.

### interface
Files backup-state.json and checkpoint.json.
### name
Approved plan

### role
Binds the target API digest, evidence, baseline state hash, checkpoint hash, worker pin, and rollout timing to one approval decision.

### interface
JSON file at /opt/lab-classroom/class82/plan.json.
### name
Durable audit stream

### role
Appends initialization, checkpoint, approval, rejection, canary, observation, promotion, apply, and rollback records without replacing prior events.

### interface
Newline-delimited JSON file at /opt/lab-classroom/class82/audit.jsonl.
### name
Verification harness

### role
Executes positive and negative scenarios and asserts planning immutability, fail-closed evidence handling, digest syntax, pin preservation, promotion, and rollback restoration.

### interface
Python program at /opt/lab-classroom/class82/verify.py.

### artifacts
### path
/opt/lab-classroom/class82/updater.py

### type
executable Python source

### lifecycle
Created during setup and retained for all scenarios.
### path
/opt/lab-classroom/class82/state.json

### type
mutable simulated runtime state

### lifecycle
Changed only by initialization, apply, or checkpoint restoration.
### path
/opt/lab-classroom/class82/catalog.json

### type
desired-state and policy input

### lifecycle
Read during planning; deliberately altered by negative verification cases.
### path
/opt/lab-classroom/class82/backup-state.json

### type
known-good state snapshot

### lifecycle
Created only by the explicit checkpoint command.
### path
/opt/lab-classroom/class82/checkpoint.json

### type
checkpoint integrity metadata

### lifecycle
Created only by the explicit checkpoint command.
### path
/opt/lab-classroom/class82/plan.json

### type
approved update plan

### lifecycle
Created after all pre-mutation gates pass.
### path
/opt/lab-classroom/class82/audit.jsonl

### type
append-only event stream

### lifecycle
Appended by normal operations; reset only by the explicit init command.

### data_flow
### stage
1

### name
Capture

### flow
state.json is copied to backup-state.json and both hashes are recorded in checkpoint.json.
### stage
2

### name
Plan

### flow
The controller validates checkpoint integrity, digest syntax, required evidence fields, digest binding, severity policy, and declared compatibility before writing plan.json.
### stage
3

### name
Canary

### flow
The first API instance changes to the approved digest while worker instances remain untouched.
### stage
4

### name
Observe

### flow
The controller measures the configured interval and checks timeout, digest, dependency, schema, and health conditions.
### stage
5

### name
Promote or restore

### flow
A healthy canary is promoted to the second API instance; a post-mutation failure restores backup-state.json.
### stage
6

### name
Audit

### flow
Every decision and transition appends a JSON event to audit.jsonl.

## Required reading

- OCI Image Specification: https://github.com/opencontainers/image-spec
- Kubernetes Deployments documentation, including rolling updates and rollback: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- NIST Secure Software Development Framework SP 800-218: https://csrc.nist.gov/publications/detail/sp/800-218/final
- SLSA verification concepts: https://slsa.dev/spec/

## References

- Open Container Initiative Image Specification: https://github.com/opencontainers/image-spec
- OCI Distribution Specification: https://github.com/opencontainers/distribution-spec
- Kubernetes Deployment concepts: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- Kubernetes image documentation: https://kubernetes.io/docs/concepts/containers/images/
- NIST Secure Software Development Framework SP 800-218: https://csrc.nist.gov/publications/detail/sp/800-218/final
- SLSA specification: https://slsa.dev/spec/
- The Update Framework specification: https://theupdateframework.github.io/specification/latest/
- Python hashlib documentation: https://docs.python.org/3/library/hashlib.html
- Python json documentation: https://docs.python.org/3/library/json.html
