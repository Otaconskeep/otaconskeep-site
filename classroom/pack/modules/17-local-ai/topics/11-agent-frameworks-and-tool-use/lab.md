# Lab: Agent Frameworks and Tool Use

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Describe the planner, tool registry, validator, policy layer, executor, observation channel, and trace recorder in an agent framework.

## Before you start

- Completion of Class 101 or equivalent familiarity with language-model prompts and structured JSON output.
- Basic Python 3 knowledge, including functions, dictionaries, exceptions, and file handling.
- A Linux shell with Python 3.10 or newer.
- Write access to /opt/lab-classroom/class102/.
- Understanding that a language model proposes actions but should not directly receive unrestricted operating-system authority.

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

## Verification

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

## Security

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
