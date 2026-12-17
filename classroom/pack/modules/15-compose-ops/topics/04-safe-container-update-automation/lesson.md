# Lesson 15.04: Safe Container Update Automation

**Module:** Compose Operations & IaC
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-05-29

## Learning objective

Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.

## Why this matters

Teach a fail-closed container update workflow that requires immutable image digests, digest-bound vulnerability evidence, an explicit known-good checkpoint, canary observation, staged promotion, durable audit events, and tested automatic and operator-initiated rollback.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the workflow to a teammate without using the words safe, secure, or automated.

### model_explanation
First, identify one exact image by digest. Next, require a scan record that explicitly includes critical and high counts and names that same digest. Capture the current working state and record hashes proving the copy matches it. Build a plan without changing the running state. During application, update only one API instance, wait for a measured observation interval, and check its digest, dependencies, schema behavior, and health. Only then update the second API instance. If a check fails after the first change, restore the captured copy. Keep every decision as a new audit event instead of replacing history.

### self_check
Why is a nonempty current state not a backup?
Why does missing vulnerability data require rejection?
Why must scan evidence name the same digest as the plan?
What evidence proves that canary observation occurred before promotion?
Why must verification prove both that apply changed the target service and that it did not change the worker service?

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
