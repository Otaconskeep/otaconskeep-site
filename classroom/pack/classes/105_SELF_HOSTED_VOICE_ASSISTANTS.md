# Class 105: Self-Hosted Voice Assistants

**Learning objective:** Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.; Explain which stages process sensitive audio or transcript data.; Distinguish deterministic command matching from probabilistic speech and language models.; Implement a wake-phrase gate and explicit action allowlist.; Verify that requests without the wake phrase cannot change controlled state.; Inspect an append-only audit trail without exposing unnecessary secrets.; Identify safe integration boundaries for Home Assistant, MQTT, Wyoming, Whisper-compatible speech recognition, and Piper-compatible speech synthesis.; Plan rollback and failure behavior that leaves controlled devices in a known state.
**Bloom level:** Understand / Apply
**Track:** Home Automation and Private AI · **Difficulty:** intermediate · **Duration:** ~120 minutes · **Lab risk:** low
**Build output:** Teach learners how a self-hosted voice assistant converts a spoken request into a controlled local action while preserving privacy, enforcing an action allowlist, and keeping cloud services optional. The lab builds a deterministic text-mode model of the voice pipeline so wake-word handling, intent recognition, state changes, audit logging, failure behavior, and verification can be studied without requiring a specific microphone, accelerator, speech model, or home-automation platform.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Debian-family Linux distributions with Python 3.9 or newer
Ubuntu Server with Python 3.9 or newer
Fedora-family Linux distributions with Python 3.9 or newer
Other Linux systems that provide Python 3.9 or newer and writable access to /opt/lab-classroom/class105/

### runtime
Python standard library only; no third-party package installation is required.

### hardware
Any system capable of running Python 3.9 or newer. A microphone, speaker, GPU, neural accelerator, and automation hub are not required for this lab.

### optional_integrations
Home Assistant Assist
Wyoming-compatible wake-word, speech-to-text, and text-to-speech services
Whisper-compatible local speech recognition
Piper-compatible local speech synthesis
openWakeWord-compatible wake detection
A narrowly scoped local automation API

### limitations
The lab does not process real audio.
The lab uses exact deterministic phrases rather than natural-language inference.
The lab does not measure recognition quality or audio latency.
The lab controls only simulated state and does not connect to a production automation controller.
Optional production integrations may have version-specific requirements that must be checked against their current documentation.

## Learning objective

- Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.
- Explain which stages process sensitive audio or transcript data.
- Distinguish deterministic command matching from probabilistic speech and language models.
- Implement a wake-phrase gate and explicit action allowlist.
- Verify that requests without the wake phrase cannot change controlled state.
- Inspect an append-only audit trail without exposing unnecessary secrets.
- Identify safe integration boundaries for Home Assistant, MQTT, Wyoming, Whisper-compatible speech recognition, and Piper-compatible speech synthesis.
- Plan rollback and failure behavior that leaves controlled devices in a known state.

## Why this matters

Teach learners how a self-hosted voice assistant converts a spoken request into a controlled local action while preserving privacy, enforcing an action allowlist, and keeping cloud services optional. The lab builds a deterministic text-mode model of the voice pipeline so wake-word handling, intent recognition, state changes, audit logging, failure behavior, and verification can be studied without requiring a specific microphone, accelerator, speech model, or home-automation platform.

## Prerequisites

- Basic Linux command-line navigation
- Permission to create files under /opt/lab-classroom/class105/
- Python 3.9 or newer
- Basic understanding of JSON
- Familiarity with client-server concepts
- No microphone, GPU, container runtime, or cloud account is required for the deterministic lab

## Required reading

- Home Assistant documentation: Assist voice pipeline overview, https://www.home-assistant.io/voice_control/
- Home Assistant developer documentation: Wyoming integration, https://www.home-assistant.io/integrations/wyoming/
- OpenAI Whisper repository documentation, https://github.com/openai/whisper
- Piper speech synthesis repository documentation, https://github.com/rhasspy/piper
- openWakeWord repository documentation, https://github.com/dscripka/openWakeWord

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Design a production-ready voice assistant for two rooms without deploying it. Produce a data-flow diagram, network-zone plan, intent allowlist, credential plan, privacy notice, and failure test matrix.

### requirements
Include separate satellite, speech, intent, automation, and audit components.
Label every location where raw audio, transcripts, credentials, and device state exist.
Define at least eight ordinary intents and identify at least four prohibited high-impact intents.
Specify behavior for network loss, unavailable speech recognition, unavailable synthesis, duplicate requests, and automation timeouts.
Describe how users can physically mute each satellite and verify the mute state.
Create a measurement plan for latency, false acceptance, and false rejection using your own environment; do not invent results.
Explain how logs are rotated, retained, protected, and deleted.
State how the deterministic lab tests would be preserved after replacing typed text with real speech recognition.

### stretch_goal
Create a second lab-only adapter under /opt/lab-classroom/class105/ that accepts synonyms but still resolves them to the same three explicit intents. Add tests proving that ambiguous phrases remain rejected.

## Feynman teach-back

### prompt
Explain the assistant to a household member without using the words artificial intelligence, model, or pipeline.

### target_explanation
The room device listens for a chosen phrase. After hearing it, another local program writes down the request. A rule checker compares that text with a short list of permitted commands. Only a match can reach the home controller. The controller changes the device and sends back a sentence that the speaker can read aloud. If the phrase or command is unknown, nothing changes.

### check_your_explanation
Did you identify where audio becomes text?
Did you explain that a wake phrase is not identity verification?
Did you state that unknown requests must not change devices?
Did you distinguish a spoken confirmation from proof that an action succeeded?
Did you mention what information may be logged?

## Retrieval check

1. 1. What are the major stages between microphone capture and a spoken response in a self-hosted voice assistant?
2. 2. Why must a wake word not be treated as authentication?
3. 3. What is the security advantage of an action allowlist?
4. 4. In the lab, what should happen when the user says 'turn on lab light' without the configured wake phrase?
5. 5. What should happen when the user says 'hey otacon unlock the front door'?
6. 6. Which artifacts may contain private conversational information even when all processing is local?
7. 7. Why does the lab use deterministic typed input before adding speech recognition?
8. 8. What principle should govern the automation credential used by the action adapter?
9. 9. Why should text-to-speech failure not cause an action to be retried automatically?
10. 10. What should be measured in the real room instead of copied from unrelated performance claims?

## Guided lab

### scope
All files created or modified by this lab remain under /opt/lab-classroom/class105/. The program makes no network connections and controls only a simulated lab light represented by a JSON file.

### steps
### step
1

### title
Create the isolated lab directory

### commands
install -d -m 0750 /opt/lab-classroom/class105/
cd /opt/lab-classroom/class105/ && pwd

### explanation
The first command creates the only filesystem location this lab is permitted to mutate. If the current account lacks permission, run the directory creation through the homelab's approved privilege-management procedure.
### step
2

### title
Write the assistant policy

### commands
cd /opt/lab-classroom/class105/ && python3 - <<'PY'
from pathlib import Path
import json
base = Path('/opt/lab-classroom/class105')
config = {
    'assistant_name': 'Otacon Local',
    'wake_phrase': 'hey otacon',
    'device': 'lab light',
    'allowed_commands': {
        'turn on lab light': 'light_on',
        'turn off lab light': 'light_off',
        'what is the lab light status': 'light_status'
    }
}
(base / 'config.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
PY

### explanation
The JSON policy separates configuration from code and explicitly lists every phrase that may reach the simulated action layer.
### step
3

### title
Create the deterministic pipeline model

### commands
cd /opt/lab-classroom/class105/ && python3 - <<'PY'
from pathlib import Path
source = r'''#!/usr/bin/env python3
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "config.json"
STATE_PATH = BASE / "state.json"
AUDIT_PATH = BASE / "audit.jsonl"


def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def load_state():
    if not STATE_PATH.exists():
        return {"lab_light": "off"}
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    if state.get("lab_light") not in {"on", "off"}:
        raise ValueError("state.json contains an invalid lab_light value")
    return state


def save_state(state):
    temporary = BASE / "state.json.tmp"
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    temporary.replace(STATE_PATH)


def audit(event):
    event = {"time": datetime.now(timezone.utc).isoformat(), **event}
    with AUDIT_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")


def normalize(text):
    return " ".join(text.casefold().strip().split())


def process(text):
    config = load_config()
    normalized = normalize(text)
    wake = normalize(config["wake_phrase"])

    if normalized == wake:
        command = ""
    elif normalized.startswith(wake + " "):
        command = normalized[len(wake):].strip()
    else:
        result = {
            "outcome": "ignored",
            "intent": None,
            "state_changed": False,
            "response": "Wake phrase not detected."
        }
        audit({"input": normalized, **result})
        return result

    intent = config["allowed_commands"].get(command)
    if intent is None:
        result = {
            "outcome": "rejected",
            "intent": None,
            "state_changed": False,
            "response": "Command is not in the action allowlist."
        }
        audit({"input": normalized, "command": command, **result})
        return result

    state = load_state()
    changed = False
    if intent == "light_on":
        changed = state["lab_light"] != "on"
        state["lab_light"] = "on"
        save_state(state)
        response = "The lab light is on."
    elif intent == "light_off":
        changed = state["lab_light"] != "off"
        state["lab_light"] = "off"
        save_state(state)
        response = "The lab light is off."
    elif intent == "light_status":
        response = f"The lab light is {state['lab_light']}."
    else:
        raise RuntimeError("Configured intent has no implementation")

    result = {
        "outcome": "accepted",
        "intent": intent,
        "state_changed": changed,
        "response": response
    }
    audit({"input": normalized, "command": command, **result})
    return result


def self_test():
    save_state({"lab_light": "off"})

    no_wake = process("turn on lab light")
    assert no_wake["outcome"] == "ignored"
    assert load_state()["lab_light"] == "off"

    turn_on = process("HEY OTACON   turn on lab light")
    assert turn_on["outcome"] == "accepted"
    assert turn_on["intent"] == "light_on"
    assert load_state()["lab_light"] == "on"

    status = process("hey otacon what is the lab light status")
    assert status["response"] == "The lab light is on."
    assert status["state_changed"] is False

    unknown = process("hey otacon unlock the front door")
    assert unknown["outcome"] == "rejected"
    assert load_state()["lab_light"] == "on"

    turn_off = process("hey otacon turn off lab light")
    assert turn_off["outcome"] == "accepted"
    assert load_state()["lab_light"] == "off"
    print("PASS: wake gate, allowlist, state handling, rejection, and audit path verified")


def main():
    parser = argparse.ArgumentParser(description="Deterministic local voice-pipeline model")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("utterance", nargs="*")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return
    if args.utterance:
        print(json.dumps(process(" ".join(args.utterance)), indent=2))
        return

    print("Type an utterance, or press Ctrl-D to exit.")
    try:
        while True:
            print(json.dumps(process(input("> ")), indent=2))
    except EOFError:
        print()


if __name__ == "__main__":
    main()
'''
Path('/opt/lab-classroom/class105/assistant.py').write_text(source, encoding='utf-8')
PY
cd /opt/lab-classroom/class105/ && python3 -m py_compile assistant.py

### explanation
Compilation catches Python syntax errors. Python may create a __pycache__ directory, but it remains within the authorized class directory.
### step
4

### title
Run the automated checks

### commands
cd /opt/lab-classroom/class105/ && python3 assistant.py --self-test

### explanation
The test demonstrates that missing wake phrases are ignored, allowlisted actions change state, status requests do not change state, and a sensitive unlisted request is rejected.
### step
5

### title
Exercise individual requests

### commands
cd /opt/lab-classroom/class105/ && python3 assistant.py hey otacon turn on lab light
cd /opt/lab-classroom/class105/ && python3 assistant.py hey otacon what is the lab light status
cd /opt/lab-classroom/class105/ && python3 assistant.py hey otacon unlock the front door
cd /opt/lab-classroom/class105/ && python3 assistant.py turn off lab light

### explanation
Compare accepted, rejected, and ignored outcomes. The rejected door request and the wake-word-free light request must not alter the simulated light.
### step
6

### title
Inspect state and audit evidence

### commands
cd /opt/lab-classroom/class105/ && python3 -m json.tool state.json
cd /opt/lab-classroom/class105/ && python3 - <<'PY'
from pathlib import Path
import json
path = Path('/opt/lab-classroom/class105/audit.jsonl')
for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
    event = json.loads(line)
    print(number, event['outcome'], event.get('intent'), event['state_changed'], event['response'])
PY

### explanation
The audit reader parses each line as JSON instead of relying on visual inspection of unstructured text.

### production_extension
To extend this design, connect a real speech-to-text component only to the process input boundary and connect the response field to text-to-speech. Replace the simulated state adapter with a narrowly scoped, authenticated automation API. Preserve the wake gate, allowlist, fail-closed behavior, audit policy, and deterministic tests. Do not give a speech model or general-purpose language model unrestricted access to an administrator token.

## Expected results

- Python compilation completes without output or errors.
- The self-test prints: PASS: wake gate, allowlist, state handling, rejection, and audit path verified
- An allowlisted request containing the wake phrase returns an accepted outcome and the matching intent.
- The front-door request returns a rejected outcome because it is absent from the allowlist.
- The request without the wake phrase returns an ignored outcome.
- The final state remains confined to /opt/lab-classroom/class105/state.json.
- The audit log contains JSON records for accepted, rejected, and ignored requests.

## Verification checkpoints

- [ ] Run `cd /opt/lab-classroom/class105/ && python3 assistant.py --self-test` and confirm that it exits successfully with the PASS message.
- [ ] Run `cd /opt/lab-classroom/class105/ && python3 -m json.tool config.json` and confirm that exactly three commands are allowlisted.
- [ ] Run `cd /opt/lab-classroom/class105/ && python3 -m json.tool state.json` and confirm that lab_light is either on or off.
- [ ] Run `cd /opt/lab-classroom/class105/ && python3 assistant.py hey otacon unlock the front door` and confirm that outcome is rejected and state_changed is false.
- [ ] Run `cd /opt/lab-classroom/class105/ && python3 assistant.py turn on lab light` and confirm that outcome is ignored and state_changed is false.
- [ ] Parse every audit line with Python or another JSON parser and confirm that no malformed record is present.
- [ ] Confirm that the lab did not require a microphone, network listener, external package installation, or cloud credential.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Creating /opt/lab-classroom/class105/ reports permission denied. | The current account does not have write permission under /opt/lab-classroom/. | Use the homelab's approved privilege-management process to create only /opt/lab-classroom/class105/, assign it to the learner account, and then continue without broadening permissions elsewhere. |
| The python3 command is not found. | Python 3 is not installed or is not available through the current PATH. | Install a distribution-supported Python 3.9 or newer package through the host's normal package-management process, then confirm `python3 --version`. Do not download and execute an unreviewed installation script. |
| Python reports that config.json cannot be found. | The configuration step was skipped, failed, or wrote to a different directory. | Repeat the configuration creation step exactly and confirm that /opt/lab-classroom/class105/config.json exists. |
| A spoken-style command is ignored. | The typed request did not begin with the configured wake phrase. | Inspect wake_phrase in config.json and begin the request with that exact phrase. Remember that the lab normalizes capitalization and repeated whitespace, but it does not guess alternate wake phrases. |
| A request containing the wake phrase is rejected. | The remaining command is not an exact key in allowed_commands. | Compare the normalized command with the allowlist. Add new commands only after defining a corresponding implemented intent and an authorization policy. |
| The self-test reports an assertion failure after the code was edited. | An edit changed fail-closed behavior, intent mapping, response text, or state handling. | Review the edited function against the original policy contract. Restore wake-word rejection, exact allowlist matching, valid state values, and non-mutating status behavior before integrating audio. |
| state.json contains an invalid value and the program stops. | The state file was manually edited or partially replaced by another process. | Move the invalid state file to a diagnostic filename within /opt/lab-classroom/class105/, write a valid JSON object with lab_light set to on or off, and rerun the self-test. |
| Real speech recognition later produces inconsistent commands. | Acoustics, model choice, microphone placement, noise, or vocabulary differs from the deterministic text lab. | Collect consented local test phrases, inspect transcripts before the intent stage, tune the audio stage independently, and retain exact allowlist enforcement at the action boundary. |

## Security considerations

### principles
Treat wake-word detection as activation logic, not user authentication.
Use least-privilege credentials between the action adapter and the automation controller.
Allowlist intents and devices; reject unknown or ambiguous requests.
Keep lock, alarm, payment, account, and other high-impact operations outside ordinary voice control unless an independent authorization control is present.
Bind voice services only to required interfaces and isolate satellites from management networks where practical.
Encrypt authenticated traffic that crosses an untrusted network segment.
Do not place long-lived administrator tokens in transcripts, command examples, or general logs.
Set explicit retention periods for raw audio, transcripts, and audit data.
Patch the operating system, voice services, models, and automation integrations through reviewed release processes.
Test behavior when speech recognition, synthesis, automation, or networking is unavailable.

### privacy_model
Raw audio is the most sensitive artifact, but transcripts can reveal the same private content in searchable form. Disable retention unless it serves a defined purpose, disclose recording behavior to household members and guests, and provide a physical mute control whose state can be verified independently of software.

### lab_controls
The lab opens no network sockets, invokes no external services, stores no audio, uses no credentials, and limits all files to /opt/lab-classroom/class105/. The audit log intentionally records normalized typed input to demonstrate why transcript retention must be governed.

### production_warning
Never expose an unauthenticated action endpoint to a satellite VLAN, the public internet, or a general-purpose language model. A fluent response is not evidence that an action was authorized or completed.

## Rollback

### goal
Disable the lab while preserving evidence and allowing later restoration.

### steps
Stop any interactive assistant.py process with Ctrl-C or end-of-file.
Run `cd /opt/lab-classroom/class105/ && mv config.json config.json.disabled` to prevent further normal operation while retaining the policy.
If code changes caused a regression and a reviewed copy exists inside the class directory, restore that copy and rerun the self-test before re-enabling the configuration.
To re-enable the unchanged lab, run `cd /opt/lab-classroom/class105/ && mv config.json.disabled config.json` and then run the self-test.
Retain audit.jsonl until its review or retention requirement is satisfied. Do not copy it to a less protected location because it contains transcript-like input.

### state_effect
Rollback does not operate a real device. The simulated lab-light state remains in state.json for inspection.

### scope_assurance
Every rollback mutation remains within /opt/lab-classroom/class105/.

## Video narration notes

Begin with a diagram showing a room satellite on the left and an automation controller on the right. Trace a request through voice activity detection, wake-word detection, speech-to-text, intent matching, policy enforcement, action execution, and text-to-speech. Emphasize that each arrow is a trust boundary and that the wake word is not proof of identity. Next, open config.json and point out the three-command allowlist. Explain that the class intentionally substitutes typed text for audio so the authorization contract can be tested without acoustic variability. Run the self-test and pause on the PASS result. Then issue an accepted light command, the rejected front-door command, and a light command without the wake phrase. Compare the outcome and state_changed fields. Open state.json to show that the only controlled resource is a simulated light. Parse audit.jsonl and explain both its diagnostic value and its privacy cost. Finish by mapping typed input to a future local speech-to-text adapter and the response field to text-to-speech. Warn that adding a language model does not remove the need for an allowlist, narrow credentials, network segmentation, retention limits, and independent authorization for high-impact actions.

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
