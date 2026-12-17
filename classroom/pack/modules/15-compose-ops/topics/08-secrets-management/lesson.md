# Lesson 15.08: Secrets Management

**Module:** Compose Operations & IaC
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Distinguish a secret from ordinary configuration data.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Distinguish a secret from ordinary configuration data.

## Why this matters

Teach a practical secrets lifecycle for a homelab: generate sensitive material without embedding it in lesson content, restrict access, encrypt it at rest, consume it without exposing plaintext in terminal output, verify integrity, record safe audit metadata, and retire the lab without moving sensitive files outside the authorized classroom directory.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Explain the lab to a new homelab operator without using jargon: a protected value is created inside a private room, a locked version is placed in storage, the original loose copy is removed, and an authorized process can temporarily unlock a byte stream to prove it is correct without showing it. Then explain the weakness: the key to the lock is still in another private drawer controlled by the same account. File permissions and encryption reduce accidental exposure, but a thief controlling that account can open both drawers. A dedicated secret manager improves the design by checking workload identity, enforcing policy, recording access, issuing shorter-lived values, and supporting rapid revocation and rotation.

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
