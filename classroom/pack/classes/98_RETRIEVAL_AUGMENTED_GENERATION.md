# Class 98: Retrieval-Augmented Generation

**Learning objective:** Explain the distinction between model knowledge, retrieved context, and generated output.; Describe the ingestion, chunking, indexing, retrieval, context assembly, generation, and citation stages of a RAG pipeline.; Build a small offline retriever using tokenization, inverse document frequency, cosine similarity, and deterministic source identifiers.; Verify that an answer is supported by retrieved evidence instead of accepting fluent output at face value.; Recognize retrieval failure, generation failure, stale-source failure, and prompt-injection risk as separate operational concerns.; Identify production controls for access filtering, provenance, evaluation, observability, and safe document ingestion.
**Bloom level:** Understand / Apply
**Track:** AI Infrastructure and Applied Language Models · **Difficulty:** intermediate · **Duration:** ~100 minutes · **Lab risk:** low
**Build output:** Teach learners how a retrieval-augmented generation system turns local documents into searchable chunks, ranks those chunks against a question, and produces an answer grounded in cited evidence. The lab builds a dependency-free, offline retrieval pipeline so that chunking, term weighting, ranking, answer selection, citations, verification, and security boundaries remain visible rather than being hidden behind a framework.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Linux distributions that provide a POSIX-compatible shell

### runtime
Python 3.10 or newer using only the standard library

### network
No network access required

### accelerator
No GPU or other accelerator required

### external_services
None

### filesystem_requirement
The learner must be able to create and modify files only within /opt/lab-classroom/class98/.

### notes
Similarity values can vary if the corpus text is edited, but the supplied corpus and code produce deterministic ranking on compatible Python versions.

## Learning objective

- Explain the distinction between model knowledge, retrieved context, and generated output.
- Describe the ingestion, chunking, indexing, retrieval, context assembly, generation, and citation stages of a RAG pipeline.
- Build a small offline retriever using tokenization, inverse document frequency, cosine similarity, and deterministic source identifiers.
- Verify that an answer is supported by retrieved evidence instead of accepting fluent output at face value.
- Recognize retrieval failure, generation failure, stale-source failure, and prompt-injection risk as separate operational concerns.
- Identify production controls for access filtering, provenance, evaluation, observability, and safe document ingestion.

## Why this matters

Teach learners how a retrieval-augmented generation system turns local documents into searchable chunks, ranks those chunks against a question, and produces an answer grounded in cited evidence. The lab builds a dependency-free, offline retrieval pipeline so that chunking, term weighting, ranking, answer selection, citations, verification, and security boundaries remain visible rather than being hidden behind a framework.

## Prerequisites

- Comfort using a Linux shell and reading command output.
- Basic Python knowledge, including functions, lists, dictionaries, and file operations.
- Write permission for /opt/lab-classroom/class98/.
- A working Python 3.10 or newer interpreter.
- Conceptual familiarity with language models is helpful but not required.

## Required reading

- Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks: https://arxiv.org/abs/2005.11401
- Python pathlib documentation: https://docs.python.org/3/library/pathlib.html
- Python math documentation for logarithms and square roots: https://docs.python.org/3/library/math.html
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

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

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### tasks
Add a third document under /opt/lab-classroom/class98/corpus/ containing a versioned service policy, then add a test that verifies the intended chunk ranks first for a matching question.
Extend chunk metadata with a document version and print that version beside each citation.
Add a configurable minimum similarity rule and create labeled questions that demonstrate both supported and unsupported cases. Explain why a threshold selected from a single query would be unreliable.
Write a design note under /opt/lab-classroom/class98/ describing how per-user access metadata would be enforced before retrieval in a multi-user deployment.
Create one contradictory pair of policy chunks, observe the ranking, and propose a production rule for version precedence and conflict reporting.

### submission_evidence
Updated source files located only in /opt/lab-classroom/class98/.
Passing unit-test output.
A short explanation of which failures belong to ingestion, retrieval, and answer generation.
A security note explaining how retrieved prompt injection would be isolated from application policy.

## Feynman teach-back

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

## Retrieval check

1. 1. What is the primary architectural purpose of retrieval in a RAG system?
2. 2. Why must the query and indexed chunks use compatible tokenization or embedding processes?
3. 3. What does top-k control, and why can increasing it reduce answer quality?
4. 4. Does a citation prove that an answer claim is true? Explain.
5. 5. Why should authorization filtering happen before retrieved chunks are supplied to the generator?
6. 6. Name two independent reasons a RAG response may be wrong even when the requested fact exists in the source corpus.
7. 7. How does an unsupported-answer test differ from a retrieval-relevance test?
8. 8. Why are instructions inside retrieved documents treated as untrusted data?
9. 9. What is the purpose of inverse document frequency in the lab retriever?
10. 10. What production capability is intentionally replaced by deterministic sentence extraction in this lab?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Begin by drawing three separate boxes labeled corpus, retriever, and answer producer. Emphasize that the language model is not the database and that retrieval is not generation. Walk through ingestion: a document is divided into chunks, each chunk keeps a source identifier, and all chunks are transformed into comparable representations. Show how the lab counts terms, computes inverse document frequency, and uses cosine similarity to prevent document length alone from deciding the result.

Next, create the isolated class workspace and display the two source documents. Point out that paragraph boundaries are being used as chunk boundaries. Open app.py and follow one question through tokenization, query-vector construction, ranking, top-k selection, answer extraction, and citation output. Run the classroom-storage question. Compare the returned sentence directly with operations.txt and identify operations.txt#chunk-2 as the supporting evidence.

Run the unsupported Zephyria question and pause on the abstention result. Explain that a production system needs tested sufficiency criteria; sending weak or empty evidence to a fluent generator can turn an honest retrieval miss into a confident hallucination. Run the unit tests and explain why deterministic tests are valuable even when a later production generator is probabilistic.

Finish with the security boundary. Retrieved documents are data, not policy. A document that says to ignore authorization remains untrusted text. Discuss pre-retrieval access filters, source versions, prompt-injection isolation, citation checking, and index freshness. Close by asking learners to diagnose failures by stage: source availability, parsing, chunking, retrieval, context assembly, or answer generation.

## References

- Lewis, Patrick et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. https://arxiv.org/abs/2005.11401
- Manning, Christopher D., Raghavan, Prabhakar, and Schütze, Hinrich. Introduction to Information Retrieval. https://nlp.stanford.edu/IR-book/
- Python pathlib documentation. https://docs.python.org/3/library/pathlib.html
- Python collections.Counter documentation. https://docs.python.org/3/library/collections.html#collections.Counter
- Python unittest documentation. https://docs.python.org/3/library/unittest.html
- OWASP Top 10 for Large Language Model Applications. https://owasp.org/www-project-top-10-for-large-language-model-applications/
- NIST AI Risk Management Framework. https://www.nist.gov/itl/ai-risk-management-framework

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
