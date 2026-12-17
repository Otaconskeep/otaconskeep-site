# Lesson 17.02: NVIDIA Container Toolkit and GPU Containers

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image

## Why this matters

Explain how the NVIDIA Container Toolkit connects host NVIDIA drivers to containers, distinguish Docker runtime integration from CDI device injection, and safely inspect an existing installation without changing packages, daemon configuration, runtime configuration, or GPU state.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Explain the system as if the GPU were a workshop machine shared through a controlled doorway. The host NVIDIA driver is the trained operator permanently attached to the machine. The container image is a toolbox containing the application and many of its user-space tools. NVIDIA Container Toolkit is the attendant who opens access to the requested machine and places the correct host-side controls and instruments within reach. CDI is a standardized equipment card describing which machine and attachments should be presented. Finding nvidia-smi in the toolbox after entry does not prove it was packed into the original toolbox; the attendant may have supplied it from the host. Likewise, the toolbox cannot bring its own operator for the host kernel. If the application tools require a newer operator than the host provides, the job fails even though the container starts.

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
