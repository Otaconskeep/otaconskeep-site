# Lesson 16.01: Metrics Collection with Prometheus-Compatible Tools

**Module:** Observability
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the pull-based Prometheus collection model.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the pull-based Prometheus collection model.

## Why this matters

Build a local metrics pipeline that exposes application metrics in the Prometheus text exposition format, scrapes them with Prometheus, stores time-series samples, and verifies collection through the Prometheus HTTP API. The lesson also explains how the same instrumentation model can be used with compatible backends such as VictoriaMetrics, Grafana Mimir, and Thanos components.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

Explain the lab to another learner without using the word monitoring. Describe the exporter as a shopkeeper who posts a small numerical inventory sheet, Prometheus as a clerk who visits every five seconds and files a dated copy, labels as the headings used to separate kinds of inventory, and PromQL as the questions asked of the filed copies. Then explain why putting a customer ID on every item would create too many separate filing categories. Finally, explain why a successful visit proves that the sheet was readable but does not prove that every operation in the shop is healthy.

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
