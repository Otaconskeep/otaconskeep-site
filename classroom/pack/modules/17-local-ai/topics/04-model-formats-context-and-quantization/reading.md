# Reading: Model Formats, Context, and Quantization

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Distinguish a model architecture from a model serialization or deployment format.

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

## Required reading

- Hugging Face SafeTensors documentation: https://huggingface.co/docs/safetensors/
- GGUF format documentation in llama.cpp: https://github.com/ggml-org/llama.cpp/blob/master/docs/gguf.md
- ONNX documentation: https://onnx.ai/onnx/intro/
- Hugging Face Transformers quantization overview: https://huggingface.co/docs/transformers/main/en/quantization/overview
- Hugging Face cache explanation: https://huggingface.co/docs/transformers/main/en/cache_explanation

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
