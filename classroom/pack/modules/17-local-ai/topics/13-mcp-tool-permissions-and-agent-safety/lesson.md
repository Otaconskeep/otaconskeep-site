# Lesson 17.13: MCP, Tool Permissions, and Agent Safety

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the roles of an MCP host, client, server, resource, prompt, and tool.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the roles of an MCP host, client, server, resource, prompt, and tool.

## Why this matters

Teach students how Model Context Protocol components expose tools to agents, where authorization must be enforced, and how to build a deny-by-default tool gateway with scoped roles, path containment, approval checks, audit records, and predictable failure behavior.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain the lesson to a teammate without using the words MCP, agent, or authorization.

### model_explanation
A program can suggest that another program perform an action, but the suggestion is not permission. A trusted gate checks who is asking, whether that person may use the requested capability, whether the target is inside the allowed area, and whether a specific one-time confirmation is required. Only then does the narrow operation run. Every acceptance and rejection is recorded so an administrator can understand what happened.

### self_check
Can you explain why a tool description cannot grant permission?
Can you identify which values must come from trusted host context?
Can you explain why canonical path resolution happens before containment checking?
Can you explain why human approval and role permission are separate checks?
Can you describe what information belongs in an audit event and what should be excluded?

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
