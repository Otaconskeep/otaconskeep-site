# Lab: Capacity Planning

**Module:** Observability
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Distinguish resource utilization, demand, capacity, headroom, and saturation.

## Before you start

- Basic Linux command-line navigation
- Ability to read CPU, memory, storage, and network utilization metrics
- Basic understanding of averages, percentages, and time-series data
- Python 3.8 or newer
- An existing writable /opt/lab-classroom/ directory
- Completion of introductory monitoring and observability lessons is recommended

## Guided lab

### name
Forecast a Synthetic Storage Threshold

### scope
All files created, changed, or removed by this lab are confined to /opt/lab-classroom/class91/. The input is synthetic and must not be presented as a hardware benchmark.

### scenario
A service has 1000 GiB of installed storage. Its planning policy starts expansion at 75 percent utilization. Eight weekly observations show a steady synthetic increase. Approval, acquisition, deployment, and validation require six weeks.

### steps
### step
1

### instruction
Confirm that the classroom parent directory exists, then create the class-specific directory.

### commands
test -d /opt/lab-classroom && mkdir -p /opt/lab-classroom/class91
### step
2

### instruction
Create the synthetic observation file. The CPU and memory values are percentages, and storage_used_gib is a synthetic capacity measurement.

### commands
cat > /opt/lab-classroom/class91/observations.csv <<'CSV'
week,cpu_percent,memory_percent,storage_used_gib
0,35,50,400
1,42,53,430
2,49,55,460
3,45,57,490
4,55,59,520
5,61,62,550
6,58,64,580
7,64,67,610
CSV
### step
3

### instruction
Create a dependency-free Python analysis program. It uses least-squares linear regression for storage growth and the nearest-rank definition for p95.

### commands
cat > /opt/lab-classroom/class91/analyze_capacity.py <<'PY'
import csv
import json
import math
from pathlib import Path

base = Path('/opt/lab-classroom/class91')
input_path = base / 'observations.csv'
output_path = base / 'report.json'

with input_path.open(newline='', encoding='utf-8') as handle:
    rows = list(csv.DictReader(handle))

if len(rows) < 2:
    raise SystemExit('At least two observations are required')

weeks = [float(row['week']) for row in rows]
cpu = [float(row['cpu_percent']) for row in rows]
memory = [float(row['memory_percent']) for row in rows]
storage = [float(row['storage_used_gib']) for row in rows]

if weeks != sorted(weeks) or len(set(weeks)) != len(weeks):
    raise SystemExit('Week values must be unique and ordered')

x_mean = sum(weeks) / len(weeks)
y_mean = sum(storage) / len(storage)
denominator = sum((x - x_mean) ** 2 for x in weeks)
if denominator == 0:
    raise SystemExit('Observation times do not support a trend calculation')

slope = sum((x - x_mean) * (y - y_mean) for x, y in zip(weeks, storage)) / denominator
intercept = y_mean - slope * x_mean

def nearest_rank_p95(values):
    ordered = sorted(values)
    rank = math.ceil(0.95 * len(ordered))
    return ordered[rank - 1]

installed_capacity_gib = 1000.0
planning_threshold_fraction = 0.75
planning_threshold_gib = installed_capacity_gib * planning_threshold_fraction
current_week = weeks[-1]
current_storage_gib = storage[-1]
forecast_horizon_weeks = 4.0
projected_storage_gib = intercept + slope * (current_week + forecast_horizon_weeks)
lead_time_weeks = 6.0

if slope > 0:
    weeks_until_threshold = (planning_threshold_gib - current_storage_gib) / slope
else:
    weeks_until_threshold = None

if weeks_until_threshold is not None and weeks_until_threshold <= lead_time_weeks:
    decision = 'expansion_required_now'
elif weeks_until_threshold is None:
    decision = 'no_positive_growth_detected_review_manually'
else:
    decision = 'monitor_and_recalculate'

report = {
    'data_classification': 'synthetic_training_data_not_a_benchmark',
    'observation_count': len(rows),
    'installed_capacity_gib': installed_capacity_gib,
    'planning_threshold_percent': planning_threshold_fraction * 100,
    'planning_threshold_gib': planning_threshold_gib,
    'current_storage_gib': current_storage_gib,
    'estimated_growth_gib_per_week': round(slope, 2),
    'projected_storage_after_4_weeks_gib': round(projected_storage_gib, 2),
    'estimated_weeks_until_threshold': None if weeks_until_threshold is None else round(weeks_until_threshold, 2),
    'expansion_lead_time_weeks': lead_time_weeks,
    'cpu_p95_percent_nearest_rank': nearest_rank_p95(cpu),
    'memory_p95_percent_nearest_rank': nearest_rank_p95(memory),
    'decision': decision,
    'limitations': [
        'Only eight synthetic weekly observations are present.',
        'The linear model does not represent seasonality or step changes.',
        'CPU and memory percentages do not reveal saturation by themselves.',
        'A production decision requires real metrics, failure-domain analysis, and service objectives.'
    ]
}

with output_path.open('w', encoding='utf-8') as handle:
    json.dump(report, handle, indent=2, sort_keys=True)
    handle.write('\n')
PY
### step
4

### instruction
Run the analysis. The only generated report is written inside the class directory.

### commands
python3 /opt/lab-classroom/class91/analyze_capacity.py
### step
5

### instruction
Review the report and relate runway to lead time.

### commands
python3 -m json.tool /opt/lab-classroom/class91/report.json
### step
6

### instruction
Write a short decision record containing an action, owner role, and evidence. Replace the owner role only if your instructor assigns a different role.

### commands
cat > /opt/lab-classroom/class91/decision.txt <<'TXT'
Action: Begin storage expansion planning now.
Owner role: Homelab administrator.
Evidence: Synthetic storage growth is 30 GiB per week, threshold runway is approximately 4.67 weeks, and expansion lead time is 6 weeks.
Assumptions: The synthetic linear trend continues, the planning threshold remains 75 percent, and the installed capacity is 1000 GiB.
Validation: Recalculate with real monitoring data before making any purchase or production change.
TXT

### analysis_questions
Why does the decision recommend action before the storage device is full?
How would a one-time 200 GiB migration affect confidence in the linear model?
What additional measurements would reveal a storage performance constraint before a capacity constraint?
How would the recommendation change if six weeks of procurement time were reduced to two weeks?
How should usable capacity change if the service must survive the loss of one storage node?

## Expected results

- The observations.csv file contains eight synthetic weekly observations.
- The report identifies the data as synthetic training data and not a benchmark.
- The estimated storage growth is 30.0 GiB per week.
- The planning threshold is 750.0 GiB, derived from 75 percent of 1000.0 GiB.
- The current synthetic storage use is 610.0 GiB.
- The projected synthetic storage use after four additional weeks is 730.0 GiB.
- The estimated runway to the planning threshold is approximately 4.67 weeks.
- The nearest-rank CPU p95 is 64.0 percent and the nearest-rank memory p95 is 67.0 percent.
- The decision is expansion_required_now because the 4.67-week estimated runway is shorter than the 6-week lead time.
- The decision.txt file documents an action, owner role, evidence, assumptions, and validation requirement.

## Verification

- [ ] Run: test -s /opt/lab-classroom/class91/observations.csv && echo 'observation file present'
- [ ] Run: test -s /opt/lab-classroom/class91/report.json && echo 'report present'
- [ ] Run: python3 -m json.tool /opt/lab-classroom/class91/report.json
- [ ] Run: python3 -c "import json; p='/opt/lab-classroom/class91/report.json'; d=json.load(open(p, encoding='utf-8')); assert d['estimated_growth_gib_per_week'] == 30.0; assert d['estimated_weeks_until_threshold'] == 4.67; assert d['decision'] == 'expansion_required_now'; print('capacity calculations verified')"
- [ ] Run: python3 -c "import json; p='/opt/lab-classroom/class91/report.json'; d=json.load(open(p, encoding='utf-8')); assert d['data_classification'] == 'synthetic_training_data_not_a_benchmark'; print('data classification verified')"
- [ ] Run: test -s /opt/lab-classroom/class91/decision.txt && echo 'decision record present'

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The initial directory command produces no output and the class directory is not created. | The required /opt/lab-classroom parent directory does not exist or the current account cannot write to it. | Ask the lab administrator to provide the required classroom parent directory and class-specific write access. Do not redirect the exercise to another system path because the lab scope is restricted. |
| python3 reports that the command is unavailable. | Python 3.8 or newer is not installed or is not available through the current command search path. | Use a compatible lab host supplied by the instructor. Do not install packages as part of this lesson because installation would mutate paths outside the permitted lab directory. |
| The script reports that at least two observations are required. | The CSV heredoc was incomplete or observations.csv was overwritten. | Recreate observations.csv from the lab step and confirm that all eight data rows are present. |
| A KeyError names week, cpu_percent, memory_percent, or storage_used_gib. | A CSV header was changed or misspelled. | Restore the exact header: week,cpu_percent,memory_percent,storage_used_gib. |
| The verification assertion fails even though report.json exists. | The synthetic observations, policy values, calculation code, or report were modified. | Compare the local files with the lesson steps, recreate the synthetic inputs and analysis script, rerun the analysis, and repeat verification. |
| The forecast shows no positive growth or a negative runway. | The observations were changed to a flat or declining series, or current use already exceeds the configured threshold. | Inspect the input data and policy. Treat a negative runway as an already-crossed threshold rather than silently converting it into additional time. |
| The calculated p95 seems unexpectedly equal to the maximum value. | The lab has only eight observations and uses nearest-rank p95, for which the selected rank is the eighth observation after sorting. | Confirm the documented percentile method. In production, use a longer observation window and ensure the monitoring system's percentile implementation is understood. |

## Security

### principles
Capacity telemetry can reveal hostnames, workload schedules, customer activity, storage growth, and infrastructure limits; treat it as operationally sensitive.
Grant read access to raw monitoring data and reports only to roles that need it.
Avoid embedding credentials, tokens, personal information, or sensitive workload names in exported data sets.
Validate metric labels before broad ingestion because unbounded label cardinality can consume monitoring capacity.
Protect the integrity of capacity records so that accidental or malicious metric changes cannot drive inappropriate purchasing or scaling decisions.
Use separate approval and verification steps before making production capacity changes.
Do not treat a forecast as authorization to copy production data into the classroom.

### lab_controls
The exercise uses only synthetic observations, requires no network access, changes no service configuration, and confines persistent changes to /opt/lab-classroom/class91/.

## Rollback

### impact
The lab does not alter services, packages, schedules, network policy, or system configuration. Rollback consists only of deleting the class-specific directory and its synthetic files.

### pre_cleanup_verification
Confirm the path is exactly /opt/lab-classroom/class91 and copy decision.txt elsewhere only if the instructor requires its retention.

### command
python3 -c "import shutil; shutil.rmtree('/opt/lab-classroom/class91')"

### post_cleanup_verification
Run: test ! -e /opt/lab-classroom/class91 && echo 'class91 lab removed'

### recovery
If the directory is removed unintentionally, recreate it and repeat the lab steps. No automatic backup is created.
