# Lesson 16.02: Grafana Dashboards

**Module:** Observability
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Describe the relationship among a Grafana dashboard, panels, variables, a Prometheus data source, and provisioning files.

## Why this matters

Build, validate, and review a provisioned Grafana dashboard that visualizes Prometheus data with a reusable job variable, appropriate instant and range queries, a six-hour default time range, and a controlled refresh interval.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Explain the design to a learner without using the Grafana interface: the dashboard is a JSON recipe, the provider tells Grafana where recipes live, and the data-source document tells Grafana where Prometheus lives. The job variable acts like a reusable filter inserted into both panel queries. The stat panel asks one current-time question, so it uses an instant query. The time-series panel asks the same kind of question repeatedly across six hours, so it uses a range query. The dashboard refreshes every thirty seconds, which reruns queries but does not change how often Prometheus collects data. For the stat color, the red base covers values below one, and the green threshold begins at one because each threshold number is a lower bound.

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Topic path (do in order)

| Step | Activity | Purpose |
|---|---|---|
| 1 | [Reading](./reading.md) | Learn |
| 2 | This lesson (Feynman) | Explain |
| 3 | [Lab](./lab.md) | Practice |
| 4 | [Homework](./homework.md) | Apply |
| 5 | [Quiz](./quiz.md) | Test |
