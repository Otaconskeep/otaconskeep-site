# Lesson 17.05: Open WebUI

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the roles of Open WebUI, a model backend, a browser, and persistent application data
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the roles of Open WebUI, a model backend, a browser, and persistent application data

## Why this matters

Introduce Open WebUI as a self-hosted browser interface for large language model services, explain its relationship to model backends such as Ollama, and create a security-conscious deployment definition without starting containers or modifying any location outside the class workspace.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain Open WebUI to someone who thinks it is the language model.

### model_explanation
Open WebUI is like the front desk of a service. It provides the page, user accounts, conversation controls, and stored history. The model backend is the worker that actually reads the prompt and generates an answer. Open WebUI sends work to that backend over an API. If the front desk is open but cannot contact the worker, the page may load while model requests fail. If the worker is healthy but the front desk has the wrong address, users still cannot chat. Persistent storage preserves the front desk's records, while a stable application secret helps preserve trusted sessions and protected state.

### self_check
Can you identify which component performs inference?
Can you explain why 127.0.0.1 has a different meaning inside a container?
Can you explain why both application data and the secret must be protected?
Can you describe why local-only publication is safer than immediate network-wide exposure?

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
