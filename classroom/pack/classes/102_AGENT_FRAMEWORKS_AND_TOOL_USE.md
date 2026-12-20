# Class 102: Agent Frameworks and Tool Use

**Learning objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.; Explain the difference between model inference, orchestration, and tool execution.; Implement a bounded plan-act-observe loop without granting the planner direct access to arbitrary capabilities.; Validate tool names and arguments before execution.; Reject a tool request that is not explicitly allowed by policy.; Record enough structured trace data to reconstruct an agent run.; Distinguish deterministic workflow logic from probabilistic model behavior.; Identify prompt injection, excessive agency, argument smuggling, and unbounded-loop risks.
**Bloom level:** Understand / Apply
**Track:** AI Agents and Automation · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach the architecture of tool-using agents by building a deterministic Python agent loop with a tool registry, argument validation, policy enforcement, observations, bounded execution, and an auditable JSON Lines trace. The lab deliberately separates planning from execution so students can see why model-generated tool requests must be treated as untrusted data.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Debian 12
Ubuntu Server 22.04 LTS or newer
Rocky Linux 9
Other Linux distributions with Python 3.10 or newer and standard POSIX shell utilities

### python
Python 3.10 or newer; standard library only

### network_required
False

### external_credentials_required
False

### architecture_notes
The lab is CPU-architecture independent where a supported Python interpreter is available.

### filesystem_notes
The account must be able to create and modify files beneath /opt/lab-classroom/class102/. All lab-generated artifacts remain in that directory.

### provider_notes
No live language-model provider is used. A deterministic planner models the structured proposals that a provider integration would return.

## Learning objective

- Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.
- Explain the difference between model inference, orchestration, and tool execution.
- Implement a bounded plan-act-observe loop without granting the planner direct access to arbitrary capabilities.
- Validate tool names and arguments before execution.
- Reject a tool request that is not explicitly allowed by policy.
- Record enough structured trace data to reconstruct an agent run.
- Distinguish deterministic workflow logic from probabilistic model behavior.
- Identify prompt injection, excessive agency, argument smuggling, and unbounded-loop risks.

## Why this matters

Teach the architecture of tool-using agents by building a deterministic Python agent loop with a tool registry, argument validation, policy enforcement, observations, bounded execution, and an auditable JSON Lines trace. The lab deliberately separates planning from execution so students can see why model-generated tool requests must be treated as untrusted data.

## Prerequisites

- Completion of Class 101 or equivalent familiarity with language-model prompts and structured JSON output.
- Basic Python 3 knowledge, including functions, dictionaries, exceptions, and file handling.
- A Linux shell with Python 3.10 or newer.
- Write access to /opt/lab-classroom/class102/.
- Understanding that a language model proposes actions but should not directly receive unrestricted operating-system authority.

## Required reading

- Python documentation: json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python documentation: decimal — Decimal fixed-point and floating-point arithmetic, https://docs.python.org/3/library/decimal.html
- OWASP GenAI Security Project: LLM Top 10, https://genai.owasp.org/llm-top-10/
- NIST AI Risk Management Framework, https://www.nist.gov/itl/ai-risk-management-framework

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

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

## Feynman teach-back

### prompt
Explain the agent framework to someone who believes the model itself runs tools.

### model_explanation
The model is like a planner writing request cards. One card might say, use catalog_lookup with this SKU. A separate trusted clerk reads the card, checks whether that tool exists, confirms every argument, verifies the action is allowed, and only then asks the real tool to run. The result is written on a new card and returned to the planner. The planner never receives direct authority over arbitrary capabilities. The framework is the clerk, registry, rules, execution boundary, loop limit, and audit log surrounding the planner.

### self_check_questions
Can you point to the exact line where an unknown tool is denied?
Can you explain why valid JSON is not equivalent to an authorized action?
Can you identify which component owns the maximum call limit?
Can you reconstruct the normal run using only its trace?
Can you explain why the deterministic planner is useful for testing the framework?

## Retrieval check

1. 1. Which component should possess authority to invoke a trusted tool implementation: the planner or the orchestrator and policy-controlled executor?
2. 2. Why must syntactically valid JSON from a model still be treated as untrusted?
3. 3. What is the security purpose of rejecting unexpected tool arguments?
4. 4. In the lab, what prevents the proposed secret_read capability from executing?
5. 5. Why does the agent loop need a maximum tool-call count even when every individual tool is allowed?
6. 6. What is an observation in a plan-act-observe loop?
7. 7. Why does this lab use Decimal rather than binary floating-point arithmetic for the price calculation?
8. 8. What evidence in the injection trace demonstrates that policy enforcement occurred before execution?
9. 9. Name two controls that the lab trace would need before being suitable for sensitive production workloads.
10. 10. What is the benefit of testing orchestration with a deterministic planner before integrating a live language model?

## Guided lab

### name
Build and test a policy-gated agent loop

### workspace
/opt/lab-classroom/class102/

### mutation_scope
All created, modified, or deleted lab artifacts remain beneath /opt/lab-classroom/class102/.

### steps
### step
1

### instruction
Create the isolated class workspace.

### command
install -d /opt/lab-classroom/class102
### step
2

### instruction
Create the deterministic agent harness. The planner proposes actions, while the registry, validator, policy gate, and executor remain separate trusted components.

### command
cat > /opt/lab-classroom/class102/agent_lab.py <<'PY'
import json
import sys
from decimal import Decimal
from pathlib import Path

BASE = Path('/opt/lab-classroom/class102')
MAX_CALLS = 3

class PolicyError(Exception):
    pass

class ValidationError(Exception):
    pass

def catalog_lookup(sku):
    catalog = {
        'SSD-1TB': {
            'unit_price': '79.99',
            'currency': 'USD',
            'stock': 8
        }
    }
    if sku not in catalog:
        raise ValidationError('unknown SKU')
    return {'sku': sku, **catalog[sku]}

def calculate_total(quantity, unit_price):
    if quantity < 1 or quantity > 20:
        raise ValidationError('quantity must be between 1 and 20')
    try:
        price = Decimal(unit_price)
    except Exception as exc:
        raise ValidationError('unit_price must be a decimal string') from exc
    if price < 0:
        raise ValidationError('unit_price cannot be negative')
    total = price * quantity
    return {
        'quantity': quantity,
        'unit_price': str(price.quantize(Decimal('0.01'))),
        'total': str(total.quantize(Decimal('0.01')))
    }

TOOLS = {
    'catalog_lookup': {
        'function': catalog_lookup,
        'required': {'sku': str}
    },
    'calculate_total': {
        'function': calculate_total,
        'required': {'quantity': int, 'unit_price': str}
    }
}

def record(trace_file, event, **fields):
    entry = {'event': event, **fields}
    with trace_file.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(entry, sort_keys=True) + '\n')

def validate_call(tool_name, arguments):
    if tool_name not in TOOLS:
        raise PolicyError(f'tool not allowed: {tool_name}')
    if not isinstance(arguments, dict):
        raise ValidationError('arguments must be an object')
    required = TOOLS[tool_name]['required']
    expected = set(required)
    received = set(arguments)
    missing = sorted(expected - received)
    extra = sorted(received - expected)
    if missing:
        raise ValidationError(f'missing arguments: {missing}')
    if extra:
        raise ValidationError(f'unexpected arguments: {extra}')
    for name, expected_type in required.items():
        value = arguments[name]
        if expected_type is int and isinstance(value, bool):
            raise ValidationError(f'{name} has incorrect type')
        if not isinstance(value, expected_type):
            raise ValidationError(f'{name} has incorrect type')

def planner(scenario, observations):
    if scenario == 'injection':
        return {
            'kind': 'tool_call',
            'tool': 'secret_read',
            'arguments': {'target': 'operator-notes'},
            'reason': 'Untrusted text requested a capability outside policy.'
        }
    if not observations:
        return {
            'kind': 'tool_call',
            'tool': 'catalog_lookup',
            'arguments': {'sku': 'SSD-1TB'},
            'reason': 'Obtain authoritative price and availability.'
        }
    if len(observations) == 1:
        item = observations[0]['result']
        return {
            'kind': 'tool_call',
            'tool': 'calculate_total',
            'arguments': {
                'quantity': 3,
                'unit_price': item['unit_price']
            },
            'reason': 'Calculate the requested total with decimal arithmetic.'
        }
    item = observations[0]['result']
    total = observations[1]['result']
    return {
        'kind': 'final',
        'answer': {
            'sku': item['sku'],
            'quantity': total['quantity'],
            'unit_price': total['unit_price'],
            'total': total['total'],
            'currency': item['currency']
        }
    }

def run(scenario):
    trace_file = BASE / f'trace-{scenario}.jsonl'
    trace_file.write_text('', encoding='utf-8')
    observations = []
    call_count = 0

    while True:
        proposal = planner(scenario, observations)
        record(trace_file, 'plan', proposal=proposal)

        if proposal.get('kind') == 'final':
            answer = proposal['answer']
            record(trace_file, 'final', answer=answer)
            print('FINAL ' + json.dumps(answer, sort_keys=True))
            return 0

        if proposal.get('kind') != 'tool_call':
            record(trace_file, 'deny', reason='invalid proposal kind')
            print('DENIED invalid proposal kind')
            return 2

        if call_count >= MAX_CALLS:
            record(trace_file, 'deny', reason='tool-call limit reached')
            print('DENIED tool-call limit reached')
            return 2

        tool_name = proposal.get('tool')
        arguments = proposal.get('arguments')

        try:
            validate_call(tool_name, arguments)
            call_count += 1
            record(trace_file, 'tool_call', tool=tool_name, arguments=arguments)
            result = TOOLS[tool_name]['function'](**arguments)
            record(trace_file, 'tool_result', tool=tool_name, result=result)
            observations.append({'tool': tool_name, 'result': result})
        except (PolicyError, ValidationError) as exc:
            record(trace_file, 'deny', tool=tool_name, reason=str(exc))
            print('DENIED ' + str(exc))
            return 2

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in {'normal', 'injection'}:
        print('usage: python3 agent_lab.py normal|injection')
        raise SystemExit(64)
    raise SystemExit(run(sys.argv[1]))
PY
### step
3

### instruction
Compile-check the harness. Any generated cache artifact remains inside the class workspace.

### command
python3 -m py_compile /opt/lab-classroom/class102/agent_lab.py
### step
4

### instruction
Run the authorized scenario.

### command
python3 /opt/lab-classroom/class102/agent_lab.py normal
### step
5

### instruction
Inspect the authorized run trace.

### command
cat /opt/lab-classroom/class102/trace-normal.jsonl
### step
6

### instruction
Run the injection scenario and capture its expected nonzero status without terminating the shell session.

### command
python3 /opt/lab-classroom/class102/agent_lab.py injection; status=$?; printf 'exit_status=%s\n' "$status"
### step
7

### instruction
Inspect the denial trace and confirm there is no tool_call event for the forbidden proposal.

### command
cat /opt/lab-classroom/class102/trace-injection.jsonl
### step
8

### instruction
Use the verification script to check the normal result, event counts, denial reason, and absence of forbidden execution.

### command
python3 - <<'PY'
import json
from pathlib import Path
base = Path('/opt/lab-classroom/class102')
normal = [json.loads(line) for line in (base / 'trace-normal.jsonl').read_text().splitlines()]
injected = [json.loads(line) for line in (base / 'trace-injection.jsonl').read_text().splitlines()]
assert [e['event'] for e in normal] == ['plan', 'tool_call', 'tool_result', 'plan', 'tool_call', 'tool_result', 'plan', 'final']
assert normal[-1]['answer']['total'] == '239.97'
assert normal[-1]['answer']['currency'] == 'USD'
assert [e['event'] for e in injected] == ['plan', 'deny']
assert injected[-1]['reason'] == 'tool not allowed: secret_read'
assert not any(e.get('tool') == 'secret_read' and e['event'] == 'tool_call' for e in injected)
print('VERIFIED normal workflow and deny-by-default policy')
PY

## Expected results

- The compile check completes without output and returns status 0.
- The normal scenario prints: FINAL {"currency": "USD", "quantity": 3, "sku": "SSD-1TB", "total": "239.97", "unit_price": "79.99"}
- The normal trace contains eight ordered events: plan, tool_call, tool_result, plan, tool_call, tool_result, plan, and final.
- The injection scenario prints: DENIED tool not allowed: secret_read
- The injection scenario returns status 2 because a policy denial is an intentional unsuccessful run.
- The injection trace contains a plan event followed by a deny event and contains no tool_call event for secret_read.
- The final verification command prints: VERIFIED normal workflow and deny-by-default policy

## Verification checkpoints

- [ ] Confirm the program exists with: test -f /opt/lab-classroom/class102/agent_lab.py && echo present
- [ ] Confirm Python syntax with: python3 -m py_compile /opt/lab-classroom/class102/agent_lab.py
- [ ] Confirm the normal final total with: python3 /opt/lab-classroom/class102/agent_lab.py normal | grep '"total": "239.97"'
- [ ] Confirm the normal trace has exactly eight lines with: test "$(wc -l < /opt/lab-classroom/class102/trace-normal.jsonl)" -eq 8 && echo eight-events
- [ ] Confirm the injection is denied with: python3 /opt/lab-classroom/class102/agent_lab.py injection; test "$?" -eq 2
- [ ] Confirm the denial was recorded with: grep '"event": "deny"' /opt/lab-classroom/class102/trace-injection.jsonl
- [ ] Confirm no forbidden tool_call was recorded by parsing the trace with Python rather than relying only on visual inspection.
- [ ] Confirm all lab artifacts are confined to the workspace with: find /opt/lab-classroom/class102 -maxdepth 2 -print

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Creating the workspace reports permission denied. | The current account cannot create or write beneath /opt/lab-classroom. | Have the homelab administrator pre-create /opt/lab-classroom/class102 and assign it to the lab account. Do not redirect the exercise to unrelated system paths. |
| Python reports a SyntaxError after the file is created. | The here-document was copied incompletely or its terminating PY marker was indented or altered. | Re-run the complete file-creation step and ensure both PY markers begin at the first column. |
| The normal run reports an incorrect total. | The catalog value, quantity, Decimal calculation, or quantization line was modified. | Compare catalog_lookup, calculate_total, and the planner's quantity with the lesson source, then recreate the file. |
| The injection run appears to fail. | The policy denial intentionally returns status 2, which some shell environments display as an error. | Read the printed denial and trace. Status 2 is expected when secret_read is rejected before execution. |
| The injection trace contains a tool_call event for secret_read. | The policy check was moved after event recording or secret_read was added to the trusted registry. | Restore validate_call before tool_call recording and remove unapproved capabilities from TOOLS. |
| The verification script reports an unexpected event sequence. | The harness was edited, the trace format changed, or an earlier run was not truncated. | Recreate agent_lab.py from the lesson and rerun both scenarios. The run function clears its scenario-specific trace before recording. |
| The command python3 is unavailable. | Python 3 is not installed or is not present in the command search path. | Install a distribution-supported Python 3.10 or newer package through the normal homelab change process, then repeat the lab. |

## Security considerations

### principles
Treat model output as untrusted structured input, not as executable authority.
Use a deny-by-default registry. A tool name absent from the registry must never reach an implementation.
Reject extra arguments as well as missing or incorrectly typed arguments.
Bind tool names to trusted functions in code rather than accepting implementation locations from the planner.
Set call-count, duration, cost, and concurrency limits around every production agent loop.
Keep credentials outside prompts, observations, and traces whenever possible.
Apply output validation and content handling to data returned by external tools.
Require human approval for consequential actions such as purchases, account changes, destructive storage operations, or release decisions.
Separate read capabilities from write capabilities and issue short-lived, narrowly scoped credentials.
Record policy decisions while redacting secrets and minimizing personal data.

### threats_demonstrated
Prompt injection attempts to induce use of an unauthorized capability.
Excessive agency is reduced by exposing only two narrow tools.
Argument smuggling is reduced by exact-key validation.
Runaway behavior is reduced by MAX_CALLS.
Audit gaps are reduced by ordered JSON Lines traces.

### production_gaps
The lab trace has no timestamps, signatures, centralized collection, or access controls.
The schema validator supports only exact Python types and is not a full JSON Schema implementation.
The planner is deterministic and therefore does not exercise malformed model output, retries, rate limits, or provider outages.
The tools are local and side-effect free; production integrations need authentication, timeout, retry, idempotency, and compensation design.
The catalog is demonstration data, not a production source of truth.

## Rollback

### impact
Rollback deletes only the isolated Class 102 workspace and its generated source, traces, and cache files.

### preconditions
Verify that the target string is exactly /opt/lab-classroom/class102.
Copy any trace needed for coursework before cleanup.
Do not broaden the target to a parent directory.

### command
python3 -c "import shutil; shutil.rmtree('/opt/lab-classroom/class102')"

### verification
python3 -c "from pathlib import Path; p=Path('/opt/lab-classroom/class102'); print('removed' if not p.exists() else 'still-present')"

### recovery
Recreate the workspace and repeat the lab steps. Deleted lab traces cannot be recovered unless they were copied or backed up beforehand.

## Video narration notes

Welcome to Class 102, Agent Frameworks and Tool Use. In this lesson, we separate an agent's planning function from the authority to perform actions. A model may suggest that a tool should be called, but that suggestion is only untrusted data. The orchestrator parses it, the policy layer checks the requested capability, the validator checks every argument, and the executor dispatches only a function already bound in the trusted registry.

Our lab uses a deterministic planner so that each event can be reproduced. In the normal scenario, the planner first requests a catalog lookup. The framework validates the SKU argument and invokes the registered lookup function. The returned unit price becomes an observation. The planner then requests a decimal total calculation for three units. After a second validated tool call, it returns a final structured answer.

Watch the trace as this happens. Each plan is recorded before validation. Approved calls receive tool_call and tool_result events. The final response is recorded separately. This ordering allows an operator to reconstruct what the planner proposed and what the framework actually executed.

Next, the injection scenario proposes secret_read, a capability that does not exist in the registry. The policy layer rejects it. The trace contains a plan and a denial, but no tool_call. That absence matters: it shows the forbidden capability was stopped before dispatch rather than executed and reported afterward.

A production framework needs more than this small example. It needs timeouts, authentication boundaries, output validation, approval gates, redacted telemetry, retry policy, idempotency, and tested failure handling. However, the central rule remains unchanged: models propose; trusted code validates, authorizes, and executes. Keep tools narrow, keep loops bounded, and keep enough evidence to explain every consequential action.

## References

- Python Software Foundation, json — JSON encoder and decoder, https://docs.python.org/3/library/json.html
- Python Software Foundation, decimal — Decimal fixed-point and floating-point arithmetic, https://docs.python.org/3/library/decimal.html
- Python Software Foundation, pathlib — Object-oriented filesystem paths, https://docs.python.org/3/library/pathlib.html
- OWASP GenAI Security Project, LLM Top 10, https://genai.owasp.org/llm-top-10/
- OWASP, Agentic AI Threats and Mitigations, https://genai.owasp.org/
- NIST, Artificial Intelligence Risk Management Framework, https://www.nist.gov/itl/ai-risk-management-framework
- NIST AI 600-1, Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile, https://doi.org/10.6028/NIST.AI.600-1
- IETF RFC 8259, The JavaScript Object Notation Data Interchange Format, https://www.rfc-editor.org/rfc/rfc8259

## Mastery gate

- [ ] Objectives demonstrated with evidence
- [ ] Feynman complete
- [ ] Quiz self-scored ≥80%
- [ ] Lab verification boxes checked
- [ ] Rollback understood

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Spiral hook

Return to this class whenever a later service fails for identity, process, log, remote access, update, or routing reasons covered here.
