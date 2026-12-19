# Lesson 17.06: Multi-GPU Inference and Local Model Routing

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.

## Why this matters

Build and verify a deterministic local model router that selects single GPUs, complete tensor-parallel peer groups, or a declared CPU fallback while responding safely to GPU disable and restore events.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the router to someone who knows that GPUs have memory but has never managed multi-GPU inference.

### model_explanation
First, the router asks whether one healthy GPU has enough currently free memory. If several do, it chooses the smallest total-capacity GPU that works, preserving larger devices. A model that must be split across two GPUs cannot use any two convenient devices. It must use one complete declared peer group, every member must be healthy, the group must have the exact requested device count, the group's total memory must be sufficient, and no forbidden pair may appear. Among valid groups, the smallest sufficient aggregate capacity wins. If nothing valid exists and policy allows it, the router says explicitly that it is using a slower CPU fallback. Disabling one GPU invalidates its whole peer group; restoring it makes the preferred group eligible again.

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
