# Class 103: Long-Term Memory Systems

**Learning objective:** Differentiate working context, episodic memory, semantic memory, and procedural memory.; Explain why an append-only event journal and a consolidated fact store serve different purposes.; Apply confidence, memory class, provenance, and replacement rules during consolidation.; Build a deterministic file-backed memory prototype without external services.; Verify that promoted facts retain links to their source events.; Identify security threats including secret retention, poisoned memories, unauthorized retrieval, and incomplete deletion.; Plan retention, backup, compaction, and rollback procedures for a production memory service.
**Bloom level:** Understand / Apply
**Track:** AI Infrastructure and Operations · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach students how to design, operate, and evaluate a durable long-term memory subsystem for an AI agent or automation service. The lesson distinguishes raw event history from consolidated facts, demonstrates provenance-preserving updates, and introduces retrieval, retention, security, verification, and rollback practices.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-02-20
**Compatibility:** ### operating_systems
Linux distributions providing a POSIX-compatible shell

### python
Python 3.9 or newer

### dependencies
Python standard library
Core shell utilities including mkdir, test, wc, and find

### storage
Local filesystem with write access limited to /opt/lab-classroom/class103/.

### network
No network access required.

### idempotency
The generated Python program can be rerun safely and deterministically. Workspace creation intentionally refuses to reuse an existing memory-demo directory.

### limitations
The prototype is single-process, file-backed, and unsuitable for concurrent or multi-tenant production use.

## Learning objective

- Differentiate working context, episodic memory, semantic memory, and procedural memory.
- Explain why an append-only event journal and a consolidated fact store serve different purposes.
- Apply confidence, memory class, provenance, and replacement rules during consolidation.
- Build a deterministic file-backed memory prototype without external services.
- Verify that promoted facts retain links to their source events.
- Identify security threats including secret retention, poisoned memories, unauthorized retrieval, and incomplete deletion.
- Plan retention, backup, compaction, and rollback procedures for a production memory service.

## Why this matters

Teach students how to design, operate, and evaluate a durable long-term memory subsystem for an AI agent or automation service. The lesson distinguishes raw event history from consolidated facts, demonstrates provenance-preserving updates, and introduces retrieval, retention, security, verification, and rollback practices.

## Prerequisites

- Comfort using a Linux shell and reading basic Python.
- Understanding of files, directories, JSON, and JSON Lines.
- Basic familiarity with application state, logs, and backups.
- Write access to /opt/lab-classroom/class103/.
- Python 3.9 or newer.

## Required reading

- Python documentation: json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python documentation: pathlib — object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- NIST SP 800-53 Rev. 5, controls AU-3, AU-9, SI-10, and SI-12, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- OWASP Logging Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Working context | Short-lived information made available to the current model invocation or task. It is not automatically durable. |
| Episodic memory | A record of events or interactions associated with time, actors, and circumstances. |
| Semantic memory | Consolidated facts or relationships intended to remain useful independently of a single event. |
| Procedural memory | Durable instructions, workflows, policies, or skills describing how an action should be performed. |
| Event journal | An append-oriented sequence of observations that preserves ordering and source detail. |
| Consolidation | The process of evaluating observations and promoting, replacing, merging, or rejecting durable memory. |
| Provenance | Metadata that identifies where a memory came from, when it was observed, and which event or authority supports it. |
| Retrieval | Selecting memories relevant to a query, task, identity, or authorization context. |
| Compaction | Rewriting or summarizing stored history to reduce cost while preserving required state and auditability. |
| Tombstone | A durable marker indicating that a record has been deleted or invalidated without silently erasing the fact that a change occurred. |
| Memory poisoning | The insertion of false, malicious, or unauthorized information intended to influence later retrieval or behavior. |

## Instruction

A model's prompt window is not a long-term memory system. Prompt context is temporary, capacity-limited, and often reconstructed for every request. A durable memory system must decide what to retain, preserve evidence about where it came from, retrieve it under an authorization policy, and support correction or deletion. A useful design separates an event journal from a consolidated fact store. The journal answers, "What was observed?" The fact store answers, "What does the system currently believe?" Keeping these concerns separate avoids destroying history every time a preference or configuration changes.

Memory should be typed rather than treated as an undifferentiated transcript archive. Episodic records describe events, semantic records represent facts, and procedural records represent approved instructions. Temporary failures, speculative text, tool output, and untrusted user claims should not automatically become durable facts. A consolidation policy can consider memory class, source authority, confidence, timestamp, scope, and whether the new observation supersedes an earlier one. The policy must be deterministic enough to test and observable enough to audit.

Provenance is essential. A fact such as "the dashboard listens on port 8443" should include the event identifier and source that justified it. Without provenance, operators cannot distinguish a verified configuration observation from a model-generated guess. Corrections should create a visible replacement event rather than silently editing history. Production systems may also use validity intervals, version numbers, conflict sets, or tombstones so that retrieval does not return stale state.

Retrieval quality is not only a similarity-search problem. It also depends on metadata filters, tenant boundaries, identity, freshness, trust, and token budget. Vector similarity can locate conceptually related material, while exact keys and structured filters enforce scope. A secure pipeline filters unauthorized records before they reach a model. Retrieved text must remain data, not privileged instructions, because stored content can contain prompt-injection attempts.

Operationally, long-term memory needs the same discipline as other stateful services: schema migration, backups, restore testing, retention schedules, integrity monitoring, capacity planning, and deletion verification. Compaction must not remove evidence required by policy. Backups must follow deletion and encryption requirements rather than becoming permanent shadow archives. Metrics should describe real workloads, such as retrieval success, stale-result rate, rejected promotion count, and restore outcomes; this lesson does not prescribe invented performance targets. The laboratory uses deterministic local files to demonstrate these boundaries without claiming that a JSON Lines file is sufficient for multi-user production service.

## Architecture

### overview
The reference architecture separates ingestion, immutable observations, policy-driven consolidation, current facts, retrieval, and auditing.

### components
### name
Ingestion boundary

### responsibility
Validates schema, assigns an event identifier, labels the source, and rejects malformed input.
### name
Event journal

### responsibility
Preserves ordered observations and their original provenance.
### name
Consolidation worker

### responsibility
Applies promotion, rejection, replacement, conflict, and retention rules.
### name
Fact store

### responsibility
Maintains the current durable view indexed by stable subject and predicate keys.
### name
Retrieval layer

### responsibility
Combines exact filters, authorization, freshness, and relevance scoring.
### name
Audit stream

### responsibility
Records why each observation was promoted, rejected, or used to replace an older fact.
### name
Lifecycle controller

### responsibility
Applies expiration, tombstones, compaction, backup, restore, and deletion policy.

### data_flow
An observation enters through schema and source validation.
The observation is written to the event journal.
The consolidation policy classifies the observation.
Eligible observations update the current fact store while retaining source event identifiers.
The audit stream records the consolidation decision.
Retrieval applies authorization and metadata filters before returning relevant facts.
Lifecycle jobs enforce retention and deletion across primary data, indexes, replicas, and backups.

### trust_boundaries
External observations are untrusted until validated.
Consolidation policy is trusted code and must be versioned and reviewed.
The fact store contains durable state but is not automatically safe to expose across users or tenants.
Retrieved content is data and must not be granted instruction authority merely because it was stored.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Add a fifth durable event that changes the dashboard port. Verify that the fact store changes while both port observations remain in the journal.
Add a durable event with confidence below 0.70. Document the expected audit decision and prove that it is absent from state.json.
Extend retrieval with an exact subject filter that is applied before lexical scoring.
Design a tombstone event schema for deletion of the favorite_color fact. Explain how current state, audit history, indexes, replicas, and backups should respond.
Write a one-page production design comparing a relational database, an object store plus index, and a dedicated search service for the journal and fact-store roles. Do not invent performance numbers; identify measurements that would need to be collected.
Create a threat model for a shared household assistant in which multiple users can contribute observations but private memories must remain isolated.

## Feynman teach-back

### prompt
Explain the system to a new administrator without using the terms vector database or artificial intelligence.

### model_explanation
Imagine a maintenance desk with three records. The first is an inbox containing every report in arrival order. The second is a current-status board showing only the latest accepted fact for each item. The third is a decision ledger explaining why a report was accepted, rejected, or used to replace an older status. When someone asks a question, the clerk searches the status board but only returns entries the requester is allowed to see. The inbox preserves evidence, the board makes current answers fast, and the ledger makes changes explainable.

### check_questions
Why is replacing a current fact different from deleting its original event?
How would you prove where the current dashboard port came from?
Why should a temporary failure remain in history but not become a durable fact?
What must happen before one user's stored memory can be returned to another process?

## Retrieval check

1. 1. What is the primary difference between an event journal and a consolidated fact store?
2. 2. Why should every durable fact retain a source event identifier or equivalent provenance?
3. 3. In the lab, why does evt-003 replace evt-001?
4. 4. Why is evt-004 retained in the journal but excluded from state.json?
5. 5. Why is similarity scoring alone insufficient for secure memory retrieval?
6. 6. What security risk occurs when stored text is treated as trusted instruction?
7. 7. What is a tombstone, and why can it be preferable to silently erasing a record?
8. 8. Which operational systems must be considered when verifying deletion?
9. 9. Why should consolidation policy be deterministic and auditable?
10. 10. Is the laboratory JSON Lines implementation sufficient for a multi-user production deployment? Explain.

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 103, Long-Term Memory Systems. In this lesson, memory does not mean simply saving a conversation transcript. A real long-term memory service must decide what deserves to persist, preserve evidence about its source, retrieve it under an access policy, and support correction and deletion.

Our architecture begins with an event journal. The journal records observations in order and answers what happened. We then run a consolidation policy. That policy checks whether an observation belongs to an eligible memory class and whether it meets the required confidence level. Eligible observations update a current fact store. Every fact retains a source event identifier so an operator can trace it back to evidence. A separate audit stream records whether each event was promoted, rejected, or used to replace an older fact.

In the lab, four synthetic events are recorded. The first says a user's favorite color is blue. A later correction says it is green. Both remain in the journal, but only green appears in current state. A validated dashboard port becomes a durable fact. A temporary login failure remains part of event history but is rejected from durable state because its memory class is ephemeral.

The retrieval demonstration searches structured facts with a small lexical scorer. This is intentionally simple. Production retrieval may combine exact keys, metadata filters, keyword search, and embeddings. Regardless of scoring method, authorization must be applied before content reaches a model. Similarity is not permission.

Long-term memory also creates security obligations. Secrets should not become routine memories. Stored text can contain malicious instructions, so retrieval output must be treated as untrusted data. Tenant boundaries, encryption, retention, backups, tombstones, and deletion verification all matter. By the end of the exercise, you should be able to explain not only how a memory is stored, but why it was accepted, where it came from, who may retrieve it, and how it can be corrected or removed.

## References

- Python Software Foundation, json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python Software Foundation, pathlib — object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- NIST Privacy Framework, https://www.nist.gov/privacy-framework
- OWASP Logging Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP Authorization Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- OWASP Top 10 for Large Language Model Applications, https://owasp.org/www-project-top-10-for-large-language-model-applications/
- Martin Kleppmann, Designing Data-Intensive Applications, O'Reilly Media, 2017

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
