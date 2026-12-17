# Lesson 16.03: Centralized Logging with Loki-Compatible Tools

**Module:** Observability
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain why centralized logging separates collection, storage, labels, and querying.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain why centralized logging separates collection, storage, labels, and querying.

## Why this matters

Build a loopback-only, single-node Loki-compatible logging lab; ingest labeled log events; query them with explicit time bounds; validate response bodies rather than HTTP status alone; and practice safe process and data cleanup.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the lab to someone who understands files but has never used Loki.

### model_explanation
Each log producer sends timestamped lines plus a small set of stable labels to one service. Loki groups lines with identical labels into streams. Queries first choose streams by labels and then optionally filter their text. Because a valid query can return no lines, checking only that the server replied successfully is insufficient; we inspect the JSON for expected content. We also tell Loki exactly what time interval to search so an older lab event is not missed by a default window. The single-node ring needs an explicit loopback instance address, and the HTTP server is also bound to loopback so this unauthenticated training service is not exposed to the network. count_over_time looks backward over a stated duration and converts matching log entries into numeric samples.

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
