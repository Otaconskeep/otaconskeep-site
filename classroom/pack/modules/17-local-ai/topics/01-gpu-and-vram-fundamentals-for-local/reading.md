# Reading: GPU and VRAM Fundamentals for Local AI

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Distinguish GPU compute resources from VRAM capacity.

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

## Required reading

- NVIDIA CUDA C++ Programming Guide, sections introducing the GPU execution model and compute capability: https://docs.nvidia.com/cuda/cuda-c-programming-guide/
- NVIDIA System Management Interface documentation, especially query and CSV output behavior: https://docs.nvidia.com/deploy/nvidia-smi/
- Hugging Face Transformers documentation on KV caches: https://huggingface.co/docs/transformers/main/en/kv_cache
- Hugging Face documentation on model quantization concepts: https://huggingface.co/docs/transformers/main/en/quantization/overview

## References

- NVIDIA CUDA C++ Programming Guide: https://docs.nvidia.com/cuda/cuda-c-programming-guide/
- NVIDIA System Management Interface documentation: https://docs.nvidia.com/deploy/nvidia-smi/
- Hugging Face Transformers KV cache documentation: https://huggingface.co/docs/transformers/main/en/kv_cache
- Hugging Face Transformers quantization overview: https://huggingface.co/docs/transformers/main/en/quantization/overview
- PyTorch CUDA semantics documentation: https://pytorch.org/docs/stable/notes/cuda.html
- AMD ROCm system management interface documentation: https://rocm.docs.amd.com/projects/rocm_smi_lib/en/latest/
