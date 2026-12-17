# Lesson 15.06: Git and Configuration as Code

**Module:** Compose Operations & IaC
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain how version control turns configuration changes into attributable, reviewable history.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain how version control turns configuration changes into attributable, reviewable history.

## Why this matters

Teach learners to manage service configuration as reviewed, reproducible Git history. The lab creates a deterministic configuration renderer, validates the exact staged snapshot with a pre-commit hook, practices branch and merge workflows, distinguishes uncommitted restoration from history-preserving reverts, and verifies the final commit topology.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Imagine a restaurant with a recipe card, a kitchen checklist, a plating machine, a meal log, and a locked key cabinet. The recipe card is the intended configuration: it says what should be made. Review is another cook checking the proposed recipe change before it becomes standard. The plating machine is the renderer: given the same recipe and plate template, it produces the same arrangement again. The meal log is Git history: it records the original recipe, the change, the merge, and any later decision to undo that change. If someone has only scribbled on a local copy and has not logged it, git restore replaces that disposable copy. If the changed recipe is already in the shared log, git revert adds a new entry that cancels its effect without pretending it never happened. The locked key cabinet represents external credential storage: the recipe records which cabinet reference to use, not the key itself. These parts work together because intent is reviewed, generation is repeatable, recovery is recorded, and sensitive values remain outside the history.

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
