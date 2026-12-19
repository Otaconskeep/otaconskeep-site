# Class 99: Embeddings and Vector Databases

**Learning objective:** Explain what an embedding is and how it differs from the original text; Describe dimensions, normalization, cosine similarity, and nearest-neighbor retrieval; Build a deterministic local embedding pipeline; Store documents, embeddings, and model metadata in SQLite; Retrieve documents by comparing a query vector with stored vectors; Explain why embedding-model identity and preprocessing must remain consistent; Identify privacy, authorization, poisoning, and lifecycle risks in vector-search systems; Distinguish exact brute-force search from approximate nearest-neighbor indexing
**Bloom level:** Understand / Apply
**Track:** AI Infrastructure and Data Systems · **Difficulty:** intermediate · **Duration:** ~110 minutes · **Lab risk:** low
**Build output:** Teach how unstructured content is converted into numerical vectors, stored with metadata, compared with a similarity function, and retrieved through a small local vector-search pipeline. The lab uses deterministic token hashing and SQLite so students can inspect every stage without sending data to an external model or installing a database service.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux distributions providing a POSIX-compatible shell and Python 3

### runtime
Python 3.9 or newer recommended

### python_modules
argparse
hashlib
json
math
pathlib
re
sqlite3

### external_services
None

### network_required
False

### database
SQLite through Python's standard sqlite3 module

### cpu_architecture
Architecture-independent where a compatible Python runtime is available

### storage
A small amount of free space beneath /opt/lab-classroom/class99/

### limitations
The encoder is a teaching implementation and not a semantic embedding model.
Vectors are serialized as JSON rather than stored in a native vector column.
Search is an exact full scan and does not demonstrate approximate indexing.
The lesson does not provide or imply production performance benchmarks.
The account running the lab must already be able to create the fixed lab path.

## Learning objective

- Explain what an embedding is and how it differs from the original text
- Describe dimensions, normalization, cosine similarity, and nearest-neighbor retrieval
- Build a deterministic local embedding pipeline
- Store documents, embeddings, and model metadata in SQLite
- Retrieve documents by comparing a query vector with stored vectors
- Explain why embedding-model identity and preprocessing must remain consistent
- Identify privacy, authorization, poisoning, and lifecycle risks in vector-search systems
- Distinguish exact brute-force search from approximate nearest-neighbor indexing

## Why this matters

Teach how unstructured content is converted into numerical vectors, stored with metadata, compared with a similarity function, and retrieved through a small local vector-search pipeline. The lab uses deterministic token hashing and SQLite so students can inspect every stage without sending data to an external model or installing a database service.

## Prerequisites

- Comfort with Linux shell commands and absolute paths
- Basic Python 3 syntax
- Basic SQL concepts such as tables, rows, and primary keys
- A working Python 3 installation with the standard sqlite3 module
- Permission to create /opt/lab-classroom/class99/
- Understanding that the lab encoder demonstrates vector-search mechanics but is not a production semantic embedding model

## Required reading

- Python sqlite3 documentation: https://docs.python.org/3/library/sqlite3.html
- Python hashlib documentation: https://docs.python.org/3/library/hashlib.html
- SQLite documentation on database files and transactions: https://www.sqlite.org/docs.html
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Add a non-sensitive fifth document to corpus.json, rebuild the database, and record two queries that should retrieve it.
Extend the metadata table with a preprocessing_version value and make query execution reject a mismatched version.
Add a source field to each corpus record and return it with search results while preserving all writes inside the lab directory.
Implement a topic filter that excludes nonmatching rows before similarity scoring, then explain how this differs from authorization.
Write a short migration plan for changing from a 256-dimensional encoder to a different model without mixing incompatible vectors.
Design an evaluation set containing queries, expected relevant document identifiers, and explicit failure cases. Do not invent performance numbers; describe how recall would be measured after the evaluation is run.

## Feynman teach-back

### prompt
Explain the system to a teammate without using the phrase artificial intelligence.

### model_explanation
The encoder turns each document into a fixed-length list of numbers by applying the same deterministic recipe. The database stores that list beside the document and records which recipe created it. A query is converted with the identical recipe. The retriever compares the query list with every stored list and ranks documents whose vectors point in a similar direction. In this lab, shared words drive that similarity. A real semantic encoder is more sophisticated, but the storage and retrieval contract remains similar. The score only estimates relevance; it does not grant access, prove truth, or replace a source citation.

### self_check_questions
Why must stored documents and queries use the same encoder contract?
Why can normalized vectors use a dot product for cosine similarity?
Why is a high similarity score not an authorization decision?
What must be rebuilt when the embedding model changes?
Why does this lab fail to reliably connect synonyms?

## Retrieval check

1. 1. What information must remain compatible between stored document vectors and a query vector?
2. 2. Why does the lab normalize vectors before comparing them?
3. 3. What is the main scaling limitation of the lab's exact search?
4. 4. Why is the lab encoder not a production semantic embedding model?
5. 5. What should happen to existing vectors when the embedding model or preprocessing contract changes incompatibly?
6. 6. Why must authorization filtering not be replaced by vector similarity?
7. 7. What is chunking, and why can chunk size affect retrieval quality?
8. 8. Name two types of metadata that improve governance or retrieval control.
9. 9. What security risk arises when retrieved text is passed to a generative model?
10. 10. What does an approximate nearest-neighbor index trade for reduced search work?

## Guided lab

### name
Build and Inspect a Local Vector Search Pipeline

### mutation_scope
/opt/lab-classroom/class99/

### safety_precheck
The setup intentionally refuses to start if /opt/lab-classroom/class99/ already exists. This prevents accidental replacement of an earlier lab or unrelated data. Resolve any existing directory manually before proceeding.

### steps
### step
1

### title
Create an isolated lab directory and corpus

### command
LAB=/opt/lab-classroom/class99
if [ -e "$LAB" ]; then
  printf '%s\n' "Refusing to overwrite existing path: $LAB" >&2
  exit 1
fi
mkdir -p "$LAB"
cat > "$LAB/corpus.json" <<'JSON'
[
  {"id":"doc-backup","topic":"backup","text":"backup snapshots restore recovery retention data"},
  {"id":"doc-dns","topic":"networking","text":"dns resolver names records cache network"},
  {"id":"doc-container","topic":"containers","text":"containers images runtime orchestration registry"},
  {"id":"doc-monitoring","topic":"observability","text":"metrics logs alerts dashboards monitoring"}
]
JSON
### step
2

### title
Create the deterministic embedding and vector-store program

### command
cat > /opt/lab-classroom/class99/vector_lab.py <<'PY'
#!/usr/bin/env python3
import argparse
import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path('/opt/lab-classroom/class99')
CORPUS = ROOT / 'corpus.json'
DATABASE = ROOT / 'vectors.sqlite3'
DIMENSIONS = 256
MODEL_ID = 'signed-token-hash-v1-d256'
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_PATTERN.findall(text.lower())


def embed(text):
    vector = [0.0] * DIMENSIONS
    for token in tokenize(text):
        digest = hashlib.sha256(token.encode('utf-8')).digest()
        index = int.from_bytes(digest[:4], 'big') % DIMENSIONS
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    magnitude = math.sqrt(sum(value * value for value in vector))
    if magnitude == 0.0:
        return vector
    return [value / magnitude for value in vector]


def connect():
    return sqlite3.connect(DATABASE)


def build():
    documents = json.loads(CORPUS.read_text(encoding='utf-8'))
    required = {'id', 'topic', 'text'}
    seen = set()
    for document in documents:
        if set(document) != required:
            raise ValueError('Each corpus record must contain exactly id, topic, and text')
        if not all(isinstance(document[key], str) and document[key] for key in required):
            raise ValueError('Corpus fields must be non-empty strings')
        if document['id'] in seen:
            raise ValueError('Document identifiers must be unique')
        seen.add(document['id'])

    with connect() as connection:
        connection.execute('DROP TABLE IF EXISTS documents')
        connection.execute('DROP TABLE IF EXISTS metadata')
        connection.execute('CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
        connection.execute('CREATE TABLE documents (id TEXT PRIMARY KEY, topic TEXT NOT NULL, content TEXT NOT NULL, embedding TEXT NOT NULL)')
        connection.executemany(
            'INSERT INTO metadata(key, value) VALUES (?, ?)',
            [('model_id', MODEL_ID), ('dimensions', str(DIMENSIONS)), ('metric', 'cosine-via-normalized-dot-product')]
        )
        for document in documents:
            vector = embed(document['text'])
            connection.execute(
                'INSERT INTO documents(id, topic, content, embedding) VALUES (?, ?, ?, ?)',
                (document['id'], document['topic'], document['text'], json.dumps(vector, separators=(',', ':')))
            )
    print(f'Built {DATABASE} with {len(documents)} documents using {MODEL_ID}')


def query(text, limit):
    query_vector = embed(text)
    if not any(query_vector):
        raise ValueError('Query must contain at least one alphanumeric token')
    with connect() as connection:
        metadata = dict(connection.execute('SELECT key, value FROM metadata'))
        if metadata.get('model_id') != MODEL_ID or metadata.get('dimensions') != str(DIMENSIONS):
            raise RuntimeError('Stored embedding contract does not match the query encoder')
        rows = connection.execute('SELECT id, topic, content, embedding FROM documents').fetchall()
    scored = []
    for identifier, topic, content, encoded_vector in rows:
        vector = json.loads(encoded_vector)
        if len(vector) != DIMENSIONS:
            raise RuntimeError(f'Invalid vector dimension for {identifier}')
        score = sum(left * right for left, right in zip(query_vector, vector))
        scored.append((score, identifier, topic, content))
    scored.sort(key=lambda item: (-item[0], item[1]))
    for rank, (score, identifier, topic, content) in enumerate(scored[:limit], start=1):
        print(f'{rank}\t{identifier}\t{topic}\t{score:.6f}\t{content}')


def verify():
    with connect() as connection:
        metadata = dict(connection.execute('SELECT key, value FROM metadata'))
        rows = connection.execute('SELECT id, embedding FROM documents ORDER BY id').fetchall()
    assert metadata['model_id'] == MODEL_ID
    assert metadata['dimensions'] == str(DIMENSIONS)
    assert metadata['metric'] == 'cosine-via-normalized-dot-product'
    assert len(rows) == 4
    for identifier, encoded_vector in rows:
        vector = json.loads(encoded_vector)
        assert len(vector) == DIMENSIONS, identifier
        norm = math.sqrt(sum(value * value for value in vector))
        assert abs(norm - 1.0) < 1e-12, (identifier, norm)
    query_vector = embed('restore backup recovery')
    ranked = []
    for identifier, encoded_vector in rows:
        vector = json.loads(encoded_vector)
        ranked.append((sum(a * b for a, b in zip(query_vector, vector)), identifier))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    assert ranked[0][1] == 'doc-backup', ranked
    print('PASS: metadata, row count, dimensions, normalization, and controlled ranking are valid')


def main():
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--build', action='store_true')
    action.add_argument('--query')
    action.add_argument('--verify', action='store_true')
    parser.add_argument('--limit', type=int, default=3)
    arguments = parser.parse_args()
    if arguments.limit < 1:
        parser.error('--limit must be at least 1')
    if arguments.build:
        build()
    elif arguments.query is not None:
        query(arguments.query, arguments.limit)
    else:
        verify()


if __name__ == '__main__':
    main()
PY
### step
3

### title
Build the local vector store

### command
python3 /opt/lab-classroom/class99/vector_lab.py --build
### step
4

### title
Query for backup and recovery content

### command
python3 /opt/lab-classroom/class99/vector_lab.py --query 'restore backup recovery' --limit 3
### step
5

### title
Inspect model metadata without changing the database

### command
python3 - <<'PY'
import sqlite3
from pathlib import Path
p = Path('/opt/lab-classroom/class99/vectors.sqlite3')
with sqlite3.connect(p) as connection:
    for key, value in connection.execute('SELECT key, value FROM metadata ORDER BY key'):
        print(f'{key}={value}')
PY
### step
6

### title
Run automated verification

### command
python3 /opt/lab-classroom/class99/vector_lab.py --verify
### step
7

### title
Compare a different query

### command
python3 /opt/lab-classroom/class99/vector_lab.py --query 'dns resolver cache' --limit 2

### observations
The database stores the model identifier, vector dimension, and metric alongside the records.
The backup query ranks doc-backup first because it shares controlled tokens with that document.
Every non-empty document vector is normalized to approximately unit length.
The DNS query should rank doc-dns first under the controlled corpus.
The program scans every document, so it demonstrates exact search rather than an approximate vector index.
Changing the encoder or dimension without rebuilding would invalidate the comparison contract.

## Expected results

- The build command reports that four documents were written to /opt/lab-classroom/class99/vectors.sqlite3.
- The query for restore, backup, and recovery ranks doc-backup first.
- The metadata inspection reports dimensions=256, metric=cosine-via-normalized-dot-product, and model_id=signed-token-hash-v1-d256.
- The automated verification prints PASS and exits successfully.
- The DNS query ranks doc-dns first.
- All files created by the lesson remain beneath /opt/lab-classroom/class99/.

## Verification checkpoints

- [ ] Run: python3 /opt/lab-classroom/class99/vector_lab.py --verify
- [ ] Confirm that the verification output begins with PASS and that the process exits with status zero.
- [ ] Run: python3 /opt/lab-classroom/class99/vector_lab.py --query 'restore backup recovery' --limit 1
- [ ] Confirm that the only result has identifier doc-backup.
- [ ] Run: python3 -c "import json,sqlite3; p='/opt/lab-classroom/class99/vectors.sqlite3'; c=sqlite3.connect(p); rows=c.execute('select embedding from documents').fetchall(); assert len(rows)==4; assert all(len(json.loads(r[0]))==256 for r in rows); print('PASS: four 256-dimensional vectors')"
- [ ] Run: find /opt/lab-classroom/class99 -maxdepth 1 -type f -printf '%f\n' | sort
- [ ] Confirm that corpus.json, vector_lab.py, and vectors.sqlite3 are present.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The setup refuses to overwrite /opt/lab-classroom/class99/. | A previous lab directory or another file already exists at the controlled path. | Inspect the existing path and preserve any data that matters. Use the documented rollback only when you have verified that the path contains disposable Class 99 lab data, then repeat the setup. |
| mkdir reports permission denied. | The current account does not have permission to create the class directory beneath /opt/lab-classroom/. | Use a classroom host where the lab parent is pre-provisioned as writable for the student. Do not redirect the exercise to another path because the lesson mutation boundary is fixed. |
| Python reports that the sqlite3 module is unavailable. | The Python installation was built or packaged without standard SQLite support. | Use a compatible Python 3 installation that includes the standard sqlite3 module. Do not install or modify system packages as part of this lab. |
| The query fails because the documents table does not exist. | The query was run before the build step, or the database was incomplete. | Run vector_lab.py with --build and then repeat the query. |
| Verification reports an invalid vector dimension or model mismatch. | The script, metadata, or database was modified after the build. | Review the changes. If the lab data is disposable, perform the controlled rollback and rebuild the lesson from the supplied commands. |
| A natural-language synonym query produces weak results. | The lab encoder uses token hashing and mainly captures token overlap rather than semantic meaning. | Treat this as an expected limitation. A production experiment should use a documented embedding model and a separately versioned index, not reinterpret the lab scores as semantic quality. |
| The top result changes after editing corpus.json. | The database still contains vectors from the earlier corpus, or the edited tokens changed similarity. | Run the build step again to recreate the database from the current corpus, then rerun verification and inspect the changed ranking. |

## Security considerations

### principles
Embeddings can disclose attributes of their source data and must be protected according to the sensitivity of the source.
Similarity is not authorization. Enforce tenant, user, document, and classification controls before returning source content.
Store model identity, preprocessing version, dimensions, and metric so incompatible queries can be rejected.
Treat ingested documents and retrieved passages as untrusted data. In a RAG system they may contain prompt-injection instructions or misleading statements.
Validate document size, field types, identifiers, and metadata before embedding or indexing.
Preserve provenance so a retrieved chunk can be traced to its source, revision, and owner.
Use encryption, access logging, retention rules, and backups appropriate to the source data when deploying a persistent service.
Separate tenants through enforced filters or separate collections where the threat model requires stronger isolation.
Evaluate index poisoning risks: an attacker who can add or alter documents may manipulate which records are retrieved.
Do not assume deleting source text automatically removes all derived vectors, caches, replicas, or backups; design a deletion workflow covering each copy.

### lab_controls
The corpus is synthetic and contains no secrets or personal information.
No network access or external embedding service is used.
The program uses parameterized SQL for inserted values.
The setup refuses to overwrite an existing lab path.
All intended writes are confined to /opt/lab-classroom/class99/.
The rollback validates the exact path and rejects a symbolic-link target before recursive deletion.

## Rollback

### scope
Delete only the disposable Class 99 lab directory after verifying its exact identity and contents.

### preconditions
Confirm that /opt/lab-classroom/class99/ contains only disposable files created by this lesson.
Preserve any intentionally modified corpus or results before rollback.
Confirm that the path is not a symbolic link.

### command
python3 - <<'PY'
from pathlib import Path
import shutil
path = Path('/opt/lab-classroom/class99')
expected = Path('/opt/lab-classroom/class99')
if path != expected:
    raise SystemExit('Refusing deletion: unexpected path')
if path.is_symlink():
    raise SystemExit('Refusing deletion: lab path is a symbolic link')
if path.exists():
    shutil.rmtree(path)
print('Rollback complete')
PY

### postcheck
Run: test ! -e /opt/lab-classroom/class99 && printf '%s\n' 'PASS: class99 path is absent'

### recovery_note
Rollback is destructive. Recovery requires restoring a separately created backup or repeating the lab setup.

## Video narration notes

Welcome to Class 99, Embeddings and Vector Databases. In this lesson we will build a transparent retrieval pipeline entirely inside the Class 99 lab directory. We begin with four synthetic documents. Each document has an identifier, a topic, and a short text body. Our encoder tokenizes that text, hashes each token into one of 256 coordinates, assigns a deterministic sign, and normalizes the vector to unit length.

This encoder is intentionally simple. It helps us inspect the mechanics of vector storage and comparison, but it is not a semantic language model. Shared tokens tend to create similar vectors, while synonyms may remain unrelated. That limitation is important because a working query command is not proof of production retrieval quality.

The build operation validates the corpus and creates a SQLite database. It stores the content, metadata, serialized vectors, model identifier, dimensions, and comparison metric. Recording the model contract prevents a query encoder from silently comparing incompatible vectors. If a production model changes, the normal response is to build a new versioned index and re-embed the source data.

At query time, the program embeds the query with the same encoder, scans each stored vector, and calculates a dot product. Because both sides are normalized, this dot product acts as cosine similarity. The results are sorted from highest to lowest score. The backup query should rank the backup document first, and the DNS query should rank the DNS document first.

The automated verification goes beyond checking whether a file exists. It validates the stored model metadata, confirms that there are four records, checks that every vector has 256 dimensions, verifies unit-length normalization, and confirms the controlled backup ranking. This is a small example of the invariants a production ingestion pipeline should monitor.

Finally, remember that relevance is not authorization. A vector result can be close to a query and still be forbidden to the user. Embeddings may also reveal sensitive properties of their source material. Apply access controls, tenant isolation, provenance, retention rules, and deletion workflows to both vectors and source content. If retrieved passages are passed to a generative model, treat them as untrusted input and preserve citations for human review.

## References

- Python sqlite3 module: https://docs.python.org/3/library/sqlite3.html
- Python hashlib module: https://docs.python.org/3/library/hashlib.html
- Python math module: https://docs.python.org/3/library/math.html
- SQLite documentation: https://www.sqlite.org/docs.html
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- PostgreSQL pgvector project documentation: https://github.com/pgvector/pgvector
- FAISS documentation: https://faiss.ai/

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
