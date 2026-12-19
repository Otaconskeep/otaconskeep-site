# Class 94: Ollama Installation and Model Management

**Learning objective:** Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs; Install Ollama into an isolated directory without changing system-wide paths or services; Confine Ollama model storage, temporary data, logs, and user data to the class laboratory directory; Bind the Ollama API to a loopback address rather than exposing it to other hosts; Pull, list, inspect, copy, invoke, and remove a model through the Ollama CLI; Use the local HTTP API to verify server health and perform a non-streaming generation request; Describe the resource, supply-chain, access-control, and data-handling risks associated with local model serving; Stop the laboratory server and safely return the class directory to a clean state
**Bloom level:** Understand / Apply
**Track:** Local AI and Model Operations · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** medium
**Build output:** Install Ollama as an isolated, non-root application, run its API only on the loopback interface, and practice pulling, inspecting, copying, invoking, listing, and removing models without modifying files outside the class laboratory directory.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
64-bit Linux on x86_64 using the official amd64 archive
64-bit Linux on ARM64 using the official arm64 archive

### ollama_version_policy
The laboratory uses the current archive published at the official download URL and records the version after extraction. Because that URL may change over time, production systems must pin and approve a specific release instead.

### hardware
CPU execution is sufficient for functional validation. Supported accelerators may be used automatically when compatible drivers and runtime components are present, but driver installation or modification is outside the scope of this class.

### model_tag
The lab uses qwen2.5:0.5b. If the publisher removes or renames that tag, select a currently documented small model only after reviewing its license, provenance, disk requirements, and memory requirements, and update the lesson records accordingly.

### shell
Commands require a POSIX-style shell with common Linux utilities. The brace-expansion command used for initial directory creation requires a shell supporting brace expansion, such as Bash.

### port
The lab uses 127.0.0.1:11495 to avoid interfering with a conventional local Ollama listener. The port must be unused.

### known_variability
Archive layout, model metadata, disk consumption, runtime selection, and API response fields may evolve. Consult the documentation matching the installed version when observed behavior differs.

## Learning objective

- Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs
- Install Ollama into an isolated directory without changing system-wide paths or services
- Confine Ollama model storage, temporary data, logs, and user data to the class laboratory directory
- Bind the Ollama API to a loopback address rather than exposing it to other hosts
- Pull, list, inspect, copy, invoke, and remove a model through the Ollama CLI
- Use the local HTTP API to verify server health and perform a non-streaming generation request
- Describe the resource, supply-chain, access-control, and data-handling risks associated with local model serving
- Stop the laboratory server and safely return the class directory to a clean state

## Why this matters

Install Ollama as an isolated, non-root application, run its API only on the loopback interface, and practice pulling, inspecting, copying, invoking, listing, and removing models without modifying files outside the class laboratory directory.

## Prerequisites

- A 64-bit Linux host using either x86_64 or ARM64 architecture
- A shell with tar, curl, sha256sum, find, grep, sed, and standard process-management utilities
- Write permission to /opt/lab-classroom/class94/
- Outbound HTTPS access to ollama.com and the Ollama model registry
- At least 4 GB of free disk space for the installation archive, extracted files, model data, logs, and temporary files
- At least 4 GB of system memory; additional memory may be required by larger models
- No requirement for root access because this lesson uses a portable installation

## Required reading

- Ollama Linux documentation: https://github.com/ollama/ollama/blob/main/docs/linux.md
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama model library: https://ollama.com/library
- Ollama GitHub releases: https://github.com/ollama/ollama/releases

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Draw a request-flow diagram showing the CLI, loopback API, Ollama server, manifest, shared blobs, and generated response.
Compare `ollama list` and `ollama ps` in your own words and provide one operational question answered by each command.
Write a production change plan that pins an Ollama version, validates a publisher-provided digest, limits API access, defines model storage capacity, and includes rollback criteria.
Use the official API documentation to identify the purpose of the tags, show, generate, and delete endpoints. Do not execute delete operations against any non-laboratory server.
Estimate required storage only after inspecting the published model metadata and available filesystem capacity; clearly label the result as a planning estimate rather than a benchmark.

### submission
Submit the architecture diagram, command-purpose comparison, production change plan, API endpoint summary, and storage-planning method. Do not submit model blobs or prompts containing sensitive information.

## Feynman teach-back

### prompt
Explain Ollama to a classmate without using the words artificial intelligence, container, or daemon.

### model_explanation
Ollama is a local program with a listening server and a command-line client. The server stores named descriptions of models and the large shared files those descriptions reference. A client asks the server to download a model, report its metadata, or produce text from a prompt. Installing the executable does not automatically start the server, and downloading a model does not guarantee that the computer has enough memory to load it. Binding the server to 127.0.0.1 keeps requests on the same host, although other local programs may still reach it.

### check_questions
Why can the CLI be installed correctly while `ollama list` still fails?
Why might copying a model name use far less additional disk space than downloading another independent model?
Why is a SHA-256 value calculated after a download not automatically proof that the file is genuine?
Why can a model appear in `ollama list` but not in `ollama ps`?

## Retrieval check

1. 1. What is the operational difference between installing the Ollama executable and starting `ollama serve`?
2. 2. Why does the lab set OLLAMA_MODELS to a directory beneath the class path?
3. 3. What does `ollama list` show that `ollama ps` may not show?
4. 4. Why can two model references consume less storage than two completely independent copies of their apparent model sizes?
5. 5. Does calculating SHA-256 after downloading an archive prove that the publisher created that archive? Explain.
6. 6. Why is 127.0.0.1 safer for this lesson than binding the API to every host interface?
7. 7. What should be checked when a model downloads successfully but cannot be loaded for inference?
8. 8. Why should verification avoid requiring an exact generated sentence?
9. 9. What remains after removing class94-demo if qwen2.5:0.5b still references the same blobs?

## Guided lab

### scope_rule
Every filesystem path created, changed, or deleted by the laboratory is beneath /opt/lab-classroom/class94/. Do not add a system service, change a system executable path, or reuse a pre-existing system-wide Ollama model directory.

### steps
### step
1

### title
Create the isolated directory structure and environment file

### commands
BASE=/opt/lab-classroom/class94; mkdir -p "$BASE"/{downloads,install,models,logs,run,tmp,home,xdg/cache,xdg/config,xdg/data}
BASE=/opt/lab-classroom/class94; printf '%s\n' 'export BASE=/opt/lab-classroom/class94' 'export HOME=/opt/lab-classroom/class94/home' 'export XDG_CACHE_HOME=/opt/lab-classroom/class94/xdg/cache' 'export XDG_CONFIG_HOME=/opt/lab-classroom/class94/xdg/config' 'export XDG_DATA_HOME=/opt/lab-classroom/class94/xdg/data' 'export TMPDIR=/opt/lab-classroom/class94/tmp' 'export OLLAMA_MODELS=/opt/lab-classroom/class94/models' 'export OLLAMA_HOST=127.0.0.1:11495' 'export OLLAMA_KEEP_ALIVE=0' > "$BASE/class94.env"
. /opt/lab-classroom/class94/class94.env; printf 'BASE=%s\nOLLAMA_MODELS=%s\nOLLAMA_HOST=%s\n' "$BASE" "$OLLAMA_MODELS" "$OLLAMA_HOST"

### notes
Source the environment file in each new shell used for this lab. OLLAMA_KEEP_ALIVE=0 asks the server to unload a model after a request, reducing persistent memory use at the cost of reloading it for later requests.
### step
2

### title
Select and download the architecture-specific portable archive

### commands
. /opt/lab-classroom/class94/class94.env; case "$(uname -m)" in x86_64) ARCHIVE=ollama-linux-amd64.tgz ;; aarch64|arm64) ARCHIVE=ollama-linux-arm64.tgz ;; *) printf 'Unsupported architecture: %s\n' "$(uname -m)" >&2; exit 1 ;; esac; printf '%s\n' "$ARCHIVE" > "$BASE/downloads/archive-name.txt"; curl --fail --location --proto '=https' --tlsv1.2 --output "$BASE/downloads/$ARCHIVE" "https://ollama.com/download/$ARCHIVE"
. /opt/lab-classroom/class94/class94.env; ARCHIVE=$(cat "$BASE/downloads/archive-name.txt"); sha256sum "$BASE/downloads/$ARCHIVE" | tee "$BASE/downloads/$ARCHIVE.sha256-recorded"
. /opt/lab-classroom/class94/class94.env; ARCHIVE=$(cat "$BASE/downloads/archive-name.txt"); tar -tzf "$BASE/downloads/$ARCHIVE" | sed -n '1,40p'

### notes
Review the archive listing before extraction. The recorded SHA-256 value is an audit record, not proof of publisher authenticity. A controlled deployment must compare it with an independently trusted expected value for a pinned release.
### step
3

### title
Extract and identify the Ollama executable

### commands
. /opt/lab-classroom/class94/class94.env; ARCHIVE=$(cat "$BASE/downloads/archive-name.txt"); tar -xzf "$BASE/downloads/$ARCHIVE" -C "$BASE/install"
. /opt/lab-classroom/class94/class94.env; test -x "$BASE/install/bin/ollama"
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" --version | tee "$BASE/install/version.txt"

### notes
A successful version command confirms that the extracted executable can start. It does not confirm that the server is running or that a model can be loaded.
### step
4

### title
Start the isolated loopback server

### commands
. /opt/lab-classroom/class94/class94.env; if test -s "$BASE/run/ollama.pid" && kill -0 "$(cat "$BASE/run/ollama.pid")" 2>/dev/null; then printf 'A class94 Ollama process is already running with PID %s\n' "$(cat "$BASE/run/ollama.pid")"; exit 1; fi; nohup "$BASE/install/bin/ollama" serve > "$BASE/logs/ollama.log" 2>&1 & printf '%s\n' "$!" > "$BASE/run/ollama.pid"
. /opt/lab-classroom/class94/class94.env; i=0; until curl --silent --show-error --fail "http://$OLLAMA_HOST/api/tags" > "$BASE/run/tags-initial.json"; do i=$((i+1)); if test "$i" -ge 30; then printf 'Server did not become ready; inspect %s\n' "$BASE/logs/ollama.log" >&2; exit 1; fi; sleep 1; done
. /opt/lab-classroom/class94/class94.env; cat "$BASE/run/tags-initial.json"; printf '\n'; tail -n 20 "$BASE/logs/ollama.log"

### notes
The readiness loop waits up to approximately 30 seconds. It queries the tags endpoint rather than assuming that creation of a process means the API is ready.
### step
5

### title
Pull and inspect a small model

### commands
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" pull qwen2.5:0.5b
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" list | tee "$BASE/run/model-list.txt"
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" show qwen2.5:0.5b | tee "$BASE/run/model-show.txt"
. /opt/lab-classroom/class94/class94.env; du -sh "$BASE/models" | tee "$BASE/run/model-store-size.txt"

### notes
The download size and disk usage are properties of the current published artifact and local filesystem. They are observations, not performance benchmarks.
### step
6

### title
Generate through the HTTP API

### commands
. /opt/lab-classroom/class94/class94.env; curl --silent --show-error --fail --header 'Content-Type: application/json' --data '{"model":"qwen2.5:0.5b","prompt":"In one short sentence, explain what a loopback address is.","stream":false}' "http://$OLLAMA_HOST/api/generate" | tee "$BASE/run/generation.json"
. /opt/lab-classroom/class94/class94.env; grep -q '"done":true' "$BASE/run/generation.json"
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" ps | tee "$BASE/run/loaded-models.txt"

### notes
Generated wording is nondeterministic and must not be compared with a fixed sentence. Verification checks the protocol-level completion marker. Because OLLAMA_KEEP_ALIVE is zero, the model may already be absent from `ollama ps`.
### step
7

### title
Practice model reference management

### commands
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" cp qwen2.5:0.5b class94-demo
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" list | tee "$BASE/run/model-list-after-copy.txt"
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" rm class94-demo
. /opt/lab-classroom/class94/class94.env; "$BASE/install/bin/ollama" list | tee "$BASE/run/model-list-after-remove.txt"

### notes
Copying creates another model reference. Removing class94-demo must not remove qwen2.5:0.5b, because the original model reference remains.
### step
8

### title
Stop the laboratory server

### commands
. /opt/lab-classroom/class94/class94.env; test -s "$BASE/run/ollama.pid"; PID=$(cat "$BASE/run/ollama.pid"); kill "$PID"; i=0; while kill -0 "$PID" 2>/dev/null; do i=$((i+1)); if test "$i" -ge 20; then printf 'Process %s did not stop after the termination request\n' "$PID" >&2; exit 1; fi; sleep 1; done
. /opt/lab-classroom/class94/class94.env; printf 'stopped\n' > "$BASE/run/server-state.txt"
. /opt/lab-classroom/class94/class94.env; if curl --silent --max-time 2 "http://$OLLAMA_HOST/api/tags" > "$BASE/run/unexpected-response.json" 2> "$BASE/run/post-stop-curl-error.txt"; then printf 'Unexpected API response after stop\n' >&2; exit 1; else printf 'API is no longer reachable at %s\n' "$OLLAMA_HOST"; fi

### notes
The PID is read from the laboratory PID file. Confirm that it belongs to the expected class process before issuing the stop command if the lab was interrupted or the host was rebooted.

## Expected results

- The portable Ollama executable is present beneath /opt/lab-classroom/class94/install/bin/ and reports a version.
- While the server is running, the tags endpoint at 127.0.0.1:11495 returns valid JSON.
- The model store beneath /opt/lab-classroom/class94/models/ contains the manifest and blobs required by qwen2.5:0.5b.
- The `ollama list` output includes qwen2.5:0.5b after the pull.
- The generation endpoint returns a JSON response containing generated text and a true completion marker.
- The temporary class94-demo model reference appears after the copy and disappears after its removal.
- The original qwen2.5:0.5b reference remains after class94-demo is removed.
- After the stop step, the saved server PID is no longer running and the laboratory API is no longer reachable.

## Verification checkpoints

- [ ] Run `. /opt/lab-classroom/class94/class94.env; test -x "$BASE/install/bin/ollama"` and confirm that the command exits successfully.
- [ ] Run `. /opt/lab-classroom/class94/class94.env; cat "$BASE/install/version.txt"` and confirm that it contains the Ollama version reported during the lab.
- [ ] Before stopping the server, run `. /opt/lab-classroom/class94/class94.env; curl --fail "http://$OLLAMA_HOST/api/tags"` and confirm that JSON is returned.
- [ ] Run `. /opt/lab-classroom/class94/class94.env; grep -q 'qwen2.5:0.5b' "$BASE/run/model-list-after-remove.txt"` and confirm a zero exit status.
- [ ] Run `. /opt/lab-classroom/class94/class94.env; if grep -q 'class94-demo' "$BASE/run/model-list-after-remove.txt"; then exit 1; else printf 'Copied reference was removed\n'; fi` and confirm the success message.
- [ ] Run `. /opt/lab-classroom/class94/class94.env; grep -q '"done":true' "$BASE/run/generation.json"` and confirm a zero exit status.
- [ ] After stopping the server, run `. /opt/lab-classroom/class94/class94.env; PID=$(cat "$BASE/run/ollama.pid"); if kill -0 "$PID" 2>/dev/null; then printf 'Still running\n'; exit 1; else printf 'Stopped\n'; fi` and confirm that Stopped is printed.
- [ ] Run `find /opt/lab-classroom/class94 -xdev -maxdepth 3 -print | sed -n '1,120p'` and review that all lesson-created files are confined beneath the class directory.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The download command reports an unsupported architecture. | The host is not x86_64, aarch64, or arm64, or the architecture name differs from the supported cases. | Run `uname -m`, consult the current Ollama release documentation, and use a supported host or an approved archive matching the host architecture. Do not extract an archive built for a different processor. |
| The archive download returns an HTTP or TLS error. | Outbound HTTPS is unavailable, a proxy is required, certificate trust is broken, or the official download path has changed. | Validate DNS, system time, certificate trust, and approved proxy settings. Confirm the current Linux download URL in the official documentation before retrying. |
| The extracted ollama executable cannot be found. | The archive layout changed, extraction failed, or the wrong file was downloaded. | Inspect the saved archive with `tar -tzf` and review the download response. Do not guess a new executable path without confirming the official archive layout. |
| The version command fails because a shared library cannot be loaded. | The archive was only partially extracted, supporting files were moved away from the executable, or the host is incompatible with the current package. | Confirm that the complete archive was extracted beneath the install directory and review the current Ollama Linux compatibility requirements. |
| The server log reports that 127.0.0.1:11495 is already in use. | Another process is listening on the selected port or an earlier class process remains active. | Inspect the PID file and local listener ownership. Stop only a verified class94 process, or choose another unused loopback port and update OLLAMA_HOST in the class environment file before restarting. |
| The CLI tries to connect to the common default port instead of 127.0.0.1:11495. | The class environment file was not sourced in the current shell. | Run `. /opt/lab-classroom/class94/class94.env`, verify `printf '%s\n' "$OLLAMA_HOST"`, and retry the CLI command from that shell. |
| The model pull fails partway through. | The connection was interrupted, the model registry is unavailable, or the class directory lacks sufficient free space. | Check available storage and the server log, retain the confined model directory, and retry the pull. Ollama may reuse already downloaded content-addressed data. |
| Generation fails with an out-of-memory or model-load error. | The model and runtime require more available memory than the host can provide, or other workloads are consuming memory. | Stop unrelated workloads when operationally safe, verify that the intended small model tag was used, and choose an approved smaller or more heavily quantized model if necessary. |
| GPU acceleration is not used. | The host lacks a supported accelerator, compatible drivers are unavailable, device access is restricted, or the packaged runtime cannot use the installed device. | Review the server log and current Ollama hardware documentation. CPU execution is acceptable for this lesson; do not alter host drivers as part of the class. |
| The generation response does not contain the exact sentence expected by the student. | Language-model output is nondeterministic and the prompt does not define a guaranteed literal response. | Verify the JSON structure, the requested model name, and the true completion marker instead of comparing generated prose word for word. |
| The stop command reports that the PID does not exist. | The server exited earlier, the process was already stopped, or the PID file is stale. | Review the server log and confirm that no process is listening on 127.0.0.1:11495. Treat a stale PID file as state to inspect, not as authority to signal an unrelated reused PID. |

## Security considerations

### principles
Use a non-root portable installation for the laboratory.
Bind the native API to 127.0.0.1 rather than to all interfaces.
Assume the native local API does not provide sufficient per-user authentication or authorization for untrusted access.
Keep models, logs, temporary files, configuration, and home data inside the class directory.
Pin approved versions and verify publisher digests or signatures through a trusted process in production.
Treat models and model definitions as executable-adjacent supply-chain inputs that can influence resource use and application behavior.
Do not place secrets, credentials, private keys, regulated records, or confidential documents in prompts used for practice.
Apply storage quotas, request limits, monitoring, and access controls before offering model inference to multiple users.

### data_handling
Prompts, generated text, model metadata, and logs may disclose sensitive information. This lab uses a generic prompt and stores its response beneath the class directory. Review retention requirements before using real organizational data.

### network_exposure
The class listener is limited to 127.0.0.1:11495. Local processes may still reach it, so loopback binding reduces remote exposure but does not establish isolation from other users or compromised software on the same host.

### supply_chain
HTTPS protects the transport session but does not replace version pinning and independent digest or signature verification. The lab-generated SHA-256 record supports later comparison but is not, by itself, a trusted expected value.

### resource_abuse
Model pulls can consume substantial disk space, while inference can consume processor time, accelerator capacity, memory, and power. Monitor capacity and avoid unattended use of arbitrary model names.

## Rollback

### preserve_evidence
Stop the server using the verified PID from /opt/lab-classroom/class94/run/ollama.pid.
Retain /opt/lab-classroom/class94/logs/ollama.log, install/version.txt, and downloads/*.sha256-recorded if troubleshooting or audit evidence is required.
If evidence must be preserved, leave the class directory intact and do not run the destructive cleanup command.

### full_cleanup
Confirm that the class server is stopped and that no required evidence remains only in the class directory.
Review the cleanup target with `printf '%s\n' /opt/lab-classroom/class94` and `find /opt/lab-classroom/class94 -xdev -maxdepth 2 -print`.
Run `find /opt/lab-classroom/class94 -xdev -mindepth 1 -delete` only after confirming the exact target. This removes the portable installation, model data, logs, downloads, and all other class artifacts while retaining the empty class94 directory.

### post_rollback_check
Run `find /opt/lab-classroom/class94 -xdev -mindepth 1 -print -quit` and confirm that it produces no output.

## Video narration notes

Welcome to Class 94, Ollama Installation and Model Management. In this lesson we will install Ollama without root access and keep every laboratory file beneath /opt/lab-classroom/class94. We begin by creating separate directories for the executable, downloads, models, logs, runtime state, temporary files, and confined user data. The environment file redirects Ollama's model store and the common user-data locations into that tree. It also selects 127.0.0.1 on port 11495 so the class server does not intentionally listen for remote connections.

Next, we detect whether the Linux host is x86_64 or ARM64 and download the corresponding official archive over HTTPS. We calculate and record SHA-256, but remember the important limitation: a digest calculated from the file we just downloaded is not an independent statement of authenticity. In production, pin a reviewed release and compare it with a trusted publisher digest or signature before executing it. We inspect the archive listing, extract it into the portable install directory, and run the version command.

The server is then started in the background with its output written to the class log. A readiness loop calls the tags endpoint and proves that the API, not merely the process, is ready. The CLI and server are separate roles. The executable can be present even when no server is listening, which is why connection failures should not automatically be diagnosed as installation failures.

We pull qwen2.5:0.5b, list the local model references, inspect model metadata, and observe the model-store disk usage. No speed or resource benchmark is implied. Hardware, memory, quantization, context, software versions, and prompt content all affect performance. We then submit a non-streaming request to the generate endpoint. Since generated wording can vary, validation checks the JSON completion marker rather than comparing the answer with an exact sentence.

Finally, we copy the original model reference to class94-demo, confirm that both references exist, and remove only the copied reference. Content-addressed blobs can be shared, so removing one model name does not delete layers still needed by another model. We stop the server using the laboratory PID and confirm that the API is no longer reachable. The rollback procedure can preserve logs and provenance records or, after explicit review, delete all contents beneath the class directory. At no point should this lesson modify a system service, a system installation directory, or a normal user model store.

## References

- Ollama project repository: https://github.com/ollama/ollama
- Ollama Linux installation documentation: https://github.com/ollama/ollama/blob/main/docs/linux.md
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama model library: https://ollama.com/library
- Ollama qwen2.5 library page: https://ollama.com/library/qwen2.5
- Ollama release history: https://github.com/ollama/ollama/releases
- NIST Secure Software Development Framework: https://csrc.nist.gov/Projects/ssdf
- OWASP Machine Learning Security Top Ten: https://owasp.org/www-project-machine-learning-security-top-10/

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
