# Module 02 - Vector Search

This repository contains my solutions and experiments for **Module 2 – Vector Search** from the **LLM Zoomcamp 2026**.

## Overview

In this module, I implemented the core components of semantic search using vector embeddings. Starting from raw course documents, I generated embeddings, performed similarity search, compared keyword search with vector search, and implemented hybrid retrieval using Reciprocal Rank Fusion (RRF).

The homework uses lightweight **ONNX embeddings** together with **MinSearch** to build an efficient retrieval pipeline without relying on heavyweight deep learning frameworks.

---

## Topics Covered

* ONNX-based text embeddings
* Cosine similarity
* Document chunking
* Batch embedding generation
* Vector Search
* Keyword (BM25-style) Search
* Hybrid Search
* Reciprocal Rank Fusion (RRF)
* Semantic Retrieval

---

## Learning Objectives

* Generate dense vector embeddings for natural language text.
* Measure semantic similarity using cosine similarity.
* Improve retrieval quality through document chunking.
* Build an in-memory vector search engine.
* Compare semantic retrieval with traditional keyword search.
* Combine multiple retrieval strategies using Reciprocal Rank Fusion.
* Understand the strengths and limitations of different search techniques.

---

## Homework Tasks

### Q1 – Embedding a Query

* Generated embeddings using the ONNX Embedder.
* Examined the resulting embedding vector.

### Q2 – Cosine Similarity

* Embedded a lesson document.
* Computed cosine similarity between the query embedding and document embedding.

### Q3 – Chunking and Manual Vector Search

* Split documents into overlapping chunks.
* Generated embeddings for every chunk.
* Performed similarity search manually using NumPy.

### Q4 – Vector Search with MinSearch

* Built an in-memory vector index.
* Retrieved the most relevant chunks using semantic similarity.

### Q5 – Text Search vs Vector Search

Compared:

* Vector Search
* Keyword Search

Observed how semantic retrieval and lexical retrieval produce different ranking behaviour.

### Q6 – Hybrid Search

Implemented Hybrid Search using:

* Vector Search
* Keyword Search
* Reciprocal Rank Fusion (RRF)

and compared the combined ranking with the individual retrieval methods.

---

## Technologies Used

* Python
* NumPy
* ONNX Runtime
* Tokenizers
* MinSearch
* GitSource
* Jupyter Notebook
* UV Package Manager

---

## Project Structure

```text
module-02-vector-search/
│
├── notebook.ipynb
├── embedder.py
├── download.py
├── README.md
└── model/
```

---

## Key Takeaways

* Embeddings capture semantic meaning instead of exact words.
* Cosine similarity enables efficient semantic comparison between documents.
* Chunking improves retrieval precision by reducing irrelevant context.
* Vector search retrieves semantically similar documents even without keyword overlap.
* Keyword search remains effective for exact terminology and identifiers.
* Hybrid Search combines the strengths of both approaches to improve retrieval quality.

---

## References

* LLM Zoomcamp 2026
* DataTalksClub
* ONNX Runtime
* MinSearch

---

## Author

**Adhish Nanda**

MSc Data Science • Berlin, Germany

Interested in:

* Artificial Intelligence
* Machine Learning
* LLM Engineering
* Retrieval-Augmented Generation (RAG)
* Agentic AI
* Data Science
