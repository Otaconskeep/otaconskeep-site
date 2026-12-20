# Homework: Document Ingestion and Data Quality

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.

## Requirements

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

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
