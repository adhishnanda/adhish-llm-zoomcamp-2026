# Homework 5 – OpenTelemetry Tracing

This homework instruments the text-search RAG pipeline from Homework 1 with [OpenTelemetry](https://opentelemetry.io/) tracing, first exporting spans to the console, then persisting them to SQLite, and finally querying the collected traces with SQL/pandas to analyze latency and token usage.

## Setup

`starter.py` is the shared starting point for every script in this homework:

- Loads the course lesson markdown from the `DataTalksClub/llm-zoomcamp` repo (commit `8c1834d`) via `gitsource.GithubRepositoryDataReader`, filtered to files under `/lessons/` with a `.md` extension
- Builds a MinSearch `Index` over the parsed documents (`text_fields=["content"]`, `keyword_fields=["filename"]`)
- Creates a shared `OpenAI` client (reads `OPENAI_API_KEY` from `.env` via `python-dotenv`)
- Exposes `index`, `client`, and a plain (untraced) `rag = RAGBase(index=index, llm_client=client)` instance

`rag_helper.py` defines `RAGBase`: `search` -> `build_context` -> `build_prompt` -> `llm` -> `rag`, using the OpenAI Responses API (`responses.create`, model `gpt-5.4-mini`).

`test_rag.py` is a minimal smoke test that imports the untraced `rag` from `starter.py` and runs one query end-to-end.

All scripts run the same fixed query for comparability:

> "How does the agentic loop keep calling the model until it stops?"

## Instrumentation

### Console exporter (`openTL.py`)

- Configures a `TracerProvider` with a `SimpleSpanProcessor` + `ConsoleSpanExporter`, so every span is printed to stdout as it completes
- Subclasses `RAGBase` as `RAGTraced`, wrapping `search`, `llm`, and `rag` each in their own span (`tracer.start_as_current_span(...)`)
- On the `llm` span, records `input_tokens` and `output_tokens` from the OpenAI response usage, and computes a `cost` attribute using per-token pricing (`$0.75` / 1M input tokens, `$4.50` / 1M output tokens)
- Running it (`uv run python openTL.py`) prints the full span tree (`search`, `llm`, `rag`, each with start/end timestamps and attributes) followed by the final answer

### SQLite exporter (`sqlite_tracing.py`)

- Implements a custom `SQLiteSpanExporter(SpanExporter)` that creates a `spans` table (`name`, `start_time`, `end_time`, `input_tokens`, `output_tokens`, `cost`) in `traces.db` and inserts one row per exported span
- Uses the same `RAGTraced` pattern (`search` / `llm` / `rag` spans) as `openTL.py`, wired to this exporter instead of the console one
- Each run of `uv run python sqlite_tracing.py` appends a new `search` + `llm` + `rag` span triple to `traces.db` for the fixed query above
- `traces.db` in this repo was produced by running this script **4 times**, giving 12 rows total (4 runs x 3 span types)

## Querying the Traces (`q5_q6.py`)

Reads `traces.db` with `pandas.read_sql_query` and answers two questions about the collected spans.

### Q5 – Total duration by span type

```sql
SELECT name, SUM(end_time - start_time) / 1000000.0 AS total_duration_ms
FROM spans
WHERE name != 'rag'
GROUP BY name
ORDER BY total_duration_ms DESC
```

(The `rag` span is excluded because it wraps `search` + `llm` and would double-count their time.)

**Result:**

| name   | total_duration_ms |
|--------|-------------------:|
| llm    | 17551.78 |
| search | 8.98 |

The `llm` span accounts for essentially all of the pipeline's latency — search over the local MinSearch index is ~2000x faster than the round trip to the OpenAI API.

### Q6 – Input token variation across runs

```sql
SELECT input_tokens
FROM spans
WHERE name = 'llm'
ORDER BY start_time
```

**Result (first four `llm` runs, in order):** `[7111, 7111, 7111, 7111]`

- Minimum: `7111`
- Maximum: `7111`
- Variation: `0.00%`

Input tokens are identical across all four runs because the query, the underlying document index, and the search boost/filter configuration are all fixed — the same top-`k` context is retrieved and formatted into the prompt every time, so the prompt (and therefore the input token count) never changes run to run.

## How to Reproduce

1. Create a `.env` file in this directory with `OPENAI_API_KEY` set (see [`../.env.example`](../.env.example) for the module-level equivalent).
2. Run `uv run python sqlite_tracing.py` one or more times to populate `traces.db` with span data.
3. Run `uv run python q5_q6.py` to reproduce the Q5/Q6 analysis above.
4. Run `uv run python openTL.py` to see the same trace printed to the console instead of persisted to SQLite.

## Technologies Used

- OpenTelemetry (`opentelemetry-api`, `opentelemetry-sdk`) — `TracerProvider`, custom spans, `ConsoleSpanExporter`, and a custom `SQLiteSpanExporter`
- OpenAI API (Responses API, `gpt-5.4-mini`)
- MinSearch (text search over lesson chunks)
- gitsource (GitHub markdown ingestion)
- SQLite + pandas (trace storage and analysis)
