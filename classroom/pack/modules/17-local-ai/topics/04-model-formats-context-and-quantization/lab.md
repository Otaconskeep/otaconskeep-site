# Lab: Model Formats, Context, and Quantization

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Distinguish a model architecture from a model serialization or deployment format.

## Before you start

- Basic Linux shell navigation
- Basic understanding of files, directories, and JSON
- Familiarity with RAM, VRAM, bytes, and binary units
- A conceptual understanding of language-model inference
- Python 3.9 or newer

## Guided lab

### name
Offline model capacity planner

### goal
Create and inspect a synthetic model manifest, then calculate transparent weight and KV-cache estimates without downloading or executing a model.

### scope
Every created or modified file remains under /opt/lab-classroom/class95/. The manifest describes a hypothetical model solely for arithmetic practice and does not claim to represent a measured production artifact.

### steps
### step
1

### instruction
Create the isolated classroom directory.

### command
mkdir -p /opt/lab-classroom/class95/
### step
2

### instruction
Write a synthetic manifest. The values are explicit inputs to the exercise rather than benchmark results.

### command
cat > /opt/lab-classroom/class95/model_manifest.json <<'EOF'
{
  "name": "synthetic-gqa-practice-model",
  "parameter_count": 7000000000,
  "layers": 32,
  "query_heads": 32,
  "kv_heads": 8,
  "head_dimension": 128,
  "configured_contexts": [4096, 8192],
  "weight_precisions_bits": [16, 8, 4],
  "kv_cache_bytes_per_element": [2, 1]
}
EOF
### step
3

### instruction
Create a standard-library-only estimator that records formulas and clearly labels theoretical values.

### command
cat > /opt/lab-classroom/class95/estimate.py <<'PY'
import json
from pathlib import Path

base = Path('/opt/lab-classroom/class95')
manifest = json.loads((base / 'model_manifest.json').read_text())

def gib(value):
    return value / (1024 ** 3)

lines = []
lines.append('OFFLINE CAPACITY PLANNING REPORT')
lines.append('All figures are arithmetic estimates, not measured benchmarks.')
lines.append(f"Model label: {manifest['name']}")
lines.append('')
lines.append('THEORETICAL WEIGHT STORAGE')
for bits in manifest['weight_precisions_bits']:
    byte_count = manifest['parameter_count'] * bits / 8
    lines.append(f"{bits} bits/weight: {byte_count:.0f} bytes ({gib(byte_count):.3f} GiB)")
lines.append('The estimate excludes metadata, scales, padding, alignment, and higher-precision tensors.')
lines.append('')
lines.append('APPROXIMATE KV-CACHE STORAGE')
for tokens in manifest['configured_contexts']:
    for element_bytes in manifest['kv_cache_bytes_per_element']:
        byte_count = (
            2
            * manifest['layers']
            * tokens
            * manifest['kv_heads']
            * manifest['head_dimension']
            * element_bytes
        )
        lines.append(
            f"{tokens} tokens at {element_bytes} byte(s)/element: "
            f"{byte_count:.0f} bytes ({gib(byte_count):.3f} GiB)"
        )
lines.append('Formula: 2 × layers × tokens × KV heads × head dimension × bytes per element.')
lines.append('The estimate excludes allocator overhead, padding, temporary buffers, and implementation details.')
lines.append('')
lines.append('CONTEXT BUDGET EXAMPLE')
configured = 8192
reserved_generation = 1024
lines.append(f"Configured context: {configured} tokens")
lines.append(f"Reserved generation: {reserved_generation} tokens")
lines.append(f"Upper-bound prompt budget: {configured - reserved_generation} tokens")
lines.append('Templates, system messages, history, and runtime reservations consume part of that prompt budget.')

report = '\n'.join(lines) + '\n'
(base / 'capacity_report.txt').write_text(report)
print(report, end='')
PY
python3 /opt/lab-classroom/class95/estimate.py
### step
4

### instruction
Inspect the generated report and retain it as the lab artifact.

### command
cat /opt/lab-classroom/class95/capacity_report.txt
### step
5

### instruction
Validate the manifest structure and confirm that grouped-query attention uses fewer KV heads than query heads.

### command
python3 - <<'PY'
import json
from pathlib import Path
p = Path('/opt/lab-classroom/class95/model_manifest.json')
d = json.loads(p.read_text())
required = {'parameter_count', 'layers', 'query_heads', 'kv_heads', 'head_dimension', 'configured_contexts'}
assert required.issubset(d), 'manifest is missing required fields'
assert d['parameter_count'] > 0
assert d['layers'] > 0
assert d['query_heads'] >= d['kv_heads'] > 0
assert d['head_dimension'] > 0
assert all(value > 0 for value in d['configured_contexts'])
print('Manifest validation: PASS')
print(f"Query heads: {d['query_heads']}; KV heads: {d['kv_heads']}")
PY

### discussion_questions
Why is the 4-bit theoretical value not guaranteed to equal the size of a real 4-bit model file?
Why does changing weight precision not automatically change KV-cache precision?
How would doubling context length affect the cache estimate when all other inputs remain fixed?
Why does the KV-head count matter for grouped-query attention?
Which compatibility facts must be checked before selecting a quantized artifact?

## Expected results

- The directory /opt/lab-classroom/class95/ contains model_manifest.json, estimate.py, and capacity_report.txt.
- The report states that its figures are arithmetic estimates rather than measured benchmarks.
- The report contains three theoretical weight-storage estimates corresponding to 16, 8, and 4 bits per weight.
- The report contains four KV-cache estimates covering two context lengths and two cache element sizes.
- The 8,192-token cache estimates are exactly twice the corresponding 4,096-token estimates because token count is the only changed variable.
- The upper-bound prompt budget in the example is 7,168 tokens before templates, messages, history, and runtime-specific reservations.
- Manifest validation prints PASS and reports 32 query heads and 8 KV heads.

## Verification

- [ ] Run `test -f /opt/lab-classroom/class95/model_manifest.json && echo PASS` and confirm that PASS is printed.
- [ ] Run `test -f /opt/lab-classroom/class95/capacity_report.txt && echo PASS` and confirm that PASS is printed.
- [ ] Run `python3 -m json.tool /opt/lab-classroom/class95/model_manifest.json > /dev/null && echo PASS` and confirm that the JSON is valid.
- [ ] Run `grep -F 'All figures are arithmetic estimates, not measured benchmarks.' /opt/lab-classroom/class95/capacity_report.txt` and confirm that the disclaimer is present.
- [ ] Run `grep -F 'Upper-bound prompt budget: 7168 tokens' /opt/lab-classroom/class95/capacity_report.txt` and confirm that the context subtraction is correct.
- [ ] Run `python3 /opt/lab-classroom/class95/estimate.py` a second time and confirm that it reproduces the report without requiring network access.
- [ ] Run `find /opt/lab-classroom/class95/ -maxdepth 1 -type f -printf '%f\n' | sort` and confirm that the expected three lab files are listed.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Creating the classroom directory returns a permission error. | The current account does not have permission to create directories beneath /opt/lab-classroom/. | Have the homelab administrator pre-create /opt/lab-classroom/class95/ with ownership assigned to the student account, then repeat the lab without changing any path outside the approved lab directory. |
| The shell reports that python3 is unavailable. | Python 3 is not installed or is not present in the command search path. | Use a host or classroom container that already provides Python 3.9 or newer. Do not install packages as part of this lab because the permitted mutation scope is limited to the class directory. |
| The manifest fails JSON validation. | A quote, comma, brace, or numeric value was changed while entering the manifest. | Recreate model_manifest.json from the supplied lab step, then run the JSON validation command again. |
| The generated values differ from the expected arithmetic relationships. | The manifest inputs or estimator formula were edited. | Confirm that layers is 32, KV heads is 8, head dimension is 128, contexts are 4096 and 8192, and cache element sizes are 2 and 1 before rerunning the estimator. |
| A real model does not fit even though the theoretical weight estimate is below available memory. | The estimate excludes quantization metadata, unquantized tensors, KV cache, runtime buffers, allocator overhead, or host-to-device duplication. | Inventory all memory consumers, reduce configured context or batch size, select a supported smaller artifact, and consult runtime-specific memory reporting before deployment. |
| A model file is recognized by extension but rejected by the runtime. | The runtime lacks support for the architecture, format version, quantization type, tokenizer metadata, or required operators. | Inspect model metadata and runtime documentation. Match the exact architecture, format version, quantization method, and runtime build rather than relying on the filename. |

## Security

### principles
Treat model artifacts, tokenizers, configuration files, adapters, and conversion tools as untrusted supply-chain inputs.
Prefer formats and loaders that do not require general object deserialization when an equivalent deployment artifact is available.
Verify the source repository, expected file inventory, license, immutable revision, and published cryptographic hashes before loading an artifact.
Do not assume that a safety-oriented tensor container makes surrounding configuration or application code trustworthy.
Perform conversion and initial inspection in an isolated, least-privileged environment without secrets or unnecessary network access.
Reject unexpected executable files, custom loader requirements, unexplained external references, or format metadata inconsistent with the declared architecture.
Apply resource limits when inspecting unfamiliar artifacts because malformed dimensions or metadata can trigger excessive memory or storage consumption.
Protect prompts, retrieved documents, conversation logs, and generated output according to their data classification; local inference does not automatically provide confidentiality.

### lab_controls
This lab uses a synthetic JSON manifest and Python standard-library arithmetic. It downloads no artifacts, loads no model weights, requires no credentials, and writes only beneath /opt/lab-classroom/class95/.

## Rollback

### strategy
The lab is self-contained. Rollback consists of deleting the three known files and then removing the class directory only if it is empty.

### commands
python3 - <<'PY'
from pathlib import Path
base = Path('/opt/lab-classroom/class95')
for name in ('capacity_report.txt', 'estimate.py', 'model_manifest.json'):
    path = base / name
    if path.exists() and path.is_file():
        path.unlink()
if base.exists():
    try:
        base.rmdir()
    except OSError:
        print('Directory retained because it contains additional files.')
PY

### validation
Run `test ! -e /opt/lab-classroom/class95/model_manifest.json && test ! -e /opt/lab-classroom/class95/estimate.py && test ! -e /opt/lab-classroom/class95/capacity_report.txt && echo 'Rollback PASS'`.
