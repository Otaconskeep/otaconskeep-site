# Reading: Agent Frameworks and Tool Use

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.

## Vocabulary

| Term | Meaning |
|---|---|
| Agent | A system that repeatedly interprets a goal, selects an action, observes the result, and decides whether to continue or return a final response. |
| Planner | The component that proposes the next action. In production this may use a language model, deterministic rules, or a combination of both. |
| Tool | A narrowly defined capability exposed to an agent through a named interface with documented inputs and outputs. |
| Tool registry | The authoritative mapping between allowed tool names, input schemas, and trusted implementation functions. |
| Tool call | Structured data containing a requested tool name and arguments. A tool call is a proposal until validation and policy checks succeed. |
| Observation | A structured result returned to the planner after a tool succeeds or fails. |
| Orchestrator | The control layer that manages state, invokes the planner, validates proposed actions, executes approved tools, and enforces stopping conditions. |
| Policy enforcement point | The code boundary that authorizes or rejects an action before a side effect can occur. |
| Prompt injection | Untrusted content crafted to redirect a model away from its intended instructions or induce unauthorized behavior. |
| Argument smuggling | Supplying unexpected, extra, incorrectly typed, or misleading tool arguments in an attempt to bypass the intended interface. |
| Least agency | The design principle of giving an agent only the capabilities, autonomy, and execution duration required for its assigned task. |
| Trace | An ordered, machine-readable record of plans, calls, results, denials, and final outcomes from an agent run. |

## Instruction

An agent framework is not merely a chat model with access to functions. It is a control system around a planner. The planner proposes an action, but the orchestrator owns execution authority. A safe design treats every planner response as untrusted input, even when the planner is operated by the same organization. The response must be parsed, matched against an explicit tool registry, validated against a narrow argument schema, checked against policy, and executed with bounded resources. The result then becomes an observation that may inform the next planning step.

A typical loop is plan, validate, authorize, execute, observe, and repeat. The loop needs explicit termination conditions: a final-answer state, a maximum number of tool calls, a time budget, and well-defined failure handling. Without these controls, a model can repeat an action, consume resources, amplify a bad assumption, or continue after a partial failure. Framework features such as memory, retrieval, multiple agents, and asynchronous jobs do not eliminate this requirement; they create additional state and trust boundaries that must be governed.

Tools should be narrow. A catalog lookup tool is safer than a general data-access tool because its arguments and effects are easier to reason about. The registry should bind a public tool description to trusted implementation code. The model may know the description, but it should not choose implementation paths or dynamically register new tools. Input validation must reject missing fields, extra fields, incorrect types, malformed identifiers, and values outside approved ranges. Output validation is also important because external systems can return malformed or adversarial content.

The lab uses a deterministic planner rather than a live model. This isolates framework mechanics from provider credentials, network availability, model drift, and nondeterministic output. The same orchestration boundary applies when a real model is substituted: the model returns structured proposals, while local trusted code performs validation and execution. The normal scenario looks up an item and calculates a total. The injection scenario asks for an unregistered capability. The policy layer denies it before any implementation is invoked.

Observability is part of correctness. A final answer alone does not show which tools were requested, which arguments were accepted, or why an action was denied. The JSON Lines trace records one event per line so operators can reconstruct ordering and inspect failures. Production traces should use correlation identifiers, timestamps, policy versions, redaction, integrity controls, and retention limits. They should not contain raw credentials or unnecessary personal data. Human approval should be introduced before actions with material financial, privacy, availability, or safety consequences.

## Architecture

### pattern
Bounded plan-act-observe loop with a deny-by-default tool gateway

### components
### name
Request

### responsibility
Supplies the user goal and untrusted contextual text.
### name
Planner

### responsibility
Returns either a structured tool proposal or a final response. The lab planner is deterministic so orchestration behavior can be verified exactly.
### name
Orchestrator

### responsibility
Maintains observations, counts calls, invokes validation, dispatches approved tools, and stops at a fixed limit.
### name
Tool registry

### responsibility
Maps approved public names to schemas and trusted local functions.
### name
Validator and policy gate

### responsibility
Rejects unknown tools, missing arguments, extra arguments, incorrect types, and calls beyond the configured budget.
### name
Executor

### responsibility
Invokes only the implementation selected from the trusted registry; it never evaluates planner-supplied code.
### name
Trace recorder

### responsibility
Writes ordered JSON events under the isolated class directory.

### data_flow
The request enters the planner as data.
The planner emits a JSON-like action proposal.
The policy gate checks the tool name before dispatch.
The schema validator checks the complete argument set and types.
The executor invokes the registry-bound function.
The structured result is appended to observations and returned to the planner.
The planner emits a final response or another bounded proposal.
Every transition is recorded in the trace.

### trust_boundaries
User text and retrieved content are untrusted.
Planner output is untrusted even if it is syntactically valid JSON.
Registry definitions and tool implementations belong to the trusted computing base.
Tool outputs must be treated as untrusted when they originate from external systems.
The trace contains sensitive operational metadata and requires access control in production.

## Required reading

- Python documentation: json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python documentation: decimal — Decimal fixed-point and floating-point arithmetic, https://docs.python.org/3/library/decimal.html
- OWASP GenAI Security Project: LLM Top 10, https://genai.owasp.org/llm-top-10/
- NIST AI Risk Management Framework, https://www.nist.gov/itl/ai-risk-management-framework

## References

- Python Software Foundation, json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python Software Foundation, decimal — Decimal fixed-point and floating-point arithmetic, https://docs.python.org/3/library/decimal.html
- Python Software Foundation, pathlib — Object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- OWASP GenAI Security Project, LLM Top 10, https://genai.owasp.org/llm-top-10/
- OWASP, Agentic AI Threats and Mitigations, https://genai.owasp.org/
- NIST, Artificial Intelligence Risk Management Framework, https://www.nist.gov/itl/ai-risk-management-framework
- NIST AI 600-1, Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile, https://doi.org/10.6028/NIST.AI.600-1
- IETF RFC 8259, The JavaScript Object Notation Data Interchange Format, https://www.rfc-editor.org/rfc/rfc8259
