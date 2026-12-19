# Lab: Open WebUI

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the roles of Open WebUI, a model backend, a browser, and persistent application data

## Before you start

- Comfort with Linux command-line navigation and text files
- Basic understanding of containers and Compose files
- Basic understanding of HTTP clients, servers, ports, and URLs
- An existing model backend is helpful but not required
- Write permission to /opt/lab-classroom/class96/
- Python 3 for generating a lab-only secret
- Docker Compose v2 is optional for syntax normalization; the lab does not start containers

## Guided lab

### objective
Construct and inspect an Open WebUI Compose definition while keeping every lab-created file under /opt/lab-classroom/class96/.

### scope
The exercise creates configuration files and directories only. Do not run a Compose start, create, pull, build, or image-load operation during this lab.

### steps
### step
1

### title
Create the isolated workspace

### commands
install -d -m 0700 /opt/lab-classroom/class96
install -d -m 0700 /opt/lab-classroom/class96/data
install -d -m 0700 /opt/lab-classroom/class96/docker-config
cd /opt/lab-classroom/class96

### explanation
All class artifacts remain beneath the authorized directory. Restrictive directory modes reduce accidental disclosure of the generated secret and future application state.
### step
2

### title
Generate the lab environment file

### commands
cd /opt/lab-classroom/class96 && umask 077 && python3 -B - <<'PY' > .env
import secrets
print('OPEN_WEBUI_IMAGE=ghcr.io/open-webui/open-webui:main')
print('OLLAMA_BASE_URL=http://ollama:11434')
print('WEBUI_SECRET_KEY=' + secrets.token_urlsafe(48))
PY
chmod 0600 /opt/lab-classroom/class96/.env

### explanation
The image uses a floating tag only because no image is pulled or executed in this configuration exercise. A real deployment should replace it with a reviewed release and preferably an immutable digest. The backend hostname assumes a future shared container network and must be changed if the backend resides elsewhere.
### step
3

### title
Write the Compose definition

### commands
cd /opt/lab-classroom/class96 && cat > compose.yaml <<'YAML'
services:
  open-webui:
    image: ${OPEN_WEBUI_IMAGE}
    container_name: class96-open-webui
    restart: unless-stopped
    ports:
      - "127.0.0.1:3000:8080"
    environment:
      OLLAMA_BASE_URL: ${OLLAMA_BASE_URL}
      WEBUI_SECRET_KEY: ${WEBUI_SECRET_KEY}
      ENABLE_SIGNUP: "false"
    volumes:
      - ./data:/app/backend/data
    security_opt:
      - no-new-privileges:true
YAML
chmod 0600 /opt/lab-classroom/class96/compose.yaml

### explanation
The definition uses local-only port publication, persistent data, disabled public signup, and a no-new-privileges restriction. It is a starting point for review, not an instruction to deploy.
### step
4

### title
Run local invariant checks

### commands
cd /opt/lab-classroom/class96 && python3 -B - <<'PY'
from pathlib import Path
import os
root = Path('/opt/lab-classroom/class96')
compose = (root / 'compose.yaml').read_text()
env_lines = (root / '.env').read_text().splitlines()
env = dict(line.split('=', 1) for line in env_lines if '=' in line)
checks = {
    'loopback publication': '127.0.0.1:3000:8080' in compose,
    'signup disabled': 'ENABLE_SIGNUP: "false"' in compose,
    'persistent data mapping': './data:/app/backend/data' in compose,
    'backend variable present': 'OLLAMA_BASE_URL' in env,
    'secret length': len(env.get('WEBUI_SECRET_KEY', '')) >= 48,
    'no-new-privileges': 'no-new-privileges:true' in compose,
    'environment file private': (os.stat(root / '.env').st_mode & 0o077) == 0,
}
for name, result in checks.items():
    print(f'{name}: {"PASS" if result else "FAIL"}')
if not all(checks.values()):
    raise SystemExit(1)
PY

### explanation
These checks do not prove that a future Open WebUI release will run successfully, but they verify the intended local security and persistence properties.
### step
5

### title
Optionally normalize the Compose configuration

### commands
cd /opt/lab-classroom/class96 && if docker compose version >/dev/null 2>&1; then HOME=/opt/lab-classroom/class96 DOCKER_CONFIG=/opt/lab-classroom/class96/docker-config docker compose --env-file .env -f compose.yaml config --quiet && echo 'Compose normalization: PASS'; else echo 'Compose v2 unavailable: SKIPPED'; fi

### explanation
The config operation parses and resolves the definition without starting a service. HOME and DOCKER_CONFIG are redirected into the lab directory. Do not add an operation that creates containers or retrieves images.
### step
6

### title
Review values without revealing the secret

### commands
cd /opt/lab-classroom/class96 && grep '^OPEN_WEBUI_IMAGE=' .env
cd /opt/lab-classroom/class96 && grep '^OLLAMA_BASE_URL=' .env
cd /opt/lab-classroom/class96 && awk -F= '/^WEBUI_SECRET_KEY=/{print "WEBUI_SECRET_KEY is set; characters=" length($2)}' .env
cd /opt/lab-classroom/class96 && sed -n '1,120p' compose.yaml

### explanation
Operational checks should confirm that a secret exists without printing its value into terminal logs, screenshots, tickets, or shared transcripts.

## Expected results

- /opt/lab-classroom/class96/ contains compose.yaml, .env, data/, and docker-config/.
- The .env file has no permissions for group or other users.
- The generated WEBUI_SECRET_KEY contains at least 48 characters.
- The Compose definition publishes container port 8080 as 127.0.0.1:3000.
- The Compose definition maps ./data to /app/backend/data.
- ENABLE_SIGNUP is set to false.
- Every local invariant reports PASS.
- Compose normalization either reports PASS or is explicitly skipped because Compose v2 is unavailable.
- No image is retrieved and no container is created or started.

## Verification

- [ ] Run: test -d /opt/lab-classroom/class96/data && echo PASS
- [ ] Run: test -f /opt/lab-classroom/class96/compose.yaml && echo PASS
- [ ] Run: test -f /opt/lab-classroom/class96/.env && echo PASS
- [ ] Run: test "$(stat -c '%a' /opt/lab-classroom/class96/.env)" = 600 && echo PASS
- [ ] Run: grep -F '127.0.0.1:3000:8080' /opt/lab-classroom/class96/compose.yaml
- [ ] Run: grep -F 'ENABLE_SIGNUP: "false"' /opt/lab-classroom/class96/compose.yaml
- [ ] Run: grep -F './data:/app/backend/data' /opt/lab-classroom/class96/compose.yaml
- [ ] Run: grep -F 'no-new-privileges:true' /opt/lab-classroom/class96/compose.yaml
- [ ] Run: awk -F= '/^WEBUI_SECRET_KEY=/{if(length($2)>=48) print "PASS"; else exit 1}' /opt/lab-classroom/class96/.env
- [ ] Confirm operationally that no Compose start, create, pull, build, or image-load action was performed.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Creating /opt/lab-classroom/class96/ fails with permission denied. | The current account does not have permission to create the assigned classroom directory. | Have the lab administrator pre-create /opt/lab-classroom/class96/ with ownership assigned to the student. Do not redirect the exercise to another location because the class mutation boundary is mandatory. |
| The Python check reports that the environment file is not private. | The file was created with permissions that allow group or other access. | Run chmod 0600 /opt/lab-classroom/class96/.env and repeat the check. |
| Compose normalization says that a variable is unset. | The .env file is missing, malformed, or was not passed through the --env-file option. | Confirm that /opt/lab-classroom/class96/.env contains OPEN_WEBUI_IMAGE, OLLAMA_BASE_URL, and WEBUI_SECRET_KEY entries, then run the exact optional validation command from the lab. |
| Compose normalization is skipped. | Docker Compose v2 is not installed or is not available to the current account. | Use the Python invariant check as the required lab verification. Compose normalization is optional and should be completed later on an approved administration host. |
| A future Open WebUI deployment loads its page but lists no models. | Open WebUI cannot reach the configured backend, the backend has no available models, or OLLAMA_BASE_URL is valid from the host but not from the application container. | Evaluate the URL from the application's network perspective, confirm name resolution and routing, verify backend health and model inventory, and inspect application logs without disclosing prompts or credentials. |
| A future deployment reports that port 3000 is already allocated. | Another local process is already listening on 127.0.0.1:3000. | Select an unused loopback host port in compose.yaml while retaining container port 8080, then update the reverse-proxy upstream or local access URL accordingly. |
| Users appear logged out after a future service recreation. | WEBUI_SECRET_KEY changed or persistent application data was not restored consistently. | Restore the original protected secret together with the matching data backup. Treat both as part of the service recovery plan. |
| A future backend address using 127.0.0.1 is unreachable from Open WebUI. | Loopback inside the Open WebUI container refers to the Open WebUI container itself. | Use the backend service name on a shared network or a deliberately routed backend address appropriate to the deployment platform. |

## Security

### identity
Disable public signup unless open registration is an explicit requirement. Create the first administrator only during a controlled deployment and review role assignments regularly.

### secrets
Keep WEBUI_SECRET_KEY stable, random, confidential, and backed up through an approved secret-management process. Do not commit .env to source control or include the secret in screenshots and support records.

### network
The lab definition binds only to 127.0.0.1. If remote access is needed, use a reviewed TLS-enabled entry point and a deliberate authentication policy rather than publishing the application directly to an untrusted network.

### backend
Treat model APIs as sensitive services. They may consume substantial resources and may receive private prompts, uploaded documents, retrieved context, and generated content.

### data
Conversation history and uploaded material may contain credentials, personal information, source code, or internal documents. Define retention, backup, access, deletion, and incident-response policies before production use.

### images
A floating image tag can change without local configuration changes. Production deployments should select a reviewed release and preferably pin the image by digest after verifying its provenance.

### extensions
Tools, functions, retrieval connectors, pipelines, and external integrations expand the trust boundary. Review their code, permissions, outbound destinations, credentials, and data handling before enabling them.

### logs
Application and proxy logs can expose usernames, endpoint names, errors, and request metadata. Restrict access and avoid unnecessarily recording prompt or secret content.

### updates
Back up data and the stable application secret before updating. Read release notes, test in a non-production environment, and maintain a known rollback path.

### lab_boundary
Do not start containers in this exercise. Starting a service or retrieving an image would create runtime-managed state beyond /opt/lab-classroom/class96/ and violate the lab mutation boundary.

## Rollback

### goal
Remove all class-created contents while leaving the assigned class directory available.

### commands
find /opt/lab-classroom/class96 -mindepth 1 -depth -delete
test -d /opt/lab-classroom/class96 && test -z "$(find /opt/lab-classroom/class96 -mindepth 1 -print -quit)" && echo 'Rollback complete'

### notes
Review the path before execution. The command is intentionally constrained to /opt/lab-classroom/class96/ and does not stop or remove containers because the lab never creates any.
