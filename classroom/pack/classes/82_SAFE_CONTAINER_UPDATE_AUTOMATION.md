# Class 82: Safe Container Update Automation

**Learning objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.; Implement fail-closed validation for required vulnerability evidence and digest binding.; Require a captured, hash-verified known-good checkpoint before approving an update.; Prove that planning does not change the running-state model.; Run a canary observation window before promoting an update to additional instances.; Preserve plan, apply, promotion, rejection, and rollback events in an append-only audit log.; Automatically restore a checkpoint after post-mutation validation failures.; Verify that unrelated services remain pinned during a targeted update.; Perform and validate an operator-initiated rollback.
**Bloom level:** Understand / Apply
**Track:** Container Operations and Reliability · **Difficulty:** advanced · **Duration:** ~105 minutes · **Lab risk:** medium
**Build output:** Teach a fail-closed container update workflow that requires immutable image digests, digest-bound vulnerability evidence, an explicit known-good checkpoint, canary observation, staged promotion, durable audit events, and tested automatic and operator-initiated rollback.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-05-29
**Compatibility:** ### operating_systems
Linux systems that provide /opt and Python 3.9 or newer

### runtime
Python standard library only; no container engine is required because the lab models deployment state as JSON.

### shell
A POSIX-compatible shell is sufficient for creating the two Python files and running the listed commands.

### container_platforms
The principles apply to Docker-compatible engines, Podman, Kubernetes, Nomad, and other controllers that can deploy immutable digests and report health, but production integration is platform-specific.

### limitations
The lab uses synthetic digests and does not contact a registry.
Vulnerability and health evidence is simulated.
The audit log is append-only by application behavior but is not protected from a privileged local user.
The checkpoint models workload configuration only and does not include persistent application data.

## Learning objective

- Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.
- Implement fail-closed validation for required vulnerability evidence and digest binding.
- Require a captured, hash-verified known-good checkpoint before approving an update.
- Prove that planning does not change the running-state model.
- Run a canary observation window before promoting an update to additional instances.
- Preserve plan, apply, promotion, rejection, and rollback events in an append-only audit log.
- Automatically restore a checkpoint after post-mutation validation failures.
- Verify that unrelated services remain pinned during a targeted update.
- Perform and validate an operator-initiated rollback.

## Why this matters

Teach a fail-closed container update workflow that requires immutable image digests, digest-bound vulnerability evidence, an explicit known-good checkpoint, canary observation, staged promotion, durable audit events, and tested automatic and operator-initiated rollback.

## Prerequisites

- Comfort reading Python and JSON.
- Basic understanding of containers, image registries, image tags, and OCI image digests.
- Basic understanding of health checks, canary deployments, and rollback.
- Python 3.9 or newer installed on the lab host.
- Permission to create and modify only /opt/lab-classroom/class82/.

## Required reading

- OCI Image Specification: https://github.com/opencontainers/image-spec
- Kubernetes Deployments documentation, including rolling updates and rollback: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- NIST Secure Software Development Framework SP 800-218: https://csrc.nist.gov/publications/detail/sp/800-218/final
- SLSA verification concepts: https://slsa.dev/spec/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Extend the catalog with a second approved API digest and require a unique change identifier in each plan.
Add an evidence freshness policy that parses generated_at and rejects evidence older than a configurable threshold.
Add a lock file inside /opt/lab-classroom/class82/ that prevents two apply operations from running concurrently.
Add a policy requiring a signature-verification object containing verifier identity, verified digest, and verification time.
Write a negative test proving that a checkpoint becomes stale when state.json changes after capture.
Add a promotion percentage model with four API instances while retaining one canary, an observation stage, and a final promotion stage.

### submission
Submit the modified files from /opt/lab-classroom/class82/, the successful verification output, and a short explanation of every new fail-closed condition.

## Feynman teach-back

### prompt
Explain the workflow to a teammate without using the words safe, secure, or automated.

### model_explanation
First, identify one exact image by digest. Next, require a scan record that explicitly includes critical and high counts and names that same digest. Capture the current working state and record hashes proving the copy matches it. Build a plan without changing the running state. During application, update only one API instance, wait for a measured observation interval, and check its digest, dependencies, schema behavior, and health. Only then update the second API instance. If a check fails after the first change, restore the captured copy. Keep every decision as a new audit event instead of replacing history.

### self_check
Why is a nonempty current state not a backup?
Why does missing vulnerability data require rejection?
Why must scan evidence name the same digest as the plan?
What evidence proves that canary observation occurred before promotion?
Why must verification prove both that apply changed the target service and that it did not change the worker service?

## Retrieval check

1. Why should an update plan approve an image digest instead of an image tag?
2. How must the planner interpret a missing high-vulnerability count?
3. What proves that backup-state.json is a captured checkpoint rather than merely a nonempty current state?
4. Why must planning leave state.json unchanged?
5. What is the difference between the canary observation stage and the promotion stage?
6. When scan evidence names a digest different from the proposed target, should the system roll back or reject planning, and why?
7. Which lab failures trigger automatic rollback after state mutation?
8. How does the lab preserve audit history across repeated plan operations?
9. Why does verification compare the successful target digest with the original API digest?
10. What assertion proves that the worker service remained outside the API update?

## Guided lab

### scope
Every file created, changed, or restored by this lab is under /opt/lab-classroom/class82/.

### setup_commands
mkdir -p /opt/lab-classroom/class82/
cat > /opt/lab-classroom/class82/updater.py <<'PY'
#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/opt/lab-classroom/class82')
STATE = ROOT / 'state.json'
CATALOG = ROOT / 'catalog.json'
BACKUP = ROOT / 'backup-state.json'
CHECKPOINT = ROOT / 'checkpoint.json'
PLAN = ROOT / 'plan.json'
AUDIT = ROOT / 'audit.jsonl'
DIGEST_RE = re.compile(r'^sha256:[0-9a-f]{64}$')

class GateError(RuntimeError):
    pass

def now():
    return datetime.now(timezone.utc).isoformat()

def read_json(path):
    with path.open('r', encoding='utf-8') as handle:
        return json.load(handle)

def write_json(path, value):
    ROOT.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    with temporary.open('w', encoding='utf-8') as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write('\n')
    os.replace(temporary, path)

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def append_event(event, **details):
    ROOT.mkdir(parents=True, exist_ok=True)
    record = {'time': now(), 'event': event, **details}
    with AUDIT.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(record, sort_keys=True) + '\n')

def validate_digest(value, field):
    if not isinstance(value, str) or not DIGEST_RE.fullmatch(value):
        raise GateError(field + ' must match sha256 followed by 64 lowercase hexadecimal characters')

def validate_evidence(evidence, target_digest):
    if not isinstance(evidence, dict):
        raise GateError('scan evidence object is required')
    required = ('scanner', 'generated_at', 'scanned_digest', 'vulnerabilities')
    for key in required:
        if key not in evidence:
            raise GateError('scan evidence is missing required key: ' + key)
    if not isinstance(evidence['scanner'], str) or not evidence['scanner'].strip():
        raise GateError('scanner identity must be a nonempty string')
    if not isinstance(evidence['generated_at'], str) or not evidence['generated_at'].strip():
        raise GateError('generated_at must be a nonempty string')
    validate_digest(evidence['scanned_digest'], 'scanned_digest')
    if evidence['scanned_digest'] != target_digest:
        raise GateError('scan evidence is bound to another digest')
    vulnerabilities = evidence['vulnerabilities']
    if not isinstance(vulnerabilities, dict):
        raise GateError('vulnerabilities object is required')
    for severity in ('critical', 'high'):
        if severity not in vulnerabilities:
            raise GateError('vulnerabilities is missing required key: ' + severity)
        value = vulnerabilities[severity]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise GateError(severity + ' count must be a nonnegative integer')
    if vulnerabilities['critical'] != 0 or vulnerabilities['high'] != 0:
        raise GateError('critical and high vulnerability counts must both be zero')

def initialize():
    ROOT.mkdir(parents=True, exist_ok=True)
    for path in ROOT.iterdir():
        if path.is_file() and path.name not in ('updater.py', 'verify.py'):
            path.unlink()
    old_api = 'sha256:' + ('1' * 64)
    new_api = 'sha256:' + ('a' * 64)
    worker = 'sha256:' + ('2' * 64)
    state = {
        'services': {
            'api': {'instances': {'api-1': old_api, 'api-2': old_api}},
            'worker': {'instances': {'worker-1': worker, 'worker-2': worker}}
        }
    }
    catalog = {
        'api': {
            'target_digest': new_api,
            'evidence': {
                'scanner': 'lab-scanner-1.0',
                'generated_at': '2025-05-01T00:00:00+00:00',
                'scanned_digest': new_api,
                'vulnerabilities': {'critical': 0, 'high': 0}
            },
            'compatibility': {'dependency_ok': True, 'schema_ok': True},
            'runtime_health': 'healthy',
            'observation_seconds': 1.0,
            'timeout_seconds': 2.0
        }
    }
    write_json(STATE, state)
    write_json(CATALOG, catalog)
    append_event('initialized', state_hash=file_hash(STATE))

def checkpoint():
    if not STATE.exists():
        raise GateError('state.json does not exist; run init first')
    state_hash = file_hash(STATE)
    shutil.copyfile(STATE, BACKUP)
    backup_hash = file_hash(BACKUP)
    metadata = {
        'captured_at': now(),
        'known_good': True,
        'source_state_hash': state_hash,
        'backup_hash': backup_hash
    }
    write_json(CHECKPOINT, metadata)
    append_event('checkpoint_captured', source_state_hash=state_hash, backup_hash=backup_hash)

def require_checkpoint():
    if not BACKUP.exists() or not CHECKPOINT.exists():
        raise GateError('an explicit known-good checkpoint is required')
    metadata = read_json(CHECKPOINT)
    required = ('captured_at', 'known_good', 'source_state_hash', 'backup_hash')
    if any(key not in metadata for key in required):
        raise GateError('checkpoint metadata is incomplete')
    if metadata['known_good'] is not True:
        raise GateError('checkpoint is not marked known-good')
    if file_hash(BACKUP) != metadata['backup_hash']:
        raise GateError('backup hash does not match checkpoint metadata')
    if file_hash(STATE) != metadata['source_state_hash']:
        raise GateError('current state changed after checkpoint capture')
    if metadata['source_state_hash'] != metadata['backup_hash']:
        raise GateError('captured backup does not exactly match its source state')
    return metadata

def make_plan():
    before = STATE.read_bytes()
    metadata = require_checkpoint()
    catalog = read_json(CATALOG)
    state = read_json(STATE)
    if 'api' not in catalog or not isinstance(catalog['api'], dict):
        raise GateError('catalog api object is required')
    candidate = catalog['api']
    for key in ('target_digest', 'evidence', 'compatibility', 'runtime_health', 'observation_seconds', 'timeout_seconds'):
        if key not in candidate:
            raise GateError('catalog api object is missing: ' + key)
    target = candidate['target_digest']
    validate_digest(target, 'target_digest')
    validate_evidence(candidate['evidence'], target)
    compatibility = candidate['compatibility']
    if not isinstance(compatibility, dict):
        raise GateError('compatibility object is required')
    if compatibility.get('dependency_ok') is not True:
        raise GateError('declared dependency compatibility failed')
    if compatibility.get('schema_ok') is not True:
        raise GateError('declared schema compatibility failed')
    observation = candidate['observation_seconds']
    timeout = candidate['timeout_seconds']
    if isinstance(observation, bool) or not isinstance(observation, (int, float)) or observation <= 0:
        raise GateError('observation_seconds must be positive')
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= observation:
        raise GateError('timeout_seconds must exceed observation_seconds')
    worker_instances = state['services']['worker']['instances']
    plan = {
        'approved': True,
        'approved_at': now(),
        'service': 'api',
        'target_digest': target,
        'evidence': candidate['evidence'],
        'compatibility': compatibility,
        'expected_health': candidate['runtime_health'],
        'observation_seconds': float(observation),
        'timeout_seconds': float(timeout),
        'baseline_state_hash': file_hash(STATE),
        'checkpoint_hash': metadata['backup_hash'],
        'pinned_services': {'worker': dict(worker_instances)},
        'stages': ['canary', 'observation', 'promotion']
    }
    if STATE.read_bytes() != before:
        raise GateError('planning unexpectedly changed state.json')
    write_json(PLAN, plan)
    append_event('plan_approved', service='api', target_digest=target, baseline_state_hash=plan['baseline_state_hash'])

def restore(reason, mode):
    if not BACKUP.exists() or not CHECKPOINT.exists():
        raise GateError('verified checkpoint is unavailable')
    metadata = read_json(CHECKPOINT)
    if file_hash(BACKUP) != metadata.get('backup_hash'):
        raise GateError('rollback refused because backup integrity failed')
    shutil.copyfile(BACKUP, STATE)
    append_event(mode + '_rollback', reason=reason, restored_hash=file_hash(STATE))

def apply_plan(fault):
    if not PLAN.exists():
        raise GateError('approved plan does not exist')
    plan = read_json(PLAN)
    if plan.get('approved') is not True:
        raise GateError('plan is not approved')
    require_checkpoint()
    if file_hash(STATE) != plan.get('baseline_state_hash'):
        raise GateError('state no longer matches the approved baseline')
    validate_digest(plan.get('target_digest'), 'plan target_digest')
    validate_evidence(plan.get('evidence'), plan['target_digest'])
    state = read_json(STATE)
    if state['services']['worker']['instances'] != plan['pinned_services']['worker']:
        raise GateError('worker pin changed before apply')
    target = plan['target_digest']
    mutated = False
    try:
        state['services']['api']['instances']['api-1'] = target
        if fault == 'digest-mismatch':
            state['services']['api']['instances']['api-1'] = 'sha256:' + ('f' * 64)
        write_json(STATE, state)
        mutated = True
        append_event('canary_started', instance='api-1', target_digest=target, observation_seconds=plan['observation_seconds'])
        started = time.monotonic()
        if fault == 'timeout':
            time.sleep(plan['timeout_seconds'] + 0.1)
        else:
            time.sleep(plan['observation_seconds'])
        elapsed = time.monotonic() - started
        append_event('canary_observed', instance='api-1', elapsed_seconds=round(elapsed, 3))
        current = read_json(STATE)
        if elapsed > plan['timeout_seconds']:
            raise GateError('observation_timeout')
        if current['services']['api']['instances']['api-1'] != target:
            raise GateError('deployed_digest_mismatch')
        if fault == 'dependency-failure':
            raise GateError('runtime_dependency_failure')
        if fault == 'schema-failure':
            raise GateError('runtime_schema_failure')
        if fault == 'health-failure' or plan['expected_health'] != 'healthy':
            raise GateError('canary_health_failure')
        current['services']['api']['instances']['api-2'] = target
        write_json(STATE, current)
        append_event('promotion_completed', instance='api-2', target_digest=target)
        final = read_json(STATE)
        if final['services']['worker']['instances'] != plan['pinned_services']['worker']:
            raise GateError('worker_pin_changed_during_apply')
        append_event('apply_completed', service='api', target_digest=target)
    except Exception as error:
        if mutated:
            restore(str(error), 'automatic')
        raise

def operator_rollback():
    restore('operator_requested', 'operator')

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('init')
    sub.add_parser('checkpoint')
    sub.add_parser('plan')
    apply_parser = sub.add_parser('apply')
    apply_parser.add_argument('--fault', choices=['digest-mismatch', 'dependency-failure', 'schema-failure', 'timeout', 'health-failure'])
    sub.add_parser('rollback')
    args = parser.parse_args()
    try:
        if args.command == 'init':
            initialize()
        elif args.command == 'checkpoint':
            checkpoint()
        elif args.command == 'plan':
            make_plan()
        elif args.command == 'apply':
            apply_plan(args.fault)
        elif args.command == 'rollback':
            operator_rollback()
    except Exception as error:
        append_event('command_rejected', command=args.command, reason=str(error))
        print('REJECTED:', error, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
PY
cat > /opt/lab-classroom/class82/verify.py <<'PY'
#!/usr/bin/env python3
import json
import re
import subprocess
from pathlib import Path

ROOT = Path('/opt/lab-classroom/class82')
UPDATER = ROOT / 'updater.py'
STATE = ROOT / 'state.json'
CATALOG = ROOT / 'catalog.json'
BACKUP = ROOT / 'backup-state.json'
PLAN = ROOT / 'plan.json'
AUDIT = ROOT / 'audit.jsonl'
DIGEST_RE = re.compile(r'^sha256:[0-9a-f]{64}$')

def run(*args, ok=True):
    result = subprocess.run(['python3', str(UPDATER), *args], text=True, capture_output=True)
    if ok and result.returncode != 0:
        raise AssertionError(result.stderr)
    if not ok and result.returncode == 0:
        raise AssertionError('expected rejection for ' + ' '.join(args))
    return result

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def events():
    return [json.loads(line) for line in AUDIT.read_text(encoding='utf-8').splitlines() if line]

run('init')
initial_bytes = STATE.read_bytes()
initial = load(STATE)
run('checkpoint')
assert BACKUP.read_bytes() == initial_bytes
run('plan')
assert STATE.read_bytes() == initial_bytes, 'plan changed state.json'
plan = load(PLAN)
catalog = load(CATALOG)
assert plan['approved'] is True
assert DIGEST_RE.fullmatch(plan['target_digest'])
assert plan['target_digest'] == catalog['api']['target_digest']
assert plan['evidence']['scanned_digest'] == plan['target_digest']
assert plan['pinned_services']['worker'] == initial['services']['worker']['instances']
run('plan')
assert len([event for event in events() if event['event'] == 'plan_approved']) == 2
old_api = initial['services']['api']['instances']['api-1']
worker_before = initial['services']['worker']['instances']
run('apply')
applied = load(STATE)
assert plan['target_digest'] != old_api, 'test target must differ from baseline'
assert set(applied['services']['api']['instances'].values()) == {plan['target_digest']}
assert applied['services']['worker']['instances'] == worker_before
names = [event['event'] for event in events()]
assert 'canary_started' in names
assert 'canary_observed' in names
assert 'promotion_completed' in names
run('rollback')
assert STATE.read_bytes() == BACKUP.read_bytes(), 'operator rollback did not restore backup-state.json'
assert events()[-1]['event'] == 'operator_rollback'

run('init')
run('checkpoint')
unchanged = STATE.read_bytes()
catalog = load(CATALOG)
del catalog['api']['evidence']['vulnerabilities']['high']
CATALOG.write_text(json.dumps(catalog, indent=2, sort_keys=True) + '\n', encoding='utf-8')
run('plan', ok=False)
assert STATE.read_bytes() == unchanged

run('init')
run('checkpoint')
unchanged = STATE.read_bytes()
catalog = load(CATALOG)
bad = 'sha256:' + ('g' * 64)
catalog['api']['target_digest'] = bad
catalog['api']['evidence']['scanned_digest'] = bad
CATALOG.write_text(json.dumps(catalog, indent=2, sort_keys=True) + '\n', encoding='utf-8')
run('plan', ok=False)
assert STATE.read_bytes() == unchanged

run('init')
run('checkpoint')
unchanged = STATE.read_bytes()
catalog = load(CATALOG)
catalog['api']['evidence']['scanned_digest'] = 'sha256:' + ('b' * 64)
CATALOG.write_text(json.dumps(catalog, indent=2, sort_keys=True) + '\n', encoding='utf-8')
run('plan', ok=False)
assert STATE.read_bytes() == unchanged

for fault, reason in (
    ('digest-mismatch', 'deployed_digest_mismatch'),
    ('dependency-failure', 'runtime_dependency_failure'),
    ('schema-failure', 'runtime_schema_failure'),
    ('timeout', 'observation_timeout'),
    ('health-failure', 'canary_health_failure')
):
    run('init')
    run('checkpoint')
    run('plan')
    run('apply', '--fault', fault, ok=False)
    assert STATE.read_bytes() == BACKUP.read_bytes(), fault + ' did not restore checkpoint'
    automatic = [event for event in events() if event['event'] == 'automatic_rollback']
    assert automatic and automatic[-1]['reason'] == reason

run('init')
run('checkpoint')
run('plan')
baseline = load(STATE)
run('apply')
after = load(STATE)
assert after != baseline, 'successful apply did not change state'
assert after['services']['worker']['instances'] == baseline['services']['worker']['instances']
run('rollback')
assert STATE.read_bytes() == BACKUP.read_bytes()
print('PASS: all class 82 safety assertions succeeded')
PY

### procedure
### step
1

### action
Initialize the simulation.

### command
python3 /opt/lab-classroom/class82/updater.py init

### observation
state.json and catalog.json are created, while no checkpoint or approved plan exists yet.
### step
2

### action
Confirm that planning fails before a known-good checkpoint is captured.

### command
python3 /opt/lab-classroom/class82/updater.py plan

### observation
The command exits nonzero and reports that an explicit known-good checkpoint is required.
### step
3

### action
Capture the known-good checkpoint.

### command
python3 /opt/lab-classroom/class82/updater.py checkpoint

### observation
backup-state.json and checkpoint.json are created with matching source and backup hashes.
### step
4

### action
Approve a plan after all pre-mutation gates pass.

### command
python3 /opt/lab-classroom/class82/updater.py plan

### observation
plan.json stores the API digest, digest-bound evidence, checkpoint hash, baseline hash, worker pins, observation interval, timeout, and rollout stages.
### step
5

### action
Inspect state and the approved plan before applying.

### command
python3 -c "import json,pathlib; r=pathlib.Path('/opt/lab-classroom/class82'); print(json.dumps({'state':json.loads((r/'state.json').read_text()),'plan':json.loads((r/'plan.json').read_text())},indent=2))"

### observation
Both API instances still use the original digest because planning did not mutate state.
### step
6

### action
Apply the approved update through canary observation and promotion.

### command
python3 /opt/lab-classroom/class82/updater.py apply

### observation
The first API instance becomes the canary, the observation interval completes, and then the second API instance is promoted. Worker digests remain unchanged.
### step
7

### action
Inspect the durable audit stream.

### command
python3 -c "import json,pathlib; p=pathlib.Path('/opt/lab-classroom/class82/audit.jsonl'); [print(json.dumps(json.loads(x),indent=2)) for x in p.read_text().splitlines()]"

### observation
Distinct canary_started, canary_observed, promotion_completed, and apply_completed events are present.
### step
8

### action
Perform an operator rollback.

### command
python3 /opt/lab-classroom/class82/updater.py rollback

### observation
state.json is restored byte-for-byte from backup-state.json and operator_rollback is appended to the audit stream.
### step
9

### action
Run the complete positive and negative verification harness.

### command
python3 /opt/lab-classroom/class82/verify.py

### observation
The harness prints PASS only after all required fail-closed, canary, pinning, promotion, and rollback assertions succeed.

### fault_injection
### fault
digest-mismatch

### behavior
Mutates the canary to a digest other than the approved digest, detects the mismatch, and automatically restores the checkpoint.
### fault
dependency-failure

### behavior
Simulates a runtime dependency failure after canary mutation and automatically restores the checkpoint.
### fault
schema-failure

### behavior
Simulates a runtime schema compatibility failure after canary mutation and automatically restores the checkpoint.
### fault
timeout

### behavior
Extends observation beyond the approved timeout and automatically restores the checkpoint.
### fault
health-failure

### behavior
Simulates an unhealthy canary after observation and automatically restores the checkpoint.

## Expected results

- Planning is rejected until backup-state.json and hash-bound checkpoint metadata have been captured explicitly.
- A successful plan leaves state.json byte-for-byte unchanged.
- The approved plan stores the exact API digest from catalog.json and evidence bound to that digest.
- A missing vulnerabilities object, missing critical key, missing high key, malformed count, nonzero critical count, or nonzero high count causes rejection.
- A digest containing non-hexadecimal characters is rejected even when its prefix and total length resemble a valid digest.
- A scan record naming a different digest is rejected before state mutation.
- Repeated planning appends multiple plan_approved events instead of overwriting prior audit history.
- A normal apply records a canary start, a measured observation, a separate promotion, and completion.
- Both API instances use the approved new digest after successful promotion.
- Both worker instances retain their original pinned digest.
- Post-mutation digest, dependency, schema, timeout, and health failures automatically restore backup-state.json.
- An operator rollback restores state.json from backup-state.json and records operator_rollback.

## Verification checkpoints

- [ ] Run python3 /opt/lab-classroom/class82/verify.py and require the final line to be exactly PASS: all class 82 safety assertions succeeded.
- [ ] The harness saves the original state bytes, runs plan, and asserts that state.json remains byte-for-byte identical.
- [ ] The harness asserts that plan.json target_digest equals catalog.json api.target_digest and matches the complete lowercase hexadecimal digest expression.
- [ ] The harness asserts that the plan evidence scanned_digest equals the approved API target digest.
- [ ] The harness asserts that the plan records every worker instance digest and that successful apply leaves those worker pins unchanged.
- [ ] The harness records the old API digest and asserts that the successful apply changes the API to a different digest, preventing a false pass when apply performs no update.
- [ ] The harness asserts that both API instances contain the target digest after promotion.
- [ ] The harness asserts that canary_started, canary_observed, and promotion_completed are separate audit events.
- [ ] The harness performs two consecutive plan operations and asserts that two plan_approved events remain in audit.jsonl.
- [ ] The harness removes the required high vulnerability key and verifies fail-closed plan rejection with no state change.
- [ ] The harness uses a digest containing 64 letter g characters and verifies that non-hexadecimal content is rejected with no state change.
- [ ] The harness binds evidence to another valid digest and verifies plan rejection with no state change.
- [ ] The harness injects digest mismatch, dependency failure, schema failure, timeout, and health failure after canary mutation and asserts automatic restoration from backup-state.json.
- [ ] The harness performs an operator rollback and asserts that state.json is byte-for-byte equal to backup-state.json afterward.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Plan reports that an explicit known-good checkpoint is required. | The checkpoint command has not been run since initialization. | Run python3 /opt/lab-classroom/class82/updater.py checkpoint, inspect checkpoint.json, and retry planning. |
| Plan reports that current state changed after checkpoint capture. | state.json was modified after the checkpoint was recorded. | Review the unexpected change, confirm the state is genuinely known-good, capture a fresh checkpoint, and create a new plan. |
| Plan reports that the backup hash does not match checkpoint metadata. | backup-state.json or checkpoint.json was altered after capture. | Do not approve the update. Reinitialize the exercise if necessary, validate state, and capture a new checkpoint. |
| Plan reports that scan evidence is missing a required key. | The evidence object, vulnerabilities object, critical count, high count, scanner, generated time, or scanned digest is absent. | Supply complete evidence from the scanner. Do not substitute missing counts with assumed zero values. |
| Plan reports that evidence is bound to another digest. | The scanned_digest differs from the proposed target_digest. | Scan the exact proposed digest or select the digest for which the existing evidence was produced. |
| Plan rejects a digest that appears to have the correct length. | The value contains uppercase or non-hexadecimal characters, or does not contain exactly 64 lowercase hexadecimal characters after sha256. | Copy the canonical digest from a trusted registry or verification system and revalidate its syntax. |
| Apply reports that state no longer matches the approved baseline. | State changed between planning and application. | Treat the plan as stale. Investigate the state change, capture a new checkpoint, and produce a new plan. |
| Apply automatically rolls back after the observation interval. | A digest, dependency, schema, timeout, or health gate failed after the canary was changed. | Read the automatic_rollback reason in audit.jsonl, correct the candidate or compatibility issue, then create a fresh checkpoint and plan. |
| Verification fails because successful apply did not change state. | The catalog target was accidentally made equal to the existing API digest or the apply path did not execute. | Reinitialize the lab and rerun verify.py. Confirm that the original API digest begins with repeated 1 characters and the target begins with repeated a characters. |
| A Python permission error occurs. | The current account cannot modify /opt/lab-classroom/class82/. | Use an authorized lab account or have the directory created with suitable ownership. Do not broaden permissions indiscriminately. |

## Security considerations

### principles
Approve immutable digests, not mutable tags.
Require complete evidence and reject absent fields rather than interpreting them as zero.
Bind scan evidence, signatures, attestations, and provenance to the exact deployment digest.
Separate planning authority from deployment authority in production.
Use a captured and integrity-checked checkpoint rather than treating current state as an implicit backup.
Limit the first mutation to a canary instance and require measured observation before promotion.
Protect audit storage from update-controller deletion or rewriting in production.
Give the updater only the permissions needed to inspect approved images and update explicitly managed workloads.
Require human review for policy exceptions and record the exception, approver, scope, and expiration.

### production_considerations
Replace static lab evidence with authenticated scanner output and enforce evidence freshness.
Verify image signatures and provenance before approval.
Use registry access controls and transport authentication.
Store checkpoints and audit records in protected, versioned, independently monitored storage.
Coordinate database migrations so rollback remains technically possible.
Use deployment-controller status and service-level telemetry instead of a single health string.
Rate-limit promotions and define an error-budget threshold for automatic pauses.
Prevent concurrent plans from applying against the same baseline through locking or optimistic concurrency.

### data_handling
The lab contains only synthetic digests and state. Do not place production credentials, registry tokens, private scan reports, or real customer data in the lab directory.

## Rollback

### checkpoint_requirement
Rollback is permitted only when backup-state.json matches the hash recorded in checkpoint.json.

### implemented_triggers
### trigger
Malformed target digest

### phase
Planning

### behavior
Rejects before mutation; rollback is unnecessary because state.json remains unchanged.
### trigger
Missing vulnerability evidence or required critical/high keys

### phase
Planning

### behavior
Rejects before mutation and does not treat missing counts as zero.
### trigger
Evidence bound to another digest

### phase
Planning

### behavior
Rejects before mutation; no rollback is required.
### trigger
Declared dependency or schema incompatibility

### phase
Planning

### behavior
Rejects before mutation.
### trigger
Deployed canary digest differs from approved digest

### phase
Application after mutation

### behavior
Automatically restores backup-state.json and records deployed_digest_mismatch.
### trigger
Runtime dependency failure

### phase
Application after mutation

### behavior
Automatically restores backup-state.json and records runtime_dependency_failure.
### trigger
Runtime schema failure

### phase
Application after mutation

### behavior
Automatically restores backup-state.json and records runtime_schema_failure.
### trigger
Observation timeout

### phase
Canary observation after mutation

### behavior
Automatically restores backup-state.json and records observation_timeout.
### trigger
Canary health failure

### phase
Canary observation after mutation

### behavior
Automatically restores backup-state.json and records canary_health_failure.
### trigger
Operator decision

### phase
After checkpoint capture

### behavior
The rollback command restores backup-state.json and records operator_rollback.

### operator_command
python3 /opt/lab-classroom/class82/updater.py rollback

### validation
After rollback, state.json must be byte-for-byte equal to backup-state.json, and the final relevant audit event must identify either automatic_rollback or operator_rollback.

### production_only_extensions
Traffic draining and connection quiescence before restoration.
Database restore or forward-fix coordination for irreversible migrations.
Registry outage handling and local image availability validation.
Multi-node quorum checks and deployment-controller reconciliation.
External alerting, incident creation, and promotion lockout after repeated rollback.

## Video narration notes

Begin by showing the initial state with two API instances and two worker instances. Emphasize that initialization has not created a checkpoint. Attempt planning and show the fail-closed rejection. Capture a checkpoint, then inspect checkpoint.json to connect the source-state hash with the saved-backup hash. Create a plan and compare state.json before and after, explaining that planning approves an action without performing it. Inspect the target digest and the evidence object, highlighting the required critical and high keys and exact digest binding. Apply the plan. Describe the canary_started event, wait through the measured observation interval, then point out the separate promotion_completed event. Confirm that API digests changed while worker digests stayed pinned. Perform operator rollback and compare state.json with backup-state.json. Finally, run verify.py. Explain each negative case: missing high evidence, non-hexadecimal digest, evidence for another digest, deployed digest mismatch, dependency failure, schema failure, timeout, and health failure. Close by showing that repeated plans append audit events and that successful verification proves both mutation of the intended service and preservation of the unrelated service.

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
