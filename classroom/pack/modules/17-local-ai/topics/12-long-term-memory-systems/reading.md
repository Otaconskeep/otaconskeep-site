# Reading: Long-Term Memory Systems

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Differentiate working context, episodic memory, semantic memory, and procedural memory.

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

## Required reading

- Python documentation: json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python documentation: pathlib — object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- NIST SP 800-53 Rev. 5, controls AU-3, AU-9, SI-10, and SI-12, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- OWASP Logging Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

## References

- Python Software Foundation, json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python Software Foundation, pathlib — object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- NIST Privacy Framework, https://www.nist.gov/privacy-framework
- OWASP Logging Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP Authorization Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- OWASP Top 10 for Large Language Model Applications, https://owasp.org/www-project-top-10-for-large-language-model-applications/
- Martin Kleppmann, Designing Data-Intensive Applications, O'Reilly Media, 2017
