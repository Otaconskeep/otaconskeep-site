# Lesson 17.03: Ollama Installation and Model Management

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the difference between the Ollama server, CLI client, model manifests, and content-addressed model blobs

## Why this matters

Install Ollama as an isolated, non-root application, run its API only on the loopback interface, and practice pulling, inspecting, copying, invoking, listing, and removing models without modifying files outside the class laboratory directory.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain Ollama to a classmate without using the words artificial intelligence, container, or daemon.

### model_explanation
Ollama is a local program with a listening server and a command-line client. The server stores named descriptions of models and the large shared files those descriptions reference. A client asks the server to download a model, report its metadata, or produce text from a prompt. Installing the executable does not automatically start the server, and downloading a model does not guarantee that the computer has enough memory to load it. Binding the server to 127.0.0.1 keeps requests on the same host, although other local programs may still reach it.

### check_questions
Why can the CLI be installed correctly while `ollama list` still fails?
Why might copying a model name use far less additional disk space than downloading another independent model?
Why is a SHA-256 value calculated after a download not automatically proof that the file is genuine?
Why can a model appear in `ollama list` but not in `ollama ps`?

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
