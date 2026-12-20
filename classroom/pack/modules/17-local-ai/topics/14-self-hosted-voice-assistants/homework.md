# Homework: Self-Hosted Voice Assistants

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.

## Requirements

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

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
