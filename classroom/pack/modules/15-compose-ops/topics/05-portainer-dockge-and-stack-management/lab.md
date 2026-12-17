# Lab: Portainer, Dockge, and Stack Management

**Module:** Compose Operations & IaC
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the difference between Docker Compose, Portainer, and Dockge.

## Before you start

- A Linux host with Docker Engine and Docker Compose v2 installed.
- Permission to run read-only Docker CLI commands.
- An existing real directory at /opt/lab-classroom that is not a symbolic link.
- Basic familiarity with YAML, containers, images, ports, health checks, and environment variables.
- Portainer or Dockge is optional for the observation exercise; neither product is required for the command-line lab.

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

## Verification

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

## Security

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
