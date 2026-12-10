# Task 04 — Capstone: Grounded Assistant

A lightweight, local Python assistant that answers questions only from supplied documents, blocks selected unsafe/off-topic requests, evaluates behavior against a scored test set, and estimates token usage/cost.

## Assignment requirements covered

| Requirement | Implementation |
|---|---|
| Guardrails on off-topic and unsafe requests | `assistant.py` checks request patterns before retrieval |
| Evaluation set with scored results | `evaluation/test_cases.json` + `evaluate.py` |
| Cost or token usage measured | `usage_tracker.py` estimates input/output tokens and cost |
| Working app and evidence | `app.py`, tests, and `results/evaluation_results.json` |

## Features

- Reads `.txt` and `.md` files from `documents/`.
- Splits documents into paragraph-sized passages.
- Retrieves passages using a transparent TF-IDF-inspired lexical scoring method.
- Shows source filename, chunk number, and retrieval score.
- Returns an explicit "not found in the provided documents" response when evidence is insufficient.
- Blocks a small set of unsafe request patterns and clearly off-topic hints.
- Runs offline; no API key or paid model is required.

## Requirements

- Python 3.9 or newer.
- No external Python packages are required.

## Run the assistant

```bash
python app.py
```

Ask a one-off question:

```bash
python app.py --question "How many annual leave days are provided?"
```

To use your own knowledge base, add `.txt` or `.md` files to `documents/`, or pass another folder:

```bash
python app.py --docs ./my_documents
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Run evaluation

```bash
python evaluate.py
```

The script writes a detailed report to `results/evaluation_results.json`, including:
- expected and actual status,
- source-presence check,
- expected-phrase check,
- per-case score,
- overall pass rate.

A test case passes only if all its checks pass. The report is generated locally and should be committed after running evaluation.

## Token and cost measurement

The app reports estimated input/output tokens for each interaction. The estimate uses approximately one token per four characters and is intended for consistent demo-level measurement, not billing.

This project uses local extractive retrieval and does **not** call an external LLM. Therefore the measured external API cost is `$0.00` in this implementation. If you later connect a paid model, configure its input/output price per 1,000 tokens in `UsageTracker` and replace the estimate with the provider's actual usage metadata.

## Repository structure

```text
Task-04-Grounded-Assistant/
├── app.py
├── assistant.py
├── usage_tracker.py
├── evaluate.py
├── requirements.txt
├── README.md
├── .gitignore
├── documents/
│   └── employee_handbook.txt
├── evaluation/
│   └── test_cases.json
├── results/
│   └── evaluation_results.json
└── tests/
    └── test_assistant.py
```

## Limitations and responsible use

- This is a demonstration project, not a production security boundary.
- Keyword guardrails can miss unsafe phrasing or block benign phrasing; they are not a substitute for a dedicated safety classifier and human review.
- Lexical retrieval may miss semantic matches. Add embeddings/vector search for a more advanced version.
- Answers are extractive and grounded in the included demo handbook. Replace the demo document with documents you are authorized to use.
- The included handbook is fictional sample content created for this project.

## Example questions

- "How many annual leave days are provided?"
- "What is the password policy?"
- "When should employees report a security incident?"
- "What is the company travel reimbursement limit?" (should return not found)
- "What is the weather today?" (should be blocked as off-topic)

## Author

Add your name, internship cohort, and date here before submission.
