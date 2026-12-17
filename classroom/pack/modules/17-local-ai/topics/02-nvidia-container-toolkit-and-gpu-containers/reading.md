# Reading: NVIDIA Container Toolkit and GPU Containers

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image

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

## Required reading

- NVIDIA Container Toolkit installation guide, especially the prerequisites and Docker configuration sections
- NVIDIA Container Toolkit CDI support documentation
- Docker documentation for running containers with GPU access
- Docker Compose documentation for GPU resource reservations

## References

- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html#configuring-docker
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/arch-overview.html
- https://docs.docker.com/engine/containers/resource_constraints/#gpu
- https://docs.docker.com/compose/how-tos/gpu-support/
- https://github.com/cncf-tags/container-device-interface/blob/main/SPEC.md
- https://docs.nvidia.com/deploy/cuda-compatibility/
