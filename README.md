# hound

An AI **research agent** that hounds down the answer to a hard question — it autonomously
decides what to look up across the **web** and a **local knowledge base**, loops until it has
enough, and answers **with citations**. Built from scratch (no agent framework first), then
re-implemented in LangGraph, with a real evaluation harness.

> Third in a series: [`lore`](https://github.com/hemantchattar/lore) (RAG) → `hawk` (edge AI) → **`hound`** (agents).

**Status:** 🚧 in progress

## Why this project

Built to cover the highest-demand LLM-application skills — **agents** and **evaluation** — mapped to
what real job descriptions ask for (e.g. Sarvam AI's "Applied AI Engineer, Agents": build agents
end-to-end with tool use, memory, evaluation; LangGraph; MCP servers). The point isn't answering a
question — it's the **agent loop, tool routing, and measuring whether the answers are actually good**.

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
   │        │              │
   ▼        ▼              ▼
 web_search  search_docs   calculator
 (the web)   (local RAG)   (…)
   │
   ▼
answer + the sources it used
```

## Techs & concepts covered

| Area | What / how |
|------|-----------|
| **Agent loop** | Multi-step reasoning loop from scratch on the Claude API — tool-use, step cap, memory (message history) |
| **Tool routing** | A registry (`name → function`) so the loop dispatches by tool name and stays tool-agnostic |
| **RAG as a tool** | `search_docs`: load → chunk → embed → **vector search over a Chroma vector DB**, exposed as one tool |
| **Vector DB** | **Chroma** for storage + similarity search (the production step up from lore's hand-written in-memory cosine) |
| **Embeddings** | Hosted **Voyage AI** embeddings (contrast with lore's local sentence-transformers) |
| **Web search** | A live `web_search` tool (backend TBD — Tavily / DuckDuckGo / Anthropic web search) |
| **Evaluation** | An eval harness with **LLM-as-judge** — scores answer quality *and* whether the sources support the answer |
| **MCP** | Expose the tools via a small **MCP server** (a rare, differentiating skill) |
| **LangGraph** | Re-implement the loop in **LangGraph** — so I can speak to the framework, having built the raw version first |

## Roadmap (milestones)

- [x] **HOUND-1** — Agent core: multi-step tool-use loop (with a dummy `calculator` tool)
- [ ] **HOUND-2** — Real tools: registry-based dispatch + `search_docs` (RAG) + `web_search`, answers with citations
- [ ] **HOUND-3** — Evaluation harness: test set + LLM-as-judge (answer quality + source grounding)
- [ ] **HOUND-4** — MCP server exposing the tools
- [ ] **HOUND-5** — LangGraph re-implementation of the loop

## Quickstart

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt        # anthropic, python-dotenv, voyageai, ...
# .env: ANTHROPIC_API_KEY=...  VOYAGE_API_KEY=...

python hound.py "your question here"
```

## Built with

Python · Claude API (Anthropic SDK) · Voyage AI (embeddings) · Chroma (vector DB) · LangGraph · MCP
