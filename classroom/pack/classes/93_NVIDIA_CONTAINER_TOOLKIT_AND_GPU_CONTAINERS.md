# Class 93: NVIDIA Container Toolkit and GPU Containers

**Learning objective:** Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image; Explain why GPU containers depend on a compatible host driver even when CUDA user-space components are present in the image; Use nvidia-ctk and Docker commands for read-only inspection of CDI devices and configured runtimes; Recognize Docker Compose GPU reservation syntax and the purpose of the gpu capability; Validate a Compose document while recording both its exit status and rendered service content; Explain why production container images should be selected by immutable digest rather than only by a mutable tag; Identify common causes of GPU discovery, permission, runtime, CDI, and driver compatibility failures
**Bloom level:** Understand / Apply
**Track:** Containers and GPU Infrastructure · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Explain how the NVIDIA Container Toolkit connects host NVIDIA drivers to containers, distinguish Docker runtime integration from CDI device injection, and safely inspect an existing installation without changing packages, daemon configuration, runtime configuration, or GPU state.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### host_operating_system
Linux hosts supported by the installed NVIDIA driver, Docker Engine, and NVIDIA Container Toolkit

### container_engine
Docker Engine with the Docker Compose plugin; exact supported versions should be confirmed against current NVIDIA and Docker documentation

### gpu
NVIDIA GPU supported by the installed host driver

### toolkit
NVIDIA Container Toolkit releases that provide nvidia-ctk; CDI behavior and command output can vary by release

### compose_note
The deploy.resources.reservations.devices GPU syntax requires a Docker Compose implementation that supports GPU reservations.

### rootless_note
Rootless Docker and user-namespace configurations can require additional supported setup and are not configured by this lesson.

### platform_note
The selected image digest must match the host architecture and the intended CUDA and operating-system platform.

## Learning objective

- Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image
- Explain why GPU containers depend on a compatible host driver even when CUDA user-space components are present in the image
- Use nvidia-ctk and Docker commands for read-only inspection of CDI devices and configured runtimes
- Recognize Docker Compose GPU reservation syntax and the purpose of the gpu capability
- Validate a Compose document while recording both its exit status and rendered service content
- Explain why production container images should be selected by immutable digest rather than only by a mutable tag
- Identify common causes of GPU discovery, permission, runtime, CDI, and driver compatibility failures

## Why this matters

Explain how the NVIDIA Container Toolkit connects host NVIDIA drivers to containers, distinguish Docker runtime integration from CDI device injection, and safely inspect an existing installation without changing packages, daemon configuration, runtime configuration, or GPU state.

## Prerequisites

- A Linux host with an NVIDIA GPU and a compatible NVIDIA driver, or access to such a host for observation
- Basic Docker, Docker Compose, YAML, and Linux command-line knowledge
- Permission to read Docker daemon information and NVIDIA device information
- Docker Engine access through an authorized local account
- Understanding that this lab validates configuration but does not pull images or start containers

## Required reading

- NVIDIA Container Toolkit installation guide, especially the prerequisites and Docker configuration sections
- NVIDIA Container Toolkit CDI support documentation
- Docker documentation for running containers with GPU access
- Docker Compose documentation for GPU resource reservations

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| NVIDIA kernel driver | The host-resident kernel modules that control the physical NVIDIA GPU. Containers share the host kernel and do not carry or load their own independent NVIDIA kernel driver. |
| NVIDIA Container Toolkit | NVIDIA's container integration components that make selected GPU devices, driver libraries, utilities, and related environment settings available to a container runtime. |
| libnvidia-container | The NVIDIA library and supporting utilities used to discover host driver components and prepare a container so it can use requested NVIDIA devices. |
| nvidia-ctk | An NVIDIA Container Toolkit command-line utility used for tasks such as runtime configuration management, diagnostics, and CDI specification handling. |
| OCI runtime | A runtime implementing the Open Container Initiative runtime specification, such as runc. NVIDIA integration can modify or augment the OCI container specification before the workload starts. |
| CDI | Container Device Interface, a vendor-neutral specification for describing devices and the edits required to inject them into a container. |
| CUDA user-space libraries | Libraries and tools used by CUDA applications. Some may be supplied by the image, while driver-facing libraries required for the selected GPU are normally exposed from the compatible host driver stack. |
| image digest | An immutable content identifier such as a repository reference followed by @sha256 and a 64-character hexadecimal digest. |
| GPU capability | The Compose device reservation capability used to request GPU resources. It is distinct from Linux process capabilities. |

## Instruction

A GPU container does not emulate a GPU and does not include a private kernel. It uses the host kernel, the host NVIDIA kernel driver, and selected host driver components exposed through NVIDIA's container integration. The application image can contain a CUDA runtime, application libraries, and application code, but its CUDA requirements must remain compatible with the installed host driver. NVIDIA Container Toolkit participates between the container engine and the low-level OCI execution path. It discovers requested GPUs and arranges device nodes, driver libraries, utilities, mounts, and environment information needed by the workload. Modern deployments can also use CDI, where qualified device names such as NVIDIA GPU device identifiers refer to a generated device specification that describes the required OCI edits.

Seeing nvidia-smi inside a GPU container is not proof that the image contains an NVIDIA kernel driver. The kernel driver remains on the host. In normal NVIDIA Container Toolkit operation, nvidia-smi and relevant host driver libraries visible inside the container are injected or mounted from the host driver installation when the requested capabilities permit them. The same image can therefore behave differently on hosts with different driver versions, toolkit versions, GPU models, permissions, and runtime configuration.

Docker integration may expose an NVIDIA runtime in Docker's runtime map, while some current workflows use CDI device references instead of selecting a special runtime by name. These mechanisms are related but not identical. The nvidia-ctk utility can configure integrations, but configuration-changing subcommands are intentionally excluded from this lab. The lab only records versions, Docker runtime fields, host GPU status, and the result of nvidia-ctk cdi list. It also renders, but never executes, a Compose illustration. A successful docker compose config operation proves only that Compose accepted and rendered the document; it does not prove that a GPU, driver, image, runtime, CDI specification, or CUDA application will work. Validation must include the command's zero exit status and a non-empty rendered gpu-check service block because shell redirection can create an empty output file even when the Compose command fails.

Container image tags are mutable references. The illustrative NVIDIA CUDA tag in this lab is deliberately not pulled or run. Production automation should resolve an approved image through a trusted registry, record its repository digest, and pass the full repository@sha256 digest reference as GPU_IMAGE. Digest pinning controls image identity, but it does not remove the need for signature or provenance verification, vulnerability review, least privilege, compatible host drivers, and controlled upgrades.

## Architecture

### data_path
A user or orchestrator submits a container specification containing a GPU request.
Docker and Compose translate the request into runtime or device-selection information.
NVIDIA runtime integration or CDI applies the required OCI specification edits.
The container receives only the selected GPU device nodes and required host driver-facing components.
The application calls CUDA or another GPU API from user space.
Calls cross into the host NVIDIA kernel driver, which controls the physical GPU.

### component_roles
### host_driver
Owns the physical device and supplies kernel modules plus compatible driver-facing user-space components.

### container_image
Supplies the application and its selected CUDA or framework user-space stack; it does not supply an independent kernel driver.

### docker_engine
Creates and manages the container and passes device or runtime requests into the OCI execution path.

### nvidia_container_toolkit
Discovers NVIDIA resources and prepares device, library, utility, mount, and environment injection.

### cdi
Represents device injection through qualified device names and declarative device specifications.

### compose
Expresses the service and GPU reservation but does not by itself establish driver compatibility.

### trust_boundaries
Access to the Docker daemon is security-sensitive and can effectively grant host-level control.
GPU device access crosses the container isolation boundary into a shared host kernel driver.
A registry tag is not a stable trust identity; an approved digest and provenance evidence are stronger controls.
Generated CDI specifications and Docker daemon configuration must be treated as privileged host configuration.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Using only copies stored under /opt/lab-classroom/class93/, write a short comparison of named NVIDIA runtime integration and CDI-based device injection. Cite the observed docker-runtimes.json, docker-default-runtime.txt, cdi-list.txt, and their exit-status files. Then propose a production checklist covering host driver compatibility, toolkit version, exact image digest, provenance, least-privilege GPU selection, validation, monitoring, and rollback.

### constraints
Do not start a container.
Do not pull an image.
Do not generate or edit a host CDI specification.
Do not modify Docker daemon or runtime configuration.
Store all homework output only under /opt/lab-classroom/class93/.

### deliverable
/opt/lab-classroom/class93/homework.txt

## Feynman teach-back

Explain the system as if the GPU were a workshop machine shared through a controlled doorway. The host NVIDIA driver is the trained operator permanently attached to the machine. The container image is a toolbox containing the application and many of its user-space tools. NVIDIA Container Toolkit is the attendant who opens access to the requested machine and places the correct host-side controls and instruments within reach. CDI is a standardized equipment card describing which machine and attachments should be presented. Finding nvidia-smi in the toolbox after entry does not prove it was packed into the original toolbox; the attendant may have supplied it from the host. Likewise, the toolbox cannot bring its own operator for the host kernel. If the application tools require a newer operator than the host provides, the job fails even though the container starts.

## Retrieval check

1. Where does the NVIDIA kernel driver used by a GPU container run?
2. Why does seeing nvidia-smi inside a container not prove that the image contains nvidia-smi or an NVIDIA kernel driver?
3. What role does NVIDIA Container Toolkit play between a container request and the host GPU?
4. What is CDI, and how does it differ conceptually from selecting a named NVIDIA runtime?
5. Why is the existence of compose-rendered.yaml insufficient evidence that docker compose config succeeded?
6. What two conditions does this lesson require before declaring the Compose rendering validated?
7. Why should a production GPU image use a repository digest rather than only a tag?
8. Does a successful docker compose config operation prove that CUDA will work on the host?
9. What should be checked first when a GPU container cannot communicate with the NVIDIA driver?
10. Why is unrestricted access to the Docker daemon a security concern?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Begin with the host boundary: the physical GPU and NVIDIA kernel driver belong to the host, not to the container image. Follow a container request from Compose through Docker and into either NVIDIA runtime integration or a CDI device selection. Emphasize that the toolkit makes selected device nodes, driver libraries, and utilities available inside the container. If nvidia-smi appears in the container, it was commonly injected from the host; that is not evidence that the image contains a kernel driver. Demonstrate the read-only inspection outputs: host nvidia-smi, Docker's runtime map and default runtime, nvidia-ctk version, and nvidia-ctk cdi list. Next, open the Compose illustration and point out the required gpu capability. State clearly that its CUDA tag is mutable and is never pulled or run in this lesson. Show that production execution should receive GPU_IMAGE as an approved repository digest reference. Finally, compare compose-config.exit with compose-rendered.yaml. Explain that redirection can create the rendered file even on failure, so success requires both exit status zero and a non-empty rendered gpu-check service block. Close by reviewing least privilege, driver compatibility, digest pinning, and the class-local rollback sequence.

## References

- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html#configuring-docker
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/arch-overview.html
- https://docs.docker.com/engine/containers/resource_constraints/#gpu
- https://docs.docker.com/compose/how-tos/gpu-support/
- https://github.com/cncf-tags/container-device-interface/blob/main/SPEC.md
- https://docs.nvidia.com/deploy/cuda-compatibility/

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
