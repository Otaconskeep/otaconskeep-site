# Homework: Grafana Dashboards

**Module:** Observability
**Activity type:** Homework / independent application
**Objective:** Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.

## Requirements

Create a second dashboard file beneath /opt/lab-classroom/class88/dashboards/ that adds an instance variable dependent on the selected job.
Add a time-series panel using rate(process_cpu_seconds_total{job=~"$job"}[5m]) if that metric is available in your environment.
Extend the semantic validation script so it rejects any panel target that does not use the provisioned data-source UID.
Write a short capacity review beneath /opt/lab-classroom/class88/ explaining how viewer count, panel count, and refresh interval can affect Prometheus query volume.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
