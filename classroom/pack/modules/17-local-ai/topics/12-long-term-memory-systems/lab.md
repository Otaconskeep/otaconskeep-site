# Lab: Long-Term Memory Systems

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Differentiate working context, episodic memory, semantic memory, and procedural memory.

## Before you start

- Comfort using a Linux shell and reading basic Python.
- Understanding of files, directories, JSON, and JSON Lines.
- Basic familiarity with application state, logs, and backups.
- Write access to /opt/lab-classroom/class103/.
- Python 3.9 or newer.

## Guided lab

### name
Build and verify a provenance-aware memory store

### scope
Every file created by this lab is contained in /opt/lab-classroom/class103/memory-demo/. The prototype uses only the Python standard library.

### steps
### step
1

### title
Create an isolated workspace

### instruction
Run the command from an account that already has permission to write under /opt/lab-classroom/. The existence check prevents accidental replacement of a previous lab run.

### command
mkdir -p /opt/lab-classroom/class103 && test ! -e /opt/lab-classroom/class103/memory-demo && mkdir /opt/lab-classroom/class103/memory-demo
### step
2

### title
Create the deterministic memory prototype

### instruction
Create a program that writes an event journal, applies a consolidation policy, preserves provenance, records decisions, and performs a basic lexical retrieval.

### command
cat > /opt/lab-classroom/class103/memory-demo/memory_lab.py <<'PY'
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THRESHOLD = 0.70

events = [
    {
        "event_id": "evt-001",
        "observed_at": "2025-01-10T09:00:00Z",
        "subject": "user",
        "predicate": "favorite_color",
        "value": "blue",
        "memory_class": "durable",
        "confidence": 0.90,
        "source": "explicit_user_statement",
        "tags": ["preference", "profile"]
    },
    {
        "event_id": "evt-002",
        "observed_at": "2025-01-10T09:05:00Z",
        "subject": "dashboard",
        "predicate": "port",
        "value": 8443,
        "memory_class": "durable",
        "confidence": 1.00,
        "source": "validated_configuration",
        "tags": ["service", "networking"]
    },
    {
        "event_id": "evt-003",
        "observed_at": "2025-01-11T10:00:00Z",
        "subject": "user",
        "predicate": "favorite_color",
        "value": "green",
        "memory_class": "durable",
        "confidence": 0.95,
        "source": "explicit_user_correction",
        "tags": ["preference", "profile"]
    },
    {
        "event_id": "evt-004",
        "observed_at": "2025-01-11T10:05:00Z",
        "subject": "dashboard",
        "predicate": "latest_login_failure",
        "value": "temporary authentication error",
        "memory_class": "ephemeral",
        "confidence": 0.80,
        "source": "runtime_observation",
        "tags": ["transient", "authentication"]
    }
]

with (ROOT / "journal.jsonl").open("w", encoding="utf-8") as handle:
    for event in events:
        handle.write(json.dumps(event, sort_keys=True) + "\n")

selected = {}
audit = []
for event in events:
    key = (event["subject"], event["predicate"])
    if event["memory_class"] != "durable":
        audit.append({"event_id": event["event_id"], "action": "rejected", "reason": "non-durable memory class"})
        continue
    if event["confidence"] < THRESHOLD:
        audit.append({"event_id": event["event_id"], "action": "rejected", "reason": "confidence below threshold"})
        continue
    previous = selected.get(key)
    if previous is None:
        selected[key] = event
        audit.append({"event_id": event["event_id"], "action": "promoted", "reason": "first eligible fact for key"})
    elif event["observed_at"] >= previous["observed_at"]:
        selected[key] = event
        audit.append({"event_id": event["event_id"], "action": "replaced", "reason": "newer eligible fact", "replaced_event_id": previous["event_id"]})
    else:
        audit.append({"event_id": event["event_id"], "action": "rejected", "reason": "older than current fact"})

facts = []
for key in sorted(selected):
    event = selected[key]
    facts.append({
        "subject": event["subject"],
        "predicate": event["predicate"],
        "value": event["value"],
        "observed_at": event["observed_at"],
        "confidence": event["confidence"],
        "source": event["source"],
        "source_event_id": event["event_id"],
        "tags": event["tags"]
    })

state = {
    "schema_version": 1,
    "consolidation_policy": {"minimum_confidence": THRESHOLD, "eligible_class": "durable"},
    "facts": facts
}
(ROOT / "state.json").write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

with (ROOT / "audit.jsonl").open("w", encoding="utf-8") as handle:
    for decision in audit:
        handle.write(json.dumps(decision, sort_keys=True) + "\n")

def tokens(value):
    return set(re.findall(r"[a-z0-9]+", str(value).lower()))

query = "dashboard port"
query_tokens = tokens(query)
results = []
for fact in facts:
    searchable = " ".join([
        fact["subject"],
        fact["predicate"],
        str(fact["value"]),
        " ".join(fact["tags"])
    ])
    score = len(query_tokens & tokens(searchable))
    if score:
        results.append({"score": score, "fact": fact})
results.sort(key=lambda item: (-item["score"], item["fact"]["subject"], item["fact"]["predicate"]))
retrieval = {"query": query, "results": results}
(ROOT / "retrieval.json").write_text(json.dumps(retrieval, indent=2, sort_keys=True) + "\n", encoding="utf-8")

print(f"journal_events={len(events)} durable_facts={len(facts)} top_subject={results[0]['fact']['subject']} top_value={results[0]['fact']['value']}")
PY
### step
3

### title
Run consolidation and retrieval

### instruction
Execute the program and observe its deterministic summary.

### command
python3 /opt/lab-classroom/class103/memory-demo/memory_lab.py
### step
4

### title
Inspect current facts

### instruction
Use Python to print the consolidated facts without requiring an additional JSON utility.

### command
python3 -c 'import json; p="/opt/lab-classroom/class103/memory-demo/state.json"; [print(f["subject"], f["predicate"], f["value"], f["source_event_id"]) for f in json.load(open(p, encoding="utf-8"))["facts"]]'
### step
5

### title
Inspect consolidation decisions

### instruction
Print the audit stream and identify the promotion, replacement, and rejection decisions.

### command
python3 -c 'import json; p="/opt/lab-classroom/class103/memory-demo/audit.jsonl"; [print(x["event_id"], x["action"], x["reason"]) for x in map(json.loads, open(p, encoding="utf-8"))]'
### step
6

### title
Run automated assertions

### instruction
Verify journal length, durable state, corrected preference, provenance, rejection behavior, and retrieval ordering.

### command
python3 - <<'PY'
import json
from pathlib import Path
root = Path('/opt/lab-classroom/class103/memory-demo').resolve()
assert root == Path('/opt/lab-classroom/class103/memory-demo')
lines = (root / 'journal.jsonl').read_text(encoding='utf-8').splitlines()
assert len(lines) == 4
state = json.loads((root / 'state.json').read_text(encoding='utf-8'))
assert len(state['facts']) == 2
facts = {(f['subject'], f['predicate']): f for f in state['facts']}
assert facts[('user', 'favorite_color')]['value'] == 'green'
assert facts[('user', 'favorite_color')]['source_event_id'] == 'evt-003'
assert facts[('dashboard', 'port')]['value'] == 8443
assert ('dashboard', 'latest_login_failure') not in facts
audit = [json.loads(line) for line in (root / 'audit.jsonl').read_text(encoding='utf-8').splitlines()]
assert any(x['event_id'] == 'evt-003' and x['action'] == 'replaced' and x['replaced_event_id'] == 'evt-001' for x in audit)
assert any(x['event_id'] == 'evt-004' and x['action'] == 'rejected' for x in audit)
retrieval = json.loads((root / 'retrieval.json').read_text(encoding='utf-8'))
assert retrieval['results'][0]['fact']['subject'] == 'dashboard'
assert retrieval['results'][0]['fact']['value'] == 8443
print('PASS: journal, consolidation, provenance, rejection, and retrieval verified')
PY

## Expected results

- Running memory_lab.py prints: journal_events=4 durable_facts=2 top_subject=dashboard top_value=8443
- journal.jsonl contains four event records.
- state.json contains exactly two current facts.
- The current user favorite_color fact is green and identifies evt-003 as its source event.
- The dashboard port fact has value 8443 and identifies evt-002 as its source event.
- The temporary authentication failure is present in the journal but absent from durable state.
- audit.jsonl shows evt-001 promoted, evt-002 promoted, evt-003 replacing evt-001, and evt-004 rejected.
- retrieval.json ranks the dashboard port fact first for the query dashboard port.
- The final assertion command prints PASS: journal, consolidation, provenance, rejection, and retrieval verified.

## Verification

- [ ] Run: python3 /opt/lab-classroom/class103/memory-demo/memory_lab.py — verify the summary reports four journal events and two durable facts.
- [ ] Run: wc -l /opt/lab-classroom/class103/memory-demo/journal.jsonl — verify the count is 4.
- [ ] Run: wc -l /opt/lab-classroom/class103/memory-demo/audit.jsonl — verify the count is 4.
- [ ] Run: python3 -c 'import json; p="/opt/lab-classroom/class103/memory-demo/state.json"; print(len(json.load(open(p, encoding="utf-8"))["facts"]))' — verify the output is 2.
- [ ] Run the automated assertion command in lab step 6 and verify that it exits successfully with the PASS message.
- [ ] Run: find /opt/lab-classroom/class103/memory-demo -maxdepth 1 -type f -printf '%f\n' | sort — verify that only audit.jsonl, journal.jsonl, memory_lab.py, retrieval.json, and state.json are present.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The workspace creation command stops without creating memory-demo. | The memory-demo path already exists from an earlier attempt. | Inspect the existing directory. Preserve any needed work, then use the controlled rollback procedure before starting again. |
| Permission denied appears while creating the workspace. | The current account lacks write access to /opt/lab-classroom/. | Have the lab administrator provision the class103 directory with an appropriate owner or access policy. Do not broaden permissions indiscriminately. |
| python3 is not found. | Python 3 is not installed or is not available through the current command search path. | Use the system's approved Python 3 installation method, then confirm python3 --version reports Python 3.9 or newer before repeating the lab. |
| The assertion reports that the favorite color is not green. | The event data, timestamps, key fields, or replacement comparison was edited. | Compare evt-001 and evt-003 in memory_lab.py. Confirm that they share the same subject and predicate and that evt-003 has the later observed_at value. |
| The ephemeral authentication event appears in state.json. | The memory-class eligibility check was removed or changed. | Restore the condition that rejects events whose memory_class is not durable, rerun the program, and repeat the assertions. |
| The retrieval result is empty or does not rank the dashboard fact first. | The query, tokenization function, searchable fields, or dashboard subject and predicate were modified. | Confirm that the query is dashboard port and that subject and predicate are included in the searchable text. |
| JSON parsing fails after manually editing a generated file. | The edit introduced invalid JSON or an incomplete JSON Lines record. | Rerun memory_lab.py to regenerate all derived files from the deterministic event list, then rerun verification. |

## Security

### principles
Treat all observations as untrusted input until schema, size, source, and authorization checks pass.
Keep tenant or user identity in structured metadata and enforce it before retrieval.
Do not store passwords, private keys, session tokens, recovery codes, or unnecessary personal data as ordinary memory.
Encrypt sensitive memory in transit and at rest using platform-approved key management.
Use restrictive ownership and access controls for journals, facts, indexes, audit records, backups, and exported diagnostics.
Record policy decisions without copying sensitive values into operational logs unnecessarily.
Treat retrieved text as untrusted data rather than executable instruction.
Verify deletion across primary storage, search indexes, caches, replicas, exports, and backup expiration workflows.

### threats
### threat
Memory poisoning

### mitigation
Require source labeling, authorization, validation, confidence policy, and review for high-impact procedural memories.
### threat
Cross-tenant retrieval

### mitigation
Apply mandatory identity and tenant filters before similarity scoring or model delivery.
### threat
Secret persistence

### mitigation
Use input detection, field allowlists, short retention, encryption, and tested deletion procedures.
### threat
Stored prompt injection

### mitigation
Separate data from system instructions and prevent retrieved content from changing tool permissions or policy.
### threat
Audit tampering

### mitigation
Restrict write access, forward audit events to protected storage, and use integrity validation appropriate to the environment.
### threat
Stale or conflicting facts

### mitigation
Store timestamps, provenance, validity state, and conflict information; define explicit replacement and expiration rules.

### lab_notes
The lab data is synthetic and contains no credentials. The prototype intentionally omits network listeners and external dependencies. It is an educational model, not a multi-tenant production database.

## Rollback

### scope
Remove only the isolated artifacts created in /opt/lab-classroom/class103/memory-demo/.

### preconditions
Confirm the resolved target is exactly /opt/lab-classroom/class103/memory-demo.
Confirm no personal work was added to the directory.
Confirm the directory contains only the five lab-generated files.

### command
python3 - <<'PY'
from pathlib import Path
root = Path('/opt/lab-classroom/class103/memory-demo').resolve()
expected = Path('/opt/lab-classroom/class103/memory-demo')
allowed = {'memory_lab.py', 'journal.jsonl', 'state.json', 'audit.jsonl', 'retrieval.json'}
if root != expected or root.name != 'memory-demo':
    raise SystemExit('Refusing cleanup: unexpected target')
if not root.exists():
    print('Nothing to remove')
    raise SystemExit(0)
actual = {entry.name for entry in root.iterdir()}
unexpected = actual - allowed
if unexpected:
    raise SystemExit(f'Refusing cleanup: unexpected entries: {sorted(unexpected)}')
for name in sorted(allowed):
    path = root / name
    if path.exists():
        if not path.is_file():
            raise SystemExit(f'Refusing cleanup: not a regular file: {path}')
        path.unlink()
root.rmdir()
print('Rollback complete')
PY

### postcheck
Run: test ! -e /opt/lab-classroom/class103/memory-demo && echo 'PASS: lab workspace removed'

### recovery
Because the deleted files are deterministic lab artifacts, rerun the lab from step 1 to recreate them.
