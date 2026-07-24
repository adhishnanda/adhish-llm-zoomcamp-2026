# Module 04 – Evaluation

This module moves from *building* RAG and agentic systems to **evaluating** them. It covers offline evaluation of both search (retrieval) quality and generation quality, using ground-truth questions generated from the FAQ dataset and an LLM-as-a-judge to score answers and agent trajectories.

## Topics Covered

- Ground Truth Generation (LLM-generated questions from FAQ records)
- Search Evaluation: Hit Rate (Recall@K) and Mean Reciprocal Rank (MRR)
- Text Search vs. Vector Search vs. Hybrid Search (Reciprocal Rank Fusion)
- Search Parameter / Boost Tuning
- RAG Answer Generation (A -> Q -> A' offline evaluation setup)
- LLM-as-a-Judge for answer quality (structured output scoring)
- Agent Evaluation: judging both the final answer and the tool-call trajectory
- Token Usage and Cost Tracking for LLM calls

## Contents

### `evaluation.ipynb` – Search Evaluation Fundamentals

- Generates ground-truth questions per FAQ record using structured LLM output (`Questions` pydantic model)
- Implements Hit Rate and MRR from scratch
- Compares boost configurations for MinSearch-based text retrieval

### `Homework04.ipynb` – Homework: Search & Hybrid Retrieval

Uses the [`gitsource`](https://pypi.org/project/gitsource/) library to pull and chunk course lesson markdown from GitHub, then generates ground-truth questions from a sample of pages.

- **Q1** – Generate questions for the first 3 lesson pages and measure average input token usage per LLM call
- **Q2** – First-result relevance check with text search (MinSearch `Index`)
- Builds a vector index (MinSearch `VectorSearch`) over the same chunks using the local ONNX embedder
- Builds a hybrid search combining text and vector results via Reciprocal Rank Fusion (RRF), reusing the RRF approach from Module 02
- **Q4** – Evaluates text search using Hit Rate
- **Q5** – Evaluates vector search using MRR
- **Q6** – Tunes hybrid search by sweeping the RRF `k` parameter (`[1, 50, 100, 200]`)

### `rag_agent_evaluation.ipynb` – RAG & Agent Evaluation

Implements the **A -> Q -> A'** offline evaluation pattern:

- `A` = original FAQ answer, `Q` = LLM-generated question, `A'` = answer produced by the RAG pipeline
- Runs the full `RAGBase` pipeline (via `RAGWithUsage`, which additionally tracks token usage/cost) over all generated questions to produce `A'`
- Uses an LLM judge with a structured `AnswerEvaluation` output (`reasoning` + `good`/`bad` score) to compare `A'` against `A`
- Extends evaluation to a **tool-calling agent** (via `toyaikit`'s `OpenAIResponsesRunner`), capturing `last_message`, `all_messages`, and `cost` per run
- Judges agent runs with a structured `AgentEvaluation` output that scores both the **final answer** and the **tool-call trajectory** independently

## Supporting Modules

| File | Purpose |
|---|---|
| `ingest.py` | Downloads the DataTalks.Club FAQ dataset and builds a MinSearch `Index` |
| `embedder.py` | Local ONNX-based `Embedder` (tokenizes + mean-pools + normalizes embeddings) |
| `download.py` | Downloads the `Xenova/all-MiniLM-L6-v2` ONNX model + tokenizer from Hugging Face |
| `rag_helper.py` | `RAGBase` class: search -> build context -> build prompt -> call LLM |
| `evaluation_utils.py` | Cost calculation (`calc_price`, `calc_total_price`), structured LLM calls with retry (`llm_structured`, `llm_structured_retry`), `RAGWithUsage` (RAG + token/cost tracking), and `map_progress` for concurrent evaluation with a progress bar |

## Generated Artifacts (not tracked in git)

Running the notebooks produces the following CSV outputs and cached model files, ignored via `.gitignore`:

- `ground-truth.csv`, `ground_truth-new.csv` – generated question/document pairs
- `rag-answers-new.csv`, `rag-evaluations-new.csv` – RAG answers and judge scores
- `agent-answers.csv`, `agent-evaluations.csv` – agent answers/trajectories and judge scores
- `models/` – downloaded ONNX embedding model and tokenizer

## Technologies Used

- MinSearch (text `Index` and `VectorSearch`)
- ONNX Runtime + Hugging Face Tokenizers (local embeddings)
- OpenAI API (structured outputs via `responses.parse`)
- ToyAIKit (agent runner and tool calling)
- gitsource (GitHub markdown ingestion and chunking)
- pandas, tqdm, pydantic
