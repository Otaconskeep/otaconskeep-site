# Lesson 17.04: Model Formats, Context, and Quantization

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Distinguish a model architecture from a model serialization or deployment format.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Distinguish a model architecture from a model serialization or deployment format.

## Why this matters

Teach students how model file formats, context limits, KV-cache memory, and quantization choices interact when selecting and operating language models in a homelab. The lesson emphasizes inspection, capacity planning, provenance, and format compatibility rather than downloading or executing an unknown model.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### prompt
Explain model deployment to a new homelab operator using a cookbook analogy.

### model_explanation
The architecture is the recipe, the weights are the learned ingredient quantities, the tokenizer is the rule for chopping text into pieces, the file format is the container used to store everything, and the runtime is the kitchen equipment that knows how to execute the recipe. Quantization replaces some precise measuring tools with smaller, coarser ones to save space and memory. The context window is the size of the workbench. The KV cache is a set of notes about earlier preparation steps so the cook does not repeat all previous work for every new output token. A container label alone cannot prove that the kitchen supports the recipe or that the ingredients are safe.

### self_check
Can you explain why changing a filename does not convert a model?
Can you explain why model weights and KV cache consume separate memory?
Can you explain why longer context reduces the remaining generation or prompt budget?
Can you explain why nominal bit width does not fully specify a quantization method?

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
