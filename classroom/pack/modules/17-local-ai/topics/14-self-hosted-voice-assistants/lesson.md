# Lesson 17.14: Self-Hosted Voice Assistants

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Describe the wake word, speech-to-text, intent, action, and text-to-speech stages of a self-hosted voice assistant.

## Why this matters

Teach learners how a self-hosted voice assistant converts a spoken request into a controlled local action while preserving privacy, enforcing an action allowlist, and keeping cloud services optional. The lab builds a deterministic text-mode model of the voice pipeline so wake-word handling, intent recognition, state changes, audit logging, failure behavior, and verification can be studied without requiring a specific microphone, accelerator, speech model, or home-automation platform.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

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

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Topic path (do in order)

| Step | Activity | Purpose |
|---|---|---|
| 1 | [Reading](./reading.md) | Learn |
| 2 | This lesson (Feynman) | Explain |
| 3 | [Lab](./lab.md) | Practice |
| 4 | [Homework](./homework.md) | Apply |
| 5 | [Quiz](./quiz.md) | Test |
