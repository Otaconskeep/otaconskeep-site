# Lab: Local-AI Evaluations and Benchmarks

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the difference between a correctness evaluation and a performance benchmark.

## Before you start

- A Linux host with Python 3.10 or newer.
- Permission to create and remove /opt/lab-classroom/class101/.
- A local OpenAI-compatible HTTP API listening on 127.0.0.1 or ::1.
- A model already loaded by that local API.
- Basic familiarity with JSON, shell commands, and HTTP endpoints.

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

## Verification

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

## Security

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
