# Homework: GPU and VRAM Fundamentals for Local AI

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Distinguish GPU compute resources from VRAM capacity.

## Requirements

Use the estimator for a model with 8,000,000,000 parameters at 8 bits and again at 4 bits. Record how raw_weight_gib changes while all KV inputs remain constant.
Model grouped-query attention with 8 KV heads and 32 query heads. Use kv-head-ratio 0.25 and compare the KV-cache result with ratio 1.
Compare batch sizes 1 and 4 at the same context length. Explain why the simplified KV estimate scales linearly.
Write a capacity plan that includes raw weights, KV cache, at least 20 percent headroom, and a statement that the result is not a fit guarantee.
Identify the actual layer count, hidden size, query-head count, and KV-head count for a model you are permitted to inspect, citing its published configuration rather than guessing.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
