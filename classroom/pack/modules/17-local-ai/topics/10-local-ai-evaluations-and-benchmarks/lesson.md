# Lesson 17.10: Local-AI Evaluations and Benchmarks

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the difference between a correctness evaluation and a performance benchmark.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-02-20

## Learning objective

Explain the difference between a correctness evaluation and a performance benchmark.

## Why this matters

Build a small, reproducible evaluation harness for an OpenAI-compatible local inference endpoint. The lab distinguishes correctness checks from performance measurements, preserves exact whitespace, records missing usage data as JSON null, verifies that the requested model is actually loaded, and produces append-only JSONL evidence without sending prompts outside the loopback trust boundary.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Imagine testing a student with two separate questions. First ask, “Did the student write exactly the requested answer?” That is the correctness evaluation. Then ask, “How long did the answer take?” That is the performance measurement. The runner keeps these facts separate. Before using the stopwatch, it asks the local server which models are available and confirms the requested model by exact name. It then sends each prompt, measures that request, and compares every output character with the expected string. Spaces count. Each result is added to a notebook instead of erasing older pages. If the server reports token counts, the runner records them. If a count is missing, it records JSON null, meaning “not available”; it never changes missing evidence into zero. The runner only contacts literal loopback addresses, refuses redirects that could move a prompt off-host, and stops oversized responses. This makes the notebook useful evidence, but it does not prove that the local server itself is trustworthy or that one measured latency applies to other hardware.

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
