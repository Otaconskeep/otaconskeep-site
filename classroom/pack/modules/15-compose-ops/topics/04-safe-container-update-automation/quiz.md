# Quiz: Safe Container Update Automation

**Module:** Compose Operations & IaC
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.

## Questions

1. Why should an update plan approve an image digest instead of an image tag?
2. How must the planner interpret a missing high-vulnerability count?
3. What proves that backup-state.json is a captured checkpoint rather than merely a nonempty current state?
4. Why must planning leave state.json unchanged?
5. What is the difference between the canary observation stage and the promotion stage?
6. When scan evidence names a digest different from the proposed target, should the system roll back or reject planning, and why?
7. Which lab failures trigger automatic rollback after state mutation?
8. How does the lab preserve audit history across repeated plan operations?
9. Why does verification compare the successful target digest with the original API digest?
10. What assertion proves that the worker service remained outside the API update?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
