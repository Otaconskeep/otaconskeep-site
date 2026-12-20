# Quiz: Document Ingestion and Data Quality

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Explain why document ingestion must be treated as a controlled data pipeline rather than a file-copy operation.

## Questions

1. 1. What is the difference between structural validation and semantic validation?
2. 2. Why does the lab maintain both doc_id and content_sha256?
3. 3. Why is a malformed or invalid record written to quarantine instead of silently skipped?
4. 4. Which normalization choices in the lab contribute to deterministic output?
5. 5. What does the manifest prove, and what does it not prove?
6. 6. Why must production ingestion pipelines impose resource limits even when parsers are functioning correctly?
7. 7. A source record is valid JSON but has an updated_at value without a timezone. Should this lab accept it, and why?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
