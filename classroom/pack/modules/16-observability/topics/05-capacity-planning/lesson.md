# Lesson 16.05: Capacity Planning

**Module:** Observability
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Distinguish resource utilization, demand, capacity, headroom, and saturation.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-02-20

## Learning objective

Distinguish resource utilization, demand, capacity, headroom, and saturation.

## Why this matters

Teach students how to convert historical utilization data, growth rates, service objectives, lead times, and failure-domain requirements into defensible capacity decisions. The lesson emphasizes planning before a resource is exhausted rather than reacting to an outage after saturation.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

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
