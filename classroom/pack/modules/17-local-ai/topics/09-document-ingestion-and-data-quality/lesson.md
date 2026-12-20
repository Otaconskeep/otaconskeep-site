# Lesson 17.09: Document Ingestion and Data Quality

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.

## Why this matters

Teach learners to build a deterministic document-ingestion pipeline that validates source records, normalizes text, detects duplicate content, quarantines bad records, preserves provenance, and produces a machine-verifiable manifest before documents enter a search index, knowledge base, or retrieval system.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the pipeline to someone who thinks ingestion means copying files into a search directory.

### model_explanation
Copying transfers bytes but does not establish whether a document is valid, unique, traceable, or safe for downstream use. An ingestion pipeline reads each source record, checks its structure and meaning, converts acceptable values to a consistent form, separates rejected records with reasons, and records what happened. The stable document ID identifies the logical source document, while the content hash describes its normalized body. The manifest lets an operator verify counts and file integrity before another system consumes the results.

### self_check
Can you explain why a parseable record may still fail semantic validation?
Can you explain why document identity and content hash are separate values?
Can you explain why quarantine is preferable to silently discarding bad records?
Can you explain what deterministic output makes easier to test and audit?
Can you name one kind of source information that should not be copied casually into logs?

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Topic path (do in order)

| Step | Activity | Purpose |
|---|---|---|
| 1 | [Reading](./reading.md) | Learn |
| 2 | This lesson (Feynman) | Explain |
| 3 | [Lab](./lab.md) | Practice |
| 4 | [Homework](./homework.md) | Apply |
| 5 | [Quiz](./quiz.md) | Test |
