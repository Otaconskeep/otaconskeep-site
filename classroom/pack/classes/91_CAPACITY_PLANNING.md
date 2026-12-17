# Class 91: Capacity Planning

**Learning objective:** Distinguish resource utilization, demand, capacity, headroom, and saturation.; Identify CPU, memory, storage, network, connection, and operational constraints.; Calculate a simple growth trend from historical measurements.; Use percentiles rather than averages when evaluating bursty demand.; Estimate when a planning threshold will be crossed.; Include procurement, deployment, validation, and recovery lead time in a capacity decision.; Explain why redundancy and failure-domain requirements reduce usable capacity.; Produce a documented recommendation while clearly stating assumptions and data limitations.
**Bloom level:** Understand / Apply
**Track:** Operations and Reliability · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach students how to convert historical utilization data, growth rates, service objectives, lead times, and failure-domain requirements into defensible capacity decisions. The lesson emphasizes planning before a resource is exhausted rather than reacting to an outage after saturation.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-02-20
**Compatibility:** ### operating_systems
Linux distributions providing a POSIX-compatible shell
Linux-based virtual machines or classroom containers with persistent access to /opt/lab-classroom/

### runtime
Python 3.8 or newer using only the standard library

### privileges
No elevated privilege is required when /opt/lab-classroom/ already exists and the student has permission to create /opt/lab-classroom/class91/.

### network
No network access is required for the lab.

### limitations
The lab is not designed for native Windows command shells.
The synthetic data is not a hardware benchmark.
No package installation is included because lab mutations must remain within the class directory.
Production monitoring products may use percentile definitions that differ from the nearest-rank method used here.

## Learning objective

- Distinguish resource utilization, demand, capacity, headroom, and saturation.
- Identify CPU, memory, storage, network, connection, and operational constraints.
- Calculate a simple growth trend from historical measurements.
- Use percentiles rather than averages when evaluating bursty demand.
- Estimate when a planning threshold will be crossed.
- Include procurement, deployment, validation, and recovery lead time in a capacity decision.
- Explain why redundancy and failure-domain requirements reduce usable capacity.
- Produce a documented recommendation while clearly stating assumptions and data limitations.

## Why this matters

Teach students how to convert historical utilization data, growth rates, service objectives, lead times, and failure-domain requirements into defensible capacity decisions. The lesson emphasizes planning before a resource is exhausted rather than reacting to an outage after saturation.

## Prerequisites

- Basic Linux command-line navigation
- Ability to read CPU, memory, storage, and network utilization metrics
- Basic understanding of averages, percentages, and time-series data
- Python 3.8 or newer
- An existing writable /opt/lab-classroom/ directory
- Completion of introductory monitoring and observability lessons is recommended

## Required reading

- Google Site Reliability Engineering, Chapter 18: Software Engineering in SRE
- Google Site Reliability Engineering, Chapter 22: Addressing Cascading Failures
- Prometheus documentation: Querying basics and functions
- The USE Method by Brendan Gregg: utilization, saturation, and errors
- Documentation for the monitoring platform used in the student's homelab

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Capacity | The maximum amount of useful workload a resource or service can support while still meeting its service objectives. |
| Demand | The amount of work users, devices, jobs, or dependent systems ask a service to perform. |
| Utilization | The proportion of an available resource currently in use, such as used memory divided by installed memory. |
| Saturation | The condition in which work must wait because a resource cannot immediately accept more demand, such as a CPU run queue or storage I/O queue. |
| Headroom | Capacity intentionally left unused so that bursts, failures, maintenance, and forecast error can be absorbed. |
| Planning threshold | A utilization level below the physical maximum that triggers investigation or expansion planning. |
| Percentile | A value below which a specified percentage of observations fall; p95 represents the level at or below which 95 percent of observations occur. |
| Runway | The estimated time remaining before demand reaches a planning threshold or another limiting condition. |
| Lead time | The time needed to approve, acquire, deploy, test, and place additional capacity into service. |
| Working set | The data or memory actively needed by a workload during a relevant period. |
| Failure domain | A group of components that can fail together, such as one host, rack, power circuit, switch, or storage controller. |
| N+1 capacity | Enough total capacity to sustain the expected workload after losing one required component. |

## Instruction

Capacity planning is the practice of determining whether a system will have enough resources to meet future demand while preserving reliability, performance, and recovery objectives. It is not simply a disk-free-space calculation. A useful plan considers CPU time, memory working set, storage capacity, storage latency, network throughput, connection limits, backup windows, power, cooling, and the human effort needed to operate the environment. The first step is to define the unit of demand. Examples include active users, virtual machines, media streams, backup bytes, requests per second, or monitored devices. Resource measurements become more meaningful when they can be related to one of these workload drivers.

Averages alone are often misleading. A host with 35 percent average CPU use can still experience damaging bursts, scheduling queues, or latency spikes. Percentiles such as p95 and p99 describe the upper portion of observed demand, although they must be interpreted with the sampling interval and observation window. A five-minute average can hide a ten-second burst. Capacity records should therefore state the source, sampling interval, retention period, aggregation method, and known gaps. Saturation and errors should be reviewed alongside utilization because a resource can become constrained before a percentage reaches 100 percent.

Headroom is reserved for uncertainty and adverse conditions. Maintenance, rebuilds, backup jobs, traffic bursts, forecast error, and component failures all consume headroom. A three-node service that appears comfortable during normal operation may be overloaded when one node is unavailable. For this reason, usable capacity is normally lower than installed capacity. The correct margin depends on service objectives, workload behavior, recovery design, and expansion lead time; there is no universal safe percentage.

A basic forecast can fit a line to historical measurements and extend that trend into the future. If storage grows by a roughly stable number of GiB per week, the estimated runway is the difference between the planning threshold and current use divided by the weekly growth rate. This is an estimate, not a promise. Linear forecasting is weak when measurements cover only a short period, demand is seasonal, growth changes after migrations, or capacity is consumed in large batches. A responsible report includes the estimate, assumptions, confidence limitations, and alternative scenarios.

The decision date is determined by runway compared with lead time. Lead time includes approval, purchasing, shipping, installation, data migration, burn-in, monitoring updates, and rollback time. If a threshold is 4.7 weeks away but safe expansion requires 6 weeks, action is already due even though free capacity remains. Capacity planning should produce an owner, a trigger, a target date, and a verification plan. The lab uses a deliberately synthetic data set to demonstrate the mechanics. Its values are instructional observations, not benchmarks and not evidence about any real server, disk, hypervisor, or application.

## Architecture

### model
Metrics-to-decision capacity planning pipeline

### flow
Workload demand generates resource consumption.
Monitoring collects utilization, saturation, error, and workload-driver measurements.
Historical observations are normalized into a reviewable data set.
Percentile and trend calculations summarize recent behavior.
A planning policy supplies thresholds, required headroom, failure assumptions, and expansion lead time.
The forecast estimates threshold runway.
An operator records a decision, owner, target date, assumptions, and validation criteria.

### resource_domains
CPU execution time and scheduler queues
Memory working set, cache behavior, swap activity, and out-of-memory risk
Storage capacity, IOPS, latency, throughput, endurance, and rebuild time
Network throughput, packet rate, errors, drops, and connection state
Platform limits such as virtual machine count, file descriptors, sessions, and API quotas
Facilities constraints such as power, cooling, rack space, and UPS runtime
Operational constraints such as backup windows, restore time, and administrator availability

### planning_principle
Installed capacity is converted to usable capacity only after reserving space for service objectives, maintenance, forecast error, and the required failure model.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Create a capacity review for one real homelab service without changing that service.

### requirements
Select one demand driver, such as active clients, virtual machines, backup bytes, requests, or media streams.
Collect or export at least four weeks of existing read-only measurements if available.
Document the source, sampling interval, aggregation method, missing periods, and retention limitations.
Evaluate at least CPU, memory, storage, and one service-specific constraint.
State a planning threshold and justify it using service objectives, failure assumptions, and lead time rather than claiming it is universally safe.
Calculate a conservative runway or explain why the available data cannot support one.
Provide normal-growth and high-growth scenarios.
Record an owner, review date, action trigger, and validation method.
Remove or anonymize sensitive names and identifiers before submitting the report.

### grading_focus
Credit is based on transparent assumptions, correct reasoning, treatment of uncertainty, and an actionable decision record. A prediction is not required when the evidence is insufficient, but the insufficiency must be explained.

## Feynman teach-back

### prompt
Explain capacity planning to someone who manages a small pantry.

### model_explanation
The pantry has limited shelf space, but waiting until every shelf is completely full is risky. Deliveries take time, some space must remain available for a large shopping trip, and one shelf might need to be emptied for repair. You record how quickly supplies are accumulating, choose a level that triggers action before the pantry is full, and compare the time until that level with the time needed to add shelving. A server is similar: measurements estimate how quickly demand is approaching a limit, headroom covers surprises and failures, and lead time determines when action must begin.

### self_check
Can you explain why installed capacity and usable capacity differ?
Can you explain why a low average does not rule out saturation?
Can you calculate runway from current use, threshold, and growth rate?
Can you explain why runway shorter than lead time requires immediate action?
Can you name at least three reasons a linear forecast might be wrong?

## Retrieval check

1. 1. Which statement best defines headroom? A. Capacity already consumed by normal work B. Capacity reserved for bursts, failures, maintenance, and uncertainty C. The physical maximum printed on a device D. Historical demand that has been deleted
2. 2. A service uses 500 GiB, has a planning threshold of 800 GiB, and grows by 50 GiB per week. Assuming a stable linear trend, what is its estimated runway?
3. 3. Why can average CPU utilization be insufficient for capacity planning? A. CPU utilization can never be measured B. Averages may hide bursts, queues, and latency-sensitive saturation C. Averages always equal p99 D. CPU capacity has no relationship to workload
4. 4. A threshold is forecast to be crossed in five weeks, while safe expansion requires eight weeks. What is the appropriate planning conclusion?
5. 5. What does N+1 capacity require?
6. 6. Which item is most important to state beside a percentile? A. The terminal color B. The sampling interval, observation window, and percentile method C. The administrator's keyboard model D. The file extension used for export
7. 7. Why should a short linear forecast be treated cautiously?
8. 8. Which storage measurements can reveal a performance constraint before the device is full? A. Latency, queue depth, throughput, and IOPS B. Hostname length and screen resolution C. File owner names only D. Installed CPU model only
9. 9. In the lab, why is expansion planning recommended when projected four-week use remains below the 750 GiB threshold?
10. 10. True or false: A capacity forecast based on synthetic classroom data can be used as a benchmark for purchasing production hardware.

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 91, Capacity Planning. Capacity planning asks whether a service will continue meeting its objectives as demand grows, during maintenance, and after expected failures. Begin by identifying the workload driver and the resources that constrain it. CPU percentage, memory use, and free disk space are useful, but they are not the whole picture. Scheduler queues, memory pressure, storage latency, network drops, connection limits, backup windows, power, and operator time can all become binding constraints.

Next, select an observation window and document how the measurements were collected. Averages can hide bursts, so review suitable percentiles as well as saturation and error signals. Preserve headroom for demand spikes, forecast error, maintenance, recovery, and component loss. The amount of headroom should come from workload behavior and service objectives, not from a universal rule.

In the lab, eight synthetic weekly observations increase from 400 to 610 GiB. A simple linear fit estimates growth of 30 GiB per week. The installed capacity is 1000 GiB, but the planning threshold is 75 percent, or 750 GiB. At the current growth rate, the threshold is approximately 4.67 weeks away. Expansion takes six weeks to approve, acquire, deploy, and validate. Therefore, the correct decision is to begin planning now, even though the storage is neither full nor projected to cross the threshold within four weeks.

Remember that the model is deliberately simple. Eight synthetic points do not capture seasonality, migrations, changing growth, or storage performance. A professional capacity report states these limitations instead of hiding them. It also identifies an owner, action trigger, target date, and verification plan. The goal is not to produce a perfectly precise future. The goal is to make a timely, explainable decision with enough margin to protect the service.

## References

- Google, Site Reliability Engineering: https://sre.google/sre-book/table-of-contents/
- Google, The Site Reliability Workbook: https://sre.google/workbook/table-of-contents/
- Prometheus documentation, Querying basics: https://prometheus.io/docs/prometheus/latest/querying/basics/
- Prometheus documentation, Query functions: https://prometheus.io/docs/prometheus/latest/querying/functions/
- Brendan Gregg, The USE Method: https://www.brendangregg.com/usemethod.html
- Brendan Gregg, Linux Performance: https://www.brendangregg.com/linuxperf.html
- Python documentation, csv module: https://docs.python.org/3/library/csv.html
- Python documentation, json module: https://docs.python.org/3/library/json.html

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
