# Class 101: Local-AI Evaluations and Benchmarks

**Learning objective:** Explain the difference between a correctness evaluation and a performance benchmark.; Create deterministic evaluation cases with exact expected responses.; Perform a loopback-only model inventory preflight before starting timed requests.; Reject redirects so a loopback server cannot redirect prompts to a remote host.; Cap HTTP response size to limit memory consumption from malformed or hostile services.; Record latency, exact-match status, and token counts in append-only JSONL evidence.; Represent unavailable token counts as JSON null rather than inventing zero values.; Verify exact whitespace handling, evidence preservation, URL rejection, and sentinel-model rejection.
**Bloom level:** Understand / Apply
**Track:** Local AI Operations · **Difficulty:** beginner · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Build a small, reproducible evaluation harness for an OpenAI-compatible local inference endpoint. The lab distinguishes correctness checks from performance measurements, preserves exact whitespace, records missing usage data as JSON null, verifies that the requested model is actually loaded, and produces append-only JSONL evidence without sending prompts outside the loopback trust boundary.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-02-20
**Compatibility:** ### operating_systems
Linux distributions with a writable /opt directory

### python
Python 3.10 or newer

### api
OpenAI-compatible service implementing GET /v1/models and POST /v1/chat/completions

### network
Literal loopback HTTP endpoint on 127.0.0.1 or ::1 with an explicit port

### limitations
The lesson does not support remote inference endpoints.
The lesson does not support streaming chat responses.
Exact-match cases require sufficiently deterministic server and model behavior.
O_NOFOLLOW protection depends on operating-system support.

## Learning objective

- Explain the difference between a correctness evaluation and a performance benchmark.
- Create deterministic evaluation cases with exact expected responses.
- Perform a loopback-only model inventory preflight before starting timed requests.
- Reject redirects so a loopback server cannot redirect prompts to a remote host.
- Cap HTTP response size to limit memory consumption from malformed or hostile services.
- Record latency, exact-match status, and token counts in append-only JSONL evidence.
- Represent unavailable token counts as JSON null rather than inventing zero values.
- Verify exact whitespace handling, evidence preservation, URL rejection, and sentinel-model rejection.

## Why this matters

Build a small, reproducible evaluation harness for an OpenAI-compatible local inference endpoint. The lab distinguishes correctness checks from performance measurements, preserves exact whitespace, records missing usage data as JSON null, verifies that the requested model is actually loaded, and produces append-only JSONL evidence without sending prompts outside the loopback trust boundary.

## Prerequisites

- A Linux host with Python 3.10 or newer.
- Permission to create and remove /opt/lab-classroom/class101/.
- A local OpenAI-compatible HTTP API listening on 127.0.0.1 or ::1.
- A model already loaded by that local API.
- Basic familiarity with JSON, shell commands, and HTTP endpoints.

## Required reading

- Python documentation: urllib.request, especially opener handlers and HTTPRedirectHandler behavior.
- Python documentation: json module and JSON Lines-style record processing.
- OpenAI API documentation for the models and chat completions response shapes.
- RFC 8259: The JavaScript Object Notation data interchange format.
- RFC 3986: URI generic syntax, including bracketed IPv6 host literals.

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Add a third deterministic case whose expected output contains an embedded newline. Run the local evaluation twice and inspect the resulting JSONL records.

### requirements
Keep every created or modified file beneath /opt/lab-classroom/class101/.
Do not trim or normalize the expected or actual output.
Document the model identifier, local endpoint, server software, and relevant generation settings.
Explain why the two measured latencies may differ without claiming that either value is a universal benchmark.
Confirm that both runs remain present in the evidence file.
Explain why a missing token count must remain null rather than becoming zero.

### extension
Design a separate warm-up phase whose records are clearly labeled and excluded from the measured sample set. Explain the policy before implementing it.

## Feynman teach-back

Imagine testing a student with two separate questions. First ask, “Did the student write exactly the requested answer?” That is the correctness evaluation. Then ask, “How long did the answer take?” That is the performance measurement. The runner keeps these facts separate. Before using the stopwatch, it asks the local server which models are available and confirms the requested model by exact name. It then sends each prompt, measures that request, and compares every output character with the expected string. Spaces count. Each result is added to a notebook instead of erasing older pages. If the server reports token counts, the runner records them. If a count is missing, it records JSON null, meaning “not available”; it never changes missing evidence into zero. The runner only contacts literal loopback addresses, refuses redirects that could move a prompt off-host, and stops oversized responses. This makes the notebook useful evidence, but it does not prove that the local server itself is trustworthy or that one measured latency applies to other hardware.

## Retrieval check

1. 1. What is the main difference between a correctness evaluation and a performance benchmark?
2. 2. Why does the runner perform the models inventory preflight before starting the timed chat request?
3. 3. Why is trimming model output before exact comparison inappropriate in this lesson?
4. 4. How must an IPv6 loopback endpoint be written for port 8000 and the /v1 base path?
5. 5. Why does restricting the original URL to loopback remain insufficient if redirects are followed?
6. 6. What JSON value should represent a token count omitted by the server, and why?
7. 7. What property of JSONL makes it useful for preserving repeated evaluation runs?
8. 8. Does a loopback-only URL prove that the service receiving prompts is trustworthy?
9. 9. Why does the runner cap response size before JSON parsing?

## Guided lab

### workspace
/opt/lab-classroom/class101/

### steps
### step
1

### title
Create the isolated workspace and readable test cases

### explanation
The single-quoted heredoc writes JSON literally, so shell expansion and dense escaped shell quoting are avoided. The first case deliberately includes leading and trailing spaces. The second case provides a simple control value.

### commands
mkdir -p /opt/lab-classroom/class101/evidence
cat > /opt/lab-classroom/class101/cases.json <<'JSON'
[
  {
    "id": "preserve-surrounding-space",
    "prompt": "Reply with the word alpha surrounded by exactly one leading and one trailing space.",
    "expected_exact": " alpha "
  },
  {
    "id": "lowercase-beta",
    "prompt": "Reply with exactly: beta",
    "expected_exact": "beta"
  }
]
JSON
### step
2

### title
Install the evaluation runner

### explanation
The runner is organized into small functions. The first block validates paths, URLs, and model identifiers. The second block performs bounded HTTP requests with redirects disabled. The third block checks the model inventory before timing. The final block times chat requests and appends evidence. Comments in the file mark these responsibilities.

### commands
cat > /opt/lab-classroom/class101/eval_runner.py <<'PY'
#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

ROOT = pathlib.Path('/opt/lab-classroom/class101').resolve()
MAX_RESPONSE_BYTES = 1024 * 1024
SENTINELS = {'model_id_here', 'your-model', 'your_model', 'replace-me', 'changeme'}

# Block 1: validate every operator-controlled value before network or file work.
def confined_path(value):
    path = pathlib.Path(value).resolve(strict=False)
    try:
        path.relative_to(ROOT)
    except ValueError as exc:
        raise ValueError(f'path is outside {ROOT}: {value}') from exc
    return path


def validate_model(model):
    if not model or model.strip() != model or model.lower() in SENTINELS:
        raise ValueError('model id is empty, padded, or a forbidden sentinel value')
    return model


def validate_endpoint(value):
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme != 'http':
        raise ValueError('endpoint scheme must be http')
    if parsed.hostname not in {'127.0.0.1', '::1'}:
        raise ValueError('endpoint must use literal 127.0.0.1 or ::1')
    if parsed.username is not None or parsed.password is not None:
        raise ValueError('endpoint credentials are not allowed')
    if parsed.port is None:
        raise ValueError('endpoint must include an explicit port')
    if parsed.query or parsed.fragment or parsed.params:
        raise ValueError('endpoint query, parameters, and fragment are not allowed')
    if parsed.path.rstrip('/') != '/v1':
        raise ValueError('endpoint path must be /v1')
    return value.rstrip('/')


# Block 2: refuse redirects and cap every response before JSON parsing.
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def request_json(url, method='GET', payload=None, timeout=30):
    body = None if payload is None else json.dumps(payload).encode('utf-8')
    headers = {'Accept': 'application/json'}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    with OPENER.open(request, timeout=timeout) as response:
        declared = response.headers.get('Content-Length')
        if declared is not None and int(declared) > MAX_RESPONSE_BYTES:
            raise ValueError('response Content-Length exceeds limit')
        raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError('response body exceeds limit')
    return json.loads(raw.decode('utf-8'))


# Block 3: inventory preflight occurs before any timed completion request.
def model_preflight(endpoint, model):
    inventory = request_json(endpoint + '/models')
    entries = inventory.get('data')
    if not isinstance(entries, list):
        raise ValueError('models response does not contain a data array')
    ids = {item.get('id') for item in entries if isinstance(item, dict)}
    if model not in ids:
        raise ValueError(f'model is not present in loopback inventory: {model}')


def nullable_count(usage, key):
    if not isinstance(usage, dict):
        return None
    value = usage.get(key)
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def append_record(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    if hasattr(os, 'O_NOFOLLOW'):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags, 0o600)
    with os.fdopen(descriptor, 'a', encoding='utf-8') as handle:
        handle.write(json.dumps(record, ensure_ascii=False, separators=(',', ':')) + '\n')
        handle.flush()
        os.fsync(handle.fileno())


# Block 4: time only chat work, compare exact strings, and append evidence.
def run(endpoint, model, cases_path, evidence_path):
    endpoint = validate_endpoint(endpoint)
    model = validate_model(model)
    cases_path = confined_path(cases_path)
    evidence_path = confined_path(evidence_path)
    cases = json.loads(cases_path.read_text(encoding='utf-8'))
    if not isinstance(cases, list) or not cases:
        raise ValueError('cases must be a non-empty JSON array')

    model_preflight(endpoint, model)
    run_id = str(uuid.uuid4())
    passed = 0

    for case in cases:
        if not isinstance(case, dict):
            raise ValueError('each case must be an object')
        case_id = case.get('id')
        prompt = case.get('prompt')
        expected = case.get('expected_exact')
        if not all(isinstance(item, str) for item in (case_id, prompt, expected)):
            raise ValueError('case id, prompt, and expected_exact must be strings')

        payload = {
            'model': model,
            'messages': [{'role': 'user', 'content': prompt}],
            'temperature': 0
        }
        started = time.perf_counter_ns()
        response = request_json(endpoint + '/chat/completions', method='POST', payload=payload)
        latency_ms = (time.perf_counter_ns() - started) / 1_000_000
        actual = response['choices'][0]['message']['content']
        if not isinstance(actual, str):
            raise ValueError('assistant content is not a string')
        exact_match = actual == expected
        passed += int(exact_match)
        usage = response.get('usage')
        record = {
            'schema_version': 1,
            'run_id': run_id,
            'recorded_at': dt.datetime.now(dt.timezone.utc).isoformat(),
            'case_id': case_id,
            'model': model,
            'latency_ms': round(latency_ms, 3),
            'exact_match': exact_match,
            'expected_exact': expected,
            'actual': actual,
            'prompt_tokens': nullable_count(usage, 'prompt_tokens'),
            'completion_tokens': nullable_count(usage, 'completion_tokens'),
            'total_tokens': nullable_count(usage, 'total_tokens')
        }
        append_record(evidence_path, record)

    print(json.dumps({'run_id': run_id, 'cases': len(cases), 'exact_matches': passed}))
    return 0 if passed == len(cases) else 2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--endpoint', required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--cases', default=str(ROOT / 'cases.json'))
    parser.add_argument('--evidence', default=str(ROOT / 'evidence' / 'results.jsonl'))
    args = parser.parse_args()
    return run(args.endpoint, args.model, args.cases, args.evidence)


if __name__ == '__main__':
    raise SystemExit(main())
PY
### step
3

### title
Perform the loopback-only models preflight manually

### explanation
Set ENDPOINT to the local API base and MODEL to an exact identifier returned by that API. Use http://127.0.0.1:PORT/v1 for IPv4. The IPv6 loopback literal must be bracketed, as in http://[::1]:8000/v1. This manual inventory view occurs before the timed runner and helps catch a wrong port or model name.

### commands
cd /opt/lab-classroom/class101
ENDPOINT='http://127.0.0.1:8000/v1'; MODEL='replace-with-an-exact-model-id'; export ENDPOINT MODEL
python3 -c "import json,os,sys; sys.path.insert(0,'/opt/lab-classroom/class101'); import eval_runner as r; e=r.validate_endpoint(os.environ['ENDPOINT']); data=r.request_json(e+'/models'); print(json.dumps(data,indent=2))"
python3 -c "import os,sys; sys.path.insert(0,'/opt/lab-classroom/class101'); import eval_runner as r; r.model_preflight(r.validate_endpoint(os.environ['ENDPOINT']),r.validate_model(os.environ['MODEL'])); print('model preflight passed')"
### step
4

### title
Run the timed evaluation

### explanation
Only execute this after replacing the example model value with an exact inventory identifier. The built-in preflight runs again before timing. Exit status 0 means every case matched exactly; exit status 2 means the run completed but at least one exact comparison failed.

### commands
cd /opt/lab-classroom/class101
python3 eval_runner.py --endpoint "$ENDPOINT" --model "$MODEL" --cases /opt/lab-classroom/class101/cases.json --evidence /opt/lab-classroom/class101/evidence/results.jsonl
python3 -c "import json,pathlib; p=pathlib.Path('/opt/lab-classroom/class101/evidence/results.jsonl'); [print(json.dumps(json.loads(line),indent=2,ensure_ascii=False)) for line in p.read_text(encoding='utf-8').splitlines()]"

## Expected results

- The manual preflight prints a models inventory and reports model preflight passed only when the configured identifier is present exactly.
- The runner refuses non-loopback hosts, unbracketed IPv6 URL syntax, redirects, sentinel model identifiers, and paths outside the class workspace.
- Each completed case adds one JSON object to /opt/lab-classroom/class101/evidence/results.jsonl.
- The exact_match field reflects character-for-character equality, including leading and trailing whitespace.
- Token fields contain non-negative integers when supplied by the API and JSON null when the corresponding count is absent or invalid.
- Repeated runs preserve existing evidence lines and append new records with a new run_id.
- Observed latency values are local measurements for the current setup and are not presented as universal or comparative benchmark claims.

## Verification checkpoints

- [ ] python3 -m py_compile /opt/lab-classroom/class101/eval_runner.py
- [ ] cd /opt/lab-classroom/class101 && cat > verify_runner.py <<'PY'
import http.server
import json
import pathlib
import subprocess
import threading

ROOT = pathlib.Path('/opt/lab-classroom/class101')
cases = ROOT / 'verification-cases.json'
evidence = ROOT / 'evidence' / 'verification-results.jsonl'
cases.write_text(json.dumps([
    {'id':'space','prompt':'space','expected_exact':' alpha '},
    {'id':'intentional-mismatch','prompt':'other','expected_exact':'BETA'}
]), encoding='utf-8')
if evidence.exists() or evidence.is_symlink():
    evidence.unlink()

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def do_GET(self):
        if self.path == '/v1/models':
            body = json.dumps({'data':[{'id':'demo-model'}]}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)
    def do_POST(self):
        length = int(self.headers.get('Content-Length','0'))
        request = json.loads(self.rfile.read(length))
        prompt = request['messages'][0]['content']
        actual = ' alpha ' if prompt == 'space' else 'beta'
        response = {'choices':[{'message':{'content':actual}}]}
        if prompt == 'space':
            response['usage'] = {'prompt_tokens':3,'completion_tokens':1,'total_tokens':4}
        body = json.dumps(response).encode()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
endpoint = f'http://127.0.0.1:{server.server_port}/v1'
command = ['python3',str(ROOT/'eval_runner.py'),'--endpoint',endpoint,'--model','demo-model','--cases',str(cases),'--evidence',str(evidence)]
first = subprocess.run(command, capture_output=True, text=True)
assert first.returncode == 2, (first.stdout, first.stderr)
first_bytes = evidence.read_bytes()
first_records = [json.loads(line) for line in evidence.read_text(encoding='utf-8').splitlines()]
assert [item['exact_match'] for item in first_records] == [True, False]
assert first_records[0]['actual'] == ' alpha '
assert first_records[0]['expected_exact'] == ' alpha '
assert first_records[1]['prompt_tokens'] is None
assert first_records[1]['completion_tokens'] is None
assert first_records[1]['total_tokens'] is None
second = subprocess.run(command, capture_output=True, text=True)
assert second.returncode == 2, (second.stdout, second.stderr)
second_bytes = evidence.read_bytes()
assert second_bytes.startswith(first_bytes)
second_records = [json.loads(line) for line in evidence.read_text(encoding='utf-8').splitlines()]
assert len(second_records) == 4
assert second_records[0:2] == first_records
assert second_records[0]['run_id'] != second_records[2]['run_id']
server.shutdown()
server.server_close()
print('runner exact-match, nullable-token, and append-preservation checks passed')
PY
python3 verify_runner.py
- [ ] cd /opt/lab-classroom/class101 && if python3 eval_runner.py --endpoint http://example.com:8000/v1 --model demo-model --cases /opt/lab-classroom/class101/cases.json --evidence /opt/lab-classroom/class101/evidence/nonloop.jsonl >/dev/null 2>&1; then echo 'non-loopback URL was incorrectly accepted' >&2; exit 1; else test ! -e /opt/lab-classroom/class101/evidence/nonloop.jsonl; fi
- [ ] cd /opt/lab-classroom/class101 && if python3 eval_runner.py --endpoint http://127.0.0.1:9/v1 --model MODEL_ID_HERE --cases /opt/lab-classroom/class101/cases.json --evidence /opt/lab-classroom/class101/evidence/sentinel.jsonl >/dev/null 2>&1; then echo 'sentinel model was incorrectly accepted' >&2; exit 1; else test ! -e /opt/lab-classroom/class101/evidence/sentinel.jsonl; fi
- [ ] cd /opt/lab-classroom/class101 && cat > verify_redirect.py <<'PY'
import http.server
import pathlib
import subprocess
import threading

root = pathlib.Path('/opt/lab-classroom/class101')
evidence = root / 'evidence' / 'redirect.jsonl'
if evidence.exists() or evidence.is_symlink():
    evidence.unlink()
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def do_GET(self):
        self.send_response(302)
        self.send_header('Location','http://example.com/v1/models')
        self.end_headers()
server = http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
endpoint = f'http://127.0.0.1:{server.server_port}/v1'
result = subprocess.run(['python3',str(root/'eval_runner.py'),'--endpoint',endpoint,'--model','demo-model','--cases',str(root/'cases.json'),'--evidence',str(evidence)],capture_output=True,text=True)
server.shutdown()
server.server_close()
assert result.returncode != 0
assert not evidence.exists()
print('redirect refusal check passed')
PY
python3 verify_redirect.py
- [ ] python3 -c "import json,pathlib; p=pathlib.Path('/opt/lab-classroom/class101/evidence/verification-results.jsonl'); rows=[json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]; assert len(rows)==4; assert [r['exact_match'] for r in rows]==[True,False,True,False]; assert rows[0]['actual']==' alpha '; assert rows[1]['total_tokens'] is None; print('evidence schema checks passed')"

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The endpoint is rejected even though it uses localhost. | The runner accepts only literal 127.0.0.1 or ::1 and intentionally rejects hostnames because name resolution can change the destination. | Use http://127.0.0.1:PORT/v1 or the bracketed IPv6 form http://[::1]:PORT/v1. |
| The IPv6 endpoint fails to parse or reports a missing port. | The ::1 literal was not enclosed in brackets. | Use a URL such as http://[::1]:8000/v1. Brackets distinguish the IPv6 address colons from the port separator. |
| The preflight says that the model is not present. | The configured model string does not exactly match an id in the /v1/models response, or the model has not been loaded. | Inspect the manual inventory output, load the intended model if necessary, and copy its id exactly without added whitespace. |
| The runner rejects the model before connecting. | The value is empty, padded with whitespace, or is a forbidden placeholder such as MODEL_ID_HERE or replace-me. | Replace the placeholder with an exact model identifier returned by the local models inventory. |
| A visually correct answer has exact_match set to false. | The strings differ in capitalization, punctuation, leading whitespace, trailing whitespace, or newlines. | Inspect expected_exact and actual with a representation that exposes whitespace. Keep the exact comparison for deterministic tests rather than trimming the data. |
| Token fields are null. | The server omitted usage information or supplied a value that was not a non-negative integer. | Treat null as unavailable evidence. Enable usage reporting in the local API if supported; do not replace missing counts with zero. |
| The request fails with an HTTP redirect error. | The local service returned a redirect, possibly because the base path or proxy configuration is wrong. | Correct the local service so /v1/models and /v1/chat/completions respond directly. Do not enable redirect following because it could send prompts outside loopback. |
| The runner reports that the response exceeds the limit. | The service returned more than one mebibyte, an incorrect Content-Length, or an unexpected non-API document. | Check the selected port and local API logs. Reduce the response at the service rather than removing the safety cap for this lesson. |
| Evidence writing fails with a symbolic-link or path error. | The evidence path is a symlink or resolves outside the class workspace. | Remove the unexpected link during rollback, recreate the evidence directory under /opt/lab-classroom/class101/, and rerun the verification. |

## Security considerations

### controls
The network allowlist accepts only literal 127.0.0.1 and ::1 addresses.
IPv6 loopback must use bracketed URL syntax, such as http://[::1]:8000/v1.
HTTP redirects are refused. This is required because a normal urllib opener can follow a response from localhost to a remote URL and disclose prompts.
Responses are capped at one mebibyte using both Content-Length inspection and bounded reading.
URL credentials, query strings, fragments, and unexpected base paths are rejected.
Filesystem inputs and outputs must resolve beneath /opt/lab-classroom/class101/.
Evidence is opened in append mode with no-follow behavior when the operating system supports it.
Evidence files are created with owner-only permissions by the runner.

### limitations
Loopback restriction does not authenticate the process listening on the selected port. A malicious or compromised local process can read prompts and fabricate responses.
Redirect refusal prevents HTTP redirect exfiltration but does not validate the behavior or implementation of the loopback service itself.
The response cap limits memory exposure; it does not prove that returned JSON is truthful.
Prompts and model outputs may contain sensitive information and remain in the evidence file until rollback.
The runner uses plain HTTP because traffic is confined to loopback; it does not provide application-level authentication.

## Rollback

### goal
Remove the complete class workspace, including unexpected regular files, nested directories, bytecode caches, evidence subdirectories, and symbolic links.

### command
python3 -c "import os,pathlib,shutil; p=pathlib.Path('/opt/lab-classroom/class101'); (p.unlink() if p.is_symlink() or p.is_file() else shutil.rmtree(p)) if os.path.lexists(p) else None; assert not os.path.lexists(p), 'workspace still exists'"

### verification
test ! -e /opt/lab-classroom/class101 && test ! -L /opt/lab-classroom/class101

### notes
This rollback does not rely on empty-directory removal. Recursive traversal handles unexpected files and subdirectories, while symbolic links are unlinked rather than followed. Success is claimed only after an assertion confirms that the workspace path no longer exists in any form.

## Video narration notes

Welcome to Class 101 on local-AI evaluations and benchmarks. We begin by separating correctness from speed. A response can be fast and wrong, or correct and slow because the model is warming up. Our case file therefore states exact expected text, while the evidence file records correctness and latency as separate fields.

The workspace is confined to /opt/lab-classroom/class101. We create cases.json with a single-quoted heredoc so the JSON remains readable and the shell does not expand its contents. One case deliberately expects spaces around a word. That lets us prove that the runner compares the real output rather than stripping whitespace.

Next, examine the runner in four blocks. Validation accepts only literal IPv4 or IPv6 loopback addresses. Remember that an IPv6 URL needs brackets: http://[::1]:8000/v1. The HTTP block disables redirects and limits responses to one mebibyte. Redirect refusal matters because a local response could otherwise direct the client to a remote host. The preflight block calls the models endpoint before any timing begins and requires an exact model identifier. The execution block times each chat request, compares exact strings, and appends one JSON object per case.

When usage data is absent, token fields are null. Null means no count was provided. It must not be rewritten as zero. Repeated runs append new records with new run identifiers, preserving prior evidence.

Finally, the verification suite uses a temporary loopback mock server. It proves that surrounding spaces are preserved, an intentional mismatch remains false, missing token values remain null, a second run preserves the first run, redirects are refused, non-loopback URLs are rejected, and sentinel model identifiers fail before network use. These checks test the harness itself without inventing model-quality or performance claims.

## References

- Python Software Foundation, urllib.request documentation: https://docs.python.org/3/library/urllib.request.html
- Python Software Foundation, json documentation: https://docs.python.org/3/library/json.html
- Python Software Foundation, time.perf_counter_ns documentation: https://docs.python.org/3/library/time.html#time.perf_counter_ns
- Python Software Foundation, pathlib documentation: https://docs.python.org/3/library/pathlib.html
- IETF RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- IETF RFC 3986, Uniform Resource Identifier Generic Syntax: https://www.rfc-editor.org/rfc/rfc3986
- OpenAI API reference, Models: https://platform.openai.com/docs/api-reference/models
- OpenAI API reference, Chat Completions: https://platform.openai.com/docs/api-reference/chat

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
