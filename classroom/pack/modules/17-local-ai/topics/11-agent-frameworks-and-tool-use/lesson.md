# Lesson 17.11: Agent Frameworks and Tool Use

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.

## Why this matters

Teach the architecture of tool-using agents by building a deterministic Python agent loop with a tool registry, argument validation, policy enforcement, observations, bounded execution, and an auditable JSON Lines trace. The lab deliberately separates planning from execution so students can see why model-generated tool requests must be treated as untrusted data.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the agent framework to someone who believes the model itself runs tools.

### model_explanation
The model is like a planner writing request cards. One card might say, use catalog_lookup with this SKU. A separate trusted clerk reads the card, checks whether that tool exists, confirms every argument, verifies the action is allowed, and only then asks the real tool to run. The result is written on a new card and returned to the planner. The planner never receives direct authority over arbitrary capabilities. The framework is the clerk, registry, rules, execution boundary, loop limit, and audit log surrounding the planner.

### self_check_questions
Can you point to the exact line where an unknown tool is denied?
Can you explain why valid JSON is not equivalent to an authorized action?
Can you identify which component owns the maximum call limit?
Can you reconstruct the normal run using only its trace?
Can you explain why the deterministic planner is useful for testing the framework?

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
