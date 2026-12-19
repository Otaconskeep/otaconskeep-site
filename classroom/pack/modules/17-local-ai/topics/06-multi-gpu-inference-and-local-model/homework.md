# Homework: Multi-GPU Inference and Local Model Routing

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.

## Requirements

### tasks
Add a third two-GPU peer group with a distinct aggregate capacity and predict its rank before running the router.
Add a model requiring one GPU with more free memory than gpu0 and gpu1 but less than gpu2, then explain the selected device.
Extend the policy with an explicit fallback order array while preserving deterministic behavior and schema validation.
Add a verifier gate proving that disabling both members of pg0 still produces the same valid pg1 route.
Write a short design note explaining why actual tensor-parallel memory use may include overhead not represented by this simplified additive fixture.

### constraint
Keep every homework mutation and generated artifact under /opt/lab-classroom/class97/.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
