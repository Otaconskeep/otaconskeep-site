# Homework: Metrics Collection with Prometheus-Compatible Tools

**Module:** Observability
**Activity type:** Homework / independent application
**Objective:** Explain the pull-based Prometheus collection model.

## Requirements

Add a bounded label named state with one of only two allowed values to a new gauge, validate the output, and explain how many series that metric can create.
Write a PromQL expression using rate(class87_exporter_requests_total[1m]) and explain why the result may initially be absent or unstable when very few samples exist.
Modify the scrape interval to ten seconds, validate the configuration, restart the isolated lab, and observe the spacing of samples in the Prometheus graph interface.
Document how the same exporter endpoint would be integrated with one Prometheus-compatible backend used in your homelab. Identify any differences in authentication, ingestion, tenancy, retention, or query behavior.
Design three metrics for a fictional backup service. Choose a type for each metric and reject at least two unsafe or high-cardinality labels.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
