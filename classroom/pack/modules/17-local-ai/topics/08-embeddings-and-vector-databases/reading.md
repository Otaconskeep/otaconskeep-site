# Reading: Embeddings and Vector Databases

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain what an embedding is and how it differs from the original text

## Vocabulary

| Term | Meaning |
|---|---|
| Embedding | A numerical vector produced from an input such as text, an image, or audio. Inputs judged similar by the encoder are intended to occupy nearby regions of vector space. |
| Dimension | One coordinate in a vector. An embedding model has a fixed output dimension, and vectors compared in one index must have compatible dimensions. |
| Embedding model | The encoder and preprocessing contract that maps an input into a vector. Its identity, version, tokenizer, normalization, and output dimension are operational metadata. |
| Normalization | Scaling a vector to a standard magnitude, commonly unit length. Unit normalization makes the dot product equivalent to cosine similarity. |
| Cosine similarity | A measure of the angle between two vectors, calculated as their dot product divided by the product of their magnitudes. |
| Vector database | A data system designed to store vectors and associated records and to retrieve nearby vectors using exact or approximate similarity search. |
| Nearest neighbor | A stored vector selected because it is closest to a query vector under a configured distance or similarity function. |
| Exact search | A search that compares the query with every candidate vector. It is simple and gives exact results but scales linearly with the number of vectors. |
| Approximate nearest neighbor | An indexed search method that trades some recall or exactness for lower latency and reduced search work. |
| Metadata filtering | Restricting vector-search candidates using attributes such as tenant, document type, owner, date, or authorization scope. |
| Chunking | Splitting a larger document into smaller independently embedded units so retrieval can identify relevant passages. |
| Recall | In retrieval evaluation, the fraction of relevant items that the search system successfully returns. |
| Model drift | A change in vectors or retrieval behavior caused by replacing an encoder, changing preprocessing, or modifying source data. |
| RAG | Retrieval-augmented generation, a pattern in which retrieved context is supplied to a generative model to help produce an answer. |

## Instruction

An embedding is a fixed-length numerical representation of an input. A useful text embedding model attempts to place text with related meaning near other related text, even when the wording is not identical. The vector is not the document itself, and an individual coordinate usually has no simple human-readable interpretation. A complete retrieval system therefore retains the source text or a reference to it, the vector, metadata, and the exact encoder contract used to create that vector.

Vector comparison requires consistency. A query encoded with a different model, dimension, tokenizer, or normalization policy is generally not comparable to vectors already in an index. Production systems should record a model identifier and preprocessing version and should reject incompatible queries rather than silently returning misleading results. Replacing a model normally requires re-embedding the corpus into a new collection or versioned index. A safe migration builds and evaluates the new index before switching readers.

Cosine similarity measures vector direction rather than raw magnitude. For vectors a and b, cosine similarity is dot(a,b)/(norm(a)*norm(b)). If vectors are normalized to length one, the formula reduces to a dot product. Euclidean distance and inner product are also common, but the index configuration and query logic must agree on the metric. A number that looks larger is not automatically better unless the metric's direction and range are understood.

The simplest vector search compares a query vector against every stored vector and sorts the scores. This exact brute-force approach is transparent and appropriate for a small lab, but its work grows with the number of records. Specialized vector databases use approximate nearest-neighbor structures such as graph- or partition-based indexes to reduce search work. Approximation introduces tuning choices involving memory, build time, query latency, and recall. Those tradeoffs must be measured against a representative dataset; this lesson does not claim a benchmark.

Chunking is as important as model choice. Embedding an entire long manual may blur several unrelated topics into one vector, while extremely small chunks may lose context. Useful chunks normally carry metadata such as source document, section, tenant, owner, and revision. Retrieval should apply authorization and tenant filtering before content is exposed. A high similarity score is relevance evidence, not an authorization decision and not proof that a passage is true.

The lab uses signed token hashing to create deterministic normalized vectors. Exact token overlap tends to produce similarity, allowing students to inspect dimensions, storage, and ranking without downloading a model. It is not a semantic language model: synonyms are not guaranteed to be close, hash collisions can occur, and the vectors should not be used to evaluate production retrieval quality. The implementation stores vectors as JSON inside SQLite and scans every row. Real systems commonly use native vector types, vector indexes, batching, and carefully versioned ingestion pipelines.

A retrieval pipeline typically performs source ingestion, validation, chunking, embedding, persistence, and indexing. At query time it validates the request, applies scope and authorization constraints, embeds the query with the matching model, retrieves candidates, optionally reranks them, and returns source references. In RAG, the retrieved passages become untrusted context for a generator. They can contain stale facts or hostile instructions, so the application must preserve source boundaries, enforce policy outside the model, and make citations available for review.

## Architecture

### components
### name
Corpus

### role
A local JSON file containing document identifiers, text, and topic metadata.
### name
Deterministic encoder

### role
Tokenizes text, hashes each token into one of 256 dimensions, applies a deterministic sign, and normalizes the resulting vector.
### name
SQLite vector store

### role
Stores document text, metadata, serialized vectors, and the embedding model contract.
### name
Exact retriever

### role
Encodes a query, reads every stored vector, calculates dot-product similarity between normalized vectors, and ranks the results.
### name
Verification routine

### role
Checks document count, vector dimension, vector norm, model metadata, and expected ranking for a controlled query.

### data_flow
corpus.json -> validation and tokenization
tokens -> deterministic 256-dimensional encoder
normalized vectors plus source records -> vectors.sqlite3
query text -> the same encoder contract
query vector plus stored vectors -> exact similarity scoring
ranked records -> terminal output with identifiers, topics, scores, and text

### storage_boundary
/opt/lab-classroom/class99/

### production_contrast
The lab performs an exact scan and stores vectors as JSON for clarity. A production design may use a native vector column and approximate index, but it must still version the encoder, enforce metadata authorization, evaluate retrieval quality, and retain source provenance.

## Required reading

- Python sqlite3 documentation: https://docs.python.org/3/library/sqlite3.html
- Python hashlib documentation: https://docs.python.org/3/library/hashlib.html
- SQLite documentation on database files and transactions: https://www.sqlite.org/docs.html
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework

## References

- Python sqlite3 module: https://docs.python.org/3/library/sqlite3.html
- Python hashlib module: https://docs.python.org/3/library/hashlib.html
- Python math module: https://docs.python.org/3/library/math.html
- SQLite documentation: https://www.sqlite.org/docs.html
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- PostgreSQL pgvector project documentation: https://github.com/pgvector/pgvector
- FAISS documentation: https://faiss.ai/
