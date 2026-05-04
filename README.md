# research-paper-qa

> Ingest research papers. Ask questions. Get cited answers.

![Python](https://img.shields.io/badge/python-3.11+-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Local AI](https://img.shields.io/badge/local%20AI-Ollama-orange) ![Model](https://img.shields.io/badge/model-Qwen3-purple)

<!-- add demo GIF here -->

## What it does

- Ingest one or multiple PDF research papers into a local vector store
- Ask any natural language question across all ingested papers
- Get answers with citations — paper name and page number — 100% locally, no API keys

## Tech stack

| Component | Technology |
|---|---|
| Language | Python 3.11+ |
| CLI | Typer |
| PDF parsing | PyPDF2 |
| Text splitting | LangChain RecursiveCharacterTextSplitter (512 tok / 50 overlap) |
| Embedder | qwen3:0.6b via Ollama |
| Vector DB | ChromaDB (persistent, local) |
| LLM | qwen3:32b via Ollama |
| Runtime | Ollama (localhost:11434) |

## Pre-installation

Install Ollama and pull the models:

```bash
brew install ollama
ollama pull qwen3:0.6b    # embedder — 639MB
ollama pull qwen3:32b     # LLM — ~20GB
ollama serve              # start Ollama
```

## Installation

```bash
git clone git@github.com:himyselfdhyaneshpoojary/research-paper-qa.git
cd research-paper-qa

# Option A — one-click setup (recommended)
chmod +x setup.sh && ./setup.sh

# Option B — manual
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

**Ingest papers:**
```bash
python main.py ingest papers/dynamo.pdf --name dynamo
python main.py ingest papers/*.pdf        # ingest all at once
```

**Ask questions:**
```bash
python main.py ask "How does Raft handle leader election?"
python main.py ask "Compare how Dynamo and Raft handle network failures"
```

Example output:
```
Retrieving top-5 chunks ...

Raft handles leader election using a randomized election timeout...

Sources:
  [1] raft.pdf — page 4
  [2] raft.pdf — page 7
```

**List ingested papers:**
```bash
python main.py list
```

## Project structure

```
research-paper-qa/
├── main.py         # CLI entry point — Typer commands
├── ingest.py       # PDF parse → chunk → embed → store
├── retriever.py    # ChromaDB similarity search
├── qa.py           # Prompt builder + LLM call + formatter
├── config.py       # All settings (models, chunk size, top-k)
├── setup.sh        # One-click setup script
├── papers/         # Drop PDFs here (gitignored)
└── chroma_db/      # Auto-created vector store (gitignored)
```

## How it works

Uses Retrieval-Augmented Generation (RAG). At ingest time, PDFs are parsed, split into 512-token chunks, and embedded with `qwen3:0.6b` into a local ChromaDB store. At query time, your question is embedded with the same model, the top-5 most similar chunks are retrieved, and `qwen3:32b` generates a cited answer grounded only in those chunks.

## License

MIT
