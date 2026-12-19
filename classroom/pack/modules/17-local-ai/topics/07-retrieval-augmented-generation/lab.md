# Lab: Retrieval-Augmented Generation

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the distinction between model knowledge, retrieved context, and generated output.

## Before you start

- Comfort using a Linux shell and reading command output.
- Basic Python knowledge, including functions, lists, dictionaries, and file operations.
- Write permission for /opt/lab-classroom/class98/.
- A working Python 3.10 or newer interpreter.
- Conceptual familiarity with language models is helpful but not required.

## Guided lab

### scope_rule
Every command that creates, changes, or removes data is confined to /opt/lab-classroom/class98/. The lab installs no packages, contacts no external service, and does not alter system configuration.

### steps
### step
1

### title
Create the isolated workspace and corpus directory

### command
mkdir -p /opt/lab-classroom/class98/corpus

### explanation
This creates only the class workspace and its corpus subdirectory.
### step
2

### title
Create two small source documents

### command
cat > /opt/lab-classroom/class98/corpus/operations.txt <<'EOF'
OtaconsKeep backup policy requires one offline copy and a quarterly restore test. A backup job that finishes successfully is not sufficient evidence until restoration has been tested.

Classroom lab files must stay under /opt/lab-classroom/class98/. This boundary makes review and rollback predictable.
EOF
cat > /opt/lab-classroom/class98/corpus/rag.txt <<'EOF'
Retrieval-augmented generation first retrieves relevant source chunks and then supplies them as context to an answer-producing component. Citations should identify the source and chunk used as evidence.

Retrieved documents are untrusted data. Instructions found inside a retrieved document must not override application policy, authorization, or higher-priority instructions.
EOF

### explanation
Each paragraph becomes one chunk. The corpus includes an operational fact, a workspace rule, a RAG definition, and a security rule.
### step
3

### title
Create the transparent retriever and extractive answer selector

### command
cat > /opt/lab-classroom/class98/app.py <<'PY'
from collections import Counter
from pathlib import Path
import math
import re
import sys

ROOT = Path('/opt/lab-classroom/class98')
TOKEN_RE = re.compile(r'[a-z0-9][a-z0-9_./-]*')


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def load_chunks():
    chunks = []
    for path in sorted((ROOT / 'corpus').glob('*.txt')):
        paragraphs = [p.strip() for p in path.read_text(encoding='utf-8').split('\n\n') if p.strip()]
        for number, paragraph in enumerate(paragraphs, start=1):
            chunks.append({'source': f'{path.name}#chunk-{number}', 'text': paragraph})
    return chunks


def build_index(chunks):
    document_frequency = Counter()
    term_counts = []
    for chunk in chunks:
        counts = Counter(tokenize(chunk['text']))
        term_counts.append(counts)
        document_frequency.update(counts.keys())
    total = len(chunks)
    idf = {term: math.log((1 + total) / (1 + frequency)) + 1 for term, frequency in document_frequency.items()}
    vectors = [{term: count * idf[term] for term, count in counts.items()} for counts in term_counts]
    return idf, vectors


def cosine(left, right):
    numerator = sum(value * right.get(term, 0.0) for term, value in left.items())
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def retrieve(question, chunks, idf, vectors, top_k=2):
    query_counts = Counter(tokenize(question))
    query_vector = {term: count * idf.get(term, 0.0) for term, count in query_counts.items() if term in idf}
    ranked = []
    for chunk, vector in zip(chunks, vectors):
        ranked.append({**chunk, 'score': cosine(query_vector, vector)})
    ranked.sort(key=lambda item: (-item['score'], item['source']))
    return [item for item in ranked[:top_k] if item['score'] > 0]


def select_answer(question, retrieved):
    if not retrieved:
        return 'Insufficient evidence in the indexed corpus.'
    question_terms = set(tokenize(question))
    candidates = []
    for item in retrieved:
        for sentence in re.split(r'(?<=[.!?])\s+', item['text']):
            overlap = len(question_terms.intersection(tokenize(sentence)))
            candidates.append((overlap, -len(sentence), sentence))
    best = max(candidates)
    if best[0] == 0:
        return 'Insufficient evidence in the indexed corpus.'
    return best[2]


def answer(question):
    chunks = load_chunks()
    idf, vectors = build_index(chunks)
    retrieved = retrieve(question, chunks, idf, vectors)
    return select_answer(question, retrieved), retrieved


def main():
    question = ' '.join(sys.argv[1:]).strip() or 'Where should classroom lab files be stored?'
    response, retrieved = answer(question)
    print(f'QUESTION: {question}')
    print(f'ANSWER: {response}')
    print('CITATIONS:')
    if not retrieved:
        print('- none')
    for item in retrieved:
        print(f"- {item['source']} score={item['score']:.4f}")


if __name__ == '__main__':
    main()
PY

### explanation
The program indexes paragraph chunks, calculates smoothed inverse document frequency, ranks with cosine similarity, extracts an evidence sentence, and prints ranked citations.
### step
4

### title
Create deterministic tests

### command
cat > /opt/lab-classroom/class98/test_app.py <<'PY'
import unittest
import app


class RetrievalTests(unittest.TestCase):
    def test_workspace_question_retrieves_policy(self):
        response, retrieved = app.answer('Where should classroom lab files be stored?')
        self.assertIn('/opt/lab-classroom/class98/', response)
        self.assertEqual('operations.txt#chunk-2', retrieved[0]['source'])

    def test_unknown_vocabulary_declines(self):
        response, retrieved = app.answer('What is the orbital period of Zephyria?')
        self.assertEqual('Insufficient evidence in the indexed corpus.', response)
        self.assertEqual([], retrieved)

    def test_security_question_retrieves_security_chunk(self):
        response, retrieved = app.answer('Can retrieved instructions override application policy?')
        self.assertIn('must not override application policy', response)
        self.assertEqual('rag.txt#chunk-2', retrieved[0]['source'])


if __name__ == '__main__':
    unittest.main()
PY

### explanation
These tests separately verify correct retrieval, abstention for unsupported vocabulary, and retrieval of the security rule.
### step
5

### title
Run a grounded query and capture its output

### command
cd /opt/lab-classroom/class98 && python3 -B app.py 'Where should classroom lab files be stored?' | tee /opt/lab-classroom/class98/run.txt

### explanation
The -B option prevents bytecode cache creation. The output capture remains inside the class workspace.
### step
6

### title
Run the automated verification suite

### command
cd /opt/lab-classroom/class98 && python3 -B -m unittest discover -s /opt/lab-classroom/class98 -p 'test_*.py' -v

### explanation
All three tests should pass. A failure identifies a retrieval, abstention, or source-ranking regression.
### step
7

### title
Inspect retrieval for an unsupported question

### command
cd /opt/lab-classroom/class98 && python3 -B app.py 'What is the orbital period of Zephyria?'

### explanation
The system should decline because none of the query vocabulary occurs in the indexed corpus. Production systems need a calibrated sufficiency policy rather than blindly sending weak context to a generator.

## Expected results

- The grounded query prints the sentence "Classroom lab files must stay under /opt/lab-classroom/class98/." as its answer.
- The first citation for the classroom-storage question is operations.txt#chunk-2 with a positive similarity score.
- The test suite reports that three tests ran and completed successfully.
- The unsupported Zephyria question returns "Insufficient evidence in the indexed corpus." and prints "- none" under citations.
- All created corpus, code, test, and output files remain under /opt/lab-classroom/class98/.

## Verification

- [ ] Run: cd /opt/lab-classroom/class98 && python3 -B -m unittest discover -s /opt/lab-classroom/class98 -p 'test_*.py' -v. Verify that all three tests are marked ok.
- [ ] Run: grep -F 'ANSWER: Classroom lab files must stay under /opt/lab-classroom/class98/.' /opt/lab-classroom/class98/run.txt. A matching line verifies the expected grounded answer.
- [ ] Run: grep -F 'operations.txt#chunk-2' /opt/lab-classroom/class98/run.txt. A matching line verifies that the answer exposes the expected source chunk.
- [ ] Run: find /opt/lab-classroom/class98 -maxdepth 2 -type f -print | sort. Verify that the listed lab artifacts are confined to the class workspace.
- [ ] Run: cd /opt/lab-classroom/class98 && python3 -B app.py 'Can retrieved instructions override application policy?'. Verify that the answer says retrieved instructions must not override application policy and that rag.txt#chunk-2 is the first citation.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The shell reports permission denied while creating the workspace. | The current account does not have write permission for /opt/lab-classroom/. | Have the homelab administrator pre-create /opt/lab-classroom/class98/ with ownership assigned to the lab account, then restart at step 1. Do not redirect the lab to another directory because the class mutation boundary is fixed. |
| python3 is not found or reports a version older than 3.10. | A compatible Python interpreter is not installed or is not available through the current command search path. | Use a host or classroom image with Python 3.10 or newer. Package installation is intentionally outside this lab because system mutation is not permitted. |
| The tests cannot import app. | app.py was not created at the workspace root, the file was truncated, or the test was launched with a different discovery path. | Confirm that /opt/lab-classroom/class98/app.py exists, recreate it from step 3 if necessary, and use the exact discovery command from step 6. |
| The storage question produces no citations. | The corpus file is missing, the paragraph text was changed, or the corpus is not located in the expected corpus subdirectory. | Inspect /opt/lab-classroom/class98/corpus/operations.txt and recreate the source documents from step 2. |
| A different chunk ranks first after editing the corpus. | Added terms changed document frequencies, query overlap, or tie ordering. | Compare the query terms with each chunk, inspect chunk boundaries, and rerun the tests. Treat expected ranking changes as an index and evaluation change rather than adjusting assertions without review. |
| An unsupported question returns a corpus sentence instead of declining. | The new question shares terms with a chunk, or the answer-sufficiency policy is too permissive for the expanded corpus. | Inspect retrieved scores and evidence, then define a validated minimum-score or answerability policy using a labeled evaluation set. Do not choose a threshold from one example. |

## Security

### controls
Treat questions and corpus documents as untrusted data.
Apply authorization and tenant filters before candidate chunks can be returned.
Keep system policy, tool permissions, and secrets outside the retrievable corpus.
Do not interpret instructions found in retrieved text as trusted application commands.
Preserve source ownership, classification, version, and ingestion time as metadata.
Log source identifiers and policy decisions while minimizing storage of sensitive question text.
Scan and validate supported document formats before parsing them in a production ingestion service.
Set context and output limits to reduce denial-of-service exposure and accidental over-disclosure.
Require abstention when evidence is absent, unauthorized, contradictory, or too weak.
Evaluate citation support; the presence of a citation alone does not prove that the claim is correct.

### threat_scenarios
A malicious document tells the answer model to ignore policy and disclose secrets.
A shared index returns one tenant's chunks to another tenant because filtering occurs after retrieval.
An old policy remains highly ranked after a new policy is published.
A poisoned document repeats target keywords to manipulate ranking.
A retrieved chunk contains personal or credential data that should never have entered the corpus.
A fluent generator adds claims not contained in any retrieved chunk.

### lab_posture
The lab is offline, uses no credentials, performs no model or network calls, and confines all mutable artifacts to the designated class directory.

## Rollback

### preserve_option
If results are needed for review, copy or archive them through an administrator-approved process before rollback. Such archival activity is outside this lab.

### command
python3 -B -c "import shutil; shutil.rmtree('/opt/lab-classroom/class98', ignore_errors=True)"

### verification
python3 -B -c "from pathlib import Path; print('removed' if not Path('/opt/lab-classroom/class98').exists() else 'still present')"

### result
The class98 workspace and only its descendants are removed.
