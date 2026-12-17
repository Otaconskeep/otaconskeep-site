# Lab: GPU and VRAM Fundamentals for Local AI

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Distinguish GPU compute resources from VRAM capacity.

## Before you start

- Basic Linux shell navigation and the ability to run Python 3.
- Permission to create and remove files under /opt/lab-classroom/class92/.
- Basic familiarity with bytes, MiB, GiB, and command-line arguments.
- An NVIDIA GPU is optional; automated NVIDIA inventory requires a working nvidia-smi installation and driver.
- AMD GPUs may be inspected with vendor tools when already installed, but this lab does not parse their output.
- Intel GPUs are manual-only for this lesson: learners may consult operating-system or vendor inventory tools, but the lab does not automatically parse Intel GPU memory.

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

## Verification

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

## Security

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
