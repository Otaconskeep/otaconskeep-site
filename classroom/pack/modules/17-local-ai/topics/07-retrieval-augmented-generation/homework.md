# Homework: Retrieval-Augmented Generation

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Explain the distinction between model knowledge, retrieved context, and generated output.

## Requirements

### tasks
Add a third document under /opt/lab-classroom/class98/corpus/ containing a versioned service policy, then add a test that verifies the intended chunk ranks first for a matching question.
Extend chunk metadata with a document version and print that version beside each citation.
Add a configurable minimum similarity rule and create labeled questions that demonstrate both supported and unsupported cases. Explain why a threshold selected from a single query would be unreliable.
Write a design note under /opt/lab-classroom/class98/ describing how per-user access metadata would be enforced before retrieval in a multi-user deployment.
Create one contradictory pair of policy chunks, observe the ranking, and propose a production rule for version precedence and conflict reporting.

### submission_evidence
Updated source files located only in /opt/lab-classroom/class98/.
Passing unit-test output.
A short explanation of which failures belong to ingestion, retrieval, and answer generation.
A security note explaining how retrieved prompt injection would be isolated from application policy.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
