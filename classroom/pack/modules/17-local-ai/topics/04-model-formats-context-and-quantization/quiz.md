# Quiz: Model Formats, Context, and Quantization

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Distinguish a model architecture from a model serialization or deployment format.

## Questions

1. 1. What is the difference between a model architecture and a model serialization format?
2. 2. Why does renaming a model file from one extension to another not perform a valid conversion?
3. 3. What is the first-order formula for theoretical model-weight storage?
4. 4. Which variables appear in the KV-cache estimate taught in this lesson?
5. 5. If token count doubles while all other KV-cache inputs remain fixed, what happens to the estimated cache size?
6. 6. Why can a real quantized model file be larger than parameter count multiplied by nominal bits per weight?
7. 7. What is the difference between weight quantization and KV-cache quantization?
8. 8. Why may grouped-query attention require less KV-cache memory than full multi-head attention?
9. 9. In an 8,192-token configured context with 1,024 tokens reserved for generation, what is the upper-bound prompt budget before other reservations?
10. 10. Why is SafeTensors not, by itself, proof that an entire model repository is trustworthy?
11. 11. Name four compatibility checks that should occur before loading a model artifact.
12. 12. Why is advertised maximum context not identical to practically usable user-prompt length?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
