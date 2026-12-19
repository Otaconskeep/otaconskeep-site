# Lab: Ollama Installation and Model Management

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** medium
**Objective:** Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs

## Before you start

- A 64-bit Linux host using either x86_64 or ARM64 architecture
- A shell with tar, curl, sha256sum, find, grep, sed, and standard process-management utilities
- Write permission to /opt/lab-classroom/class94/
- Outbound HTTPS access to ollama.com and the Ollama model registry
- At least 4 GB of free disk space for the installation archive, extracted files, model data, logs, and temporary files
- At least 4 GB of system memory; additional memory may be required by larger models
- No requirement for root access because this lesson uses a portable installation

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

## Verification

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

## Security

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
