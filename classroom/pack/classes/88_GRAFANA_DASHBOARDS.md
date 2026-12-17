# Class 88: Grafana Dashboards

**Learning objective:** Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.; Create a syntactically valid Grafana dashboard as literal JSON.; Use a Grafana query variable in multiple PromQL expressions.; Distinguish an instant query from a range query and select an appropriate mode for stat and time-series panels.; Configure a six-hour default time range and a 30-second dashboard refresh interval.; Explain Grafana threshold-step lower-bound semantics.; Validate dashboard JSON and JSON-compatible YAML provisioning documents before deployment.; Explain why provisioning settings and dashboard editability are separate controls.
**Bloom level:** Understand / Apply
**Track:** Observability · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** low
**Build output:** Build, validate, and review a provisioned Grafana dashboard that visualizes Prometheus data with a reusable job variable, appropriate instant and range queries, a six-hour default time range, and a controlled refresh interval.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### grafana
Dashboard model targets modern Grafana releases that support stat and timeseries panel types, Prometheus variables, file provisioning, and the allowUiUpdates provider setting. The schemaVersion is 39; Grafana may migrate the model when opened by a newer release.

### prometheus
Requires the standard up metric for the stat panel and variable. The time-series panel additionally expects prometheus_http_requests_total from a Prometheus server selected by the job filter.

### python
Python 3 with the standard library is sufficient for all parsing and semantic checks.

### yaml
Provisioning documents use JSON syntax, which is compatible with YAML 1.2 and avoids requiring an additional YAML parser for the lab.

### platform
Commands assume a POSIX-like shell and write access beneath /opt/lab-classroom/class88/.

## Learning objective

- Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.
- Create a syntactically valid Grafana dashboard as literal JSON.
- Use a Grafana query variable in multiple PromQL expressions.
- Distinguish an instant query from a range query and select an appropriate mode for stat and time-series panels.
- Configure a six-hour default time range and a 30-second dashboard refresh interval.
- Explain Grafana threshold-step lower-bound semantics.
- Validate dashboard JSON and JSON-compatible YAML provisioning documents before deployment.
- Explain why provisioning settings and dashboard editability are separate controls.

## Why this matters

Build, validate, and review a provisioned Grafana dashboard that visualizes Prometheus data with a reusable job variable, appropriate instant and range queries, a six-hour default time range, and a controlled refresh interval.

## Prerequisites

- Basic familiarity with Grafana, Prometheus, and PromQL.
- Ability to use a shell and Python 3.
- Permission to create files only beneath /opt/lab-classroom/class88/.
- A text editor is optional because the lab supplies complete artifact contents.

## Required reading

- Grafana documentation: Dashboards overview — https://grafana.com/docs/grafana/latest/dashboards/
- Grafana documentation: Provision dashboards and data sources — https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana documentation: Variables — https://grafana.com/docs/grafana/latest/dashboards/variables/
- Prometheus documentation: Querying basics — https://prometheus.io/docs/prometheus/latest/querying/basics/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Create a second dashboard file beneath /opt/lab-classroom/class88/dashboards/ that adds an instance variable dependent on the selected job.
Add a time-series panel using rate(process_cpu_seconds_total{job=~"$job"}[5m]) if that metric is available in your environment.
Extend the semantic validation script so it rejects any panel target that does not use the provisioned data-source UID.
Write a short capacity review beneath /opt/lab-classroom/class88/ explaining how viewer count, panel count, and refresh interval can affect Prometheus query volume.

## Feynman teach-back

Explain the design to a learner without using the Grafana interface: the dashboard is a JSON recipe, the provider tells Grafana where recipes live, and the data-source document tells Grafana where Prometheus lives. The job variable acts like a reusable filter inserted into both panel queries. The stat panel asks one current-time question, so it uses an instant query. The time-series panel asks the same kind of question repeatedly across six hours, so it uses a range query. The dashboard refreshes every thirty seconds, which reruns queries but does not change how often Prometheus collects data. For the stat color, the red base covers values below one, and the green threshold begins at one because each threshold number is a lower bound.

## Retrieval check

1. 1. Why is an instant query appropriate for the Current Up Count stat panel?
2. 2. Why must the request-rate time-series panel use a range query?
3. 3. What does job=~"$job" accomplish when the job variable supports multiple values and an All value of .*?
4. 4. With a red null-valued base threshold and a green threshold at 1, what colors apply to values 0 and 2?
5. 5. What is the difference between the dashboard refresh interval and the Prometheus scrape interval?
6. 6. What does allowUiUpdates: false communicate for a provisioned dashboard provider?
7. 7. Why can the two provisioning files be parsed as JSON even though their filenames end in .yaml?
8. 8. Does renaming a staged dashboard file automatically unload a dashboard already imported into Grafana?

## Guided lab

### scope_rule
Create, modify, and rename files only beneath /opt/lab-classroom/class88/.

### steps
### step
1

### title
Create the isolated artifact directories

### commands
mkdir -p /opt/lab-classroom/class88/provisioning/datasources /opt/lab-classroom/class88/provisioning/dashboards /opt/lab-classroom/class88/dashboards
cd /opt/lab-classroom/class88

### pass_condition
The dashboards, provisioning/dashboards, and provisioning/datasources directories exist beneath /opt/lab-classroom/class88/.
### step
2

### title
Create the Prometheus data-source provisioning document

### commands
cat > /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml <<'EOF'
{
  "apiVersion": 1,
  "datasources": [
    {
      "name": "Class88-Prometheus",
      "type": "prometheus",
      "uid": "class88-prometheus",
      "access": "proxy",
      "url": "http://prometheus:9090",
      "isDefault": false,
      "editable": false,
      "jsonData": {
        "httpMethod": "POST",
        "timeInterval": "15s"
      }
    }
  ]
}
EOF

### pass_condition
The file exists and contains one Prometheus data source with UID class88-prometheus.
### step
3

### title
Create the dashboard-provider provisioning document

### commands
cat > /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml <<'EOF'
{
  "apiVersion": 1,
  "providers": [
    {
      "name": "class88",
      "orgId": 1,
      "folder": "Homelab Academy",
      "type": "file",
      "disableDeletion": false,
      "allowUiUpdates": false,
      "updateIntervalSeconds": 30,
      "options": {
        "path": "/opt/lab-classroom/class88/dashboards",
        "foldersFromFilesStructure": false
      }
    }
  ]
}
EOF

### pass_condition
The provider points only to the class dashboard directory and has allowUiUpdates set to false.
### step
4

### title
Create the literal Grafana dashboard JSON

### commands
cat > /opt/lab-classroom/class88/dashboards/class88-overview.json <<'EOF'
{
  "annotations": {
    "list": []
  },
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "id": null,
  "links": [],
  "liveNow": false,
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "class88-prometheus"
      },
      "description": "Current sum of up for the selected Prometheus job or jobs.",
      "fieldConfig": {
        "defaults": {
          "color": {
            "mode": "thresholds"
          },
          "mappings": [],
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "red",
                "value": null
              },
              {
                "color": "green",
                "value": 1
              }
            ]
          }
        },
        "overrides": []
      },
      "gridPos": {
        "h": 8,
        "w": 8,
        "x": 0,
        "y": 0
      },
      "id": 1,
      "options": {
        "colorMode": "background",
        "graphMode": "none",
        "justifyMode": "auto",
        "orientation": "auto",
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        },
        "textMode": "auto",
        "wideLayout": true
      },
      "pluginVersion": "10.4.0",
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "class88-prometheus"
          },
          "editorMode": "code",
          "expr": "sum(up{job=~\"$job\"})",
          "instant": true,
          "legendFormat": "Up targets",
          "range": false,
          "refId": "A"
        }
      ],
      "title": "Current Up Count",
      "type": "stat"
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "class88-prometheus"
      },
      "description": "Five-minute Prometheus HTTP request rate across the selected dashboard time range.",
      "fieldConfig": {
        "defaults": {
          "color": {
            "mode": "palette-classic"
          },
          "custom": {
            "axisCenteredZero": false,
            "axisColorMode": "text",
            "axisLabel": "requests per second",
            "axisPlacement": "auto",
            "barAlignment": 0,
            "drawStyle": "line",
            "fillOpacity": 10,
            "gradientMode": "none",
            "hideFrom": {
              "legend": false,
              "tooltip": false,
              "viz": false
            },
            "lineInterpolation": "linear",
            "lineWidth": 1,
            "pointSize": 5,
            "scaleDistribution": {
              "type": "linear"
            },
            "showPoints": "never",
            "spanNulls": false,
            "stacking": {
              "group": "A",
              "mode": "none"
            }
          },
          "mappings": [],
          "unit": "reqps"
        },
        "overrides": []
      },
      "gridPos": {
        "h": 8,
        "w": 16,
        "x": 8,
        "y": 0
      },
      "id": 2,
      "options": {
        "legend": {
          "calcs": [],
          "displayMode": "list",
          "placement": "bottom",
          "showLegend": true
        },
        "tooltip": {
          "mode": "multi",
          "sort": "none"
        }
      },
      "pluginVersion": "10.4.0",
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "class88-prometheus"
          },
          "editorMode": "code",
          "expr": "rate(prometheus_http_requests_total{job=~\"$job\"}[5m])",
          "instant": false,
          "legendFormat": "{{handler}} {{code}}",
          "range": true,
          "refId": "A"
        }
      ],
      "title": "Prometheus HTTP Request Rate",
      "type": "timeseries"
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "homelab-academy",
    "class88"
  ],
  "templating": {
    "list": [
      {
        "allValue": ".*",
        "current": {
          "selected": true,
          "text": "All",
          "value": "$__all"
        },
        "datasource": {
          "type": "prometheus",
          "uid": "class88-prometheus"
        },
        "definition": "label_values(up, job)",
        "hide": 0,
        "includeAll": true,
        "label": "Job",
        "multi": true,
        "name": "job",
        "options": [],
        "query": {
          "query": "label_values(up, job)",
          "refId": "PrometheusVariableQueryEditor-VariableQuery"
        },
        "refresh": 1,
        "regex": "",
        "skipUrlSync": false,
        "sort": 1,
        "type": "query"
      }
    ]
  },
  "time": {
    "from": "now-6h",
    "to": "now"
  },
  "timepicker": {
    "refresh_intervals": [
      "30s",
      "1m",
      "5m",
      "15m"
    ]
  },
  "timezone": "browser",
  "title": "Class 88 Overview",
  "uid": "class88-overview",
  "version": 1,
  "weekStart": ""
}
EOF

### pass_condition
The dashboard file contains literal JSON with explicit arrays, objects, strings, numbers, booleans, and null values.
### step
5

### title
Parse all three artifacts

### commands
python3 -m json.tool /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml >/dev/null
python3 -m json.tool /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml >/dev/null
python3 -m json.tool /opt/lab-classroom/class88/dashboards/class88-overview.json >/dev/null
printf '%s\n' 'PASS: dashboard JSON and both JSON-compatible YAML documents parse successfully.'

### pass_condition
All three parser commands exit with status zero and the PASS line is printed.
### step
6

### title
Run semantic assertions

### commands
python3 - <<'PY'
import json
from pathlib import Path
root = Path('/opt/lab-classroom/class88')
with (root / 'dashboards/class88-overview.json').open() as f:
    dashboard = json.load(f)
with (root / 'provisioning/dashboards/class88-provider.yaml').open() as f:
    provider = json.load(f)
with (root / 'provisioning/datasources/class88-prometheus.yaml').open() as f:
    datasource = json.load(f)
assert dashboard['uid'] == 'class88-overview'
assert dashboard['editable'] is False
assert dashboard['time'] == {'from': 'now-6h', 'to': 'now'}
assert dashboard['refresh'] == '30s'
assert [panel['type'] for panel in dashboard['panels']] == ['stat', 'timeseries']
assert len(dashboard['panels']) == 2
stat_target = dashboard['panels'][0]['targets'][0]
series_target = dashboard['panels'][1]['targets'][0]
assert '$job' in stat_target['expr']
assert '$job' in series_target['expr']
assert stat_target['instant'] is True and stat_target['range'] is False
assert series_target['instant'] is False and series_target['range'] is True
variable = dashboard['templating']['list'][0]
assert variable['name'] == 'job'
assert variable['query']['query'] == 'label_values(up, job)'
assert variable['includeAll'] is True and variable['allValue'] == '.*'
steps = dashboard['panels'][0]['fieldConfig']['defaults']['thresholds']['steps']
assert steps == [{'color': 'red', 'value': None}, {'color': 'green', 'value': 1}]
assert provider['providers'][0]['allowUiUpdates'] is False
assert provider['providers'][0]['options']['path'] == '/opt/lab-classroom/class88/dashboards'
assert datasource['datasources'][0]['uid'] == 'class88-prometheus'
assert datasource['datasources'][0]['type'] == 'prometheus'
print('PASS: semantic dashboard and provisioning assertions succeeded.')
PY

### pass_condition
The script prints PASS and exits without an AssertionError, KeyError, or parser error.
### step
7

### title
Generate and check the design explanation

### commands
python3 - <<'PY'
import json
from pathlib import Path
root = Path('/opt/lab-classroom/class88')
with (root / 'dashboards/class88-overview.json').open() as f:
    d = json.load(f)
stat = d['panels'][0]
series = d['panels'][1]
lines = [
    'Stat query mode: instant=true and range=false because the panel presents the current aggregate value.',
    'Time-series query mode: instant=false and range=true because the panel draws samples across time.',
    'Variable use: $job appears in both panel expressions and the All value is the regular expression .*.',
    f"Default time range: {d['time']['from']} to {d['time']['to']}.",
    f"Automatic refresh: {d['refresh']}.",
    'Threshold meaning: red is the base color below 1, and green begins at the inclusive lower bound 1.'
]
assert stat['targets'][0]['instant'] is True
assert series['targets'][0]['range'] is True
assert all('$job' in p['targets'][0]['expr'] for p in d['panels'])
assert d['time'] == {'from': 'now-6h', 'to': 'now'}
assert d['refresh'] == '30s'
(root / 'design-review.txt').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
print('PASS: design-review.txt was generated from verified dashboard properties.')
PY
test "$(wc -l < /opt/lab-classroom/class88/design-review.txt)" -eq 6 && printf '%s\n' 'PASS: design review contains all six required explanations.'

### pass_condition
Both PASS lines are printed, and design-review.txt contains explanations for instant mode, range mode, variable reuse, the six-hour range, the 30-second refresh, and threshold semantics.

## Expected results

- Both provisioning files parse successfully as JSON and, because they use JSON-compatible YAML syntax, are unambiguous YAML documents.
- The dashboard file parses as literal JSON without Python-style True, False, or None tokens.
- The dashboard has UID class88-overview, is non-editable, starts at now-6h, ends at now, and refreshes every 30 seconds.
- The job variable is populated by label_values(up, job), supports multiple values, and maps All to the regular expression .*.
- The stat and time-series PromQL expressions both reference $job.
- The stat panel uses an instant query, while the time-series panel uses a range query.
- The stat threshold is red below 1 and green at values greater than or equal to 1.
- The provider has allowUiUpdates set to false and points to /opt/lab-classroom/class88/dashboards.
- The generated design-review.txt contains six verified design statements.

## Verification checkpoints

- [ ] Run: python3 -m json.tool /opt/lab-classroom/class88/dashboards/class88-overview.json >/dev/null && echo PASS. PASS confirms the dashboard is literal JSON.
- [ ] Run: python3 -m json.tool /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml >/dev/null && echo PASS. PASS confirms the data-source provisioning document parses.
- [ ] Run: python3 -m json.tool /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml >/dev/null && echo PASS. PASS confirms the dashboard-provider provisioning document parses.
- [ ] Run: python3 -c "import json; d=json.load(open('/opt/lab-classroom/class88/dashboards/class88-overview.json')); assert d['time']=={'from':'now-6h','to':'now'} and d['refresh']=='30s'; print('PASS')". PASS verifies now-6h, now, and 30s.
- [ ] Run: python3 -c "import json; d=json.load(open('/opt/lab-classroom/class88/dashboards/class88-overview.json')); assert [p['type'] for p in d['panels']]==['stat','timeseries']; print('PASS')". PASS verifies both required panel types.
- [ ] Run: python3 -c "import json; d=json.load(open('/opt/lab-classroom/class88/dashboards/class88-overview.json')); assert all('\u0024job' in p['targets'][0]['expr'] for p in d['panels']); print('PASS')". PASS verifies $job appears in both expressions.
- [ ] Run: python3 -c "import json; d=json.load(open('/opt/lab-classroom/class88/dashboards/class88-overview.json')); a=d['panels'][0]['targets'][0]; b=d['panels'][1]['targets'][0]; assert a['instant'] is True and a['range'] is False and b['instant'] is False and b['range'] is True; print('PASS')". PASS verifies instant and range modes.
- [ ] Run: python3 -c "import json; p=json.load(open('/opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml'))['providers'][0]; d=json.load(open('/opt/lab-classroom/class88/dashboards/class88-overview.json')); assert p['allowUiUpdates'] is False and d['editable'] is False; print('PASS')". PASS verifies the non-editable provisioning intent.
- [ ] Run: test "$(wc -l < /opt/lab-classroom/class88/design-review.txt)" -eq 6 && echo PASS. PASS verifies that the design explanation was generated.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| python3 -m json.tool reports an error near True, False, or None. | The file contains Python literals instead of JSON literals. | Use true, false, and null exactly as supplied in the lab artifact, then rerun the parser. |
| The semantic assertion reports that $job is missing. | One panel expression was edited to use a fixed job value or a differently named variable. | Restore job=~"$job" in both target expressions and keep the variable name set to job. |
| The stat panel would show every nonnegative value as red. | A red threshold step was placed at 0 without a higher green boundary. | Restore the red null-valued base step and the green step at value 1. |
| The stat panel receives a sequence instead of a current value. | Its target was changed from instant mode to range mode. | Set instant to true and range to false for the stat target. |
| The time-series panel has only one point or cannot draw history. | Its target was changed to an instant query. | Set instant to false and range to true for the time-series target. |
| The dashboard opens but panel queries fail against a live environment. | The Prometheus service is not reachable at http://prometheus:9090, the metric is absent, or the service name differs in that environment. | Confirm the environment-specific Prometheus address and available metric names before deployment; keep lab changes confined to the class directory. |
| A live Grafana instance does not discover the staged files. | This lab creates isolated artifacts but does not install them into Grafana's active provisioning directories. | Treat the artifacts as reviewed source material and follow the local platform's approved deployment process outside this lab. |
| The dashboard remains visible after its staged file is renamed. | The dashboard was previously imported into Grafana or remains loaded until a provisioning rescan. | Recognize that renaming the staged source file does not unload an already imported dashboard; remove it through the approved Grafana administration process if required. |

## Security considerations

Keep data-source credentials out of dashboard JSON and source control. This lab uses an unauthenticated local service URL only as an architectural example.
Use least-privilege access for Grafana data sources. Dashboard viewers should not gain broader Prometheus access than intended.
Treat dashboard variables as query input. Use Grafana-supported interpolation and explicit matchers rather than constructing unrelated executable input.
Review refresh intervals before deployment because every open dashboard can generate recurring queries.
Keep provisioned dashboards under version control and review changes to queries, data-source UIDs, provider paths, and editability settings.
The lab stages files only beneath /opt/lab-classroom/class88/ and does not alter an active Grafana installation.

## Rollback

### purpose
Disable the staged artifacts without deleting them.

### commands
mv /opt/lab-classroom/class88/dashboards/class88-overview.json /opt/lab-classroom/class88/dashboards/class88-overview.json.disabled
mv /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml.disabled
mv /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml.disabled
mv /opt/lab-classroom/class88/design-review.txt /opt/lab-classroom/class88/design-review.txt.disabled

### verification
Run: test -f /opt/lab-classroom/class88/dashboards/class88-overview.json.disabled && test -f /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml.disabled && test -f /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml.disabled && test -f /opt/lab-classroom/class88/design-review.txt.disabled && echo PASS

### restore_commands
mv /opt/lab-classroom/class88/dashboards/class88-overview.json.disabled /opt/lab-classroom/class88/dashboards/class88-overview.json
mv /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml.disabled /opt/lab-classroom/class88/provisioning/dashboards/class88-provider.yaml
mv /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml.disabled /opt/lab-classroom/class88/provisioning/datasources/class88-prometheus.yaml
mv /opt/lab-classroom/class88/design-review.txt.disabled /opt/lab-classroom/class88/design-review.txt

### important_limit
Renaming these staged files does not unload or delete a dashboard that was already imported into Grafana. A deployed dashboard must be removed through its active provisioning lifecycle or the approved Grafana administration process.

## Video narration notes

Begin by showing the isolated class directory and emphasizing that every mutation stays under /opt/lab-classroom/class88/. Create the data-source and provider documents first. Point out that their content is explicit JSON syntax saved as YAML, avoiding ambiguous empty values while remaining acceptable as JSON-compatible YAML. In the provider, highlight allowUiUpdates set to false. Then create the dashboard as literal JSON and inspect its two panels. The stat panel uses sum(up) filtered by the reusable job variable and explicitly selects instant mode. Its threshold has a red base and a green lower bound at one, so zero is red rather than every nonnegative value becoming red. The time-series panel uses a five-minute rate expression in range mode so Grafana evaluates it repeatedly across the selected six hours. Show that both expressions contain the same $job filter. Next, identify now-6h, now, and the 30s refresh setting, explaining that refresh frequency is independent of Prometheus collection frequency. Run the three parser checks, followed by semantic assertions that verify panel types, query modes, variable use, time settings, thresholds, data-source UID, and provider behavior. Finally, generate design-review.txt from the parsed dashboard rather than relying on an unchecked prose answer. Close by demonstrating the exact rename-based rollback and warning that renaming staged files does not unload a dashboard already imported into Grafana.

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

## Mastery gate

- [ ] Objectives demonstrated with evidence
- [ ] Feynman complete
- [ ] Quiz self-scored ≥80%
- [ ] Lab verification boxes checked
- [ ] Rollback understood

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Spiral hook

Return to this class whenever a later service fails for identity, process, log, remote access, update, or routing reasons covered here.
