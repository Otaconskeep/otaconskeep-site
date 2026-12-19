# Lesson 17.08: Embeddings and Vector Databases

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain what an embedding is and how it differs from the original text
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain what an embedding is and how it differs from the original text

## Why this matters

Teach how unstructured content is converted into numerical vectors, stored with metadata, compared with a similarity function, and retrieved through a small local vector-search pipeline. The lab uses deterministic token hashing and SQLite so students can inspect every stage without sending data to an external model or installing a database service.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the system to a teammate without using the phrase artificial intelligence.

### model_explanation
The encoder turns each document into a fixed-length list of numbers by applying the same deterministic recipe. The database stores that list beside the document and records which recipe created it. A query is converted with the identical recipe. The retriever compares the query list with every stored list and ranks documents whose vectors point in a similar direction. In this lab, shared words drive that similarity. A real semantic encoder is more sophisticated, but the storage and retrieval contract remains similar. The score only estimates relevance; it does not grant access, prove truth, or replace a source citation.

### self_check_questions
Why must stored documents and queries use the same encoder contract?
Why can normalized vectors use a dot product for cosine similarity?
Why is a high similarity score not an authorization decision?
What must be rebuilt when the embedding model changes?
Why does this lab fail to reliably connect synonyms?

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
