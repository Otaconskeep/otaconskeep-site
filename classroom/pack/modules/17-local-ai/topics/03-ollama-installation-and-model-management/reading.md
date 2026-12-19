# Reading: Ollama Installation and Model Management

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs

## Vocabulary

| Term | Meaning |
|---|---|
| Ollama server | The long-running process that loads models, manages model storage, schedules inference, and exposes the local HTTP API. |
| Ollama CLI | The command-line client used to communicate with an Ollama server for operations such as pull, list, show, run, copy, and remove. |
| Model tag | A human-readable model reference such as qwen2.5:0.5b. A tag identifies a particular model variant but may not provide the immutability guarantees of a recorded content digest. |
| Manifest | Metadata describing a model and the content-addressed layers required to use it. |
| Blob | A content-addressed file containing model weights or related data. Multiple model manifests may reference the same blob. |
| Quantization | A representation that reduces the numerical precision of model weights to decrease storage and memory requirements, usually with a possible tradeoff in output quality. |
| Inference | The process of loading a trained model and generating output from an input prompt. |
| Context window | The bounded quantity of input and generated tokens that a model can consider during a request. |
| Loopback interface | A host-local network interface, represented here by 127.0.0.1, that is not directly reachable from another machine. |
| Content digest | A cryptographic identifier calculated from file content. Digests help detect accidental or malicious changes when compared with an independently trusted publisher value. |

## Instruction

Ollama combines two roles that should be understood separately. The ollama executable can act as a client, while `ollama serve` starts a server that owns model storage and performs inference. Client commands connect to the address selected by OLLAMA_HOST. This separation explains why a client can report connection errors even when its executable is installed correctly: installation of the binary does not prove that the server is running or reachable.

The portable installation in this lesson extracts the official Linux archive beneath /opt/lab-classroom/class94/install rather than placing files in system directories. HOME, XDG_CACHE_HOME, XDG_CONFIG_HOME, XDG_DATA_HOME, TMPDIR, and OLLAMA_MODELS are also redirected beneath the class directory. This is important because merely placing the executable in an isolated directory does not automatically confine model downloads, caches, logs, or temporary files. The API is bound to 127.0.0.1:11495 so that it is available only to local processes. Port 11495 is used instead of the common default to reduce the chance of interfering with an existing Ollama installation.

A model reference such as qwen2.5:0.5b identifies a manifest. Pulling the model downloads the manifest and its referenced blobs into OLLAMA_MODELS. Because blobs are content-addressed, two model names may share stored layers. Copying a model generally creates another model reference rather than duplicating every byte of the underlying weights. Removing a copied reference therefore does not necessarily remove shared data that another manifest still needs. `ollama list` displays locally available model references, while `ollama show` provides metadata and the effective model definition. `ollama ps` reports models currently loaded for inference rather than all models stored on disk.

Model size, runtime memory, context length, quantization, accelerator support, and prompt workload all influence resource use. A successful download does not guarantee that the host has enough memory to load the model. This lesson deliberately uses a comparatively small published model tag, but it makes no performance promise: generation speed varies with processor, accelerator, memory bandwidth, software version, thermal conditions, and prompt characteristics. Do not infer a benchmark from whether the verification request finishes quickly or slowly.

Treat a model-serving API as an application endpoint, not as a harmless local utility. Prompts may contain credentials, private documents, source code, or personal information. Any process able to reach an unauthenticated Ollama endpoint may be able to submit prompts, consume compute resources, inspect model names, or request model operations supported by the API. Keep the listener on loopback for this exercise. If remote access is later required, place authentication, authorization, encryption, request limits, and logging policy in a reviewed access layer rather than exposing the native endpoint casually.

Downloading an archive over authenticated HTTPS protects transport but is not equivalent to verifying a pinned release against a publisher-provided digest or signature obtained through an independently trusted path. The lab records the downloaded archive's SHA-256 value for audit and repeatability, but that locally calculated value alone does not prove publisher authenticity. Production deployments should pin an approved version, obtain its expected digest from a trusted release process, compare before extraction, and retain provenance records. Inspect archive paths before extraction and never substitute unreviewed installation pipelines for explicit download, verification, and installation steps.

## Architecture

### components
### name
Portable Ollama installation

### location
/opt/lab-classroom/class94/install/

### role
Contains the extracted Ollama executable and supporting libraries.
### name
Ollama server

### location
127.0.0.1:11495

### role
Accepts local CLI and HTTP API requests, manages models, and performs inference.
### name
Model store

### location
/opt/lab-classroom/class94/models/

### role
Stores model manifests and content-addressed blobs selected by OLLAMA_MODELS.
### name
Runtime state

### location
/opt/lab-classroom/class94/run/

### role
Stores the laboratory PID file.
### name
Logs

### location
/opt/lab-classroom/class94/logs/

### role
Captures standard output and standard error from the server.
### name
Confined user and temporary data

### location
/opt/lab-classroom/class94/home/, /opt/lab-classroom/class94/xdg/, and /opt/lab-classroom/class94/tmp/

### role
Prevents the laboratory process from intentionally using the student's normal home, XDG, or temporary directories.

### request_flow
The CLI or curl sends a request to 127.0.0.1:11495.
The Ollama server resolves the requested model manifest beneath the configured model directory.
The server loads required model layers subject to available host resources.
The runtime generates a response and returns it to the local client.
Server diagnostics are written to the laboratory log file.

### trust_boundaries
The downloaded executable and model artifacts are external supply-chain inputs.
The loopback API is reachable by local processes and does not itself establish per-user authorization.
Prompts and generated responses cross from the client process into the model-serving process.

## Required reading

- Ollama Linux documentation: https://github.com/ollama/ollama/blob/main/docs/linux.md
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama model library: https://ollama.com/library
- Ollama GitHub releases: https://github.com/ollama/ollama/releases

## References

- Ollama project repository: https://github.com/ollama/ollama
- Ollama Linux installation documentation: https://github.com/ollama/ollama/blob/main/docs/linux.md
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama model library: https://ollama.com/library
- Ollama qwen2.5 library page: https://ollama.com/library/qwen2.5
- Ollama release history: https://github.com/ollama/ollama/releases
- NIST Secure Software Development Framework: https://csrc.nist.gov/Projects/ssdf
- OWASP Machine Learning Security Top Ten: https://owasp.org/www-project-machine-learning-security-top-10/
