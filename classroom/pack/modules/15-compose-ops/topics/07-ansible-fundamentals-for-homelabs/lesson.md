# Lesson 15.07: Ansible Fundamentals for Homelabs

**Module:** Compose Operations & IaC
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.

## Why this matters

Introduce inventory, plays, tasks, modules, variables, handlers, check mode, idempotence, verification, and rollback by managing a localhost-only configuration entirely inside /opt/lab-classroom/class85/.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Explain the lab as if teaching a new homelab operator: the inventory answers which machine is managed; the play answers which desired state applies to that machine; each task asks a module to compare one resource with its desired state; and the handler runs only when the configuration task changes. Check mode predicts what supported modules would change, but a predicted file does not become readable on the real filesystem. That is why the read and content-check tasks are skipped during preview. A second real run changes nothing because the declared state is already present.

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
