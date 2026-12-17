# Homework: Centralized Logging with Loki-Compatible Tools

**Module:** Observability
**Activity type:** Homework / independent application
**Objective:** Explain why centralized logging separates collection, storage, labels, and querying.

## Requirements

### tasks
Add a third synthetic stream labeled `service="worker"` with at least three current events, keeping all generated files beneath /opt/lab-classroom/class89/.
Write and verify a bounded LogQL query that selects only worker events containing `result=retry`.
Adapt the demonstrated metric expression to calculate `sum(count_over_time({lab="class89",service="worker"} |= "result=retry" [2h]))`. Record explicit start, end, and step parameters and assert that the response contains a positive numeric sample.
Explain why a job ID with millions of possible values should remain in line content instead of becoming a label.
Document one production authentication design and one retention requirement without enabling either in this loopback-only lab.

### submission
Submit the worker payload, the bounded log query, the count_over_time query, jq assertions, and a short cardinality explanation.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
