# hound

An AI **research agent** that hounds down the answer to a hard question — it autonomously
decides what to look up across the **web** and a **local knowledge base**, loops until it has
enough, and answers **with citations**. Built from scratch on the Claude API (no agent
framework), with a real **LLM-as-judge evaluation harness** — and **deployed** as a containerized
FastAPI service.

**🔗 Live demo: https://hound-702x.onrender.com** · API docs: [`/docs`](https://hound-702x.onrender.com/docs)
<sub>(free-tier hosting — the first request after idle takes ~30–60 s to wake up)</sub>

## Why this project

hound is about the parts that make an agent actually *work* — not a wrapper around one LLM call,
but an autonomous **reasoning loop** that routes between tools, **grounds** every answer in real
sources with citations, and gets **evaluated** for whether its answers are actually good. RAG over
a vector DB, live web search, and a calculator are the tools; the agent decides which to use.

## What it does

```
question
   │
   ▼
┌─────────────────────────────────────────────┐
│  AGENT LOOP  (plan → act → observe → repeat)  │
│    picks a tool, runs it, feeds result back,  │
│    loops until it can answer (capped steps)   │
└─────────────────────────────────────────────┘
   │            │              │
   ▼            ▼              ▼
 search_docs   web_search     calculator
 (local RAG)   (live web)     (math)
   │
   ▼
answer + the sources it used
```

The agent **chooses** the tool per question — local docs for things in its knowledge base, the
live web for current events, a calculator for math — grounds its answer in what came back,
**cites the source** (`[filename]` or URL), and says **"I don't know"** rather than making things up.

## Demo

```
$ python hound.py "what is INT8 quantization?"
[Claude called search_docs {'query': 'INT8 quantization'}]
INT8 quantization reduces a network's weights from FP32 to 8-bit integers — ~4x smaller,
1–2% accuracy loss. Applied via post-training quantization (PTQ) or quantization-aware
training (QAT). [quantization.md]

$ python hound.py "what protest is going on in India?"
[Claude called web_search {'query': 'India protests 2026'}]
The 2026 Delhi Jantar Mantar protests, led by student groups, are demanding the Education
Minister's resignation over the NEET paper leak... Source: https://en.wikipedia.org/...

$ python hound.py "what is 17 * 23 + 100?"
[Claude called calculator {'a': 17, 'b': 23, 'operator': 'multiply'}]
[Claude called calculator {'a': 391, 'b': 100, 'operator': 'add'}]
491.

$ python hound.py "what did I eat for breakfast today?"
I don't have any way to know that — it's not in my knowledge base and not something I can
look up.
```

One agent, four behaviors: **retrieve + cite**, **web + cite**, **compute**, **refuse**.

## Techs & concepts

| Area | What / how |
|------|-----------|
| **Agent loop** | Multi-step reasoning loop from scratch on the Claude API — tool-use, capped iterations, memory (message history) |
| **Tool routing** | A registry so the loop dispatches by tool name and stays tool-agnostic — new tools slot in without touching the loop |
| **RAG as a tool** | `search_docs`: load → chunk → embed → **vector search over Chroma**, exposed as one tool the agent can choose |
| **Vector DB** | **Chroma** (cosine / HNSW index) for storage + similarity search — the production step up from lore's hand-written in-memory cosine |
| **Embeddings** | Hosted **Voyage AI** embeddings (document vs. query modes; contrast with lore's local sentence-transformers) |
| **Web search** | Live `web_search` via **Tavily**, with error-as-string handling so a failed call can't crash the loop |
| **Grounding + citations** | System prompt makes the agent answer only from tool results, cite sources, and refuse when nothing relevant comes back |
| **Temporal grounding** | Injects the current date into the system prompt so the agent searches the current year and doesn't answer with stale, training-cutoff-era info |
| **Evaluation** | `eval.py`: a test set (incl. adversarial paraphrases + should-refuse cases) scored by an **LLM-as-judge** — measures answer quality *and* source grounding, not just retrieval |

## Evaluation results

Latest run of `eval.py` (9 cases: retrieve-and-cite, adversarial paraphrases, live-web,
multi-step math, and a should-refuse case), graded by an LLM-as-judge:

```
Answer quality: 9/9
```

**What the eval caught (more useful than the score):** on *"what is Anthropic's latest Claude
model?"*, the judge passed the case but repeatedly noted it did so *"regardless of factual
accuracy"* — the answer named Claude models and cited a URL, which is all that case's criteria
(`mentions a current Claude model and cites a URL`) actually required. In other words the criterion
was **grounding-shaped, not fact-shaped**: an answer can pass by citing *a* source even if the
specific claim is wrong. The signal-carrying cases are the **citation** and **should-refuse** ones;
the fix for the "latest model" case is to tighten its criterion to check the *claimed* model against
the cited source. Lesson: a green eval score is not the same as factual correctness — which is
exactly the kind of thing an eval harness exists to surface.

> The run is spaced out to respect Voyage's free-tier embedding limit (3 RPM), and
> `ask_with_retry` absorbs any in-run bursts that still trip it, so the harness completes without a
> paid key.

## Two implementations

The same agent, built twice:

- **`hound.py`** — the agent loop written **from scratch** on the Anthropic SDK: hand-written tool dispatch, message loop, and grounding. Built first, to understand every layer.
- **`hound_graph.py`** — the same agent re-implemented in **LangGraph**: `StateGraph` + `ToolNode` + `tools_condition`, plus checkpointer-based **multi-turn memory** — a stateful conversation the from-scratch CLI doesn't have.

## Deployment

hound runs as a web service, not just a CLI:

```
browser / client ──► FastAPI (api.py) ──► LangGraph agent (hound_graph.py) ──► tools
                       │                        │
                       ├─ GET  /   → web chat UI  └─ checkpointer: memory per session_id
                       └─ POST /ask → JSON answer + sources
```

- **API** — `POST /ask` with `{"question": "...", "session_id": "..."}` returns
  `{"answer": "...", "sources": [...]}`. Sources (`[filename]` citations and URLs) are extracted
  from the answer so clients can render them separately.
- **Rate limiting** — every `/ask` call spends real API credits, so the public endpoint is limited
  with `slowapi`: **5/min and 30/day per IP**, plus a **global cap of 200/day** (per-IP limits can be
  dodged by spoofing `X-Forwarded-For`, so the global cap is the real spend ceiling). Inputs are
  validated with Pydantic (question ≤ 500 chars); over-limit requests get `429`, invalid ones `422`.
- **Multi-turn memory** — `session_id` maps to the LangGraph `thread_id`, so each user gets their own
  conversation that remembers earlier turns.
- **Web UI** — a minimal chat page (`static/index.html`) served by FastAPI at `/`.
- **Container** — `python:3.12-slim` image; the server binds to the `$PORT` the platform injects and
  trusts the platform proxy's forwarded headers so rate limits see each visitor's real IP.
  Secrets are passed as environment variables, never baked into the image (`.env` is excluded via
  `.dockerignore`).
- **Hosting** — deployed on **Render** from the Dockerfile. Only three env vars are needed:
  `ANTHROPIC_API_KEY`, `VOYAGE_API_KEY`, `TAVILY_API_KEY`.

Current limits (it's a demo, not a production system): the Chroma index, conversation memory and
rate-limit counters are **in-memory**, so they rebuild/reset on restart, and it runs as a single instance. Next steps for
production: persistent vector store + checkpointer (e.g. Postgres), async job queue for long
research questions, multiple stateless replicas.

## Roadmap

Planned:
- **MCP server** — expose hound's tools over the Model Context Protocol, so any MCP client (e.g. Claude Desktop) can use them.

## Quickstart

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# .env:  ANTHROPIC_API_KEY=...   VOYAGE_API_KEY=...   TAVILY_API_KEY=...

python hound.py "what is INT8 quantization?"   # searches the local docs/ knowledge base
python hound.py "what's the latest in AI?"      # searches the web
python eval.py                                   # grade the agent's answers (LLM-as-judge)

python hound_graph.py                            # same agent in LangGraph — multi-turn REPL with memory

uvicorn api:app --reload                         # web UI + API at http://localhost:8000
```

Or with Docker:

```bash
docker build -t hound .
docker run -p 8000:8000 --env-file .env hound    # then open http://localhost:8000
```

The local knowledge base is the markdown files in `docs/` (a small AI/ML-engineering corpus) —
swap in your own.

## Built with

Python · Claude API (Anthropic SDK) · LangGraph · Voyage AI (embeddings) · Chroma (vector DB) · Tavily (web search) · Pydantic · FastAPI · Docker · Render
