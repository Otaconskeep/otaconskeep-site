# Lab: Safe Container Update Automation

**Module:** Compose Operations & IaC
**Activity type:** Lab (Practice)
**Lab risk:** medium
**Objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.

## Before you start

- Comfort reading Python and JSON.
- Basic understanding of containers, image registries, image tags, and OCI image digests.
- Basic understanding of health checks, canary deployments, and rollback.
- Python 3.9 or newer installed on the lab host.
- Permission to create and modify only /opt/lab-classroom/class82/.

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

## Verification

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

## Security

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
