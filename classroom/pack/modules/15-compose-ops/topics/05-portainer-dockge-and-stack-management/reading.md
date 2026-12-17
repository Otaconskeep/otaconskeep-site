# Reading: Portainer, Dockge, and Stack Management

**Module:** Compose Operations & IaC
**Activity type:** Reading (Learn)
**Objective:** Explain the difference between Docker Compose, Portainer, and Dockge.

## Vocabulary

| Term | Meaning |
|---|---|
| Compose file | A YAML document that declares services, networks, volumes, configuration, and related metadata for a multi-container application. |
| Stack | A managed application grouping built from a Compose-style definition or another orchestrator-specific specification. The exact behavior depends on the management product and endpoint type. |
| Docker Compose | A Docker CLI plugin that parses a Compose model and can validate, create, update, inspect, and remove the model's Docker resources. |
| Portainer | A container management platform that provides a web interface for endpoints, containers, images, networks, volumes, access control, and stacks. |
| Dockge | A Compose-focused stack manager designed around editing, operating, and viewing Compose applications and their logs. |
| Manager ownership | The relationship between a management tool and the stack metadata or files it controls. A tool may display externally created resources while limiting stack-level editing or lifecycle actions. |
| Interpolation | Replacement of expressions such as ${CLASS83_PORT} with values obtained from the shell environment, an environment file, or a default expression. |
| Rendered model | The normalized Compose configuration produced after files are merged, variables are interpolated, and syntax is validated. |
| Health check | A command and timing policy used by Docker to determine whether a running container is healthy. Declaring one during validation does not execute it. |
| Drift | A difference between the intended stack definition and the resources or configuration currently present on a Docker endpoint. |

## Instruction

Docker Compose, Portainer, and Dockge overlap, but they are not interchangeable. Docker Compose is the underlying declarative workflow in this lesson: a YAML model describes services and related resources, while commands such as docker compose config and docker compose up perform different phases of work. The config command parses, interpolates, merges, normalizes, and renders the model. It does not create the declared application. Deployment commands perform reconciliation and may create or replace containers, networks, and volumes or pull images.

Portainer provides broader endpoint management. In addition to stacks, it can expose containers, images, networks, volumes, users, teams, registries, and access-control features. A Portainer-created stack normally carries management context that lets Portainer perform stack-level updates. Resources created elsewhere may still be visible, but visibility does not guarantee that Portainer has the original Compose source or considers itself the owner. The interface may therefore identify a resource as external, provide only container-level controls, or limit stack editing. Exact labels vary by Portainer release and deployment mode.

Dockge is intentionally more Compose-centered. Its normal mental model is a collection of stack directories containing Compose definitions and associated environment data. This makes the file-backed application definition prominent and keeps routine actions close to familiar Compose operations. However, seeing running Docker containers is not the same as possessing the correct source directory and project metadata. An application created outside Dockge may be absent, partially discoverable, or require an explicit adoption or import workflow depending on the installed version and configuration.

A stack file is not itself a running stack. It is desired-state input. This distinction is central to safe administration: validation should precede deployment, rendered output should be reviewed, and the operator should know which tool owns the source of truth. Editing the same application independently in multiple managers can create drift, confusing labels, unexpected recreation, or loss of manager-specific metadata.

The lab deliberately stops before deployment. It records a project-scoped Docker inventory, writes a Compose file and .env file only under /opt/lab-classroom/class83, renders the configuration, and records the inventory again. The Compose source uses real YAML double quotes. A quoted heredoc delimiter prevents the shell from expanding ${CLASS83_PORT:-18083} while the file is being written, yet it does not insert literal backslashes. Compose later reads .env and resolves the published port to 18083. The health-check test remains a valid YAML string and is only represented in the rendered model; it is not run because no container is started.

Manager observation is optional and read-only. Learners must not deploy, edit, adopt, stop, restart, or delete anything in Portainer or Dockge. If a manager does not expose ownership information, or if no manager is installed, recording the result as unknown is valid. The goal is to understand evidence and boundaries rather than force every product version to display the same interface.

## Architecture

### flow
compose.yaml + .env -> Docker Compose parser and interpolator -> rendered.yaml

### management_context
Portainer or Dockge may store, discover, or associate additional stack metadata, but the optional observation does not change the lab files or Docker endpoint.

### docker_endpoint_effect
docker compose config reads and renders the model locally. It does not create containers, networks, volumes, or application health checks, and it does not pull the declared image.

### scope_boundary
/opt/lab-classroom/class83 is the only filesystem location modified by the lab.

### components
compose.yaml: desired-state service definition
.env: interpolation values and Compose project name
baseline.objects: pre-validation project-scoped Docker inventory
rendered.yaml: normalized and interpolated Compose model
after.objects: post-validation project-scoped Docker inventory

## Required reading

- Docker Docs: Compose file reference — https://docs.docker.com/reference/compose-file/
- Docker Docs: docker compose config — https://docs.docker.com/reference/cli/docker/compose/config/
- Portainer Documentation: Stacks — https://docs.portainer.io/user/docker/stacks
- Dockge project documentation — https://github.com/louislam/dockge

## References

- Docker Docs, Compose file reference: https://docs.docker.com/reference/compose-file/
- Docker Docs, docker compose config CLI reference: https://docs.docker.com/reference/cli/docker/compose/config/
- Docker Docs, environment variables and interpolation: https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/
- Docker Docs, Compose project name: https://docs.docker.com/compose/how-tos/project-name/
- Portainer Documentation, Docker stacks: https://docs.portainer.io/user/docker/stacks
- Portainer Documentation: https://docs.portainer.io/
- Dockge source and documentation: https://github.com/louislam/dockge
- Compose Specification: https://compose-spec.io/
