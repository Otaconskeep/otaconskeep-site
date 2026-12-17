# Quiz: Centralized Logging with Loki-Compatible Tools

**Module:** Observability
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Explain why centralized logging separates collection, storage, labels, and querying.

## Questions

1. Why does this lab set both server.http_listen_address and common.instance_addr to 127.0.0.1?
2. Why is curl --fail alone insufficient to verify a Loki query?
3. What is the difference between the query_range start/end parameters and the [2h] selector inside count_over_time?
4. Why should req-004 remain in the log line rather than become a label?
5. What does `{lab="class89"} |= "login"` do?
6. Why does the startup script capture `$!` in the same shell that launches Loki?
7. What security control prevents this lab from sending Loki analytics reports?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
