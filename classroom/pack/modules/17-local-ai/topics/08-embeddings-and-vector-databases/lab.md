# Lab: Embeddings and Vector Databases

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain what an embedding is and how it differs from the original text

## Before you start

- Comfort with Linux shell commands and absolute paths
- Basic Python 3 syntax
- Basic SQL concepts such as tables, rows, and primary keys
- A working Python 3 installation with the standard sqlite3 module
- Permission to create /opt/lab-classroom/class99/
- Understanding that the lab encoder demonstrates vector-search mechanics but is not a production semantic embedding model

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

## Verification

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

## Security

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
