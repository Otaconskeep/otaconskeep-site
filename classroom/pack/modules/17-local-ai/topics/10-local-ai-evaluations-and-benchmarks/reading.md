# Reading: Local-AI Evaluations and Benchmarks

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain the difference between a correctness evaluation and a performance benchmark.

## Vocabulary

| Term | Meaning |
|---|---|
| Evaluation | A structured test that determines whether model output satisfies a defined criterion, such as exact equality with an expected string. |
| Benchmark | A repeatable measurement procedure, commonly used for latency, throughput, resource use, or quality comparisons under controlled conditions. |
| Exact match | A comparison in which every character must match, including capitalization, punctuation, leading spaces, trailing spaces, and newlines. |
| Preflight | A validation performed before timed work begins, such as confirming that the endpoint is local and the requested model appears in the models inventory. |
| Loopback | A host-local network destination. This lesson permits only the literal addresses 127.0.0.1 and ::1. |
| JSONL | A text format containing one complete JSON value per line, useful for appending independent evidence records. |
| Sentinel value | A conspicuous placeholder such as MODEL_ID_HERE that must be replaced before execution. |
| Warm-up effect | A change in measured behavior caused by initialization, model loading, cache population, or memory allocation during early requests. |
| Trust boundary | The point at which data moves between components with different security assumptions. A loopback listener is local, but it is not automatically trustworthy. |

## Instruction

A useful local-AI test begins with a precise question. Correctness evaluations ask whether an output meets a rule. Performance benchmarks ask how quickly or efficiently a system behaves under controlled conditions. Combining these without care creates misleading evidence: a fast answer can be wrong, while a correct first request can appear slow because the server is still loading a model. This lesson therefore records exact-match correctness and request latency as separate fields.

Reproducibility requires preserving inputs, model identity, endpoint policy, and raw evidence. The runner uses JSON cases with explicit prompts and expected strings. It does not trim output before comparison because whitespace may be meaningful. A response of " alpha " is different from "alpha". When the server omits token usage, the runner records JSON null. Zero would claim that the server measured no tokens, which is different from having no measurement.

The preflight is intentionally outside the timed section. It requests /v1/models, checks that the configured model identifier appears exactly, and only then sends timed chat requests. This prevents a model-loading error or misspelled identifier from being mistaken for benchmark data. The script does not claim that one latency sample is a universal model benchmark. Hardware, quantization, context length, generation length, server configuration, thermal state, concurrency, and warm-up all affect results.

Locality also needs enforcement. Merely starting with a localhost URL is insufficient because standard HTTP clients may follow a redirect to another host. The runner permits only literal 127.0.0.1 or ::1 addresses, rejects credentials, query strings, and fragments, requires the /v1 base path, installs a redirect-refusing handler, and limits each response body to one mebibyte. An IPv6 loopback URL must bracket the address, for example http://[::1]:8000/v1. These controls reduce accidental prompt disclosure, but they do not make an untrusted local process safe. Any process able to answer on the selected port can still read the prompts.

Evidence is appended rather than overwritten. Each JSONL record includes a run identifier, case identifier, model, timestamp, latency, exact-match result, expected text, actual text, and nullable token counts. Append preservation makes repeated runs auditable, while a no-follow file open prevents the evidence path from silently writing through a symbolic link. The included verification uses a loopback mock service so behavior can be tested without depending on model quality or inventing performance claims.

## Architecture

### components
cases.json: deterministic prompts and exact expected strings.
eval_runner.py: endpoint validation, model preflight, timed requests, exact comparison, and evidence writing.
Loopback OpenAI-compatible API: provides /v1/models and /v1/chat/completions.
evidence/results.jsonl: append-only records containing one JSON object per evaluated case.

### data_flow
The operator supplies a literal loopback /v1 endpoint and a real model identifier.
The runner validates the endpoint, model identifier, and all filesystem paths.
The runner requests /v1/models with redirects disabled and confirms an exact model-id match.
For each case, the runner starts a monotonic timer immediately before the chat request.
The response body is size-limited, parsed, and compared to expected_exact without normalization.
The runner appends one JSON record to evidence/results.jsonl without following symlinks.

### trust_boundaries
Only literal 127.0.0.1 and ::1 API hosts are accepted.
Redirects are refused even when the original URL is loopback.
All lesson files must resolve beneath /opt/lab-classroom/class101/.
A loopback service remains able to read every prompt sent to it and must be treated as a trusted local component.

## Required reading

- Python documentation: urllib.request, especially opener handlers and HTTPRedirectHandler behavior.
- Python documentation: json module and JSON Lines-style record processing.
- OpenAI API documentation for the models and chat completions response shapes.
- RFC 8259: The JavaScript Object Notation data interchange format.
- RFC 3986: URI generic syntax, including bracketed IPv6 host literals.

## References

- Python Software Foundation, urllib.request documentation: https://docs.python.org/3/library/urllib.request.html
- Python Software Foundation, json documentation: https://docs.python.org/3/library/json.html
- Python Software Foundation, time.perf_counter_ns documentation: https://docs.python.org/3/library/time.html#time.perf_counter_ns
- Python Software Foundation, pathlib documentation: https://docs.python.org/3/library/pathlib.html
- IETF RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- IETF RFC 3986, Uniform Resource Identifier Generic Syntax: https://www.rfc-editor.org/rfc/rfc3986
- OpenAI API reference, Models: https://platform.openai.com/docs/api-reference/models
- OpenAI API reference, Chat Completions: https://platform.openai.com/docs/api-reference/chat
