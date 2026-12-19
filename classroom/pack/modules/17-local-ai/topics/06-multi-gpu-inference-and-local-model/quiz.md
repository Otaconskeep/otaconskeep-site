# Quiz: Multi-GPU Inference and Local Model Routing

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.

## Questions

1. Why does the single-GPU rule use memory_free_gib for eligibility but memory_total_gib for ranking?
2. What makes a peer group eligible for parallel-40 in this lesson?
3. Why is gpu0 plus gpu2 invalid even if both devices are healthy and have enough combined memory?
4. When gpu1 is disabled, why is gpu0 not retained as a one-device tensor-parallel destination?
5. Why does pg0 beat pg1 for parallel-40 during the healthy baseline?
6. Which fields make the oversize-80 CPU route explicitly degraded rather than merely ambiguous?
7. What two independent properties does verification gate 12 require from every reason?
8. What outcome proves that restoration is part of the tested lifecycle rather than only a written recommendation?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
