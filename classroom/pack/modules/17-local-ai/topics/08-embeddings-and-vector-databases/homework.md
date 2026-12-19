# Homework: Embeddings and Vector Databases

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Explain what an embedding is and how it differs from the original text

## Requirements

Add a non-sensitive fifth document to corpus.json, rebuild the database, and record two queries that should retrieve it.
Extend the metadata table with a preprocessing_version value and make query execution reject a mismatched version.
Add a source field to each corpus record and return it with search results while preserving all writes inside the lab directory.
Implement a topic filter that excludes nonmatching rows before similarity scoring, then explain how this differs from authorization.
Write a short migration plan for changing from a 256-dimensional encoder to a different model without mixing incompatible vectors.
Design an evaluation set containing queries, expected relevant document identifiers, and explicit failure cases. Do not invent performance numbers; describe how recall would be measured after the evaluation is run.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
