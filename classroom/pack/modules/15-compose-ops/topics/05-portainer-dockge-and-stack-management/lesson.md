# Lesson 15.05: Portainer, Dockge, and Stack Management

**Module:** Compose Operations & IaC
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the difference between Docker Compose, Portainer, and Dockge.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the difference between Docker Compose, Portainer, and Dockge.

## Why this matters

Teach learners how Portainer, Dockge, and Docker Compose represent and manage container stacks, how ownership differs between manager-created and externally created resources, and how to validate a stack definition without deploying containers or creating Docker objects.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the lesson to someone who thinks that validating a Compose file is the same as deploying a stack.

### model_explanation
A Compose file is like a construction plan. docker compose config checks the plan, fills in values from .env, and prints a normalized copy. It does not build the structure. docker compose up is a deployment action that can create containers and networks and obtain images. Portainer and Dockge can store or operate plans, but a manager may see a container without owning the plan that created it. That is why the operator must know which tool is the source of truth and must verify ownership before editing or deleting a stack.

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
