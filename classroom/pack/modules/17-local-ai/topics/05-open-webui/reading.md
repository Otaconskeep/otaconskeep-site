# Reading: Open WebUI

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain the roles of Open WebUI, a model backend, a browser, and persistent application data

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

## Required reading

- Open WebUI documentation: https://docs.openwebui.com/
- Open WebUI environment configuration documentation: https://docs.openwebui.com/getting-started/env-configuration/
- Open WebUI repository: https://github.com/open-webui/open-webui
- Docker Compose file reference: https://docs.docker.com/reference/compose-file/
- Ollama API documentation: https://github.com/ollama/ollama/blob/main/docs/api.md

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
