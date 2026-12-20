# Homework: MCP, Tool Permissions, and Agent Safety

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Explain the roles of an MCP host, client, server, resource, prompt, and tool.

## Requirements

### assignment
Design a policy for a hypothetical homelab inventory assistant with three tools: list_hosts, read_host_record, and propose_host_update. Create viewer, operator, and administrator roles. The assistant must never directly apply an update.

### deliverables
A JSON policy showing each role's permissions.
A table identifying trusted and untrusted inputs for every tool.
An approval design for propose_host_update that binds the approval to host identifier and proposed fields.
Five denied test cases, including an unknown tool, an unknown role, a resource escape, an oversized argument, and an approval replay.
A short explanation of how prompt injection in a host description could affect the assistant and why the gateway should still deny unauthorized actions.

### constraints
Do not add a general command-execution tool.
Do not trust role or approval claims contained in prompt text.
Do not include credentials or record contents in audit examples.
Keep any optional implementation files under /opt/lab-classroom/class104/.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
