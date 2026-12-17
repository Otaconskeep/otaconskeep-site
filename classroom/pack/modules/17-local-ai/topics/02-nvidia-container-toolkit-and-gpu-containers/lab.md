# Lab: NVIDIA Container Toolkit and GPU Containers

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image

## Before you start

- A Linux host with an NVIDIA GPU and a compatible NVIDIA driver, or access to such a host for observation
- Basic Docker, Docker Compose, YAML, and Linux command-line knowledge
- Permission to read Docker daemon information and NVIDIA device information
- Docker Engine access through an authorized local account
- Understanding that this lab validates configuration but does not pull images or start containers

## Guided lab

### scope
All files created by this lab are confined to /opt/lab-classroom/class93/. The lab performs read-only queries against Docker, the host NVIDIA driver, and NVIDIA Container Toolkit. It does not install packages, edit daemon files, generate CDI specifications, pull images, start containers, or change runtime configuration.

### steps
Create the laboratory directory with: install -d -m 0750 /opt/lab-classroom/class93
Create /opt/lab-classroom/class93/inspect.sh with the supplied script content, then make only that script executable with: chmod 0750 /opt/lab-classroom/class93/inspect.sh
Run the inspection with: /opt/lab-classroom/class93/inspect.sh
Review /opt/lab-classroom/class93/summary.txt first. A status of UNAVAILABLE records an absent command or inaccessible service rather than changing the host.
Review docker-runtimes.json and docker-default-runtime.txt. An nvidia entry may be present on runtime-integrated systems, but its absence does not alone disprove a CDI-based workflow.
Review cdi-list.txt and cdi-list.exit. A zero exit status means the listing command completed, not that a GPU workload has been executed.
Review compose-config.exit and compose-validation.txt together. Do not treat compose-rendered.yaml as successful validation unless the exit status is zero and the rendered gpu-check service block is non-empty.
Do not run the illustrated service during this class. The default nvidia/cuda tag is a mutable, non-executed syntax example. For controlled execution outside this lab, set GPU_IMAGE to an approved full repository digest reference in the form repository@sha256 followed by the verified 64-character hexadecimal digest returned by the trusted registry or local image inspection.

### inspect_script
#!/bin/sh
set +e
LAB=/opt/lab-classroom/class93
umask 027

printf 'Class 93 read-only inspection\n' > "$LAB/summary.txt"

if command -v docker >/dev/null 2>&1; then
  docker --version > "$LAB/docker-version.txt" 2>&1
  printf '%s\n' "$?" > "$LAB/docker-version.exit"
  docker info --format '{{json .Runtimes}}' > "$LAB/docker-runtimes.json" 2> "$LAB/docker-runtimes.err"
  printf '%s\n' "$?" > "$LAB/docker-runtimes.exit"
  docker info --format '{{.DefaultRuntime}}' > "$LAB/docker-default-runtime.txt" 2> "$LAB/docker-default-runtime.err"
  printf '%s\n' "$?" > "$LAB/docker-default-runtime.exit"
else
  printf 'UNAVAILABLE\n' > "$LAB/docker-version.txt"
  printf '127\n' > "$LAB/docker-version.exit"
  printf 'UNAVAILABLE\n' > "$LAB/docker-runtimes.json"
  printf '127\n' > "$LAB/docker-runtimes.exit"
  : > "$LAB/docker-runtimes.err"
  printf 'UNAVAILABLE\n' > "$LAB/docker-default-runtime.txt"
  printf '127\n' > "$LAB/docker-default-runtime.exit"
  : > "$LAB/docker-default-runtime.err"
fi

if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi > "$LAB/host-nvidia-smi.txt" 2>&1
  printf '%s\n' "$?" > "$LAB/host-nvidia-smi.exit"
else
  printf 'UNAVAILABLE\n' > "$LAB/host-nvidia-smi.txt"
  printf '127\n' > "$LAB/host-nvidia-smi.exit"
fi

if command -v nvidia-ctk >/dev/null 2>&1; then
  nvidia-ctk --version > "$LAB/nvidia-ctk-version.txt" 2>&1
  printf '%s\n' "$?" > "$LAB/nvidia-ctk-version.exit"
  nvidia-ctk cdi list > "$LAB/cdi-list.txt" 2>&1
  printf '%s\n' "$?" > "$LAB/cdi-list.exit"
else
  printf 'UNAVAILABLE\n' > "$LAB/nvidia-ctk-version.txt"
  printf '127\n' > "$LAB/nvidia-ctk-version.exit"
  printf 'UNAVAILABLE\n' > "$LAB/cdi-list.txt"
  printf '127\n' > "$LAB/cdi-list.exit"
fi

cat > "$LAB/compose.yaml" <<'YAML'
name: class93-inspection
x-image-policy:
  status: non-executed-illustration
  production-requirement: Set GPU_IMAGE to an approved repository@sha256 digest reference before any controlled execution.
services:
  gpu-check:
    image: "${GPU_IMAGE:-nvidia/cuda:12.6.3-base-ubuntu24.04}"
    command: ["nvidia-smi"]
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
YAML

if command -v docker >/dev/null 2>&1 && docker compose version > "$LAB/compose-version.txt" 2>&1; then
  docker compose -f "$LAB/compose.yaml" config > "$LAB/compose-rendered.yaml" 2> "$LAB/compose-errors.txt"
  compose_status=$?
  printf '%s\n' "$compose_status" > "$LAB/compose-config.exit"
  if [ "$compose_status" -eq 0 ] && grep -Eq '^  gpu-check:' "$LAB/compose-rendered.yaml" && grep -Eq '^    image:' "$LAB/compose-rendered.yaml"; then
    printf 'VALIDATED: zero exit status and non-empty rendered gpu-check service block found.\n' > "$LAB/compose-validation.txt"
  else
    printf 'NOT_VALIDATED: inspect compose-config.exit, compose-errors.txt, and compose-rendered.yaml.\n' > "$LAB/compose-validation.txt"
  fi
else
  printf 'UNAVAILABLE\n' > "$LAB/compose-version.txt"
  printf '127\n' > "$LAB/compose-config.exit"
  : > "$LAB/compose-rendered.yaml"
  printf 'Docker Compose unavailable or inaccessible.\n' > "$LAB/compose-errors.txt"
  printf 'NOT_VALIDATED: Docker Compose unavailable or inaccessible.\n' > "$LAB/compose-validation.txt"
fi

printf 'Inspection complete; no container was pulled or started.\n' >> "$LAB/summary.txt"


### production_digest_workflow
Resolve the approved NVIDIA CUDA image through the organization's trusted registry process.
Inspect registry or local image metadata and capture the exact RepoDigest rather than copying an unverified web value.
Verify signature, provenance, platform, and policy approval for that digest.
Set GPU_IMAGE to the complete repository@sha256 digest reference.
Render and review the Compose configuration before any separately authorized execution.

### prohibited_actions
Do not invoke nvidia-ctk runtime configure.
Do not invoke nvidia-ctk cdi generate.
Do not edit Docker daemon configuration.
Do not install, remove, or upgrade NVIDIA drivers or toolkit packages.
Do not pull or run the illustrative CUDA image as part of this lab.

## Expected results

- The directory /opt/lab-classroom/class93 contains inspection output and no class files exist outside that directory.
- summary.txt states that the inspection completed without pulling or starting a container.
- On a host with Docker access, docker-runtimes.json contains Docker's configured runtime map and docker-default-runtime.txt identifies the default runtime.
- On a host with nvidia-ctk, cdi-list.txt records visible CDI devices or a diagnostic, while cdi-list.exit records the actual command exit status.
- On a host with a working NVIDIA driver, host-nvidia-smi.txt reports the detected GPU and driver information.
- compose.yaml identifies the CUDA tag as a non-executed illustration and states that controlled execution requires GPU_IMAGE to be a verified repository digest reference.
- A successful Compose syntax validation produces compose-config.exit containing 0, a non-empty compose-rendered.yaml containing the gpu-check service and image field, and compose-validation.txt beginning with VALIDATED.
- Missing software, inaccessible Docker service, absent GPU hardware, or unavailable CDI data is recorded as an observation rather than repaired by the lab.

## Verification

- [ ] Run test -d /opt/lab-classroom/class93 && printf 'lab directory present\n' to confirm that the laboratory directory exists.
- [ ] Run cat /opt/lab-classroom/class93/summary.txt and confirm it says that no container was pulled or started.
- [ ] Run cat /opt/lab-classroom/class93/compose-config.exit and require an exact value of 0 before claiming Compose validation succeeded.
- [ ] Run test -s /opt/lab-classroom/class93/compose-rendered.yaml && grep -Eq '^  gpu-check:' /opt/lab-classroom/class93/compose-rendered.yaml && grep -Eq '^    image:' /opt/lab-classroom/class93/compose-rendered.yaml to require a non-empty rendered service block.
- [ ] Run grep -F 'VALIDATED:' /opt/lab-classroom/class93/compose-validation.txt only after confirming both the zero exit status and rendered service checks.
- [ ] Run cat /opt/lab-classroom/class93/docker-runtimes.exit followed by cat /opt/lab-classroom/class93/docker-runtimes.json to correlate Docker runtime output with its exit status.
- [ ] Run cat /opt/lab-classroom/class93/cdi-list.exit followed by cat /opt/lab-classroom/class93/cdi-list.txt to correlate CDI output with its exit status.
- [ ] Run cat /opt/lab-classroom/class93/host-nvidia-smi.exit followed by cat /opt/lab-classroom/class93/host-nvidia-smi.txt to distinguish successful driver discovery from a missing command or driver error.
- [ ] Run find /opt/lab-classroom/class93 -xdev -maxdepth 1 -type f -printf '%f\n' | sort to inventory the files produced by the lab.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| nvidia-smi is unavailable on the host. | The NVIDIA driver utilities are not installed, the host has no supported NVIDIA GPU, or the command is not in the current executable search path. | Stop the lab at observation. Have the host administrator verify hardware support and the driver installation through the platform's approved maintenance process. |
| nvidia-smi reports that it cannot communicate with the NVIDIA driver. | The kernel module is not loaded, the driver installation is inconsistent, the GPU is unavailable to the host, or a host reboot is pending. | Do not attempt a container-side repair. Escalate host driver diagnosis and review kernel and driver state under an approved host maintenance procedure. |
| Docker commands report permission denied. | The current account is not authorized to access the Docker daemon socket. | Use an account explicitly authorized by the administrator. Do not broaden socket permissions because Docker daemon access is effectively privileged. |
| docker-runtimes.json does not contain an nvidia runtime. | NVIDIA runtime integration is not configured, Docker is inaccessible, or the host is designed to use CDI instead of a named NVIDIA runtime. | Correlate the runtime exit status with cdi-list.txt and the platform design. Do not modify daemon configuration during this lab. |
| nvidia-ctk is unavailable. | NVIDIA Container Toolkit is not installed or its binary is not in the current executable search path. | Record the result. Installation belongs to a separately approved host change using NVIDIA's current repository instructions. |
| nvidia-ctk cdi list returns no devices or a nonzero status. | No CDI specification exists, specifications are stale or inaccessible, the installed toolkit lacks the required support, or the host driver cannot discover a GPU. | Review cdi-list.txt, toolkit version, host driver status, and the documented CDI locations. CDI generation is intentionally outside this read-only lab. |
| compose-rendered.yaml exists but compose-config.exit is nonzero. | Shell redirection created the file before Docker Compose failed, so file existence alone is misleading. | Treat validation as failed. Read compose-errors.txt, correct only the class-local Compose document if appropriate, rerun inspect.sh, and require both a zero exit status and a non-empty rendered gpu-check service block. |
| Compose rejects the GPU reservation. | The installed Docker Compose version does not support the syntax, the YAML was altered, or the required gpu capability is missing. | Compare compose.yaml with current Docker Compose GPU documentation and inspect compose-version.txt. Do not change the Docker daemon as part of this lab. |
| A separately authorized GPU container later reports that no NVIDIA driver is found. | The GPU request was not passed through the runtime, CDI selection failed, permissions blocked device access, or host driver components were not injected. | Verify host nvidia-smi first, then inspect the effective container device request, Docker runtime or CDI path, toolkit diagnostics, and daemon logs. |
| A CUDA application reports an insufficient driver or unsupported combination. | The image's CUDA user-space requirements are newer than the supported capability of the installed host driver. | Use NVIDIA's compatibility documentation to select an approved image and host driver combination. Prefer planned driver upgrades or a compatible application image over ad hoc library replacement. |

## Security

### principles
Treat Docker daemon access as privileged access.
Request only the GPUs and driver capabilities needed by the workload.
Do not expose every GPU by default on multi-user systems.
Keep the container unprivileged and avoid unnecessary host mounts, host namespaces, and added Linux capabilities.
Pin production images by verified repository digest and validate signatures or provenance according to organizational policy.
Scan both application dependencies and container operating-system packages, while separately maintaining the host driver and toolkit.
Protect Docker configuration and CDI specification directories from unauthorized modification.
Remember that GPU isolation relies on the shared host kernel driver and is not equivalent to a separate physical security boundary.
Do not infer image contents from nvidia-smi appearing inside a running GPU container; toolkit injection commonly supplies that utility and host driver libraries.
Record toolkit, driver, engine, Compose, image digest, and application versions for repeatable incident analysis.

### image_policy
The nvidia/cuda:12.6.3-base-ubuntu24.04 tag in compose.yaml is a mutable, non-executed illustration used only for local Compose rendering. Any authorized execution should replace GPU_IMAGE with a trusted full repository@sha256 digest reference obtained and verified through the approved registry workflow.

### secrets
GPU access normally requires no registry credential inside the workload. Registry credentials must remain in approved credential stores and must not be written beneath the class directory.

## Rollback

### scope
Rollback removes only /opt/lab-classroom/class93 and does not alter Docker, NVIDIA drivers, NVIDIA Container Toolkit, CDI specifications, images, or running containers.

### sequence
Inventory the target before deletion with: find /opt/lab-classroom/class93 -xdev -maxdepth 2 -printf '%y %p\n'
Confirm that the exact target is /opt/lab-classroom/class93 and that it contains only disposable class output.
Remove the class directory with the scoped Python command documented in dangerous_commands.
Confirm removal with: test ! -e /opt/lab-classroom/class93 && printf 'class93 rollback complete\n'

### recovery_note
The inspection files are disposable observations. If they are needed for audit or troubleshooting, copy them to an approved evidence location before rollback.
