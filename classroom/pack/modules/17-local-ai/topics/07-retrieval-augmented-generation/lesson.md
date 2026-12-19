# Lesson 17.07: Retrieval-Augmented Generation

**Module:** Local AI
**Activity type:** Lesson (Orient → Recall → Learn → Explain → Reflect)
**Learning objective:** Explain the distinction between model knowledge, retrieved context, and generated output.
**Bloom level:** Understand / Apply
**Last reviewed:** 2025-03-08

## Learning objective

Explain the distinction between model knowledge, retrieved context, and generated output.

## Why this matters

Teach learners how a retrieval-augmented generation system turns local documents into searchable chunks, ranks those chunks against a question, and produces an answer grounded in cited evidence. The lab builds a dependency-free, offline retrieval pipeline so that chunking, term weighting, ranking, answer selection, citations, verification, and security boundaries remain visible rather than being hidden behind a framework.

## Learn

Complete the module reading first:

- [Reading](./reading.md)

## Feynman teach-back (required)

### explain_it_simply
Imagine an open-book exam. The language model is the student, retrieval is the act of finding relevant pages, chunks are the page sections, and citations are page labels. Finding a page does not prove the student's answer is correct, but it gives the student current evidence and gives the reviewer something concrete to inspect.

### teach_back_prompts
Explain why RAG can use a newly published local policy without retraining the language model.
Explain why a correct chunk in top-k does not guarantee a grounded final answer.
Describe what could happen when chunks are much too large or much too small.
Explain why authorization filtering must occur before retrieved text reaches the generator.
Explain the difference between an unsupported answer and a retrieval failure.

### common_misconception
RAG does not permanently teach the model the retrieved facts. It supplies selected evidence for a particular request; future requests must retrieve appropriate evidence again.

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
