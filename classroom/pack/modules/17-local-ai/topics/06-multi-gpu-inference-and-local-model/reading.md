# Reading: Multi-GPU Inference and Local Model Routing

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain why deterministic routing requires explicit capacity, health, topology, ranking, and fallback policies.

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

## Required reading

- NVIDIA NCCL documentation, Overview and GPU Direct sections: use the topology discussion to justify this lab's rule that a tensor-parallel route must remain inside one declared peer group rather than combining arbitrary devices.
- Hugging Face Transformers distributed inference documentation, tensor parallelism section: connect tensor-parallel degree to the fixture field tensor_parallel_devices and to the requirement that every selected shard device be healthy.
- vLLM distributed serving documentation, tensor parallel deployment section: use its tensor-parallel size and placement concepts to interpret the router's complete-peer-group constraint; no vLLM service is launched in this simulation.
- Python documentation for json, pathlib, and subprocess: these standard-library modules are used to serialize fixtures, constrain paths, and execute controlled verification runs.

## References

- NVIDIA Collective Communications Library documentation: https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html
- Hugging Face Transformers distributed inference documentation: https://huggingface.co/docs/transformers/perf_infer_gpu_multi
- vLLM distributed serving documentation: https://docs.vllm.ai/en/latest/serving/distributed_serving.html
- Python json module documentation: https://docs.python.org/3/library/json.html
- Python pathlib module documentation: https://docs.python.org/3/library/pathlib.html
- Python subprocess module documentation: https://docs.python.org/3/library/subprocess.html
- JSON Schema Draft 2020-12 specification: https://json-schema.org/draft/2020-12/json-schema-core.html
