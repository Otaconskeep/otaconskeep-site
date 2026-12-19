# Class 95: Model Formats, Context, and Quantization

**Learning objective:** Distinguish a model architecture from a model serialization or deployment format.; Explain the practical roles of SafeTensors, GGUF, ONNX, and framework-native checkpoints.; Identify why a filename extension alone is insufficient evidence of model compatibility or safety.; Calculate first-order weight-storage requirements from parameter count and bits per weight.; Estimate KV-cache memory from layer count, token count, KV-head count, head dimension, and cache precision.; Explain the difference between maximum context, configured context, prompt tokens, generated tokens, and usable context.; Compare weight quantization with activation and KV-cache quantization.; Select a model artifact based on runtime support, hardware capacity, provenance, and intended workload.
**Bloom level:** Understand / Apply
**Track:** AI Infrastructure and Local Inference · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach students how model file formats, context limits, KV-cache memory, and quantization choices interact when selecting and operating language models in a homelab. The lesson emphasizes inspection, capacity planning, provenance, and format compatibility rather than downloading or executing an unknown model.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux distributions capable of providing Python 3.9 or newer

### hardware
x86_64 or ARM64 CPU
No GPU is required
Less than 10 MiB of free storage is sufficient for the synthetic lab artifacts

### software
POSIX-compatible shell
Python 3.9 or newer using only the standard library
Standard utilities including cat, grep, test, and find

### network
No network access is required for the lab.

### runtime_notes
The lesson concepts apply across local inference runtimes, but actual format, architecture, quantization, accelerator, and context support must be checked against the exact runtime version and build options.

### scope_constraint
All lab-created and lab-modified files are confined to /opt/lab-classroom/class95/.

## Learning objective

- Distinguish a model architecture from a model serialization or deployment format.
- Explain the practical roles of SafeTensors, GGUF, ONNX, and framework-native checkpoints.
- Identify why a filename extension alone is insufficient evidence of model compatibility or safety.
- Calculate first-order weight-storage requirements from parameter count and bits per weight.
- Estimate KV-cache memory from layer count, token count, KV-head count, head dimension, and cache precision.
- Explain the difference between maximum context, configured context, prompt tokens, generated tokens, and usable context.
- Compare weight quantization with activation and KV-cache quantization.
- Select a model artifact based on runtime support, hardware capacity, provenance, and intended workload.

## Why this matters

Teach students how model file formats, context limits, KV-cache memory, and quantization choices interact when selecting and operating language models in a homelab. The lesson emphasizes inspection, capacity planning, provenance, and format compatibility rather than downloading or executing an unknown model.

## Prerequisites

- Basic Linux shell navigation
- Basic understanding of files, directories, and JSON
- Familiarity with RAM, VRAM, bytes, and binary units
- A conceptual understanding of language-model inference
- Python 3.9 or newer

## Required reading

- Hugging Face SafeTensors documentation: https://huggingface.co/docs/safetensors/
- GGUF format documentation in llama.cpp: https://github.com/ggml-org/llama.cpp/blob/master/docs/gguf.md
- ONNX documentation: https://onnx.ai/onnx/intro/
- Hugging Face Transformers quantization overview: https://huggingface.co/docs/transformers/main/en/quantization/overview
- Hugging Face cache explanation: https://huggingface.co/docs/transformers/main/en/cache_explanation

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Model architecture | The computational design of a model, including its layers, attention arrangement, dimensions, vocabulary, and positional encoding. A runtime must implement the architecture before it can use the weights. |
| Checkpoint | A saved collection of model parameters and related state. A checkpoint may be intended for training, fine-tuning, or inference. |
| Serialization format | The on-disk representation used to store tensors, metadata, and sometimes a computational graph. |
| SafeTensors | A tensor serialization format designed for bounded, direct tensor loading without embedding general executable object deserialization. |
| GGUF | A self-describing model container used by the GGML ecosystem and runtimes such as llama.cpp. It commonly packages metadata, tensors, and quantized weights for local inference. |
| ONNX | An open format for representing computational graphs and tensors so supported models can run through ONNX-compatible execution providers. |
| Quantization | Representing values with lower precision or a more compact encoding to reduce storage, memory traffic, or computation requirements. |
| Bits per weight | An average measure of how many bits are used to represent each model weight. Metadata, scales, padding, and alignment can make the real file size larger than the simple average. |
| Group size | The number of weights that share quantization parameters such as a scale. It influences metadata overhead, accuracy, and runtime-kernel compatibility. |
| Context window | The token span a model and runtime are configured to consider during inference. Supported, configured, and practically usable context lengths may differ. |
| Token | A unit produced by a tokenizer. A token is not necessarily a word or character, and token counts differ across tokenizers. |
| KV cache | The cached attention keys and values retained for prior tokens so autoregressive generation does not recompute all earlier attention projections at every step. |
| Grouped-query attention | An attention design in which multiple query heads share fewer key and value heads, often reducing KV-cache memory relative to full multi-head attention. |
| Calibration | The use of representative data or statistics to choose quantization parameters for methods that require information about expected weights or activations. |

## Instruction

A model name, architecture, file format, quantization label, and runtime are related but are not interchangeable. The architecture describes the mathematical network. The tokenizer determines how text becomes token IDs. The weights contain learned values. The format determines how those values and their metadata are stored. The runtime supplies implementations, kernels, memory management, and device support. Successful inference requires all of these pieces to agree.

SafeTensors is commonly used to distribute tensors in ecosystems where model configuration and tokenizer files remain separate. Its design avoids general object deserialization, but that does not prove that a repository, configuration, tokenizer, or surrounding application is trustworthy. Framework-native checkpoint files may contain plain tensor state or may rely on object deserialization behavior; therefore, operators should understand the loader before opening an untrusted artifact. GGUF is oriented toward self-describing local inference in the GGML ecosystem and commonly includes architecture metadata, tokenizer information, tensors, and quantization details. ONNX represents a computational graph plus tensors, but runtime support still depends on operator versions, graph shape, execution provider, and hardware. Renaming an extension never converts a model because conversion must transform metadata, tensor layout, tensor data types, and sometimes graph structure.

A first-order weight estimate is parameter_count multiplied by bits_per_weight and divided by eight. This is planning arithmetic, not a promise of resident memory or file size. Real artifacts also contain scales, zero points, metadata, padding, alignment, embeddings, and tensors that may remain at higher precision. Runtime memory can additionally include temporary workspaces, graph buffers, activations, allocator overhead, and duplicate copies created during loading or device transfer.

Context planning requires a separate memory estimate. During autoregressive inference, the KV cache grows with retained tokens. For a transformer using a conventional cache layout, an approximate cache size is 2 multiplied by layers, tokens, KV heads, head dimension, and bytes per cached element. The factor of two represents keys and values. This formula is more informative than using hidden size alone because grouped-query and multi-query attention can use fewer KV heads than query heads. Actual implementations may page, pad, align, compress, quantize, or partially offload the cache.

Maximum advertised context is not the same as available prompt length. The configured context must contain the system instructions, conversation history, retrieved documents, tool messages, user prompt, formatting tokens, and generated response. If generation reserves 1,024 tokens inside an 8,192-token allocation, the remaining prompt budget is at most 7,168 tokens before other runtime-specific reservations. Longer context also increases cache memory and prompt-processing work. Positional scaling can allow a runtime to accept a longer sequence, but acceptance does not guarantee unchanged output quality.

Quantization is not one universal setting. Weight-only quantization reduces the model-weight footprint while computation may use another precision internally. Activation quantization changes intermediate values and depends heavily on kernel support and calibration. KV-cache quantization targets the growing context cache. Labels such as 4-bit or 8-bit are incomplete without the quantization method, group size, tensor exceptions, runtime implementation, and hardware path. The correct operational choice is therefore the smallest artifact that meets quality requirements on supported hardware, not simply the artifact with the lowest nominal bit count.

## Architecture

### conceptual_pipeline
Input text
Tokenizer and chat template
Token IDs
Architecture implementation in the inference runtime
Loaded and possibly quantized model weights
Attention computation with a growing KV cache
Output token IDs
Tokenizer decoding
Generated text

### artifact_relationships
A SafeTensors deployment commonly combines one or more tensor shards with configuration, tokenizer, and index files.
A GGUF artifact commonly places model metadata, tokenizer-related metadata, and tensors in one container, although runtime and prompt-template settings may still be external.
An ONNX deployment may use one graph file or a graph plus external tensor data.
A training checkpoint may include optimizer state and other data unnecessary for inference.

### planning_formulas
Theoretical weight bytes = parameter count × average bits per weight ÷ 8.
Approximate KV-cache bytes = 2 × layers × retained tokens × KV heads × head dimension × bytes per cache element.
Prompt budget is no greater than configured context minus reserved generation tokens, with additional allowances required for templates and runtime-specific tokens.

### selection_order
Confirm architecture support.
Confirm tokenizer and chat-template compatibility.
Confirm format and quantization support in the selected runtime build.
Verify provenance, license, checksums, and expected file inventory.
Estimate weight, cache, and workspace memory.
Test output quality and operational stability with a representative workload.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Extend the synthetic manifest with a second hypothetical architecture that has the same layer count and head dimension but only one KV head. Calculate how its cache estimate differs without claiming a quality or speed result.
Add a context-budget function that accepts configured context, system tokens, history tokens, retrieved-document tokens, user tokens, and reserved generation tokens. Make it report whether the request fits.
Create a model-selection checklist covering architecture, tokenizer, chat template, license, provenance, hash, format version, quantization type, context requirement, RAM, VRAM, and runtime support.
Choose one inference runtime used in your homelab and document the model formats and quantization families supported by the exact installed version. Cite only its official documentation or release notes.
Explain in 200 to 300 words why an advertised maximum context value should not be interpreted as a guarantee of unchanged output quality at that length.

### submission
Submit the revised files under /opt/lab-classroom/class95/, the completed compatibility checklist, and a short explanation separating calculated estimates from measured observations.

## Feynman teach-back

### prompt
Explain model deployment to a new homelab operator using a cookbook analogy.

### model_explanation
The architecture is the recipe, the weights are the learned ingredient quantities, the tokenizer is the rule for chopping text into pieces, the file format is the container used to store everything, and the runtime is the kitchen equipment that knows how to execute the recipe. Quantization replaces some precise measuring tools with smaller, coarser ones to save space and memory. The context window is the size of the workbench. The KV cache is a set of notes about earlier preparation steps so the cook does not repeat all previous work for every new output token. A container label alone cannot prove that the kitchen supports the recipe or that the ingredients are safe.

### self_check
Can you explain why changing a filename does not convert a model?
Can you explain why model weights and KV cache consume separate memory?
Can you explain why longer context reduces the remaining generation or prompt budget?
Can you explain why nominal bit width does not fully specify a quantization method?

## Retrieval check

1. 1. What is the difference between a model architecture and a model serialization format?
2. 2. Why does renaming a model file from one extension to another not perform a valid conversion?
3. 3. What is the first-order formula for theoretical model-weight storage?
4. 4. Which variables appear in the KV-cache estimate taught in this lesson?
5. 5. If token count doubles while all other KV-cache inputs remain fixed, what happens to the estimated cache size?
6. 6. Why can a real quantized model file be larger than parameter count multiplied by nominal bits per weight?
7. 7. What is the difference between weight quantization and KV-cache quantization?
8. 8. Why may grouped-query attention require less KV-cache memory than full multi-head attention?
9. 9. In an 8,192-token configured context with 1,024 tokens reserved for generation, what is the upper-bound prompt budget before other reservations?
10. 10. Why is SafeTensors not, by itself, proof that an entire model repository is trustworthy?
11. 11. Name four compatibility checks that should occur before loading a model artifact.
12. 12. Why is advertised maximum context not identical to practically usable user-prompt length?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 95, Model Formats, Context, and Quantization. The central idea is that a model is not just one file. A successful deployment combines a supported architecture, correct weights, a matching tokenizer, an appropriate chat template, a compatible storage format, and a runtime that implements the required operations.

We begin with formats. SafeTensors stores tensors in a bounded format and is often accompanied by separate configuration and tokenizer files. GGUF is a self-describing container commonly used for local inference in the GGML ecosystem. ONNX represents a computational graph and tensors for compatible execution providers. A framework checkpoint may contain training-oriented state or rely on loading behavior that is inappropriate for untrusted input. None of these names guarantees universal compatibility. A runtime must support the exact architecture, format version, and quantization method.

Next, consider quantization. A quick weight estimate multiplies parameter count by bits per weight and divides by eight. This is useful for comparison, but it is not a complete memory forecast. Real artifacts include quantization scales, metadata, padding, and sometimes higher-precision tensors. The runtime also needs workspace and may temporarily hold more than one copy of some data.

Context creates another memory consumer: the KV cache. A useful estimate is two times the number of layers, times retained tokens, times KV heads, times head dimension, times bytes per cache element. The two represents keys and values. This formula shows why context growth consumes memory and why grouped-query attention can reduce cache requirements.

In the lab, we create a synthetic manifest rather than downloading a model. A Python script calculates theoretical weight storage for several nominal precisions and estimates KV-cache storage at two context lengths. These are arithmetic results, not performance measurements. Observe that doubling token count doubles the cache estimate when every other variable remains fixed.

Finally, remember that maximum context is a shared budget. System instructions, chat history, retrieved documents, the current request, formatting, and generated output all compete for tokens. Select an artifact only after checking runtime compatibility, provenance, license, hashes, memory requirements, and representative output quality. The smallest nominal bit width is not automatically the best operational choice.

## References

- SafeTensors documentation: https://huggingface.co/docs/safetensors/
- SafeTensors repository and format details: https://github.com/huggingface/safetensors
- GGUF format documentation: https://github.com/ggml-org/llama.cpp/blob/master/docs/gguf.md
- llama.cpp repository: https://github.com/ggml-org/llama.cpp
- ONNX introduction: https://onnx.ai/onnx/intro/
- ONNX Runtime documentation: https://onnxruntime.ai/docs/
- Hugging Face Transformers quantization overview: https://huggingface.co/docs/transformers/main/en/quantization/overview
- Hugging Face Transformers cache explanation: https://huggingface.co/docs/transformers/main/en/cache_explanation
- PyTorch serialization semantics: https://pytorch.org/docs/stable/notes/serialization.html
- NIST Secure Software Development Framework: https://csrc.nist.gov/Projects/ssdf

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
