# Homework: Agent Frameworks and Tool Use

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.

## Requirements

### tasks
Add a third registered tool named stock_check that accepts only sku and returns the catalog stock value. Keep its implementation read-only and inside agent_lab.py.
Add minimum and maximum value validation for quantity without changing the trusted calculate_total implementation.
Create a malformed-arguments scenario that proposes an extra field and verify that no tool_call event is recorded.
Add a run identifier to every event so separate traces can be correlated.
Write a short threat model identifying assets, trust boundaries, abuse cases, and mitigations for replacing the deterministic planner with a hosted language model.

### constraints
All homework mutations must remain beneath /opt/lab-classroom/class102/.
Do not add a general-purpose execution tool.
Every denial must occur before a tool_call event is recorded.
Preserve a strict maximum tool-call count.
Do not place credentials or personal data in source files or traces.

### deliverables
The revised Python source.
One successful trace.
One malformed-arguments denial trace.
A text threat model stored in the class workspace.
A verification command that parses traces and asserts the expected policy behavior.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
