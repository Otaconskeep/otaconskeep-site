# Reading: Self-Hosted Voice Assistants

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.

## Vocabulary

| Term | Meaning |
|---|---|
| Wake word | A short phrase detected before the assistant begins handling a request, such as 'hey otacon.' It reduces unintended activation but is not an authentication factor. |
| Voice activity detection | A process that estimates when speech begins and ends so silence and background sound do not need to be processed continuously by later stages. |
| Speech-to-text | The component that converts captured audio into a transcript. It is commonly abbreviated STT or ASR. |
| Intent | A structured representation of what the user appears to want, such as setting a light state or asking for that state. |
| Slot | A parameter extracted from a request, such as a room, device, color, or temperature. |
| Text-to-speech | The component that converts a response string into audio. It is commonly abbreviated TTS. |
| Pipeline | The ordered flow from audio capture through wake detection, transcription, intent handling, action execution, response generation, and speech synthesis. |
| Satellite | A room endpoint containing a microphone and often a speaker, while heavier processing runs on another local system. |
| Wyoming protocol | A protocol used by supported voice services and Home Assistant to exchange events for services such as wake-word detection, speech recognition, and speech synthesis. |
| Allowlist | An explicit set of permitted commands or actions. Anything not listed is rejected rather than guessed. |
| False acceptance | An unintended phrase or sound being accepted as a wake word, command, or authorized action. |
| False rejection | A legitimate wake word or command being rejected. |

## Instruction

A self-hosted voice assistant is best understood as a chain of small services rather than one magical model. A room satellite captures audio. Voice activity detection can identify a speech segment, and a wake-word engine decides whether the assistant should continue. Speech-to-text then produces a transcript. An intent layer maps that transcript to a constrained operation, an automation service performs the operation, and text-to-speech renders a response. Keeping these boundaries explicit makes the system easier to replace, test, secure, and troubleshoot. It also clarifies where sensitive information exists: raw audio is present near capture and recognition, transcripts are present at the intent layer, and authorization data may be present at the automation boundary.

Wake-word detection is a convenience and privacy gate, not proof of identity. A recording, television, visitor, or similar-sounding phrase may activate it. Commands that unlock doors, disable alarms, open gates, expose personal records, or spend money need additional controls such as physical confirmation, a second factor, user presence, or complete exclusion from voice control. A well-designed intent layer uses an allowlist and rejects ambiguity. It should not convert every plausible sentence into an action merely because a language model can generate an interpretation.

Local processing can reduce disclosure to third parties and preserve operation during an internet outage, but local does not automatically mean private or secure. Audio may still be retained in logs, services may listen on every interface, backups may copy transcripts, and compromised satellites may capture conversations. Bind services only where needed, segment voice devices from management systems, authenticate action APIs, limit service accounts, and define retention deliberately. Logs should record enough information to investigate behavior without becoming an indefinite transcript archive.

Probabilistic components require different tests from deterministic software. Speech recognition may vary with the room, microphone, accent, noise, model, and hardware. Wake-word thresholds trade false acceptance against false rejection. Measure these properties in the actual deployment rather than relying on an unrelated benchmark. The deterministic lab below begins after transcription. This isolates the policy-critical behavior: no wake phrase means no action, known phrases map to known intents, unknown phrases fail closed, state is stored locally, and every request receives an auditable result. Once that contract is reliable, real audio components can be attached at the input and output boundaries without granting them unrestricted authority.

## Architecture

### components
Room satellite: captures audio and plays synthesized responses.
Wake-word service: determines whether a candidate utterance should enter the assistant pipeline.
Speech-to-text service: converts audio into a transcript.
Intent service: maps a normalized transcript to a constrained intent and validates required parameters.
Policy and action adapter: checks the allowlist and invokes only approved home-automation operations.
Automation controller: owns device state and performs the requested operation.
Text-to-speech service: converts the response into audio.
Audit store: records request outcomes, denied commands, and action results according to a retention policy.

### flow
Microphone -> voice activity detection -> wake-word decision -> speech-to-text -> normalized transcript -> intent and slot recognition -> policy allowlist -> automation action -> response text -> text-to-speech -> speaker

### lab_mapping
The lab accepts typed text in place of microphone audio and speech-to-text. Its wake-phrase gate, intent matcher, action allowlist, local state file, response generation, and audit log model the policy-sensitive middle of a production pipeline.

### trust_boundaries
The satellite handles private room audio and should be treated as an untrusted edge device relative to the automation controller.
The transcript crossing from speech recognition to intent handling may contain sensitive speech.
The action adapter crosses from interpretation into state-changing authority and must authenticate, validate, and minimize privileges.
Remote access, cloud speech services, and third-party model endpoints introduce additional disclosure and authentication boundaries.

### failure_policy
Unknown, ambiguous, malformed, or wake-word-free input must fail closed and must not change controlled state. Loss of speech synthesis must not cause an action to be repeated.

## Required reading

- Home Assistant documentation: Assist voice pipeline overview, https://www.home-assistant.io/voice_control/
- Home Assistant developer documentation: Wyoming integration, https://www.home-assistant.io/integrations/wyoming/
- OpenAI Whisper repository documentation, https://github.com/openai/whisper
- Piper speech synthesis repository documentation, https://github.com/rhasspy/piper
- openWakeWord repository documentation, https://github.com/dscripka/openWakeWord

## References

- Home Assistant, Voice control documentation, https://www.home-assistant.io/voice_control/
- Home Assistant, Assist documentation, https://www.home-assistant.io/voice_control/voice_remote_local_assistant/
- Home Assistant, Wyoming Protocol integration documentation, https://www.home-assistant.io/integrations/wyoming/
- Home Assistant Developers, Assist pipeline documentation, https://developers.home-assistant.io/docs/voice/pipelines/
- OpenAI, Whisper source repository and documentation, https://github.com/openai/whisper
- rhasspy, Piper local neural text-to-speech repository, https://github.com/rhasspy/piper
- David Scripka, openWakeWord repository and documentation, https://github.com/dscripka/openWakeWord
- OWASP Foundation, Internet of Things Project, https://owasp.org/www-project-internet-of-things/
- NIST, Privacy Framework, https://www.nist.gov/privacy-framework
