# Lesson 17.01: GPU and VRAM Fundamentals for Local AI

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Distinguish GPU compute resources from VRAM capacity.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Distinguish GPU compute resources from VRAM capacity.

## Why this matters

Teach learners how GPUs execute local AI workloads, how VRAM is consumed by model weights and the KV cache, how quantization changes memory requirements, and how to produce a cautious capacity estimate before loading a model.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain GPU model fit to a learner who believes that a 4-bit seven-billion-parameter model only needs 3.5 GB and therefore must fit on any GPU advertised with 4 GB.

### model_explanation
Four-bit times seven billion parameters gives 3.5 billion raw bytes, which is about 3.260 GiB, not a complete runtime requirement. The model format may add scales and metadata. Generation adds a KV cache that grows with context and batch size. The runtime also needs temporary tensors and workspaces, while some VRAM may already be reserved or in use. Therefore raw weights are the floor of the calculation, not a promise that the model will load. Compute capability tells us which NVIDIA features are supported, while throughput and memory bandwidth help influence speed; none of those terms means the same thing as VRAM capacity.

### self_check
The explanation should separately identify raw weights, KV cache, overhead, capacity, feature support, and performance.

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
