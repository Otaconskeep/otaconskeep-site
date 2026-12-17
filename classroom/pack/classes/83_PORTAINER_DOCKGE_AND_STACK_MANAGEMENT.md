# Class 83: Portainer, Dockge, and Stack Management

**Learning objective:** Explain the difference between Docker Compose, Portainer, and Dockge.; Distinguish a stack definition from the Docker objects created when that stack is deployed.; Describe why manager ownership affects which resources can be edited, updated, or removed through a user interface.; Validate Compose interpolation, port syntax, and health-check syntax without deploying a stack.; Prove that validation did not create containers, networks, volumes, or pull an image.; Use a path-canonicalization guard before deleting classroom files.
**Bloom level:** Understand / Apply
**Track:** Container Operations and Management · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Teach learners how Portainer, Dockge, and Docker Compose represent and manage container stacks, how ownership differs between manager-created and externally created resources, and how to validate a stack definition without deploying containers or creating Docker objects.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_system
Linux host with /opt available and a POSIX-compatible shell supporting the commands used in the lab.

### docker_engine
Docker Engine with permission to perform version, container, network, volume, and image inspection.

### docker_compose
Docker Compose v2 plugin supporting docker compose config and --env-file.

### utilities
readlink with -f support
find
diff
grep
sed
sort
tee
install
rmdir

### portainer
Optional. Interface labels and ownership behavior can vary by edition, endpoint type, permissions, and release.

### dockge
Optional. Discovery, stack-directory, and ownership behavior can vary by configuration and release.

### limitations
The lesson validates a model but intentionally does not test image runtime behavior, host port availability, network connectivity, or execution of the declared health check.

## Learning objective

- Explain the difference between Docker Compose, Portainer, and Dockge.
- Distinguish a stack definition from the Docker objects created when that stack is deployed.
- Describe why manager ownership affects which resources can be edited, updated, or removed through a user interface.
- Validate Compose interpolation, port syntax, and health-check syntax without deploying a stack.
- Prove that validation did not create containers, networks, volumes, or pull an image.
- Use a path-canonicalization guard before deleting classroom files.

## Why this matters

Teach learners how Portainer, Dockge, and Docker Compose represent and manage container stacks, how ownership differs between manager-created and externally created resources, and how to validate a stack definition without deploying containers or creating Docker objects.

## Prerequisites

- A Linux host with Docker Engine and Docker Compose v2 installed.
- Permission to run read-only Docker CLI commands.
- An existing real directory at /opt/lab-classroom that is not a symbolic link.
- Basic familiarity with YAML, containers, images, ports, health checks, and environment variables.
- Portainer or Dockge is optional for the observation exercise; neither product is required for the command-line lab.

## Required reading

- Docker Docs: Compose file reference — https://docs.docker.com/reference/compose-file/
- Docker Docs: docker compose config — https://docs.docker.com/reference/cli/docker/compose/config/
- Portainer Documentation: Stacks — https://docs.portainer.io/user/docker/stacks
- Dockge project documentation — https://github.com/louislam/dockge

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Write a comparison table covering Docker Compose, Portainer, and Dockge across source storage, endpoint scope, access control, stack ownership, and intended audience.
Add a second service to a copy of compose.yaml under the same class83 directory, then validate it with docker compose config without deploying it.
Explain how using the same COMPOSE_PROJECT_NAME in two independently managed definitions could create naming conflicts or drift.
Document a proposed source-of-truth policy for homelab stacks, including backups, secret handling, change review, and rollback ownership.
Identify which evidence would prove that a stack is manager-owned rather than merely visible to a manager.

## Feynman teach-back

### prompt
Explain the lesson to someone who thinks that validating a Compose file is the same as deploying a stack.

### model_explanation
A Compose file is like a construction plan. docker compose config checks the plan, fills in values from .env, and prints a normalized copy. It does not build the structure. docker compose up is a deployment action that can create containers and networks and obtain images. Portainer and Dockge can store or operate plans, but a manager may see a container without owning the plan that created it. That is why the operator must know which tool is the source of truth and must verify ownership before editing or deleting a stack.

## Retrieval check

1. 1. What is the operational difference between docker compose config and docker compose up?
2. 2. Why can Portainer display a container without allowing full stack-level editing?
3. 3. Why does the lab record baseline.objects before rendering the Compose model?
4. 4. What causes ${CLASS83_PORT:-18083} to render as port 18083 in this lab?
5. 5. Why is unknown an acceptable result for the optional manager-ownership observation?
6. 6. Why must rollback reject a symbolic or noncanonical /opt/lab-classroom/class83 path?
7. 7. Does declaring a health check in compose.yaml execute that check during docker compose config?

## Guided lab

### goal
Create and validate a Compose stack definition without deploying it, then prove that no project Docker objects were created.

### mutation_boundary
/opt/lab-classroom/class83/

### steps
### step
1

### title
Confirm tools and classroom parent safety

### commands
docker version --format 'Engine client: {{.Client.Version}}'
docker compose version
test -d /opt/lab-classroom && test "$(readlink -f -- /opt/lab-classroom)" = /opt/lab-classroom && test ! -L /opt/lab-classroom

### notes
Stop if any command fails. The final test ensures that the classroom parent exists, resolves to the expected canonical path, and is not a symbolic link.
### step
2

### title
Safely create the class directory

### commands
target=/opt/lab-classroom/class83; if [ -e "$target" ] || [ -L "$target" ]; then test -d "$target" && test ! -L "$target" && test "$(readlink -f -- "$target")" = "$target"; fi && sudo install -d -m 0755 "$target"

### notes
An existing symbolic link or a path resolving somewhere else causes the command to stop before files are written.
### step
3

### title
Record the pre-validation Docker baseline

### commands
cd /opt/lab-classroom/class83 && { echo '[containers]'; docker ps -a --filter label=com.docker.compose.project=class83-observe --format '{{.ID}} {{.Names}}' | sort; echo '[networks]'; docker network ls --filter label=com.docker.compose.project=class83-observe --format '{{.ID}} {{.Name}}' | sort; echo '[volumes]'; docker volume ls --filter label=com.docker.compose.project=class83-observe --format '{{.Name}}' | sort; echo '[image]'; docker image inspect nginx:1.27-alpine --format '{{.Id}}' 2>/dev/null || true; } | sudo tee baseline.objects >/dev/null

### notes
This baseline is captured before the Compose source is written or validated. It records project-labeled containers, networks, volumes, and whether the exact image reference is already local.
### step
4

### title
Write a syntactically valid Compose model

### commands
sudo tee /opt/lab-classroom/class83/compose.yaml >/dev/null <<'YAML'
services:
  class83-web:
    image: nginx:1.27-alpine
    ports:
      - "${CLASS83_PORT:-18083}:80"
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://127.0.0.1/ || exit 1"]
      interval: 30s
      timeout: 5s
      retries: 3
    labels:
      academy.otaconskeep/class: "83"
      academy.otaconskeep/purpose: "validation-only"
YAML
sudo tee /opt/lab-classroom/class83/.env >/dev/null <<'ENV'
CLASS83_PORT=18083
COMPOSE_PROJECT_NAME=class83-observe
ENV

### notes
The quoted heredoc delimiters preserve the variable expression for Compose while writing actual double-quote characters into YAML. They do not write backslashes before the quotes.
### step
5

### title
Inspect the exact source files

### commands
cd /opt/lab-classroom/class83 && sed -n '1,120p' compose.yaml
cd /opt/lab-classroom/class83 && sed -n '1,20p' .env
cd /opt/lab-classroom/class83 && grep -Fqx 'CLASS83_PORT=18083' .env && grep -Fqx 'COMPOSE_PROJECT_NAME=class83-observe' .env

### notes
Confirm that the port and health-check strings contain ordinary double quotes and no literal backslashes before those quotes.
### step
6

### title
Validate and render without deployment

### commands
cd /opt/lab-classroom/class83 && docker compose --env-file .env -f compose.yaml config --quiet
cd /opt/lab-classroom/class83 && docker compose --env-file .env -f compose.yaml config | sudo tee rendered.yaml >/dev/null
cd /opt/lab-classroom/class83 && test -s rendered.yaml && ! grep -Fq '${CLASS83_PORT' rendered.yaml && grep -Fq '18083' rendered.yaml && grep -Fq 'wget -qO- http://127.0.0.1/ || exit 1' rendered.yaml

### notes
These commands only parse and render the Compose model. Do not run docker compose up, create, start, pull, or any deployment action.
### step
7

### title
Record and compare the post-validation inventory

### commands
cd /opt/lab-classroom/class83 && { echo '[containers]'; docker ps -a --filter label=com.docker.compose.project=class83-observe --format '{{.ID}} {{.Names}}' | sort; echo '[networks]'; docker network ls --filter label=com.docker.compose.project=class83-observe --format '{{.ID}} {{.Name}}' | sort; echo '[volumes]'; docker volume ls --filter label=com.docker.compose.project=class83-observe --format '{{.Name}}' | sort; echo '[image]'; docker image inspect nginx:1.27-alpine --format '{{.Id}}' 2>/dev/null || true; } | sudo tee after.objects >/dev/null
cd /opt/lab-classroom/class83 && diff -u baseline.objects after.objects

### notes
A successful comparison produces no diff output and exits with status zero. This establishes that validation did not create project objects or pull the declared image.
### step
8

### title
Optionally observe Portainer or Dockge without making changes

### optional
True

### read_only_checklist
Open the installed manager through its normal trusted URL.
Look for the class83-observe project name or a container named for class83-web.
Confirm that no such running stack or container exists, because the lab performed validation only.
Review an unrelated existing application only if authorized and note whether the interface identifies its source, ownership, or external status.
Do not click deploy, update, edit, adopt, import, start, stop, restart, recreate, remove, or delete.

### allowed_outcomes
Portainer or Dockge is not installed.
No class83-observe stack or container is shown.
Ownership is clearly identified for an authorized existing application.
Ownership cannot be determined from the installed version or current permissions and is recorded as unknown.

### notes
This is an explicitly optional, non-mutating observation. Unknown ownership is a valid result and must not be resolved by changing the endpoint.

## Expected results

- /opt/lab-classroom/class83 contains compose.yaml, .env, baseline.objects, rendered.yaml, and after.objects.
- The .env file contains CLASS83_PORT=18083 and COMPOSE_PROJECT_NAME=class83-observe as exact lines.
- docker compose config --quiet exits successfully.
- rendered.yaml contains the resolved port value 18083 and no unresolved ${CLASS83_PORT expression.
- rendered.yaml contains the health-check command wget -qO- http://127.0.0.1/ || exit 1.
- baseline.objects and after.objects are identical.
- No class83-observe container, network, or volume is created.
- The nginx:1.27-alpine image is not pulled by configuration validation.
- An optional manager observation reports no deployed class83-observe stack; manager ownership may legitimately remain unknown.

## Verification checkpoints

- [ ] Run: test "$(readlink -f -- /opt/lab-classroom/class83)" = /opt/lab-classroom/class83 && test ! -L /opt/lab-classroom/class83
- [ ] Run: cd /opt/lab-classroom/class83 && test -s compose.yaml && test -s .env && test -s baseline.objects && test -s rendered.yaml && test -s after.objects
- [ ] Run: cd /opt/lab-classroom/class83 && grep -Fqx 'CLASS83_PORT=18083' .env && grep -Fqx 'COMPOSE_PROJECT_NAME=class83-observe' .env
- [ ] Run: cd /opt/lab-classroom/class83 && docker compose --env-file .env -f compose.yaml config --quiet
- [ ] Run: cd /opt/lab-classroom/class83 && ! grep -Fq '${CLASS83_PORT' rendered.yaml && grep -Fq '18083' rendered.yaml
- [ ] Run: cd /opt/lab-classroom/class83 && grep -Fq 'wget -qO- http://127.0.0.1/ || exit 1' rendered.yaml
- [ ] Run: cd /opt/lab-classroom/class83 && diff -u baseline.objects after.objects
- [ ] Run: docker ps -a --filter label=com.docker.compose.project=class83-observe --format '{{.ID}}' and verify that it prints nothing.
- [ ] Run: docker network ls --filter label=com.docker.compose.project=class83-observe --format '{{.ID}}' and verify that it prints nothing.
- [ ] Run: docker volume ls --filter label=com.docker.compose.project=class83-observe --format '{{.Name}}' and verify that it prints nothing.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The parent-directory safety test fails. | /opt/lab-classroom does not exist, is a symbolic link, or resolves to a different canonical path. | Stop the lab. Ask the administrator to provide a real /opt/lab-classroom directory. Do not weaken or bypass the path check. |
| The class-directory creation command refuses an existing path. | /opt/lab-classroom/class83 is a symbolic link, is not a directory, or resolves outside its expected canonical location. | Do not write through the path. Inspect it with ls -ld and readlink -f, then have an administrator correct the classroom path. |
| docker compose config reports an invalid port, an invalid interpolation format, or a YAML parsing error near the ports entry. | The Compose file contains literal backslashes before double quotes, mismatched quotes, tabs, or a damaged ${CLASS83_PORT:-18083}:80 expression. | Re-run the quoted-heredoc command from step 4. Inspect with sed -n '1,120p' compose.yaml and confirm the line is exactly - "${CLASS83_PORT:-18083}:80" with real double quotes and no backslashes. |
| docker compose config reports an error near healthcheck.test or the rendered command contains escaped quote characters. | The health-check YAML array was copied with literal backslashes, malformed brackets, or missing quotation marks. | Recreate compose.yaml from step 4. The source must contain test: ["CMD-SHELL", "wget -qO- http://127.0.0.1/ || exit 1"] as YAML text, where the displayed JSON escaping is not written as backslashes by the heredoc command. |
| The rendered model still contains ${CLASS83_PORT or does not contain 18083. | The .env file is missing, has a misspelled key, or the command was run from another directory without --env-file. | Verify the exact .env lines, then run the validation command from /opt/lab-classroom/class83 with --env-file .env. |
| Docker commands return permission denied for the Docker socket. | The current account lacks authorized access to Docker Engine. | Stop and request approved Docker access from the administrator. Do not change socket permissions. |
| diff shows a newly created class83-observe object. | A deployment command was run separately, another operator used the same project name, or a manager created resources during the lab. | Do not claim successful non-deployment verification. Inspect the diff and Docker object labels, identify the responsible action, and remove resources only through the authorized owner or manager. |
| diff shows that the nginx image appeared after validation. | Another process pulled the image concurrently, or a pull or deployment command was run in addition to docker compose config. | Review shell history and concurrent activity. Repeat the exercise during a controlled window with a fresh baseline; do not delete a shared image merely to make the comparison pass. |
| Portainer or Dockge does not show class83-observe. | The lab never deployed a stack, so no manager-visible application objects exist. | Treat this as the expected result. Do not deploy the stack merely to populate the interface. |
| The manager displays containers but does not permit stack editing or does not state ownership. | The resources were created outside that manager, source metadata is unavailable, permissions are limited, or the installed version presents ownership differently. | Record ownership as external or unknown based on available evidence. Do not adopt, import, or recreate resources during this lab. |

## Security considerations

### principles
Treat access to Docker Engine as host-equivalent administrative access.
Do not expose or mount the Docker socket into an untrusted management container.
Use a single authoritative source for each stack to reduce drift and conflicting lifecycle operations.
Protect Compose files and environment files because they may contain secrets, endpoint addresses, or deployment metadata.
Prefer secret-management mechanisms over placing production credentials directly in .env files.
Use role-based access and least privilege in management interfaces.
Restrict manager interfaces to trusted networks and use authenticated encrypted access.
Review rendered Compose output before deployment because interpolation can change ports, image references, mounts, and commands.
Do not assume that a visible container is safely editable as a manager-owned stack.
Keep image references deliberately versioned and evaluate digest pinning for controlled production deployments.

### lab_specific
The sample .env contains no secret. The lab performs read-only Docker inspection and local Compose rendering. It does not deploy containers, pull images, create Docker resources, or change a manager.

## Rollback

### scope
Remove only files generated under /opt/lab-classroom/class83 after proving that the path is the expected real directory.

### pre_cleanup_preview
target=/opt/lab-classroom/class83; test -d "$target" && test ! -L "$target" && resolved=$(readlink -f -- "$target") && test "$resolved" = "$target" && find "$target" -mindepth 1 -depth -print

### cleanup_command
target=/opt/lab-classroom/class83; test -d "$target" && test ! -L "$target" && resolved=$(readlink -f -- "$target") && test "$resolved" = "$target" && test "$(readlink -f -- /opt/lab-classroom)" = /opt/lab-classroom && sudo find "$target" -mindepth 1 -depth -delete && sudo rmdir "$target"

### post_cleanup_verification
test ! -e /opt/lab-classroom/class83 && test ! -L /opt/lab-classroom/class83

### docker_cleanup
No Docker cleanup is expected because the lab does not deploy anything. If project objects exist, investigate their owner instead of deleting them as part of this rollback.

### recovery
Deleted classroom files can be recreated by repeating lab steps 1 through 7. This rollback does not provide recovery for unrelated data and therefore refuses symbolic or noncanonical targets.

## Video narration notes

Begin by separating three ideas: a Compose definition, a deployed application, and a management interface. Docker Compose supplies the declarative model and lifecycle commands. Portainer provides broad endpoint administration and stack features, while Dockge emphasizes file-backed Compose stack operations. A manager can often see Docker resources that it did not create, but seeing a resource does not prove ownership of its source definition.

Next, establish the safety boundary. The lab may write only beneath /opt/lab-classroom/class83. Verify that the parent is a real canonical directory, refuse a symbolic class path, and then create the class directory. Before writing or validating the model, record project-scoped containers, networks, volumes, and the local state of the declared image.

Write compose.yaml with a quoted heredoc. Notice that the YAML contains ordinary double quotes around the port expression and health-check strings. The quoted heredoc prevents the shell from expanding the variable, but it does not add backslashes. Write .env with port 18083 and project name class83-observe.

Run docker compose config in quiet mode, then save the rendered model. Confirm that interpolation replaced the variable expression with 18083 and that the health-check command remains present. Do not run a deployment or pull command. Capture the same Docker inventory again and compare it with the baseline. An empty diff proves that no project container, network, or volume appeared and that validation did not pull the image.

If Portainer or Dockge is available, the final observation is read-only and optional. No class83-observe stack should exist because nothing was deployed. For an authorized existing application, ownership may be explicit, external, or unknown. Never force an answer by editing, adopting, or recreating resources. Finish by reviewing the guarded rollback: resolve the path, reject links and unexpected canonical locations, preview the files, and only then delete the generated classroom content.

## References

- Docker Docs, Compose file reference: https://docs.docker.com/reference/compose-file/
- Docker Docs, docker compose config CLI reference: https://docs.docker.com/reference/cli/docker/compose/config/
- Docker Docs, environment variables and interpolation: https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/
- Docker Docs, Compose project name: https://docs.docker.com/compose/how-tos/project-name/
- Portainer Documentation, Docker stacks: https://docs.portainer.io/user/docker/stacks
- Portainer Documentation: https://docs.portainer.io/
- Dockge source and documentation: https://github.com/louislam/dockge
- Compose Specification: https://compose-spec.io/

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
