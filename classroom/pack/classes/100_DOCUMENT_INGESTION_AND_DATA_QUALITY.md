# Class 100: Document Ingestion and Data Quality

**Learning objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.; Distinguish structural validation, semantic validation, normalization, deduplication, quarantine, and provenance.; Create deterministic document identifiers and content hashes.; Validate required fields, timestamps, text content, and tag types.; Normalize Unicode and whitespace without silently inventing source content.; Route invalid or duplicate records to a quarantine stream with explicit reasons.; Produce an ingestion manifest containing counts and output hashes.; Verify that repeated runs over identical inputs produce identical accepted records.
**Bloom level:** Understand / Apply
**Track:** Data Engineering and Knowledge Systems · **Difficulty:** beginner · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach learners to build a deterministic document-ingestion pipeline that validates source records, normalizes text, detects duplicate content, quarantines bad records, preserves provenance, and produces a machine-verifiable manifest before documents enter a search index, knowledge base, or retrieval system.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux distributions with Python 3.9 or newer

### python
Python 3.9 or newer; only Python standard-library modules are used.

### shell
Commands assume a POSIX-compatible shell.

### filesystem
The learner must have permission to create and modify files beneath /opt/lab-classroom/class100/.

### external_services
None

### network_required
False

## Learning objective

- Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.
- Distinguish structural validation, semantic validation, normalization, deduplication, quarantine, and provenance.
- Create deterministic document identifiers and content hashes.
- Validate required fields, timestamps, text content, and tag types.
- Normalize Unicode and whitespace without silently inventing source content.
- Route invalid or duplicate records to a quarantine stream with explicit reasons.
- Produce an ingestion manifest containing counts and output hashes.
- Verify that repeated runs over identical inputs produce identical accepted records.

## Why this matters

Teach learners to build a deterministic document-ingestion pipeline that validates source records, normalizes text, detects duplicate content, quarantines bad records, preserves provenance, and produces a machine-verifiable manifest before documents enter a search index, knowledge base, or retrieval system.

## Prerequisites

- Basic Linux command-line navigation
- Ability to read simple Python code
- Familiarity with JSON objects and arrays
- Python 3.9 or newer available on the lab host
- Write access beneath /opt/lab-classroom/class100/

## Required reading

- RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- Unicode Standard Annex #15, Unicode Normalization Forms: https://unicode.org/reports/tr15/
- Python json module documentation: https://docs.python.org/3/library/json.html
- Python hashlib module documentation: https://docs.python.org/3/library/hashlib.html

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Ingestion | The controlled process of reading source data, validating it, transforming it into a canonical representation, and recording the outcome. |
| Canonical representation | A consistent representation of equivalent data, such as normalized Unicode, standardized timestamps, sorted tags, and predictable JSON serialization. |
| Structural validation | Checking whether a record can be parsed and whether fields have the expected container and data types. |
| Semantic validation | Checking whether parsed values make sense for the pipeline, such as requiring a nonempty body and a timezone-aware timestamp. |
| Content hash | A digest calculated from normalized content and used to detect identical content or verify integrity. |
| Deterministic identifier | An identifier produced by a repeatable function so the same identity input always yields the same result. |
| Quarantine | A separate output for records that cannot be accepted safely, including a reason and source location for later review. |
| Provenance | Information describing where a record came from and how it was processed. |
| Manifest | A summary artifact that records input files, record counts, pipeline version, and output integrity hashes. |
| Idempotence | The property that processing the same unchanged input repeatedly produces the same intended state or output. |
| Data quality | The degree to which data is complete, valid, consistent, unique, timely, and traceable enough for its intended use. |

## Instruction

A document-ingestion pipeline is a trust boundary. Files arriving from users, exports, APIs, scanners, or automation should not be assumed to be valid merely because they can be opened. A useful pipeline separates parsing from acceptance. Parsing answers whether a sequence of bytes can become a record. Structural validation checks field names and types. Semantic validation checks whether values are usable, such as whether a body is nonempty and whether an update time includes a timezone. Normalization then creates a canonical form. In this lesson, text is converted to Unicode NFC and repeated whitespace is collapsed. Tags are normalized, deduplicated, and sorted. These choices must be documented because excessive normalization can destroy meaningful distinctions.

Quality decisions should be observable. Silently dropping a malformed record makes later reconciliation difficult, while silently repairing unknown values can create facts that were never present in the source. A quarantine stream is safer: it records the source file, line number, and rejection reason without mixing the record into accepted data. Operators can then measure recurring failures and decide whether to fix a producer, update a contract, or perform a reviewed correction.

Identity and content are related but different. A deterministic document identifier can be derived from a stable source identifier, allowing the logical document to retain its identity when its text changes. A separate content hash represents the normalized body and changes when that body changes. Comparing content hashes detects copied content even when two producers use different source identifiers. Cryptographic hashes do not prove that content is truthful, and a hash is not a substitute for access control or a digital signature. It is an integrity and comparison tool.

Reproducibility requires deterministic serialization. Object keys should have a stable order, tags should be sorted, and volatile values such as the current processing time should not be inserted into content-addressed outputs unless they are deliberately excluded from reproducibility checks. A manifest provides a compact control record: which inputs were observed, how many records were examined, how many were accepted or quarantined, which pipeline version ran, and what hashes represent the outputs. Downstream systems should consume accepted data only after count, schema, and hash checks pass.

Data quality is contextual. Completeness asks whether required information exists. Validity asks whether values follow their contract. Consistency asks whether equivalent concepts use compatible forms. Uniqueness asks whether logical or content duplicates are controlled. Timeliness asks whether the data is fresh enough for its use. Provenance asks whether operators can trace an output back to a source. A pipeline should reject only according to explicit policy, preserve enough evidence to diagnose failures, and avoid exposing sensitive source data in logs. Production implementations also need limits for record size, decompression, parsing time, and total input volume so hostile or accidental oversized inputs cannot exhaust the host.

## Architecture

### pattern
Validate, normalize, classify, serialize, and attest

### data_flow
JSONL input files -> line-oriented parser -> structural and semantic validation -> Unicode and whitespace normalization -> identity and content hashing -> accepted or quarantine stream -> deterministic manifest

### stages
Discovery reads only files matching the declared input pattern.
Parsing treats each JSONL line as an independent record.
Validation checks required fields, field types, nonempty text, and timezone-aware timestamps.
Normalization produces canonical text, UTC timestamps, and sorted unique tags.
Identity assigns a stable document ID from source_id and a separate hash from normalized body content.
Classification sends valid unique records to accepted output and failures to quarantine.
Serialization uses sorted JSON keys and consistent separators.
Manifest generation records counts, input names, pipeline version, and output hashes.

### artifacts
### inputs
/opt/lab-classroom/class100/input/*.jsonl

### pipeline
/opt/lab-classroom/class100/ingest.py

### accepted
/opt/lab-classroom/class100/output/accepted.jsonl

### quarantine
/opt/lab-classroom/class100/output/quarantine.jsonl

### manifest
/opt/lab-classroom/class100/output/manifest.json

### trust_boundaries
All source records are untrusted until validation completes.
Quarantined records are evidence for review, not approved downstream data.
The manifest describes pipeline output integrity but does not prove source authenticity.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Extend a copy of the pipeline within /opt/lab-classroom/class100/ so that each accepted record includes a word_count and a quality_flags array. Add the flag stale_document when updated_at is earlier than a fixed policy date of 2024-01-01T00:00:00Z. Do not use the current clock because the exercise must remain reproducible.

### constraints
All changes and generated files must remain beneath /opt/lab-classroom/class100/.
Do not modify the original source fixtures; add a new homework fixture if needed.
Keep JSON serialization deterministic.
Add at least one accepted case and one quarantined case.
Update the manifest with a declared policy version.
Write verification assertions for counts, flags, hashes, and repeated-run stability.

### deliverables
/opt/lab-classroom/class100/homework/ingest_homework.py
/opt/lab-classroom/class100/homework/input/homework.jsonl
/opt/lab-classroom/class100/homework/output/accepted.jsonl
/opt/lab-classroom/class100/homework/output/quarantine.jsonl
/opt/lab-classroom/class100/homework/output/manifest.json
/opt/lab-classroom/class100/homework/verification.py

## Feynman teach-back

### prompt
Explain the pipeline to someone who thinks ingestion means copying files into a search directory.

### model_explanation
Copying transfers bytes but does not establish whether a document is valid, unique, traceable, or safe for downstream use. An ingestion pipeline reads each source record, checks its structure and meaning, converts acceptable values to a consistent form, separates rejected records with reasons, and records what happened. The stable document ID identifies the logical source document, while the content hash describes its normalized body. The manifest lets an operator verify counts and file integrity before another system consumes the results.

### self_check
Can you explain why a parseable record may still fail semantic validation?
Can you explain why document identity and content hash are separate values?
Can you explain why quarantine is preferable to silently discarding bad records?
Can you explain what deterministic output makes easier to test and audit?
Can you name one kind of source information that should not be copied casually into logs?

## Retrieval check

1. 1. What is the difference between structural validation and semantic validation?
2. 2. Why does the lab maintain both doc_id and content_sha256?
3. 3. Why is a malformed or invalid record written to quarantine instead of silently skipped?
4. 4. Which normalization choices in the lab contribute to deterministic output?
5. 5. What does the manifest prove, and what does it not prove?
6. 6. Why must production ingestion pipelines impose resource limits even when parsers are functioning correctly?
7. 7. A source record is valid JSON but has an updated_at value without a timezone. Should this lab accept it, and why?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 100, Document Ingestion and Data Quality. In this lesson, we will treat ingestion as a trust boundary rather than a file-copy task. Our source format is JSON Lines, where each line should be an independent JSON record. The fixtures intentionally contain valid documents, duplicated content, a bad timestamp, an empty body, and malformed JSON.

The pipeline first discovers input files in sorted order. Sorting matters because stable input order contributes to reproducible output. Each line is parsed separately so one malformed record does not erase visibility into the rest of the file. After parsing, the pipeline checks required strings, tag types, nonempty values, and timezone-aware timestamps. Records that fail these rules are not silently discarded. They are written to a quarantine stream with a source file, line number, and explicit reason.

Accepted text is normalized to Unicode NFC, and repeated whitespace is collapsed. Tags are lowercased, deduplicated, and sorted. The source identifier is hashed to produce a deterministic logical document ID. The normalized body is hashed separately. This separation is important: document identity can remain stable while content changes, and the same content can be detected under two different source identifiers.

The pipeline serializes JSON predictably and writes output through temporary files that are atomically placed at their final paths. It then creates a manifest with input names, counts, a pipeline version, and hashes of the accepted and quarantine streams. We verify the counts, accepted identities, quarantine reasons, and output hashes. Finally, we rerun the pipeline. If the inputs and pipeline have not changed, all generated files should remain byte-for-byte identical.

Remember that hashes do not establish trust by themselves. They detect changes and support comparison, but they do not prove who authored a record or whether it is true. A production ingestion service must also enforce authentication, least privilege, file-size and processing limits, sensitive-data handling, parser security, quarantine retention, and reviewed promotion procedures.

## References

- RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- Unicode Standard Annex #15, Unicode Normalization Forms: https://unicode.org/reports/tr15/
- Python Standard Library, json: https://docs.python.org/3/library/json.html
- Python Standard Library, hashlib: https://docs.python.org/3/library/hashlib.html
- Python Standard Library, datetime: https://docs.python.org/3/library/datetime.html
- NIST Secure Software Development Framework, SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/final
- W3C PROV-O, The PROV Ontology: https://www.w3.org/TR/prov-o/
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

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
