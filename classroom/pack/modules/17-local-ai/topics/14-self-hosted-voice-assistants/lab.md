# Lab: Self-Hosted Voice Assistants

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.

## Before you start

- Basic Linux command-line navigation
- Permission to create files under /opt/lab-classroom/class105/
- Python 3.9 or newer
- Basic understanding of JSON
- Familiarity with client-server concepts
- No microphone, GPU, container runtime, or cloud account is required for the deterministic lab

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

## Verification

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

## Security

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
