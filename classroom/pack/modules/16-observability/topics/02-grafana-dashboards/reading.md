# Reading: Grafana Dashboards

**Module:** Observability
**Activity type:** Reading (Learn)
**Objective:** Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.

## Vocabulary

| Term | Meaning |
|---|---|
| dashboard | A Grafana document containing panels, variables, time settings, annotations, links, and display metadata. |
| panel | A dashboard component that runs one or more queries and renders the results with a visualization such as stat or time series. |
| data source | A configured connection through which Grafana queries an external system such as Prometheus. |
| PromQL | The Prometheus Query Language used to select and aggregate time-series data. |
| dashboard variable | A named value, often populated by a query, that can be referenced by panel queries and changed by dashboard viewers. |
| instant query | A query evaluated at one point in time, producing the current value or current vector rather than a sequence across the selected time range. |
| range query | A query evaluated repeatedly over a start time, end time, and step so Grafana can draw values across time. |
| provisioning | Declarative configuration through which Grafana loads data sources and dashboards from files. |
| threshold step | A color rule whose value is the inclusive lower bound at which that step becomes active; the null-valued base step applies below the first numeric boundary. |

## Instruction

A Grafana dashboard is a structured JSON document, not merely a visual arrangement saved in a browser. The document identifies the dashboard, defines its default time range and refresh interval, declares variables, and contains panels with queries and field-display settings. A panel should match the shape of its query result. A stat panel normally summarizes a value at the current evaluation time, so an instant query is appropriate when the desired result is a single current value. A time-series panel must receive samples across the selected interval, so it normally uses a range query. In this lesson, the stat panel evaluates the current sum of the Prometheus up metric, while the time-series panel evaluates a five-minute request-rate expression repeatedly across the dashboard range.

Variables make one dashboard reusable. The job variable is populated with label_values(up, job), and both panel expressions filter with job=~"$job". The regular-expression match supports a single selected job as well as the configured All value of .*. Variable input must still be treated as query input: use supported Grafana interpolation and avoid constructing arbitrary commands or embedding credentials in a variable.

The dashboard starts at now-6h and ends at now, meaning viewers initially see the most recent six hours. A 30s refresh asks Grafana to rerun panel queries every thirty seconds while the dashboard is open. Refresh frequency is not the same as Prometheus scrape frequency, and making refresh excessively aggressive can multiply query load across viewers.

Threshold steps use lower-bound semantics. A numeric step activates at that value and remains active until a higher step is reached. The stat panel therefore uses a red base step with a null boundary and a green step at 1: values below 1 are red, while values greater than or equal to 1 are green. Setting a red step at 0 would instead make every nonnegative value red until another higher step changed the color.

Provisioning separates source control from interactive editing. The provider uses allowUiUpdates set to false, which prevents Grafana UI changes from being persisted back as provisioned updates. The dashboard also declares editable as false to communicate the intended viewer behavior. Provisioning files in this lab use JSON object syntax saved with YAML filenames. JSON is a compatible subset of YAML 1.2, so these documents remain unambiguous and can be validated with Python's standard JSON parser before Grafana reads them.

## Architecture

### flow
A browser opens the Class 88 Overview dashboard in Grafana.
Grafana loads the dashboard definition through the class88 provider.
The job variable requests job label values from the provisioned Prometheus data source.
The stat panel sends an instant PromQL query using the selected job value.
The time-series panel sends a range PromQL query using the same selected job value.
The Prometheus data source forwards those requests to http://prometheus:9090.

### artifacts
### /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml
Provisioned Prometheus data source expressed as JSON-compatible YAML.

### /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml
Dashboard provider with allowUiUpdates disabled.

### /opt/lab-classroom/class88/dashboards/class88-overview.json
Literal Grafana dashboard JSON.

### /opt/lab-classroom/class88/design-review.txt
Machine-generated explanation of the design decisions verified in the lab.

### deployment_boundary
The exercise stages and validates artifacts beneath /opt/lab-classroom/class88/. It does not copy them into a live Grafana installation.

## Required reading

- Grafana documentation: Dashboards overview — https://grafana.com/docs/grafana/latest/dashboards/
- Grafana documentation: Provision dashboards and data sources — https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana documentation: Variables — https://grafana.com/docs/grafana/latest/dashboards/variables/
- Prometheus documentation: Querying basics — https://prometheus.io/docs/prometheus/latest/querying/basics/

## References

- Grafana dashboard documentation — https://grafana.com/docs/grafana/latest/dashboards/
- Grafana dashboard JSON model — https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/view-dashboard-json-model/
- Grafana provisioning documentation — https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana variable documentation — https://grafana.com/docs/grafana/latest/dashboards/variables/
- Grafana Prometheus query editor documentation — https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/
- Grafana threshold documentation — https://grafana.com/docs/grafana/latest/panels-visualizations/configure-thresholds/
- Prometheus querying basics — https://prometheus.io/docs/prometheus/latest/querying/basics/
- Prometheus functions documentation — https://prometheus.io/docs/prometheus/latest/querying/functions/
- YAML 1.2 specification — https://yaml.org/spec/1.2.2/
