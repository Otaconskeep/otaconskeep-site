# Reading: Capacity Planning

**Module:** Observability
**Activity type:** Reading (Learn)
**Objective:** Distinguish resource utilization, demand, capacity, headroom, and saturation.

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

## Required reading

- Google Site Reliability Engineering, Chapter 18: Software Engineering in SRE
- Google Site Reliability Engineering, Chapter 22: Addressing Cascading Failures
- Prometheus documentation: Querying basics and functions
- The USE Method by Brendan Gregg: utilization, saturation, and errors
- Documentation for the monitoring platform used in the student's homelab

## References

- Google, Site Reliability Engineering: https://sre.google/sre-book/table-of-contents/
- Google, The Site Reliability Workbook: https://sre.google/workbook/table-of-contents/
- Prometheus documentation, Querying basics: https://prometheus.io/docs/prometheus/latest/querying/basics/
- Prometheus documentation, Query functions: https://prometheus.io/docs/prometheus/latest/querying/functions/
- Brendan Gregg, The USE Method: https://www.brendangregg.com/usemethod.html
- Brendan Gregg, Linux Performance: https://www.brendangregg.com/linuxperf.html
- Python documentation, csv module: https://docs.python.org/3/library/csv.html
- Python documentation, json module: https://docs.python.org/3/library/json.html
