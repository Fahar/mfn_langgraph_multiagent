# Agentic Frameworks Tutorial

A practical, interview-ready repository for learning major agentic AI frameworks through small implementations, deterministic local tools, mocked tests, sample logs, and study notes.

This project is designed for two goals:

- Help engineers understand agent patterns across frameworks.
- Demonstrate senior-level judgment around testing, safety, orchestration, and framework tradeoffs.

## What This Repo Covers

| Module | Description |
|--------|-------------|
| `00_agentic_foundations/` | Conceptual deep-dives: agents vs workflows, memory, planning, diagrams, and comparison notes. |
| `01_langgraph/` | Graph-based state machines for deterministic workflows. |

## Setup

Create the Conda environment and install shared dependencies:

```powershell
conda env create -f environment.yml
conda activate agentic_tutorial
```


Framework dependencies are intentionally split by folder to reduce version conflicts:

```powershell
pip install -r 01_langgraph/requirements.txt
```

## Environment Variables

Copy the example file and fill in keys only when running live LLM demos:

```powershell
Copy-Item .env.example .env
```

Useful variables:

- `OPENAI_API_KEY`: Required for OpenAI, CrewAI, Agno, and some LangGraph live demos.
- `GEMINI_API_KEY`: Required for Google ADK live Gemini demos.
- `DEFAULT_MODEL`: Optional; defaults to `gpt-4o-mini`.

Secrets are loaded through `shared/config.py` and are not printed by the demo utilities.

## Running Demos

The default all-demo runner is offline and should work without API keys or provider network access:

```powershell
.\run_all_demos.ps1
```

It runs one representative local demo from every framework folder.

To run the live API-backed demos, install the framework dependencies, configure valid API keys, and opt in explicitly:

You can run individual scripts:

```powershell
python 01_langgraph/src/conditional_router.py
...
```

