# ⚡ AgentFlow — Multi-Agent AI Research Engine

> A production-quality AI portfolio project demonstrating autonomous multi-agent orchestration with LangGraph, real-time streaming, and live web search — running 100% locally with no paid APIs.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-1C3C3C?style=flat-square)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)

---

## What makes this impressive

- **Live agent reasoning** — watch each agent's thought process stream into a terminal-style log in real time
- **True multi-agent architecture** — 4 specialized agents with distinct roles, coordinated by LangGraph's state machine
- **Real web search** — DuckDuckGo integration means reports cite actual, current sources (no hallucinated references)
- **Quality gate** — the Critic agent scores the report; below 7/10 triggers an automated revision pass
- **Zero cost** — Ollama runs local LLMs (Mistral, Llama 3, Gemma, etc.), DuckDuckGo needs no API key
- **Professional UI** — custom glassmorphism design system with Syne + Inter fonts, animated status indicators, amber source pills

---

## The 4-Agent Pipeline

```
User Topic
    │
    ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌────────────┐
│  🧠 Planner  │────▶│ 🔍 Researcher │────▶│ ✍️  Writer   │────▶│ 🎯 Critic  │
│             │     │              │     │             │     │            │
│ Breaks the  │     │ Searches the │     │ Synthesizes │     │ Scores the │
│ topic into  │     │ web for each │     │ findings    │     │ report and │
│ 4 focused   │     │ sub-question │     │ into a full │     │ finalizes  │
│ sub-questions│    │ (DuckDuckGo) │     │ MD report   │     │ or revises │
└─────────────┘     └──────────────┘     └─────────────┘     └────────────┘
                                                                     │
                                                                     ▼
                                                             Final Report + Sources
```

| Agent | Role | Technology |
|-------|------|------------|
| **Planner** | Strategic decomposition of topic into sub-questions | Ollama LLM |
| **Researcher** | Parallel web search for each sub-question | DuckDuckGo Search |
| **Writer** | Synthesis of sources into structured markdown report | Ollama LLM |
| **Critic** | Quality review, scoring (0–10), and revision | Ollama LLM |

---

## Tech Stack

| Layer | Technology | Notes |
|-------|-----------|-------|
| LLM Runtime | [Ollama](https://ollama.ai) | Local, free, supports Mistral/Llama 3/Gemma |
| Agent Framework | [LangGraph](https://langchain-ai.github.io/langgraph/) | State machine graph orchestration |
| LLM Bindings | langchain-core, langchain-ollama | Clean abstraction layer |
| Web Search | [duckduckgo-search](https://pypi.org/project/duckduckgo-search/) | No API key required |
| UI | [Streamlit](https://streamlit.io) | With fully custom CSS design system |
| Containerization | Docker + Docker Compose | One-command deployment |

---

## Prerequisites

1. **Python 3.11+** — [python.org](https://www.python.org/downloads/)
2. **Ollama** — [ollama.ai](https://ollama.ai) (install and run the desktop app or CLI)
3. **A local model** — Mistral 7B is the default and recommended:

```bash
ollama pull mistral
```

Other supported models: `llama3`, `llama3.1`, `gemma2`, `phi3`, `qwen2.5`

Set a different model via the `OLLAMA_MODEL` environment variable.

---

## Quick Start — Local (Windows)

```powershell
# Clone / navigate to the project
cd "Portfolio_2- AgentFlow"

# Start Ollama in a separate terminal (if not already running as a service)
ollama serve

# Run AgentFlow (creates venv, installs deps, starts app)
.\run.ps1
```

Open **http://localhost:8502** in your browser.

---

## Quick Start — Docker

```bash
# Make sure Ollama is running on the host machine first
ollama serve
ollama pull mistral

# Build and start AgentFlow
docker-compose up --build

# App is available at http://localhost:8502
```

> **Note:** The Docker container communicates with Ollama on the host via `host.docker.internal`. On Linux, `extra_hosts: host.docker.internal:host-gateway` handles this automatically.

---

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `mistral` | Model name to use |

---

## Project Structure

```
Portfolio_2- AgentFlow/
├── app/
│   ├── main.py        ← Streamlit entry point & UI orchestration
│   ├── agents.py      ← LangGraph graph + 4 agent node functions
│   ├── tools.py       ← DuckDuckGo search wrapper + formatting helpers
│   ├── llm.py         ← Ollama HTTP client (generate + chat endpoints)
│   └── ui.py          ← Custom CSS injection + all UI component renderers
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run.ps1            ← Windows PowerShell launcher
└── README.md
```

---

## How Each Agent Works

### 🧠 Planner Agent
Receives the raw topic and uses a structured prompt to decompose it into exactly 4 specific, answerable sub-questions. Parses numbered lists from the LLM response with regex fallbacks for robustness.

### 🔍 Researcher Agent
Iterates over each sub-question, calling DuckDuckGo's text search API for up to 4 results each. Handles rate limits gracefully by retrying with simplified queries and logging failures. Returns structured `{query, results}` blocks.

### ✍️ Writer Agent
Formats all search results into a structured context block (title, URL, excerpt per source), then prompts the LLM to write a full markdown report with Executive Summary, per-topic sections, Key Findings, and Conclusion. Context is truncated at 6,000 characters to stay within local model context windows.

### 🎯 Critic Agent
Reviews the draft report against completeness, structure, clarity, and evidence criteria. Gives a score out of 10. If ≥ 7: approved as-is. If < 7: makes a targeted one-pass improvement (rewrites the Executive Summary) and finalizes anyway — ensuring the pipeline always completes.

---

## Example Output Topics

- *"The impact of large language models on software engineering jobs"*
- *"Quantum computing progress and commercial applications in 2024"*
- *"Regenerative agriculture and its role in climate change mitigation"*
- *"Current state of autonomous vehicle technology and safety challenges"*
- *"AI-powered drug discovery: breakthroughs and limitations"*

---

## License

MIT — use freely for portfolio, learning, or as a foundation for production systems.

---

*Built as an AI engineering portfolio project demonstrating LangGraph multi-agent orchestration, real-time streaming UI, and local LLM integration.*
