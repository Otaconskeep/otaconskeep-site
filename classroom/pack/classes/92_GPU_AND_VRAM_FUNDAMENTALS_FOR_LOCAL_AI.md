# Class 92: GPU and VRAM Fundamentals for Local AI

**Learning objective:** Distinguish GPU compute resources from VRAM capacity.; Explain the difference between compute capability, arithmetic throughput, and memory bandwidth.; Calculate raw model-weight storage from parameter count and quantization bit width.; Estimate KV-cache growth from context length, layer count, hidden size, precision, batch size, and grouped-query attention.; Define kv-head-ratio correctly as num_kv_heads divided by num_query_heads.; Inventory NVIDIA VRAM with explicit GiB labels and visible error reporting.; Explain why a model whose raw weights fit in VRAM can still fail to load or run.
**Bloom level:** Understand / Apply
**Track:** Local AI Infrastructure · **Difficulty:** beginner · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Teach learners how GPUs execute local AI workloads, how VRAM is consumed by model weights and the KV cache, how quantization changes memory requirements, and how to produce a cautious capacity estimate before loading a model.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux systems with Python 3 and standard POSIX-oriented shell utilities
The inventory step is optional on systems without an NVIDIA GPU

### nvidia
Automatically parsed when a working nvidia-smi command is present. Query values are treated as MiB, converted to GiB, and labeled. stderr and a nonzero exit state are retained in gpu-inventory.txt.

### amd
Not automatically parsed. Existing vendor tools may be used for manual read-only inspection, but their output is not consumed by the estimator.

### intel
Manual-only. Intel GPU memory is not parsed by this lesson, and shared-memory reporting may not be comparable to dedicated discrete-GPU VRAM.

### apple_silicon
The arithmetic estimator can run under Python 3, but unified memory is not equivalent to dedicated VRAM and the NVIDIA inventory path is unavailable.

### containers
The estimator works without GPU access. NVIDIA inventory inside a container requires the host driver and correctly exposed GPU devices and utilities.

### python
Python 3.8 or newer is recommended; the script uses only the standard library.

## Learning objective

- Distinguish GPU compute resources from VRAM capacity.
- Explain the difference between compute capability, arithmetic throughput, and memory bandwidth.
- Calculate raw model-weight storage from parameter count and quantization bit width.
- Estimate KV-cache growth from context length, layer count, hidden size, precision, batch size, and grouped-query attention.
- Define kv-head-ratio correctly as num_kv_heads divided by num_query_heads.
- Inventory NVIDIA VRAM with explicit GiB labels and visible error reporting.
- Explain why a model whose raw weights fit in VRAM can still fail to load or run.

## Why this matters

Teach learners how GPUs execute local AI workloads, how VRAM is consumed by model weights and the KV cache, how quantization changes memory requirements, and how to produce a cautious capacity estimate before loading a model.

## Prerequisites

- Basic Linux shell navigation and the ability to run Python 3.
- Permission to create and remove files under /opt/lab-classroom/class92/.
- Basic familiarity with bytes, MiB, GiB, and command-line arguments.
- An NVIDIA GPU is optional; automated NVIDIA inventory requires a working nvidia-smi installation and driver.
- AMD GPUs may be inspected with vendor tools when already installed, but this lab does not parse their output.
- Intel GPUs are manual-only for this lesson: learners may consult operating-system or vendor inventory tools, but the lab does not automatically parse Intel GPU memory.

## Required reading

- NVIDIA CUDA C++ Programming Guide, sections introducing the GPU execution model and compute capability: https://docs.nvidia.com/cuda/cuda-c-programming-guide/
- NVIDIA System Management Interface documentation, especially query and CSV output behavior: https://docs.nvidia.com/deploy/nvidia-smi/
- Hugging Face Transformers documentation on KV caches: https://huggingface.co/docs/transformers/main/en/kv_cache
- Hugging Face documentation on model quantization concepts: https://huggingface.co/docs/transformers/main/en/quantization/overview

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| GPU | A processor containing many parallel execution resources that can accelerate matrix operations used by neural-network inference. |
| VRAM | Memory directly associated with a GPU and used for weights, caches, tensors, kernels, and runtime workspaces. |
| Compute capability | For NVIDIA GPUs, a versioned description of supported hardware features and instruction behavior. It is not a direct measurement of throughput. |
| Arithmetic throughput | The rate at which a device can perform arithmetic operations under specified conditions; actual application performance also depends on precision, software, memory movement, and workload shape. |
| Memory bandwidth | The rate at which data can be transferred to and from GPU memory. |
| Parameter | A learned numeric value in a model, commonly stored as part of a weight tensor. |
| Quantization | Representing model values with fewer bits or a lower-precision format to reduce storage and often reduce memory traffic, potentially with accuracy or compatibility tradeoffs. |
| KV cache | Previously computed attention keys and values retained during generation so earlier tokens do not need to be recomputed at every decoding step. |
| Context length | The number of tokens considered by the model for a request; longer contexts generally require a larger KV cache. |
| Grouped-query attention | An attention design in which multiple query heads share fewer key/value heads, reducing KV-cache memory. |
| kv-head-ratio | The number of key/value heads divided by the number of query heads: num_kv_heads / num_query_heads. The ratio is 1 for equal head counts and less than 1 when key/value heads are shared. |
| GiB | A binary unit equal to 1,073,741,824 bytes. |
| MiB | A binary unit equal to 1,048,576 bytes; 1024 MiB equals 1 GiB. |
| Offloading | Placing some model data or computation outside GPU VRAM, commonly in system RAM or on the CPU, to operate within GPU capacity at a possible performance cost. |

## Instruction

A GPU has two constraints that beginners often combine into one idea: its ability to perform a computation and its ability to hold the data needed for that computation. Compute capability describes supported NVIDIA hardware features; it does not state how quickly a model will run. Arithmetic throughput describes a rate of computation, while memory bandwidth describes a rate of data movement. VRAM capacity answers a different question: whether weights, caches, temporary tensors, runtime workspaces, and software overhead can coexist on the device. Raw weight storage can be approximated as parameter_count multiplied by bits_per_parameter divided by eight. A seven-billion-parameter model represented at exactly four bits per parameter therefore has 3,500,000,000 raw bytes, or approximately 3.260 GiB. This is only a storage baseline. Real quantized formats can include scales, metadata, padding, tensors retained at higher precision, and implementation-specific overhead. During generation, the KV cache also consumes memory and normally grows with token count and batch size. In the simplified estimator used here, KV bytes equal layers multiplied by two for keys and values, multiplied by hidden size, multiplied by kv-head-ratio, bytes per cache element, token count, and batch size. The kv-head-ratio must be num_kv_heads divided by num_query_heads; reversing that division produces an incorrect estimate. A ratio below one models grouped-query or multi-query attention. Additional memory may be required for activations, allocator fragmentation, graph capture, kernels, and temporary workspaces. Consequently, an estimate should be treated as a planning lower bound plus headroom, not as a benchmark or guarantee. Performance cannot be inferred from VRAM size alone, and model fit cannot be inferred from raw weights alone.

## Architecture

### overview
The lesson separates device inventory from a transparent model-memory estimator. Inventory reports hardware facts or explicit errors. The estimator calculates raw weight storage, KV-cache storage, their subtotal, and a configurable planning value with headroom.

### data_flow
The optional NVIDIA inventory path asks nvidia-smi for device name, total memory, and free memory.
nvidia-smi memory values returned with nounits are interpreted as MiB, converted by dividing by 1024, and written with explicit GiB labels.
The estimator accepts model parameters, quantization width, transformer dimensions, token count, cache precision, batch size, and kv-head-ratio.
The estimator writes deterministic calculations to text files for comparison; it does not load a model or measure performance.

### formulas
raw_weight_bytes = parameter_count * bits_per_parameter / 8
kv_head_ratio = num_kv_heads / num_query_heads
kv_cache_bytes = layers * 2 * hidden_size * kv_head_ratio * bytes_per_cache_element * sequence_tokens * batch_size
estimated_minimum_bytes = raw_weight_bytes + kv_cache_bytes
planning_bytes = estimated_minimum_bytes * headroom_factor
GiB = bytes / 1,073,741,824

### worked_example
With 7,000,000,000 parameters at 4 bits, raw weights are 3,500,000,000 bytes or 3.259629 GiB. With 32 layers, hidden size 4096, kv-head-ratio 1, two bytes per KV element, batch size 1, and 2048 tokens, the simplified KV cache is exactly 1 GiB. At 8192 tokens it is 4 GiB. Raw weight storage remains 3.259629 GiB because context length does not change the number of model parameters.

### limitations
The formula assumes a simplified decoder-only attention layout.
The raw-weight calculation excludes quantization metadata, scales, padding, and tensors stored at other precisions.
The KV approximation depends on accurate architecture values.
The calculation excludes activations, allocator fragmentation, runtime workspaces, driver reservations, and framework-specific duplication.
Unified-memory and shared-memory systems may not expose a dedicated-VRAM value comparable to a discrete GPU.
The estimator is not a speed benchmark and predicts no tokens-per-second result.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Use the estimator for a model with 8,000,000,000 parameters at 8 bits and again at 4 bits. Record how raw_weight_gib changes while all KV inputs remain constant.
Model grouped-query attention with 8 KV heads and 32 query heads. Use kv-head-ratio 0.25 and compare the KV-cache result with ratio 1.
Compare batch sizes 1 and 4 at the same context length. Explain why the simplified KV estimate scales linearly.
Write a capacity plan that includes raw weights, KV cache, at least 20 percent headroom, and a statement that the result is not a fit guarantee.
Identify the actual layer count, hidden size, query-head count, and KV-head count for a model you are permitted to inspect, citing its published configuration rather than guessing.

## Feynman teach-back

### prompt
Explain GPU model fit to a learner who believes that a 4-bit seven-billion-parameter model only needs 3.5 GB and therefore must fit on any GPU advertised with 4 GB.

### model_explanation
Four-bit times seven billion parameters gives 3.5 billion raw bytes, which is about 3.260 GiB, not a complete runtime requirement. The model format may add scales and metadata. Generation adds a KV cache that grows with context and batch size. The runtime also needs temporary tensors and workspaces, while some VRAM may already be reserved or in use. Therefore raw weights are the floor of the calculation, not a promise that the model will load. Compute capability tells us which NVIDIA features are supported, while throughput and memory bandwidth help influence speed; none of those terms means the same thing as VRAM capacity.

### self_check
The explanation should separately identify raw weights, KV cache, overhead, capacity, feature support, and performance.

## Retrieval check

1. 1. What does NVIDIA compute capability describe, and what separate term refers to the rate of arithmetic work?
2. 2. Using the idealized raw-weight formula, approximately how many GiB are required for 7,000,000,000 parameters at 4 bits per parameter?
3. 3. What is the correct definition of kv-head-ratio?
4. 4. In the simplified formula, what happens to KV-cache memory when token count increases from 2048 to 8192 and all other inputs remain constant?
5. 5. Why can a model fail to load even when its raw-weight estimate is below free VRAM?
6. 6. Why must a successful nounits memory query be explicitly labeled and converted before comparing it with estimator output in GiB?
7. 7. Does a larger VRAM capacity by itself prove that one GPU will generate tokens faster than another?

## Guided lab

### step
1

### instruction
Create the isolated classroom directory. All files created by this lab remain under /opt/lab-classroom/class92/.

### command
sudo install -d -m 0755 -o "$(id -un)" -g "$(id -gn)" /opt/lab-classroom/class92 && test -d /opt/lab-classroom/class92

### expected_check
The test exits with status 0 and /opt/lab-classroom/class92 exists.
### step
2

### instruction
Create a read-only-oriented GPU inventory report. NVIDIA query failures and their stderr are appended to gpu-inventory.txt. Successful NVIDIA memory values are converted from MiB to GiB and labeled. No driver installation or configuration change is attempted.

### command
ROOT=/opt/lab-classroom/class92
REPORT="$ROOT/gpu-inventory.txt"
TMP="$ROOT/nvidia-query-mib.tmp"
: > "$REPORT"
{
  echo "GPU inventory generated_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Memory convention: 1024 MiB = 1 GiB"
  if command -v nvidia-smi >/dev/null 2>&1; then
    if nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader,nounits > "$TMP" 2>> "$REPORT"; then
      echo "NVIDIA inventory OK; source memory unit=MiB; reported memory unit=GiB"
      awk -F',' '{name=$1; total=$2; free=$3; gsub(/^[[:space:]]+|[[:space:]]+$/, "", name); gsub(/[[:space:]]/, "", total); gsub(/[[:space:]]/, "", free); printf "gpu_name=%s memory_total_GiB=%.3f memory_free_GiB=%.3f\n", name, total/1024, free/1024}' "$TMP"
    else
      status=$?
      echo "NVIDIA inventory ERROR exit_status=$status; inspect preceding stderr"
    fi
  else
    echo "NVIDIA inventory UNAVAILABLE; nvidia-smi not found"
  fi
  if command -v lspci >/dev/null 2>&1; then
    echo "Generic display controllers:"
    lspci 2>> "$REPORT" | grep -Ei 'VGA|3D|Display' || echo "No display controller matched lspci filters"
  else
    echo "Generic PCI inventory UNAVAILABLE; lspci not found"
  fi
} >> "$REPORT"
rm -f "$TMP"
cat "$REPORT"

### expected_check
gpu-inventory.txt contains exactly one explicit NVIDIA state: OK, ERROR, or UNAVAILABLE. If the state is OK, every parsed NVIDIA memory value is labeled memory_total_GiB or memory_free_GiB.
### step
3

### instruction
Create the transparent Python estimator. Its help text defines kv-head-ratio as num_kv_heads divided by num_query_heads.

### command
cat > /opt/lab-classroom/class92/vram_estimator.py <<'PY'
import argparse

GIB = 1024 ** 3

parser = argparse.ArgumentParser(description="Estimate raw model-weight and KV-cache storage; this is not a benchmark or a fit guarantee.")
parser.add_argument("--parameters", type=float, required=True, help="Model parameter count, for example 7000000000")
parser.add_argument("--bits-per-parameter", type=float, required=True, help="Idealized average bits used for each raw weight")
parser.add_argument("--layers", type=int, required=True, help="Transformer layer count")
parser.add_argument("--hidden-size", type=int, required=True, help="Model hidden size")
parser.add_argument("--tokens", type=int, required=True, help="Sequence or context token count")
parser.add_argument("--bytes-per-kv-element", type=float, default=2.0, help="Bytes per KV-cache element, commonly 2 for FP16 or BF16")
parser.add_argument("--batch-size", type=int, default=1, help="Number of concurrent sequences represented in this estimate")
parser.add_argument("--kv-head-ratio", type=float, default=1.0, help="num_kv_heads / num_query_heads; use 1 when the counts are equal and a value below 1 for shared KV heads")
parser.add_argument("--headroom-factor", type=float, default=1.20, help="Multiplier applied after adding raw weights and KV cache")
args = parser.parse_args()

positive = {
    "parameters": args.parameters,
    "bits_per_parameter": args.bits_per_parameter,
    "layers": args.layers,
    "hidden_size": args.hidden_size,
    "tokens": args.tokens,
    "bytes_per_kv_element": args.bytes_per_kv_element,
    "batch_size": args.batch_size,
    "headroom_factor": args.headroom_factor,
}
for name, value in positive.items():
    if value <= 0:
        parser.error(f"{name} must be greater than zero")
if not 0 < args.kv_head_ratio <= 1:
    parser.error("kv-head-ratio must be greater than 0 and no greater than 1; it is num_kv_heads / num_query_heads")

raw_weight_bytes = args.parameters * args.bits_per_parameter / 8
kv_cache_bytes = (
    args.layers
    * 2
    * args.hidden_size
    * args.kv_head_ratio
    * args.bytes_per_kv_element
    * args.tokens
    * args.batch_size
)
estimated_minimum_bytes = raw_weight_bytes + kv_cache_bytes
planning_bytes = estimated_minimum_bytes * args.headroom_factor

print("estimate_type=capacity_planning_not_benchmark")
print(f"raw_weight_gib={raw_weight_bytes / GIB:.6f}")
print(f"kv_cache_gib={kv_cache_bytes / GIB:.6f}")
print(f"estimated_minimum_gib={estimated_minimum_bytes / GIB:.6f}")
print(f"headroom_factor={args.headroom_factor:.6f}")
print(f"planning_gib={planning_bytes / GIB:.6f}")
print("excluded=quantization_metadata,activations,allocator_fragmentation,runtime_workspaces,driver_reservations")
PY
python3 /opt/lab-classroom/class92/vram_estimator.py --help > /opt/lab-classroom/class92/estimator-help.txt
cat /opt/lab-classroom/class92/estimator-help.txt

### expected_check
estimator-help.txt exists and defines --kv-head-ratio as num_kv_heads / num_query_heads.
### step
4

### instruction
Estimate a simplified seven-billion-parameter, four-bit model with a 2048-token context. The selected dimensions make the simplified KV-cache result exactly 1 GiB.

### command
python3 /opt/lab-classroom/class92/vram_estimator.py --parameters 7000000000 --bits-per-parameter 4 --layers 32 --hidden-size 4096 --tokens 2048 --bytes-per-kv-element 2 --batch-size 1 --kv-head-ratio 1 --headroom-factor 1.20 | tee /opt/lab-classroom/class92/estimate-2048.txt

### expected_check
estimate-2048.txt reports raw_weight_gib=3.259629, kv_cache_gib=1.000000, and estimated_minimum_gib=4.259629.
### step
5

### instruction
Repeat the estimate at 8192 tokens while leaving all model-weight inputs unchanged.

### command
python3 /opt/lab-classroom/class92/vram_estimator.py --parameters 7000000000 --bits-per-parameter 4 --layers 32 --hidden-size 4096 --tokens 8192 --bytes-per-kv-element 2 --batch-size 1 --kv-head-ratio 1 --headroom-factor 1.20 | tee /opt/lab-classroom/class92/estimate-8192.txt

### expected_check
estimate-8192.txt exists, still reports raw_weight_gib=3.259629, and reports kv_cache_gib=4.000000.
### step
6

### instruction
Run numeric assertions that verify the worked example and confirm that context growth changes KV cache but not raw weight storage.

### command
python3 - <<'PY'
from pathlib import Path
root = Path('/opt/lab-classroom/class92')
required = [root / 'estimate-2048.txt', root / 'estimate-8192.txt']
for path in required:
    assert path.is_file(), f'missing {path}'

def values(path):
    result = {}
    for line in path.read_text().splitlines():
        if '=' in line:
            key, value = line.split('=', 1)
            try:
                result[key] = float(value)
            except ValueError:
                pass
    return result

small = values(required[0])
large = values(required[1])
assert abs(small['raw_weight_gib'] - 3.259629) <= 0.000001
assert abs(large['raw_weight_gib'] - 3.259629) <= 0.000001
assert small['raw_weight_gib'] == large['raw_weight_gib']
assert abs(small['kv_cache_gib'] - 1.0) <= 0.000001
assert abs(large['kv_cache_gib'] - 4.0) <= 0.000001
assert large['kv_cache_gib'] > small['kv_cache_gib']
print('PASS: raw-weight and KV-cache assertions succeeded')
PY

### expected_check
The command prints PASS: raw-weight and KV-cache assertions succeeded.

## Expected results

- /opt/lab-classroom/class92/gpu-inventory.txt records an explicit NVIDIA OK, ERROR, or UNAVAILABLE state rather than silently treating a driver failure as valid inventory.
- A successful NVIDIA inventory labels converted values as memory_total_GiB and memory_free_GiB.
- /opt/lab-classroom/class92/estimator-help.txt defines kv-head-ratio as num_kv_heads / num_query_heads.
- /opt/lab-classroom/class92/estimate-2048.txt reports raw_weight_gib=3.259629 and kv_cache_gib=1.000000.
- /opt/lab-classroom/class92/estimate-8192.txt reports raw_weight_gib=3.259629 and kv_cache_gib=4.000000.
- Increasing context from 2048 to 8192 tokens multiplies this simplified KV-cache estimate by four while leaving raw weight storage unchanged.
- No result produced by the estimator is presented as measured throughput or as a guarantee that a runtime can load the model.

## Verification checkpoints

- [ ] Run: test -f /opt/lab-classroom/class92/gpu-inventory.txt && grep -Eq 'NVIDIA inventory (OK|ERROR|UNAVAILABLE)' /opt/lab-classroom/class92/gpu-inventory.txt
- [ ] Run: if grep -q 'NVIDIA inventory OK' /opt/lab-classroom/class92/gpu-inventory.txt; then grep -Eq 'memory_total_GiB=[0-9]+\.[0-9]{3} memory_free_GiB=[0-9]+\.[0-9]{3}' /opt/lab-classroom/class92/gpu-inventory.txt; fi
- [ ] Run: test -f /opt/lab-classroom/class92/estimate-2048.txt && test -f /opt/lab-classroom/class92/estimate-8192.txt
- [ ] Run: grep -qx 'raw_weight_gib=3.259629' /opt/lab-classroom/class92/estimate-2048.txt && grep -qx 'kv_cache_gib=1.000000' /opt/lab-classroom/class92/estimate-2048.txt
- [ ] Run: grep -qx 'raw_weight_gib=3.259629' /opt/lab-classroom/class92/estimate-8192.txt && grep -qx 'kv_cache_gib=4.000000' /opt/lab-classroom/class92/estimate-8192.txt
- [ ] Run: test "$(grep '^raw_weight_gib=' /opt/lab-classroom/class92/estimate-2048.txt)" = "$(grep '^raw_weight_gib=' /opt/lab-classroom/class92/estimate-8192.txt)"
- [ ] Run: python3 -c "from pathlib import Path; p=Path('/opt/lab-classroom/class92/estimate-2048.txt'); q=Path('/opt/lab-classroom/class92/estimate-8192.txt'); get=lambda x,k: float(next(v for line in x.read_text().splitlines() if line.startswith(k+'=') for v in [line.split('=',1)[1]])); assert abs(get(p,'raw_weight_gib')-3.259629)<=1e-6; assert abs(get(q,'raw_weight_gib')-3.259629)<=1e-6; assert get(q,'kv_cache_gib')>get(p,'kv_cache_gib'); print('verified')"

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| gpu-inventory.txt reports NVIDIA inventory UNAVAILABLE. | nvidia-smi is not installed, the host has no NVIDIA GPU, or the utility is not in PATH. | Use the generic display-controller lines for basic identification. If NVIDIA hardware is expected, validate the host driver installation outside this lab rather than changing drivers during the exercise. |
| gpu-inventory.txt reports NVIDIA inventory ERROR and includes driver communication text. | The NVIDIA kernel driver is missing, incompatible, unloaded, or inaccessible from the current environment. | Read the captured stderr and exit status. Confirm that the operating system can access the GPU and that a container, if used, has GPU device access. Do not treat the failed query as a zero-memory device. |
| The NVIDIA inventory succeeds but memory values appear smaller than expected. | Free memory may be reduced by displays or other processes, and vendor-advertised capacity may use a different presentation or rounding convention. | Compare memory_total_GiB with memory_free_GiB, inspect active processes with read-only vendor tools, and retain the explicit GiB convention used by the report. |
| The estimator rejects kv-head-ratio. | The ratio was zero, negative, greater than one, or inverted. | Calculate num_kv_heads / num_query_heads. For example, 8 KV heads and 32 query heads produce 0.25, not 4. |
| A runtime cannot load a model even though estimated_minimum_gib is below reported free VRAM. | The simplified estimate omits metadata, activations, allocator fragmentation, runtime workspaces, driver reservations, or architecture-specific allocations. | Use the planning value as a starting point, increase headroom, reduce context or batch size, select a smaller model or quantization, or use supported offloading. |
| The estimator reports a plausible capacity but generation is slow. | The estimator does not measure arithmetic throughput, memory bandwidth, software efficiency, CPU offload, or tokens per second. | Use a separate controlled benchmark after capacity planning, record software versions and workload settings, and avoid inferring speed from VRAM size. |
| Creating /opt/lab-classroom/class92 fails with a permission error. | The account lacks permission to use the required elevated directory-creation command. | Ask the lab administrator to create and assign /opt/lab-classroom/class92. Do not redirect the exercise to another location because the class mutation boundary is fixed. |

## Security considerations

### principles
The lab does not download or execute remote code.
Hardware inventory commands are read-only with respect to GPU configuration.
The NVIDIA query excludes serial numbers and UUIDs to reduce unnecessary hardware-identifying data.
Inventory output may still reveal GPU model names and should be reviewed before sharing publicly.
All generated lesson artifacts are confined to /opt/lab-classroom/class92/.
The estimator validates positive values and limits kv-head-ratio to the interval greater than zero and no greater than one.

### data_handling
The generated files contain model assumptions, capacity calculations, timestamps, and local hardware names. They contain no intended credentials, but learners should inspect them before publication.

### privilege_scope
Elevated permission is used only to create and assign the class directory. Estimation and inventory should run as the normal learner account.

## Rollback

### instruction
Review the target path, delete only the contents of the Class 92 workspace, and remove the now-empty class directory.

### command
test "$(realpath -m /opt/lab-classroom/class92)" = "/opt/lab-classroom/class92" && find /opt/lab-classroom/class92 -mindepth 1 -delete && rmdir /opt/lab-classroom/class92

### verification
Run: test ! -e /opt/lab-classroom/class92 && echo 'Class 92 workspace removed'

### recovery
Deleted lab artifacts are not automatically recoverable. Recreate them by rerunning the lesson steps.

## Video narration notes

Begin by separating three questions: can the GPU support the required operations, can it hold the workload, and how quickly can it run that workload? NVIDIA compute capability addresses feature and instruction support. VRAM capacity addresses how much device-resident data can fit. Arithmetic throughput and memory bandwidth influence performance, but neither can be inferred solely from VRAM capacity. Next, calculate the idealized raw storage for seven billion parameters at four bits. Multiplying and converting from bits gives 3.5 billion bytes, which is approximately 3.260 GiB. Emphasize that this is not the complete runtime requirement. Explain the KV cache and show that it grows with layers, hidden size, cache precision, token count, batch size, and the ratio of KV heads to query heads. State the ratio in the correct direction: num_kv_heads divided by num_query_heads. Demonstrate the inventory file, pointing out that NVIDIA nounits output is treated as MiB, converted to GiB, and labeled. Show that stderr and an explicit error state are retained when the driver query fails. Run the estimator at 2048 and 8192 tokens. The raw weight value remains 3.259629 GiB, while the simplified KV cache grows from 1 GiB to 4 GiB. Conclude by identifying omitted costs such as metadata, activations, workspaces, fragmentation, and reservations. The estimator is a transparent capacity-planning exercise, not a benchmark and not a guarantee that a particular framework will load the model.

## References

- NVIDIA CUDA C++ Programming Guide: https://docs.nvidia.com/cuda/cuda-c-programming-guide/
- NVIDIA System Management Interface documentation: https://docs.nvidia.com/deploy/nvidia-smi/
- Hugging Face Transformers KV cache documentation: https://huggingface.co/docs/transformers/main/en/kv_cache
- Hugging Face Transformers quantization overview: https://huggingface.co/docs/transformers/main/en/quantization/overview
- PyTorch CUDA semantics documentation: https://pytorch.org/docs/stable/notes/cuda.html
- AMD ROCm system management interface documentation: https://rocm.docs.amd.com/projects/rocm_smi_lib/en/latest/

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
