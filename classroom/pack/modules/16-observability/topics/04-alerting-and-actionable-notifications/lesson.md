# Lesson 16.04: Alerting and Actionable Notifications

**Module:** Observability
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Distinguish a raw metric, alert condition, alert instance, and notification.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Distinguish a raw metric, alert condition, alert instance, and notification.

## Why this matters

Teach students to turn monitored conditions into stateful, actionable alerts while controlling noise, preserving context, documenting ownership, and validating notification behavior without contacting an external notification service.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the alert pipeline to a new homelab operator without using the words deduplication or state machine.

### model_explanation
The system repeatedly checks a measurement. A high reading starts a timer instead of immediately bothering someone. If the reading stays high long enough, the system sends one message containing the owner, impact, measured value, threshold, and recovery instructions. Continued high readings do not create a message every time; a later reminder is allowed only after a chosen waiting period. When the reading returns to normal, the system sends a recovery message and clears its remembered incident state.

### self_check_questions
Can you explain why a threshold crossing and a notification are different events?
Can you explain what operational problem the hold duration solves?
Can you explain why a resolved message matters?
Can you identify at least four fields that make a notification actionable?
Can you explain why the notification destination should be tested separately from the alert condition?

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
