# Class 96: Open WebUI

**Learning objective:** Explain the roles of Open WebUI, a model backend, a browser, and persistent application data; Distinguish a user interface from the service that loads and executes a language model; Create a Compose definition that binds Open WebUI to the loopback interface; Configure an Ollama endpoint through OLLAMA_BASE_URL; Disable open account registration and provide a persistent application secret; Describe why application data and WEBUI_SECRET_KEY must survive service recreation; Validate deployment invariants without starting a container or pulling an image; Identify production decisions that remain outside the scope of the isolated lab
**Bloom level:** Understand / Apply
**Track:** Self-Hosted AI Services · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Introduce Open WebUI as a self-hosted browser interface for large language model services, explain its relationship to model backends such as Ollama, and create a security-conscious deployment definition without starting containers or modifying any location outside the class workspace.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_system
Linux host with write access to /opt/lab-classroom/class96/.

### python
Python 3 is used only for secret generation and local invariant checks.

### compose
Docker Compose v2 is optional for config-only normalization. The lab remains valid when that optional check is skipped.

### open_webui
The configuration uses commonly documented Open WebUI environment variables and the /app/backend/data application data path. Confirm these settings against the documentation for the exact release selected before deployment.

### ollama
The example URL assumes a future backend service named ollama on a shared network. It is not expected to resolve during this non-deployment lab.

### image_policy
The training file uses the main tag only for offline configuration parsing. It must not be treated as a production pin or retrieved as part of this lab.

## Learning objective

- Explain the roles of Open WebUI, a model backend, a browser, and persistent application data
- Distinguish a user interface from the service that loads and executes a language model
- Create a Compose definition that binds Open WebUI to the loopback interface
- Configure an Ollama endpoint through OLLAMA_BASE_URL
- Disable open account registration and provide a persistent application secret
- Describe why application data and WEBUI_SECRET_KEY must survive service recreation
- Validate deployment invariants without starting a container or pulling an image
- Identify production decisions that remain outside the scope of the isolated lab

## Why this matters

Introduce Open WebUI as a self-hosted browser interface for large language model services, explain its relationship to model backends such as Ollama, and create a security-conscious deployment definition without starting containers or modifying any location outside the class workspace.

## Prerequisites

- Comfort with Linux command-line navigation and text files
- Basic understanding of containers and Compose files
- Basic understanding of HTTP clients, servers, ports, and URLs
- An existing model backend is helpful but not required
- Write permission to /opt/lab-classroom/class96/
- Python 3 for generating a lab-only secret
- Docker Compose v2 is optional for syntax normalization; the lab does not start containers

## Required reading

- Open WebUI documentation: https://docs.openwebui.com/
- Open WebUI environment configuration documentation: https://docs.openwebui.com/getting-started/env-configuration/
- Open WebUI repository: https://github.com/open-webui/open-webui
- Docker Compose file reference: https://docs.docker.com/reference/compose-file/
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Open WebUI | A self-hosted web application that provides chat, model selection, conversation storage, administration, and integrations for supported AI backends. |
| Model backend | A separate service that loads models, performs inference, and exposes an API. Ollama is one example. |
| Inference | The process of using a loaded model to generate output from an input prompt. |
| OLLAMA_BASE_URL | The Open WebUI setting that identifies the base HTTP URL of an Ollama-compatible backend. |
| WEBUI_SECRET_KEY | A persistent secret used by Open WebUI for security-sensitive application operations. It should be random, confidential, and stable across restarts. |
| Loopback binding | Publishing a service only on a local address such as 127.0.0.1 so it is not directly reachable from other machines. |
| Reverse proxy | A front-end service that accepts client connections and forwards them to an internal application, often adding TLS, authentication, and request policy. |
| Persistent volume | Storage that remains available when an application container is replaced or recreated. |
| Trust boundary | A point where data or requests move between components with different security assumptions. |
| Immutable image reference | A container image reference pinned to a digest so that the selected artifact cannot silently change while retaining the same tag. |

## Instruction

Open WebUI is the application layer that gives users a browser-based chat experience; it is not, by itself, the process that executes a large language model. In a common homelab design, a browser connects to Open WebUI, Open WebUI authenticates the user and stores conversation state, and Open WebUI sends inference requests to an Ollama service. Ollama then loads the selected model and returns generated tokens. Keeping these roles separate makes troubleshooting easier: a working page does not prove that the model backend is reachable, and a healthy backend does not prove that Open WebUI is configured with the correct URL.

The backend URL must be considered from the Open WebUI container's network perspective. An address such as 127.0.0.1 inside a container refers to that container, not automatically to the host or another container. If both services share a Compose network, a service name is normally preferable. If Ollama runs on another system, use that system's reachable address and protect the connection according to the sensitivity of the network and prompts. Avoid exposing an unauthenticated inference API to an untrusted network.

Open WebUI also maintains application state. User records, conversations, settings, and related metadata belong in persistent storage. Recreating a container without preserving its data directory can produce apparent data loss. The application secret is also state-like configuration: replacing it unexpectedly can invalidate sessions or disrupt protected application data. Treat the secret as confidential, back it up securely, and restore it with the data it protects.

This lab deliberately stops before deployment. Pulling an image or creating a container would mutate runtime-managed storage outside the authorized class directory. Instead, the exercise creates a deployment definition, generates a lab-only secret, and verifies important invariants. The published port is bound to 127.0.0.1, public registration is disabled, application data maps to the class directory, and privilege escalation is restricted. For production, place a reviewed reverse proxy in front of the loopback listener, use TLS, select an explicit supported Open WebUI release, prefer an immutable image digest, define backup procedures, and test restoration before relying on the service.

## Architecture

### components
User browser
Open WebUI application
Persistent Open WebUI data directory
Ollama or another supported model backend
Optional reverse proxy for controlled remote access

### request_flow
The browser sends an authenticated request to Open WebUI.
Open WebUI checks application identity, authorization, settings, and conversation state.
Open WebUI sends a model request to the configured backend URL.
The backend performs inference and returns generated output.
Open WebUI presents the response and records application state according to its configuration.

### lab_layout
### /opt/lab-classroom/class96/compose.yaml
Deployment definition reviewed during the lesson

### /opt/lab-classroom/class96/.env
Mode-0600 lab configuration containing the generated application secret

### /opt/lab-classroom/class96/data/
Prospective bind-mounted application data directory

### /opt/lab-classroom/class96/docker-config/
Isolated client configuration directory for optional Compose validation

### trust_boundaries
Browser to Open WebUI
Open WebUI to the model backend
Application process to persistent storage
Reverse proxy to Open WebUI when remote access is introduced

### network_policy
The proposed listener is published as 127.0.0.1:3000, so it is local-only. Remote access requires a separately reviewed proxy or access mechanism.

### data_policy
Open WebUI state is mapped to ./data, which resolves beneath /opt/lab-classroom/class96/. The lab never starts the service.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Draw a production architecture showing the browser, TLS entry point, Open WebUI, persistent storage, model backend, backup destination, and each trust boundary.
Write a deployment checklist that includes image pinning, administrator enrollment, signup policy, backend reachability, backup testing, restoration testing, logging policy, and update rollback.
Determine the correct OLLAMA_BASE_URL for three designs: Ollama as a service on the same container network, Ollama on another trusted host, and Ollama exposed through an authenticated internal gateway.
Document which Open WebUI data your household or organization permits users to upload and how long conversations should be retained.
Review the current Open WebUI release documentation and record any release-specific configuration changes that would be required before deploying this class definition.

### submission
Submit the architecture diagram, checklist, backend URL analysis, and data-handling policy. Do not submit the generated .env file or any secret value.

## Feynman teach-back

### prompt
Explain Open WebUI to someone who thinks it is the language model.

### model_explanation
Open WebUI is like the front desk of a service. It provides the page, user accounts, conversation controls, and stored history. The model backend is the worker that actually reads the prompt and generates an answer. Open WebUI sends work to that backend over an API. If the front desk is open but cannot contact the worker, the page may load while model requests fail. If the worker is healthy but the front desk has the wrong address, users still cannot chat. Persistent storage preserves the front desk's records, while a stable application secret helps preserve trusted sessions and protected state.

### self_check
Can you identify which component performs inference?
Can you explain why 127.0.0.1 has a different meaning inside a container?
Can you explain why both application data and the secret must be protected?
Can you describe why local-only publication is safer than immediate network-wide exposure?

## Retrieval check

1. 1. Does Open WebUI normally perform model inference itself, or does it send requests to a model backend?
2. 2. Why can OLLAMA_BASE_URL=http://127.0.0.1:11434 fail when Open WebUI runs in a container?
3. 3. What is the security effect of publishing 127.0.0.1:3000:8080 instead of 0.0.0.0:3000:8080?
4. 4. Why should /app/backend/data be stored persistently?
5. 5. Why should WEBUI_SECRET_KEY remain stable and confidential?
6. 6. What does ENABLE_SIGNUP=false accomplish?
7. 7. Why is a floating container image tag undesirable for production?
8. 8. What additional control is normally required to provide secure browser access from other machines while retaining a loopback application listener?
9. 9. Why does a successful browser page load not prove that the model backend is working?
10. 10. Why does this lab avoid starting the Compose service?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 96, Open WebUI. In this lesson, we separate the web experience from the model execution service. Open WebUI provides the browser interface, user management, conversation history, model selection, and integration points. A backend such as Ollama performs inference. The distinction matters because each component has its own health, configuration, logs, data, and security boundary.

Follow a request from beginning to end. A user opens Open WebUI in a browser and authenticates. Open WebUI reads application settings and sends the model request to the URL defined by OLLAMA_BASE_URL. The backend loads or selects the requested model, performs inference, and returns generated output. Open WebUI presents the result and can save conversation state. If the browser page works but model selection or generation fails, investigate the connection between Open WebUI and the backend rather than assuming the whole stack is healthy.

Pay close attention to addressing. Loopback means the current network namespace. Inside a container, 127.0.0.1 points back to that same container. A backend in another container is usually reached by a service name on a shared network. A backend on another host needs an address that is routable from the Open WebUI service. Never expose a model API casually; prompts and generated output may be sensitive, and unauthenticated inference can consume significant resources.

The lab creates a deployment definition but does not deploy it. This constraint ensures that all mutations remain under the assigned class directory. The environment file contains a generated secret, the Compose file binds the web port to 127.0.0.1, public signup is disabled, and the data directory is persistent. An invariant script confirms these properties. If Compose v2 is available, a config-only operation can additionally normalize the file without creating a service.

For a real deployment, replace the floating image tag with a reviewed release and preferably an immutable digest. Protect and back up WEBUI_SECRET_KEY together with persistent application state. Put a TLS-enabled, access-controlled entry point in front of the local listener if remote access is needed. Review every plugin, tool, retrieval source, and external connector as an expansion of the trust boundary. Finally, practice restoration before treating the system as reliable. A backup is only an assumption until a restore has been tested.

## References

- Open WebUI documentation: https://docs.openwebui.com/
- Open WebUI getting started documentation: https://docs.openwebui.com/getting-started/
- Open WebUI environment configuration: https://docs.openwebui.com/getting-started/env-configuration/
- Open WebUI GitHub repository: https://github.com/open-webui/open-webui
- Open WebUI releases: https://github.com/open-webui/open-webui/releases
- Docker Compose file reference: https://docs.docker.com/reference/compose-file/
- Docker Compose interpolation reference: https://docs.docker.com/reference/compose-file/interpolation/
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md
- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- OWASP Secrets Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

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
