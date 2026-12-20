# Lesson 17.12: Long-Term Memory Systems

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Differentiate working context, episodic memory, semantic memory, and procedural memory.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-02-20

## Learning objective

Differentiate working context, episodic memory, semantic memory, and procedural memory.

## Why this matters

Teach students how to design, operate, and evaluate a durable long-term memory subsystem for an AI agent or automation service. The lesson distinguishes raw event history from consolidated facts, demonstrates provenance-preserving updates, and introduces retrieval, retention, security, verification, and rollback practices.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the system to a new administrator without using the terms vector database or artificial intelligence.

### model_explanation
Imagine a maintenance desk with three records. The first is an inbox containing every report in arrival order. The second is a current-status board showing only the latest accepted fact for each item. The third is a decision ledger explaining why a report was accepted, rejected, or used to replace an older status. When someone asks a question, the clerk searches the status board but only returns entries the requester is allowed to see. The inbox preserves evidence, the board makes current answers fast, and the ledger makes changes explainable.

### check_questions
Why is replacing a current fact different from deleting its original event?
How would you prove where the current dashboard port came from?
Why should a temporary failure remain in history but not become a durable fact?
What must happen before one user's stored memory can be returned to another process?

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
