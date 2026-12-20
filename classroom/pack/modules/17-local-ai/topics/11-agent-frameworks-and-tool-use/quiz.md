# Quiz: Agent Frameworks and Tool Use

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.

## Questions

1. 1. Which component should possess authority to invoke a trusted tool implementation: the planner or the orchestrator and policy-controlled executor?
2. 2. Why must syntactically valid JSON from a model still be treated as untrusted?
3. 3. What is the security purpose of rejecting unexpected tool arguments?
4. 4. In the lab, what prevents the proposed secret_read capability from executing?
5. 5. Why does the agent loop need a maximum tool-call count even when every individual tool is allowed?
6. 6. What is an observation in a plan-act-observe loop?
7. 7. Why does this lab use Decimal rather than binary floating-point arithmetic for the price calculation?
8. 8. What evidence in the injection trace demonstrates that policy enforcement occurred before execution?
9. 9. Name two controls that the lab trace would need before being suitable for sensitive production workloads.
10. 10. What is the benefit of testing orchestration with a deterministic planner before integrating a live language model?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
