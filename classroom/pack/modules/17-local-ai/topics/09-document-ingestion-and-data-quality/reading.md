# Reading: Document Ingestion and Data Quality

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.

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

## Required reading

- RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- Unicode Standard Annex #15, Unicode Normalization Forms: https://unicode.org/reports/tr15/
- Python json module documentation: https://docs.python.org/3/library/json.html
- Python hashlib module documentation: https://docs.python.org/3/library/hashlib.html

## References

- RFC 8259, The JavaScript Object Notation Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259
- Unicode Standard Annex #15, Unicode Normalization Forms: https://unicode.org/reports/tr15/
- Python Standard Library, json: https://docs.python.org/3/library/json.html
- Python Standard Library, hashlib: https://docs.python.org/3/library/hashlib.html
- Python Standard Library, datetime: https://docs.python.org/3/library/datetime.html
- NIST Secure Software Development Framework, SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/final
- W3C PROV-O, The PROV Ontology: https://www.w3.org/TR/prov-o/
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
