# Class 97: Multi-GPU Inference and Local Model Routing

**Learning objective:** Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.; Select a single GPU by sufficient free memory, then by the smallest memory_total_gib and stable device ID.; Select only complete, healthy tensor-parallel peer groups and rank eligible groups by ascending aggregate memory_total_gib.; Reject prohibited cross-topology GPU pairs.; Produce an explicit degraded CPU fallback when no valid GPU placement exists.; Disable a simulated GPU, verify a correct reroute, restore it, and verify that preferred placement returns.; Implement executable verification predicates for route reasons, prohibited pairs, fallback flags, and failure recovery.
**Bloom level:** Understand / Apply
**Track:** Local AI Infrastructure · **Difficulty:** advanced · **Duration:** ~150 minutes · **Lab risk:** low
**Build output:** Build and verify a deterministic local model router that selects single GPUs, complete tensor-parallel peer groups, or a declared CPU fallback while responding safely to GPU disable and restore events.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### platform
Linux host or Linux virtual machine with writable access to /opt/lab-classroom/class97/.

### python
Python 3.10 or newer; only standard-library modules are required.

### gpu_requirement
No physical GPU is required because device capacity, topology, and failures are simulated JSON data.

### runtime_scope
No CUDA, ROCm, NCCL, Hugging Face Transformers, or vLLM installation is required.

### schema_note
Schema documents use JSON Schema Draft 2020-12 syntax. The supplied verifier performs targeted standard-library predicates rather than requiring an external JSON Schema package.

## Learning objective

- Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.
- Select a single GPU by sufficient free memory, then by the smallest memory_total_gib and stable device ID.
- Select only complete, healthy tensor-parallel peer groups and rank eligible groups by ascending aggregate memory_total_gib.
- Reject prohibited cross-topology GPU pairs.
- Produce an explicit degraded CPU fallback when no valid GPU placement exists.
- Disable a simulated GPU, verify a correct reroute, restore it, and verify that preferred placement returns.
- Implement executable verification predicates for route reasons, prohibited pairs, fallback flags, and failure recovery.

## Why this matters

Build and verify a deterministic local model router that selects single GPUs, complete tensor-parallel peer groups, or a declared CPU fallback while responding safely to GPU disable and restore events.

## Prerequisites

- Comfort with Python 3, JSON, lists, dictionaries, sorting, and subprocess execution.
- Understanding of GPU memory capacity, model weight memory, tensor parallelism, and CPU fallback.
- Ability to distinguish total device memory from currently free memory.
- Permission to create files only under /opt/lab-classroom/class97/.
- Python 3.10 or newer available locally.

## Required reading

- NVIDIA NCCL documentation, Overview and GPU Direct sections: use the topology discussion to justify this lab's rule that a tensor-parallel route must remain inside one declared peer group rather than combining arbitrary devices.
- Hugging Face Transformers distributed inference documentation, tensor parallelism section: connect tensor-parallel degree to the fixture field tensor_parallel_devices and to the requirement that every selected shard device be healthy.
- vLLM distributed serving documentation, tensor parallel deployment section: use its tensor-parallel size and placement concepts to interpret the router's complete-peer-group constraint; no vLLM service is launched in this simulation.
- Python documentation for json, pathlib, and subprocess: these standard-library modules are used to serialize fixtures, constrain paths, and execute controlled verification runs.

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Single-GPU placement | A route in which one healthy GPU has enough currently free memory for the model. |
| Tensor parallelism | Execution in which model tensors are divided across a declared number of GPUs that cooperate during inference. |
| Peer group | A policy-declared array of devices treated as a valid high-speed collective domain for this simulation. |
| Complete peer group | Every device listed in a selected peer group; the router may not silently use only its healthy subset. |
| Aggregate memory | The sum of memory_total_gib for all devices in a tensor-parallel candidate group. |
| Prohibited pair | A nested two-device array that may not appear together in any GPU destination. |
| Deterministic ranking | A stable ordering that produces the same placement from the same inputs, including defined tie breakers. |
| Degraded fallback | An explicit nonpreferred route, here CPU execution, used only when no valid GPU placement can satisfy policy. |
| Failure-domain reroute | A new valid placement selected after a device is marked unavailable. |

## Instruction

Multi-GPU routing is not merely a search for the largest amount of memory. A reliable router separates facts from policy. Facts describe device health, total memory, free memory, and peer-group membership. Policy defines which facts matter, how candidates are ranked, which combinations are forbidden, and whether CPU fallback is permitted. In this lesson, a single-GPU model first filters for healthy devices with enough memory_free_gib. It then ranks eligible devices by ascending memory_total_gib and finally by device ID. This preserves larger accelerators for models that may need them while keeping the result deterministic. Tensor-parallel routing follows a different rule. The router evaluates each declared peer group as a complete unit: it never turns a partially healthy group into an implicit subgroup. A group is eligible only when all members are healthy, its device count exactly matches tensor_parallel_devices, its aggregate memory_total_gib meets model_memory_gib, and it contains no prohibited pair. Eligible groups are sorted by ascending aggregate memory_total_gib, then by peer-group name. These choices are explicit policy fields rather than hidden verifier assumptions. The fixtures provide two valid two-GPU groups. The 40 GiB tensor-parallel model initially selects gpu0 plus gpu1 because their 48 GiB aggregate is the smallest sufficient group; gpu2 plus gpu3 has 64 GiB. When gpu1 is disabled, the entire first group becomes ineligible, so the router must move the model to gpu2 plus gpu3 rather than retaining a healthy subset or constructing gpu0 plus gpu2. A larger model that fits no complete GPU group receives an explicit CPU route with degraded and cpu_fallback flags. Route reasons are operational evidence: each must be at least 20 characters and must state a policy or capacity fact, not merely repeat destination IDs. The lab is a topology and policy simulation; it does not measure hardware performance, initialize NCCL, or claim throughput results.

## Architecture

### scope
All fixtures, scripts, state, plans, and reports reside under /opt/lab-classroom/class97/.

### inputs
topology.json supplies device capacity and nested peer-group arrays.
models.json supplies model memory and tensor-parallel requirements.
policy.json supplies ranking direction, complete-group behavior, prohibited pairs, and CPU fallback permission.
state/disabled_devices.json supplies simulated device failures.

### decision_pipeline
Load and structurally validate the fixture fields used by the router.
Overlay disabled-device state onto topology health.
For single-GPU models, filter by health and free memory, then sort by memory_total_gib ascending and device ID ascending.
For tensor-parallel models, evaluate complete groups, require an exact device count, require all members healthy, reject prohibited pairs, and require sufficient aggregate total memory.
Sort tensor-parallel candidates by aggregate memory_total_gib ascending and peer-group name ascending.
If no GPU candidate exists and policy allows it, emit a degraded CPU fallback.
Write route_plan.json atomically enough for this single-process classroom simulation.

### failure_flow
disable.py records gpu1 as disabled. The next router run rejects all of pg0 and selects pg1. restore.py clears simulated failures, after which pg0 becomes the preferred placement again.

### non_goals
No actual GPU runtime, model weights, network service, NCCL process group, Hugging Face model, or vLLM server is started.
No performance, latency, throughput, or memory-overhead benchmark is asserted.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Add a third two-GPU peer group with a distinct aggregate capacity and predict its rank before running the router.
Add a model requiring one GPU with more free memory than gpu0 and gpu1 but less than gpu2, then explain the selected device.
Extend the policy with an explicit fallback order array while preserving deterministic behavior and schema validation.
Add a verifier gate proving that disabling both members of pg0 still produces the same valid pg1 route.
Write a short design note explaining why actual tensor-parallel memory use may include overhead not represented by this simplified additive fixture.

### constraint
Keep every homework mutation and generated artifact under /opt/lab-classroom/class97/.

## Feynman teach-back

### prompt
Explain the router to someone who knows that GPUs have memory but has never managed multi-GPU inference.

### model_explanation
First, the router asks whether one healthy GPU has enough currently free memory. If several do, it chooses the smallest total-capacity GPU that works, preserving larger devices. A model that must be split across two GPUs cannot use any two convenient devices. It must use one complete declared peer group, every member must be healthy, the group must have the exact requested device count, the group's total memory must be sufficient, and no forbidden pair may appear. Among valid groups, the smallest sufficient aggregate capacity wins. If nothing valid exists and policy allows it, the router says explicitly that it is using a slower CPU fallback. Disabling one GPU invalidates its whole peer group; restoring it makes the preferred group eligible again.

## Retrieval check

1. Why does the single-GPU rule use memory_free_gib for eligibility but memory_total_gib for ranking?
2. What makes a peer group eligible for parallel-40 in this lesson?
3. Why is gpu0 plus gpu2 invalid even if both devices are healthy and have enough combined memory?
4. When gpu1 is disabled, why is gpu0 not retained as a one-device tensor-parallel destination?
5. Why does pg0 beat pg1 for parallel-40 during the healthy baseline?
6. Which fields make the oversize-80 CPU route explicitly degraded rather than merely ambiguous?
7. What two independent properties does verification gate 12 require from every reason?
8. What outcome proves that restoration is part of the tested lifecycle rather than only a written recommendation?

## Guided lab

### workspace
/opt/lab-classroom/class97/

### fixture_schemas
### topology.schema.json
### $schema
https://json-schema.org/draft/2020-12/schema

### type
object

### additionalProperties
False

### required
devices
peer_groups

### properties
### devices
### type
array

### items
### type
object

### additionalProperties
False

### required
id
kind
memory_total_gib
memory_free_gib
healthy

### properties
### id
### type
string

### kind
### const
gpu

### memory_total_gib
### type
integer

### minimum
1

### memory_free_gib
### type
integer

### minimum
0

### healthy
### type
boolean

### peer_groups
### type
array

### items
### type
array

### minItems
2

### items
### type
string

### models.schema.json
### $schema
https://json-schema.org/draft/2020-12/schema

### type
object

### additionalProperties
False

### required
models

### properties
### models
### type
array

### items
### type
object

### additionalProperties
False

### required
id
model_memory_gib
tensor_parallel_devices

### properties
### id
### type
string

### model_memory_gib
### type
integer

### minimum
1

### tensor_parallel_devices
### type
integer

### minimum
1

### policy.schema.json
### $schema
https://json-schema.org/draft/2020-12/schema

### type
object

### additionalProperties
False

### required
single_gpu_sort
tensor_parallel
prohibited_pairs
allow_cpu_fallback

### properties
### single_gpu_sort
### const
memory_total_gib_ascending_then_id

### tensor_parallel
### type
object

### additionalProperties
False

### required
require_complete_peer_group
require_all_healthy
aggregate_memory_sort

### properties
### require_complete_peer_group
### const
True

### require_all_healthy
### const
True

### aggregate_memory_sort
### const
ascending_then_group_name

### prohibited_pairs
### type
array

### items
### type
array

### minItems
2

### maxItems
2

### items
### type
string

### allow_cpu_fallback
### type
boolean

### route_plan.schema.json
### $schema
https://json-schema.org/draft/2020-12/schema

### type
object

### additionalProperties
False

### required
disabled_devices
routes

### properties
### disabled_devices
### type
array

### items
### type
string

### routes
### type
array

### items
### type
object

### additionalProperties
False

### required
model_id
execution_mode
destinations
degraded
cpu_fallback
reason

### properties
### model_id
### type
string

### execution_mode
### enum
single_gpu
tensor_parallel
cpu

### destinations
### type
array

### minItems
1

### items
### type
string

### degraded
### type
boolean

### cpu_fallback
### type
boolean

### reason
### type
string

### minLength
20

### fixtures
### topology.json
### devices
### id
gpu0

### kind
gpu

### memory_total_gib
24

### memory_free_gib
22

### healthy
True
### id
gpu1

### kind
gpu

### memory_total_gib
24

### memory_free_gib
21

### healthy
True
### id
gpu2

### kind
gpu

### memory_total_gib
32

### memory_free_gib
30

### healthy
True
### id
gpu3

### kind
gpu

### memory_total_gib
32

### memory_free_gib
29

### healthy
True

### peer_groups
gpu0
gpu1
gpu2
gpu3

### models.json
### models
### id
compact-12

### model_memory_gib
12

### tensor_parallel_devices
1
### id
parallel-40

### model_memory_gib
40

### tensor_parallel_devices
2
### id
oversize-80

### model_memory_gib
80

### tensor_parallel_devices
2

### policy.json
### single_gpu_sort
memory_total_gib_ascending_then_id

### tensor_parallel
### require_complete_peer_group
True

### require_all_healthy
True

### aggregate_memory_sort
ascending_then_group_name

### prohibited_pairs
gpu0
gpu2

### allow_cpu_fallback
True

### state/disabled_devices.json
### disabled_devices


### bootstrap_script
from pathlib import Path
import json

BASE = Path('/opt/lab-classroom/class97')
(BASE / 'schemas').mkdir(parents=True, exist_ok=True)
(BASE / 'state').mkdir(parents=True, exist_ok=True)

schemas = {
    'topology.schema.json': {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'type': 'object', 'additionalProperties': False, 'required': ['devices', 'peer_groups'], 'properties': {'devices': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['id', 'kind', 'memory_total_gib', 'memory_free_gib', 'healthy'], 'properties': {'id': {'type': 'string'}, 'kind': {'const': 'gpu'}, 'memory_total_gib': {'type': 'integer', 'minimum': 1}, 'memory_free_gib': {'type': 'integer', 'minimum': 0}, 'healthy': {'type': 'boolean'}}}}, 'peer_groups': {'type': 'array', 'items': {'type': 'array', 'minItems': 2, 'items': {'type': 'string'}}}}},
    'models.schema.json': {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'type': 'object', 'additionalProperties': False, 'required': ['models'], 'properties': {'models': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['id', 'model_memory_gib', 'tensor_parallel_devices'], 'properties': {'id': {'type': 'string'}, 'model_memory_gib': {'type': 'integer', 'minimum': 1}, 'tensor_parallel_devices': {'type': 'integer', 'minimum': 1}}}}}},
    'policy.schema.json': {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'type': 'object', 'additionalProperties': False, 'required': ['single_gpu_sort', 'tensor_parallel', 'prohibited_pairs', 'allow_cpu_fallback'], 'properties': {'single_gpu_sort': {'const': 'memory_total_gib_ascending_then_id'}, 'tensor_parallel': {'type': 'object', 'additionalProperties': False, 'required': ['require_complete_peer_group', 'require_all_healthy', 'aggregate_memory_sort'], 'properties': {'require_complete_peer_group': {'const': True}, 'require_all_healthy': {'const': True}, 'aggregate_memory_sort': {'const': 'ascending_then_group_name'}}}, 'prohibited_pairs': {'type': 'array', 'items': {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {'type': 'string'}}}, 'allow_cpu_fallback': {'type': 'boolean'}}},
    'route_plan.schema.json': {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'type': 'object', 'additionalProperties': False, 'required': ['disabled_devices', 'routes'], 'properties': {'disabled_devices': {'type': 'array', 'items': {'type': 'string'}}, 'routes': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['model_id', 'execution_mode', 'destinations', 'degraded', 'cpu_fallback', 'reason'], 'properties': {'model_id': {'type': 'string'}, 'execution_mode': {'enum': ['single_gpu', 'tensor_parallel', 'cpu']}, 'destinations': {'type': 'array', 'minItems': 1, 'items': {'type': 'string'}}, 'degraded': {'type': 'boolean'}, 'cpu_fallback': {'type': 'boolean'}, 'reason': {'type': 'string', 'minLength': 20}}}}}}
}

fixtures = {
    'topology.json': {'devices': [{'id': 'gpu0', 'kind': 'gpu', 'memory_total_gib': 24, 'memory_free_gib': 22, 'healthy': True}, {'id': 'gpu1', 'kind': 'gpu', 'memory_total_gib': 24, 'memory_free_gib': 21, 'healthy': True}, {'id': 'gpu2', 'kind': 'gpu', 'memory_total_gib': 32, 'memory_free_gib': 30, 'healthy': True}, {'id': 'gpu3', 'kind': 'gpu', 'memory_total_gib': 32, 'memory_free_gib': 29, 'healthy': True}], 'peer_groups': [['gpu0', 'gpu1'], ['gpu2', 'gpu3']]},
    'models.json': {'models': [{'id': 'compact-12', 'model_memory_gib': 12, 'tensor_parallel_devices': 1}, {'id': 'parallel-40', 'model_memory_gib': 40, 'tensor_parallel_devices': 2}, {'id': 'oversize-80', 'model_memory_gib': 80, 'tensor_parallel_devices': 2}]},
    'policy.json': {'single_gpu_sort': 'memory_total_gib_ascending_then_id', 'tensor_parallel': {'require_complete_peer_group': True, 'require_all_healthy': True, 'aggregate_memory_sort': 'ascending_then_group_name'}, 'prohibited_pairs': [['gpu0', 'gpu2']], 'allow_cpu_fallback': True},
    'state/disabled_devices.json': {'disabled_devices': []}
}

for name, value in schemas.items():
    (BASE / 'schemas' / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
for name, value in fixtures.items():
    target = BASE / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
print(f'Bootstrapped {BASE}')


### router_script
from pathlib import Path
import json

BASE = Path('/opt/lab-classroom/class97')

def load(name):
    return json.loads((BASE / name).read_text(encoding='utf-8'))

def write(name, value):
    (BASE / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')

topology = load('topology.json')
models = load('models.json')['models']
policy = load('policy.json')
disabled = set(load('state/disabled_devices.json')['disabled_devices'])
devices = {d['id']: d for d in topology['devices']}
prohibited = {frozenset(pair) for pair in policy['prohibited_pairs']}

if policy['single_gpu_sort'] != 'memory_total_gib_ascending_then_id':
    raise ValueError('Unsupported single-GPU ranking policy')
tp_policy = policy['tensor_parallel']
if tp_policy != {'require_complete_peer_group': True, 'require_all_healthy': True, 'aggregate_memory_sort': 'ascending_then_group_name'}:
    raise ValueError('Unsupported tensor-parallel policy')

def healthy(device_id):
    return devices[device_id]['healthy'] and device_id not in disabled

def contains_prohibited(ids):
    chosen = set(ids)
    return any(set(pair).issubset(chosen) for pair in prohibited)

def cpu_route(model, explanation):
    if not policy['allow_cpu_fallback']:
        raise RuntimeError(f"No valid route for {model['id']} and CPU fallback is disabled")
    return {'model_id': model['id'], 'execution_mode': 'cpu', 'destinations': ['cpu'], 'degraded': True, 'cpu_fallback': True, 'reason': explanation}

def route_single(model):
    candidates = [d for d in devices.values() if healthy(d['id']) and d['memory_free_gib'] >= model['model_memory_gib']]
    candidates.sort(key=lambda d: (d['memory_total_gib'], d['id']))
    if not candidates:
        return cpu_route(model, f"No healthy single GPU has {model['model_memory_gib']} GiB free; policy permits degraded CPU fallback.")
    selected = candidates[0]
    return {'model_id': model['id'], 'execution_mode': 'single_gpu', 'destinations': [selected['id']], 'degraded': False, 'cpu_fallback': False, 'reason': f"Selected smallest sufficient healthy GPU by total memory; {selected['memory_free_gib']} GiB free meets {model['model_memory_gib']} GiB."}

def route_parallel(model):
    candidates = []
    for index, group in enumerate(topology['peer_groups']):
        group_name = f'pg{index}'
        ids = list(group)
        if len(ids) != model['tensor_parallel_devices']:
            continue
        if not all(device_id in devices and healthy(device_id) for device_id in ids):
            continue
        if contains_prohibited(ids):
            continue
        aggregate = sum(devices[device_id]['memory_total_gib'] for device_id in ids)
        if aggregate < model['model_memory_gib']:
            continue
        candidates.append((aggregate, group_name, ids))
    candidates.sort(key=lambda item: (item[0], item[1]))
    if not candidates:
        return cpu_route(model, f"No complete healthy peer group meets {model['model_memory_gib']} GiB without a prohibited pair; using degraded CPU fallback.")
    aggregate, group_name, ids = candidates[0]
    return {'model_id': model['id'], 'execution_mode': 'tensor_parallel', 'destinations': ids, 'degraded': False, 'cpu_fallback': False, 'reason': f"Selected complete healthy peer group {group_name}; aggregate memory_total_gib {aggregate} meets required {model['model_memory_gib']}."}

routes = []
for model in models:
    if model['tensor_parallel_devices'] == 1:
        routes.append(route_single(model))
    else:
        routes.append(route_parallel(model))
write('route_plan.json', {'disabled_devices': sorted(disabled), 'routes': routes})
print('Wrote route_plan.json')


### disable_script
from pathlib import Path
import json

BASE = Path('/opt/lab-classroom/class97')
target = BASE / 'state/disabled_devices.json'
state = json.loads(target.read_text(encoding='utf-8'))
disabled = set(state.get('disabled_devices', []))
disabled.add('gpu1')
target.write_text(json.dumps({'disabled_devices': sorted(disabled)}, indent=2) + '\n', encoding='utf-8')
print('gpu1 disabled in simulation state')


### restore_script
from pathlib import Path
import json

BASE = Path('/opt/lab-classroom/class97')
target = BASE / 'state/disabled_devices.json'
target.write_text(json.dumps({'disabled_devices': []}, indent=2) + '\n', encoding='utf-8')
print('simulated device state restored')


### verify_script
from pathlib import Path
import json
import re
import subprocess
import sys

BASE = Path('/opt/lab-classroom/class97')
results = []

def load(relative):
    return json.loads((BASE / relative).read_text(encoding='utf-8'))

def check(number, condition, message):
    passed = bool(condition)
    results.append({'gate': number, 'passed': passed, 'message': message})
    print(('PASS' if passed else 'FAIL') + f' gate {number}: {message}')

def run(script):
    subprocess.run([sys.executable, str(BASE / script)], cwd=BASE, check=True)

def route(plan, model_id):
    return next(item for item in plan['routes'] if item['model_id'] == model_id)

required = ['topology.json', 'models.json', 'policy.json', 'router.py', 'disable.py', 'restore.py']
check(1, all((BASE / name).is_file() for name in required), 'required fixtures and executable lesson scripts exist')
schema_names = ['topology.schema.json', 'models.schema.json', 'policy.schema.json', 'route_plan.schema.json']
schemas = [load('schemas/' + name) for name in schema_names]
check(2, all(schema.get('additionalProperties') is False for schema in schemas), 'all root schemas reject undeclared properties')
topology = load('topology.json')
check(3, topology['peer_groups'] == [['gpu0', 'gpu1'], ['gpu2', 'gpu3']], 'peer groups retain exact nested-array topology')
policy = load('policy.json')
check(4, policy['prohibited_pairs'] == [['gpu0', 'gpu2']], 'prohibited pairs retain exact nested-array structure')
check(5, policy['tensor_parallel'] == {'require_complete_peer_group': True, 'require_all_healthy': True, 'aggregate_memory_sort': 'ascending_then_group_name'}, 'tensor-parallel completeness, health, and ascending aggregate ranking are explicit')
run('restore.py')
run('router.py')
normal = load('route_plan.json')
check(6, normal['disabled_devices'] == [], 'normal plan records no disabled devices')
check(7, len(normal['routes']) == 3 and {r['model_id'] for r in normal['routes']} == {'compact-12', 'parallel-40', 'oversize-80'}, 'normal plan has exactly one route per model')
small = route(normal, 'compact-12')
check(8, small['execution_mode'] == 'single_gpu' and small['destinations'] == ['gpu0'], 'single-GPU ranking chooses gpu0')
oversize = route(normal, 'oversize-80')
check(9, oversize['execution_mode'] == 'cpu' and oversize['destinations'] == ['cpu'] and oversize['degraded'] is True and oversize['cpu_fallback'] is True, 'oversize model has explicit degraded CPU fallback flags')
all_gpu_destinations = [r['destinations'] for r in normal['routes'] if r['execution_mode'] != 'cpu']
check(10, all(not {'gpu0', 'gpu2'}.issubset(set(ids)) for ids in all_gpu_destinations), 'no normal route contains the prohibited gpu0 and gpu2 pair')
parallel = route(normal, 'parallel-40')
check(11, parallel['destinations'] in topology['peer_groups'] and len(parallel['destinations']) == 2, 'tensor-parallel placement is one complete declared peer group')
reasons_valid = True
for item in normal['routes']:
    reason = item['reason']
    stripped = re.sub(r'gpu[0-9]+|cpu', '', reason, flags=re.IGNORECASE)
    if len(reason) < 20 or len(re.findall(r'[A-Za-z]{3,}', stripped)) < 3:
        reasons_valid = False
check(12, reasons_valid, 'every reason is at least 20 characters and contains policy or capacity evidence beyond destination IDs')
run('disable.py')
state = load('state/disabled_devices.json')
check(13, state == {'disabled_devices': ['gpu1']}, 'disable action records exactly gpu1')
run('router.py')
disabled_plan = load('route_plan.json')
disabled_parallel = route(disabled_plan, 'parallel-40')
check(14, disabled_parallel['destinations'] == ['gpu2', 'gpu3'] and disabled_parallel['execution_mode'] == 'tensor_parallel' and not {'gpu0', 'gpu2'}.issubset(set(disabled_parallel['destinations'])), 'failure analysis reroutes to complete pg1 without constructing gpu0 plus gpu2')
run('restore.py')
run('router.py')
restored = load('route_plan.json')
restored_parallel = route(restored, 'parallel-40')
check(15, restored['disabled_devices'] == [] and restored_parallel['destinations'] == ['gpu0', 'gpu1'], 'restore returns parallel-40 to preferred gpu0 plus gpu1 placement')
report = {'passed': all(item['passed'] for item in results), 'gates': results}
(BASE / 'verification_report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
if not report['passed']:
    raise SystemExit(1)
print('All 15 gates passed')


### steps
### step
1

### action
Create /opt/lab-classroom/class97/bootstrap.py with the supplied bootstrap_script and run it with Python 3.

### success_condition
The schemas directory, state directory, four schema files, and all JSON fixtures exist under the class workspace. No route plan is expected yet.
### step
2

### action
Inspect topology.json and policy.json as JSON. Confirm that peer_groups is exactly [["gpu0","gpu1"],["gpu2","gpu3"]] and prohibited_pairs is exactly [["gpu0","gpu2"]]. Do not flatten either nested array.

### success_condition
The two peer groups and the prohibited pair remain arrays of arrays, matching both the fixture_schemas objects and bootstrap output.
### step
3

### action
Create router.py, disable.py, restore.py, and verify.py in the workspace by saving the supplied router_script, disable_script, restore_script, and verify_script verbatim.

### success_condition
All four scripts exist inside /opt/lab-classroom/class97/; no routing result is required before router.py is run.
### step
4

### action
Run restore.py and then router.py from the class workspace to establish the healthy baseline.

### success_condition
route_plan.json exists and records an empty disabled_devices array.
### step
5

### action
Inspect the baseline route plan after step 4.

### success_condition
compact-12 uses gpu0; parallel-40 uses the complete ["gpu0","gpu1"] group; no route contains both gpu0 and gpu2; oversize-80 uses destination cpu with degraded and cpu_fallback both true.
### step
6

### action
Run disable.py, run router.py again, and inspect state/disabled_devices.json and route_plan.json.

### success_condition
gpu1 is recorded as disabled and parallel-40 reroutes to the complete ["gpu2","gpu3"] group. The router does not use the healthy subset ["gpu0"] and does not construct ["gpu0","gpu2"].
### step
7

### action
Inspect every route reason in the disabled plan. Confirm each reason has at least 20 characters and describes a health, capacity, topology, ranking, or fallback fact beyond merely naming destinations.

### success_condition
All route reasons satisfy the 20-character minimum and provide policy or capacity evidence.
### step
8

### action
Run restore.py, run router.py, and confirm the preferred healthy route returns.

### success_condition
disabled_devices is empty and parallel-40 again uses ["gpu0","gpu1"].
### step
9

### action
Run verify.py. The verifier performs a clean baseline, disables gpu1, checks the failure reroute, restores state, checks the preferred route, and writes verification_report.json.

### success_condition
The process exits successfully, prints All 15 gates passed, leaves the simulated device state restored, and records passed as true.

## Expected results

- The bootstrap creates exact JSON schemas and fixtures under /opt/lab-classroom/class97/, including nested peer_groups and prohibited_pairs arrays.
- With all GPUs healthy, compact-12 routes to gpu0 because it is a sufficient GPU with the smallest total memory and wins the device-ID tie.
- With all GPUs healthy, parallel-40 routes to gpu0 plus gpu1 because pg0 is a complete healthy two-device group with 48 GiB aggregate memory, smaller than pg1's 64 GiB.
- oversize-80 routes to CPU with execution_mode cpu, degraded true, and cpu_fallback true because neither complete GPU group reaches 80 GiB.
- After gpu1 is disabled, parallel-40 routes to gpu2 plus gpu3; it does not use a partial pg0 or a fabricated gpu0 plus gpu2 pair.
- After restoration, parallel-40 returns to gpu0 plus gpu1.
- verification_report.json records all 15 executable gates as passed.

## Verification checkpoints

- [ ] Run: cd /opt/lab-classroom/class97 && python3 verify.py
- [ ] Gate 1 checks that fixtures and all four lesson scripts exist.
- [ ] Gate 2 checks that every root schema sets additionalProperties to false.
- [ ] Gate 3 checks the exact nested peer-group arrays.
- [ ] Gate 4 checks the exact nested prohibited-pair array.
- [ ] Gate 5 checks the explicit complete-group, all-healthy, and ascending aggregate-memory tensor-parallel policy.
- [ ] Gates 6 and 7 check baseline state and exactly one route for each model.
- [ ] Gate 8 checks that compact-12 selects gpu0.
- [ ] Gate 9 checks all CPU fallback flags and destination semantics for oversize-80.
- [ ] Gate 10 checks that no normal GPU route contains both gpu0 and gpu2.
- [ ] Gate 11 checks that the tensor-parallel destination equals one complete declared peer group.
- [ ] Gate 12 checks a 20-character minimum and verifies that reasons contain meaningful words after destination identifiers are removed.
- [ ] Gate 13 checks that disable.py records exactly gpu1.
- [ ] Gate 14 executes the failure scenario and checks that parallel-40 reroutes to gpu2 plus gpu3 without creating gpu0 plus gpu2.
- [ ] Gate 15 executes restoration and checks that parallel-40 returns to gpu0 plus gpu1.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| bootstrap.py reports a permission error. | The current account cannot create or write the assigned class workspace. | Have the lab administrator pre-create /opt/lab-classroom/class97/ with appropriate ownership, then rerun bootstrap.py. Do not redirect the exercise to another system path. |
| A JSON decode error occurs. | A fixture or state file was manually edited with invalid JSON syntax. | Rerun bootstrap.py to recreate the exact fixtures, then recreate the supplied scripts and repeat the lab. |
| parallel-40 selects gpu2 and gpu3 during the healthy baseline. | Tensor-parallel candidates were sorted by descending aggregate memory or by free memory instead of ascending aggregate memory_total_gib. | Use the tuple (aggregate memory_total_gib, peer-group name) as the ascending sort key. |
| parallel-40 uses gpu0 alone after gpu1 is disabled. | The implementation converted a partially healthy group into an undeclared healthy subset. | Evaluate each peer-group array as a complete unit and reject the entire group when any member is unhealthy or disabled. |
| parallel-40 uses gpu0 and gpu2 after gpu1 is disabled. | The router combined individually healthy devices instead of selecting a declared group, or it ignored prohibited_pairs. | Generate candidates only from complete topology peer_groups and reject any candidate containing a prohibited pair. |
| Gate 9 fails even though oversize-80 points to CPU. | The route omitted degraded true, cpu_fallback true, or execution_mode cpu. | Emit all fallback semantics explicitly; a destination string alone is insufficient. |
| Gate 12 fails. | A reason is shorter than 20 characters or merely lists destination IDs. | State the governing fact, such as sufficient free memory, complete-group health, aggregate capacity, prohibited-pair avoidance, or CPU fallback policy. |
| Gate 15 fails after the failure test. | restore.py was not saved correctly, disabled state was not cleared, or router.py was not rerun after restoration. | Run restore.py, confirm disabled_devices is an empty array, rerun router.py, and then rerun verify.py. |

## Security considerations

### principles
The lab is an offline routing simulation and does not download or execute remote code.
All intentional file mutation is confined to /opt/lab-classroom/class97/.
Scripts use fixed Path objects rather than user-controlled destination paths.
The verifier invokes Python with an argument array and does not construct a shell command.
No credentials, model tokens, private model weights, device nodes, or host service configuration are required.
Input schemas reject undeclared root and nested properties to make policy drift visible.

### operational_note
In production, topology and health data must come from authenticated, trusted inventory and telemetry sources. A malicious or stale health record can force unsafe placement or unnecessary fallback even when the routing algorithm itself is correct.

## Rollback

### state_restore
Run /opt/lab-classroom/class97/restore.py and then router.py to leave the simulation in its healthy baseline.

### artifact_cleanup
After verification, an administrator may delete the class97 workspace through the academy's normal classroom cleanup mechanism. This lesson intentionally supplies no broad recursive deletion command.

### scope_check
Before cleanup, confirm that the target is exactly /opt/lab-classroom/class97/ and that no unrelated files were placed inside it.

### data_loss
The workspace contains only reproducible lesson fixtures, scripts, plans, state, and reports.

## Video narration notes

Begin by separating routing facts from routing policy. Show topology.json and point out that peer_groups is an array containing two arrays, not a flattened list. Then show policy.json and the nested prohibited pair. Explain that the first group totals 48 GiB and the second totals 64 GiB. For compact-12, eligibility uses free memory, but ranking uses the smallest total capacity and then device ID, so gpu0 wins. For parallel-40, explain the concrete constraint drawn from distributed inference practice: the simulation only permits complete declared collective groups. Both groups are healthy and large enough, so ascending aggregate memory selects gpu0 and gpu1. Emphasize that this ordering is a policy field, not a hidden verifier preference. Next, show oversize-80. Neither complete group reaches 80 GiB, so the plan must state CPU execution and set both degraded and cpu_fallback to true. Run disable.py and show that only gpu1 enters disabled state. Rerun the router. The entire gpu0 and gpu1 group is now invalid because healthy subsets are forbidden. The valid reroute is gpu2 and gpu3. The router must never invent gpu0 and gpu2, because they are not a declared group and are explicitly prohibited. Review route reasons and explain the 20-character minimum plus the requirement for policy or capacity evidence. Run restore.py and router.py to return parallel-40 to gpu0 and gpu1. Finally, run verify.py and walk through the important gates: exact nested fixtures, explicit tensor-parallel policy, CPU flags, prohibited-pair rejection, reason quality, failure reroute, and restored preferred placement. Close by noting that this lab models decisions only; it does not start a real distributed runtime or provide performance claims.

## References

- NVIDIA Collective Communications Library documentation: https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html
- Hugging Face Transformers distributed inference documentation: https://huggingface.co/docs/transformers/perf_infer_gpu_multi
- vLLM distributed serving documentation: https://docs.vllm.ai/en/latest/serving/distributed_serving.html
- Python json module documentation: https://docs.python.org/3/library/json.html
- Python pathlib module documentation: https://docs.python.org/3/library/pathlib.html
- Python subprocess module documentation: https://docs.python.org/3/library/subprocess.html
- JSON Schema Draft 2020-12 specification: https://json-schema.org/draft/2020-12/json-schema-core.html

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
