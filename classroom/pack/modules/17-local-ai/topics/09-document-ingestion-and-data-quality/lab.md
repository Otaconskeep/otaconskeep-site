# Lab: Document Ingestion and Data Quality

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.

## Before you start

- Basic Linux command-line navigation
- Ability to read simple Python code
- Familiarity with JSON objects and arrays
- Python 3.9 or newer available on the lab host
- Write access beneath /opt/lab-classroom/class100/

## Guided lab

### name
Build and verify a deterministic JSONL ingestion pipeline

### workspace
/opt/lab-classroom/class100/

### mutation_scope
Every file and directory created or changed by this lab is beneath /opt/lab-classroom/class100/.

### steps
### step
1

### instruction
Create the isolated input and output directories.

### command
mkdir -p /opt/lab-classroom/class100/input /opt/lab-classroom/class100/output
### step
2

### instruction
Create /opt/lab-classroom/class100/input/source_a.jsonl with the exact source_a.jsonl artifact content. It contains two valid records.
### step
3

### instruction
Create /opt/lab-classroom/class100/input/source_b.jsonl with the exact source_b.jsonl artifact content. It contains one content duplicate, one invalid timestamp, one empty body, and one malformed JSON line.
### step
4

### instruction
Create /opt/lab-classroom/class100/ingest.py with the exact ingest.py artifact content.
### step
5

### instruction
Run the ingestion pipeline. The script reads only the lab input directory and writes only beneath the lab output directory.

### command
python3 /opt/lab-classroom/class100/ingest.py
### step
6

### instruction
Inspect the deterministic manifest.

### command
python3 -m json.tool /opt/lab-classroom/class100/output/manifest.json
### step
7

### instruction
Inspect accepted records without modifying them.

### command
python3 -c "from pathlib import Path; print(Path('/opt/lab-classroom/class100/output/accepted.jsonl').read_text(encoding='utf-8'), end='')"
### step
8

### instruction
Inspect quarantine reasons without modifying the quarantine file.

### command
python3 -c "import json; from pathlib import Path; p=Path('/opt/lab-classroom/class100/output/quarantine.jsonl'); [print(json.loads(line)['reason']) for line in p.read_text(encoding='utf-8').splitlines()]"
### step
9

### instruction
Test reproducibility by recording output hashes, rerunning the pipeline, and comparing the hashes.

### command
python3 -c "import hashlib; from pathlib import Path; root=Path('/opt/lab-classroom/class100/output'); print('\n'.join(f'{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()}' for p in sorted(root.glob('*'))))"
### step
10

### instruction
Run the pipeline again and repeat the preceding hash command. All three hashes should remain unchanged.

### command
python3 /opt/lab-classroom/class100/ingest.py

### artifacts
### path
/opt/lab-classroom/class100/input/source_a.jsonl

### content
{"source_id":"kb-001","title":"UPS Runbook","body":"Check battery status.\nRecord voltage.","updated_at":"2025-01-15T10:00:00Z","tags":["power","runbook"]}
{"source_id":"kb-002","title":"Storage Notes","body":"Verify pool health before maintenance.","updated_at":"2025-01-16T09:30:00+00:00","tags":["storage","maintenance","storage"]}

### path
/opt/lab-classroom/class100/input/source_b.jsonl

### content
{"source_id":"kb-001-copy","title":"Copied UPS Instructions","body":"  Check battery status.   Record voltage.  ","updated_at":"2025-01-15T10:00:00Z","tags":["power"]}
{"source_id":"kb-003","title":"Network Notes","body":"Confirm the maintenance window.","updated_at":"not-a-time","tags":["network"]}
{"source_id":"kb-004","title":"Empty Article","body":"   ","updated_at":"2025-01-17T12:00:00Z","tags":[]}
{"source_id":"kb-005","title":"Broken JSON","body":"missing closing brace"

### path
/opt/lab-classroom/class100/ingest.py

### content
import hashlib
import json
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/opt/lab-classroom/class100')
INPUT = ROOT / 'input'
OUTPUT = ROOT / 'output'
PIPELINE_VERSION = '1.0'


def normalize_text(value):
    return ' '.join(unicodedata.normalize('NFC', value).split())


def sha256_text(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def jsonl_bytes(rows):
    text = ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n' for row in rows)
    return text.encode('utf-8')


def atomic_write(path, data):
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_bytes(data)
    temporary.replace(path)


def parse_timestamp(value):
    candidate = value[:-1] + '+00:00' if value.endswith('Z') else value
    parsed = datetime.fromisoformat(candidate)
    if parsed.tzinfo is None:
        raise ValueError('timestamp lacks timezone')
    return parsed.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    accepted = []
    quarantine = []
    seen_content = {}
    seen_sources = {}
    input_files = sorted(INPUT.glob('*.jsonl'))
    input_records = 0

    for source_file in input_files:
        with source_file.open('r', encoding='utf-8') as handle:
            for line_number, line in enumerate(handle, start=1):
                input_records += 1
                raw = line.rstrip('\n')
                if not raw.strip():
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'blank_line'})
                    continue
                try:
                    record = json.loads(raw)
                except json.JSONDecodeError as exc:
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'invalid_json', 'detail': exc.msg})
                    continue
                if not isinstance(record, dict):
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'record_not_object'})
                    continue

                errors = []
                normalized = {}
                for field in ('source_id', 'title', 'body', 'updated_at'):
                    value = record.get(field)
                    if not isinstance(value, str):
                        errors.append(field + '_must_be_string')
                    elif not normalize_text(value):
                        errors.append(field + '_must_not_be_empty')
                    else:
                        normalized[field] = normalize_text(value)

                tags = record.get('tags', [])
                if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
                    errors.append('tags_must_be_string_array')
                else:
                    normalized['tags'] = sorted({normalize_text(tag).lower() for tag in tags if normalize_text(tag)})

                if 'updated_at' in normalized:
                    try:
                        normalized['updated_at'] = parse_timestamp(normalized['updated_at'])
                    except ValueError:
                        errors.append('invalid_updated_at')

                if errors:
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'validation_failed', 'errors': sorted(set(errors))})
                    continue

                source_id = normalized['source_id']
                body_hash = sha256_text(normalized['body'])
                if source_id in seen_sources:
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'duplicate_source_id', 'first_seen': seen_sources[source_id]})
                    continue
                if body_hash in seen_content:
                    quarantine.append({'source_file': source_file.name, 'line_number': line_number, 'reason': 'duplicate_content', 'duplicate_of': seen_content[body_hash]})
                    continue

                document = {
                    'doc_id': sha256_text(source_id),
                    'source_id': source_id,
                    'title': normalized['title'],
                    'body': normalized['body'],
                    'updated_at': normalized['updated_at'],
                    'tags': normalized['tags'],
                    'content_sha256': body_hash,
                    'provenance': {'source_file': source_file.name, 'line_number': line_number}
                }
                accepted.append(document)
                seen_sources[source_id] = document['doc_id']
                seen_content[body_hash] = document['doc_id']

    accepted_data = jsonl_bytes(accepted)
    quarantine_data = jsonl_bytes(quarantine)
    manifest = {
        'pipeline_version': PIPELINE_VERSION,
        'input_files': [path.name for path in input_files],
        'input_records': input_records,
        'accepted_records': len(accepted),
        'quarantined_records': len(quarantine),
        'accepted_sha256': hashlib.sha256(accepted_data).hexdigest(),
        'quarantine_sha256': hashlib.sha256(quarantine_data).hexdigest()
    }
    manifest_data = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    atomic_write(OUTPUT / 'accepted.jsonl', accepted_data)
    atomic_write(OUTPUT / 'quarantine.jsonl', quarantine_data)
    atomic_write(OUTPUT / 'manifest.json', manifest_data)
    print(json.dumps(manifest, sort_keys=True))


if __name__ == '__main__':
    main()


## Expected results

- The manifest reports two input files and six input records.
- The manifest reports two accepted records and four quarantined records.
- accepted.jsonl contains the logical documents kb-001 and kb-002.
- The repeated storage tag is reduced to one normalized tag.
- The duplicate UPS content from source_b.jsonl is quarantined even though it has a different source_id.
- The malformed JSON line, invalid timestamp, and empty body are quarantined with explicit reasons.
- Every accepted record contains doc_id, content_sha256, normalized fields, and source provenance.
- A second run over unchanged inputs produces byte-identical accepted, quarantine, and manifest outputs.

## Verification

- [ ] Run `python3 -c "import json; from pathlib import Path; m=json.loads(Path('/opt/lab-classroom/class100/output/manifest.json').read_text()); assert m['input_records']==6; assert m['accepted_records']==2; assert m['quarantined_records']==4; print('manifest counts: PASS')"` and confirm it prints `manifest counts: PASS`.
- [ ] Run `python3 -c "import json; from pathlib import Path; rows=[json.loads(x) for x in Path('/opt/lab-classroom/class100/output/accepted.jsonl').read_text().splitlines()]; assert [r['source_id'] for r in rows]==['kb-001','kb-002']; print('accepted identities: PASS')"`.
- [ ] Run `python3 -c "import json; from pathlib import Path; rows=[json.loads(x) for x in Path('/opt/lab-classroom/class100/output/quarantine.jsonl').read_text().splitlines()]; reasons=[r['reason'] for r in rows]; assert reasons.count('duplicate_content')==1; assert reasons.count('invalid_json')==1; assert reasons.count('validation_failed')==2; print('quarantine routing: PASS')"`.
- [ ] Run `python3 -c "import hashlib,json; from pathlib import Path; root=Path('/opt/lab-classroom/class100/output'); m=json.loads((root/'manifest.json').read_text()); assert hashlib.sha256((root/'accepted.jsonl').read_bytes()).hexdigest()==m['accepted_sha256']; assert hashlib.sha256((root/'quarantine.jsonl').read_bytes()).hexdigest()==m['quarantine_sha256']; print('output integrity: PASS')"`.
- [ ] Capture the three output hashes, rerun ingest.py without changing inputs, and confirm that the hashes are unchanged.
- [ ] Confirm that all generated lab artifacts resolve beneath /opt/lab-classroom/class100/ and that no input-derived value is used as an output filename.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Python reports that ingest.py does not exist. | The artifact was saved under a different filename or outside the required lab workspace. | Confirm the script path is exactly /opt/lab-classroom/class100/ingest.py and recreate it from the supplied artifact if necessary. |
| The manifest reports zero input files or zero records. | The fixture files are missing, have a different extension, or were not placed in the input directory. | Confirm that source_a.jsonl and source_b.jsonl exist directly beneath /opt/lab-classroom/class100/input/ and retain the .jsonl suffix. |
| The accepted or quarantine counts differ from two and four. | Fixture content was edited, line breaks changed the record layout, or the pipeline source differs from the supplied artifact. | Compare both fixture files and ingest.py with the exact artifact content, then rerun the pipeline. |
| An accepted record contains unexpected spacing. | The normalization function was modified or the inspected file is an old output. | Verify that normalize_text applies Unicode NFC and joins split text with single spaces, then rerun ingest.py. |
| Repeated runs produce different hashes. | A volatile timestamp, unsorted collection, nondeterministic input order, or environment-dependent serialization was introduced. | Remove volatile fields from deterministic outputs, sort file discovery and tags, use sorted JSON keys, and retain fixed serialization separators. |
| Permission is denied while creating lab files. | The learner account lacks write permission to the pre-provisioned class workspace. | Have the lab administrator correct ownership or grant the learner access specifically to /opt/lab-classroom/class100/ without broadening permissions elsewhere. |
| A timestamp that looks valid is quarantined. | The timestamp lacks an explicit UTC marker or numeric timezone offset. | Use an ISO 8601 timestamp with a timezone, such as 2025-01-15T10:00:00Z or 2025-01-15T10:00:00+00:00. |

## Security

### principles
Treat all source content and metadata as untrusted.
Use fixed output paths rather than constructing filenames from source identifiers.
Keep accepted and quarantined records separate so unapproved content cannot enter downstream indexes accidentally.
Avoid logging complete source bodies when validation reasons and source locations are sufficient.
Apply least privilege so an ingestion account can read declared sources and write only its assigned workspace.
Use atomic output replacement to reduce the chance that downstream readers observe a partially written file.
Add file-size, line-size, record-count, recursion, decompression, and execution-time limits before using this design with untrusted production inputs.
Scan or isolate formats that can contain active content, macros, embedded objects, or parser exploits.
Classify personal, confidential, and regulated data before copying quarantine records into tickets or shared logs.

### hash_limitations
SHA-256 supports integrity checks and deterministic comparisons, but it does not prove authorship, authorization, truthfulness, or freedom from malicious content.

### production_controls
Authenticate source systems and preserve source-system audit identifiers.
Pin parser dependencies and monitor relevant security advisories.
Reject unexpected media types and archive formats.
Set retention and access policies for quarantine data.
Require a reviewed promotion process if corrected records move from quarantine to accepted data.

## Rollback

### strategy
Preserve generated evidence by moving the current output files into a numbered rollback directory beneath the class workspace. Inputs and the pipeline script remain available for correction and rerun.

### command
python3 - <<'PY'
from pathlib import Path
root = Path('/opt/lab-classroom/class100')
base = root / 'rollback'
base.mkdir(parents=True, exist_ok=True)
number = 1
while (base / f'run-{number}').exists():
    number += 1
stash = base / f'run-{number}'
stash.mkdir()
for name in ('accepted.jsonl', 'quarantine.jsonl', 'manifest.json'):
    source = root / 'output' / name
    if source.exists():
        source.replace(stash / name)
print(stash)
PY

### result
The current generated outputs are no longer active in the output directory, but they remain available beneath /opt/lab-classroom/class100/rollback/ for audit or comparison.

### recovery
Correct the input or script within the class workspace, rerun ingest.py, complete every verification check, and compare the new manifest with the preserved rollback artifacts.
