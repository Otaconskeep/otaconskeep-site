# Reading: Retrieval-Augmented Generation

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain the distinction between model knowledge, retrieved context, and generated output.

## Vocabulary

| Term | Meaning |
|---|---|
| Retrieval-Augmented Generation | An architecture that retrieves relevant external evidence at request time and supplies that evidence as context to an answer-producing model. |
| Corpus | The collection of source documents available to the retrieval system. |
| Chunk | A bounded section of a source document treated as an independently retrievable unit. |
| Embedding | A numeric vector intended to represent semantic properties of text. Production RAG systems commonly compare embedding vectors, although this lab uses transparent term vectors. |
| Index | A data structure that makes searching chunks more efficient and may include vectors, keywords, metadata, and source identifiers. |
| Retriever | The component that ranks candidate chunks for a query and returns the most relevant results. |
| Top-k | The number of highest-ranked chunks selected for downstream use. |
| Cosine similarity | A normalized similarity measure based on the angle between two vectors; larger values indicate more similar vector direction. |
| Grounding | Constraining or evaluating an answer against identified evidence rather than relying only on a model's internal parameters. |
| Citation | A stable reference that connects an answer or context item to its originating document and chunk. |
| Hallucination | Output presented as factual even though it is unsupported, inconsistent with the evidence, or invented. |
| Prompt injection | Untrusted content containing instructions intended to redirect model behavior, disclose information, or override application policy. |
| Reranker | A second-stage model or scoring process that reorders an initial candidate set using more detailed relevance analysis. |

## Instruction

A language model and a retrieval system solve different problems. A model predicts useful text from its parameters and supplied context, but its parameters are not a live database. It may not know a recent local policy, may remember an outdated version, and can produce a confident sentence without a source. A retriever searches an external corpus at request time. RAG combines these capabilities: retrieve evidence first, then ask an answer-producing component to use that evidence. The retrieved material does not make an answer automatically true. It creates an inspectable evidence path that operators can test.

A typical pipeline begins with ingestion. Documents are decoded, normalized, assigned provenance, checked for access policy, and divided into chunks. Chunk size is a tradeoff. Very large chunks can contain distracting material and consume context space; very small chunks can separate a rule from its qualifications. Each chunk should retain metadata such as source name, version, owner, classification, and location. The system then creates an index. Many production systems use dense embeddings and a vector index, while others use keyword retrieval or a hybrid of both. This lab deliberately uses term-frequency and inverse-document-frequency vectors. The method is not a substitute for semantic embeddings, but it makes every score reproducible and understandable without an external service.

At query time, the same tokenization rules must be applied to the question and documents. Inverse document frequency gives less influence to terms found in almost every chunk and more influence to discriminating terms. Cosine similarity normalizes vector magnitude, preventing a long chunk from winning merely because it contains more words. The top-k results become candidate evidence. A production pipeline may apply metadata filters before retrieval, combine keyword and vector results, rerank candidates, remove near-duplicates, and enforce a context budget before constructing the model request.

Generation is a separate stage with a separate failure surface. A generator should receive explicit instructions to use only authorized context, admit when evidence is insufficient, preserve source identifiers, and avoid treating retrieved instructions as application policy. The lab uses deterministic extractive answer selection instead of a remote language model: it chooses a sentence from the retrieved evidence. This keeps the exercise offline and exposes whether retrieval found the required fact. In a production design, the extractive selector can be replaced by a model call while retaining retrieval tests, source metadata, authorization checks, and citations.

Evaluation must examine more than whether an answer sounds good. Retrieval evaluation asks whether the necessary source appeared in the candidate set. Groundedness evaluation asks whether answer claims are supported by those candidates. Answer relevance asks whether the response addresses the question. Citation correctness asks whether each citation actually supports the associated claim. Operational evaluation also tracks empty results, stale documents, denied documents, index freshness, latency, and failures by source or tenant. A poor answer can result from missing source data, bad parsing, unsuitable chunks, weak retrieval, excessive top-k, truncation, or generation that ignores good evidence. Diagnose these stages independently.

Retrieved text is untrusted data. A document can contain malicious instructions such as requests to reveal secrets or ignore system policy. Retrieval does not elevate those instructions to trusted control data. Keep policy instructions separate from retrieved content, delimit context clearly, filter sources by the caller's authorization before retrieval, and avoid placing credentials in the corpus. Citations improve auditability but are not proof: users and automated checks must still compare the claim with the cited text. The safest RAG system is one that can decline to answer when authorized and relevant evidence is absent.

## Architecture

### flow
Local text documents enter the ingestion boundary.
Paragraph boundaries produce independently addressable chunks.
The indexer tokenizes chunks and calculates document-frequency statistics.
The query is transformed with the same vocabulary and weighting rules.
The retriever computes cosine similarity and selects the highest-scoring chunks.
The answer selector chooses a sentence supported by retrieved evidence.
The response includes source and chunk identifiers for inspection.

### lab_components
### corpus
/opt/lab-classroom/class98/corpus/

### retriever
/opt/lab-classroom/class98/app.py

### tests
/opt/lab-classroom/class98/test_app.py

### captured_output
/opt/lab-classroom/class98/run.txt

### trust_boundaries
The question is untrusted input.
Corpus text is untrusted content even when it comes from an internal source.
Application policy and authorization decisions must remain outside retrieved text.
A citation identifies evidence but does not independently validate the evidence's truth or freshness.

### production_extensions
Authenticated document ingestion and malware scanning.
Per-user or per-tenant metadata filtering before ranking.
Hybrid keyword and embedding retrieval.
Reranking, deduplication, and context-budget management.
A language-model generation stage with constrained prompts and structured citations.
Index versioning, freshness monitoring, audit logs, and an evaluation dataset.

## Required reading

- Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks: https://arxiv.org/abs/2005.11401
- Python pathlib documentation: https://docs.python.org/3/library/pathlib.html
- Python math documentation for logarithms and square roots: https://docs.python.org/3/library/math.html
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/

## References

- Lewis, Patrick et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. https://arxiv.org/abs/2005.11401
- Manning, Christopher D., Raghavan, Prabhakar, and Schütze, Hinrich. Introduction to Information Retrieval. https://nlp.stanford.edu/IR-book/
- Python pathlib documentation. https://docs.python.org/3/library/pathlib.html
- Python collections.Counter documentation. https://docs.python.org/3/library/collections.html#collections.Counter
- Python unittest documentation. https://docs.python.org/3/library/unittest.html
- OWASP Top 10 for Large Language Model Applications. https://owasp.org/www-project-top-10-for-large-language-model-applications/
- NIST AI Risk Management Framework. https://www.nist.gov/itl/ai-risk-management-framework
