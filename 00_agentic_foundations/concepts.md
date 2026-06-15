# Core Concepts of Agentic AI

## What is an Agent?

An **agent** is a software system that uses a language model (LLM) as its reasoning engine to:
1. **Observe** — Receive input and understand context
2. **Think** — Reason about what to do next
3. **Act** — Execute tools, call APIs, or produce output
4. **Reflect** — Evaluate the result and decide if more work is needed

Unlike simple chatbots that produce a single response, agents operate in a **loop** — they can take multiple steps, use tools, and iteratively refine their output.

## The Agent Loop (ReAct Pattern)

Most agentic frameworks implement some variation of the **ReAct** (Reasoning + Acting) pattern:

```
User Input → LLM Reasoning → Action (tool call) → Observation → LLM Reasoning → ... → Final Answer
```

The loop continues until the agent decides it has enough information to produce a final answer, or a maximum step limit is reached.

## Key Components

### 1. LLM (The Brain)
The language model that powers reasoning. Common choices:
- **OpenAI**: GPT-4o, GPT-4o-mini
- **Google**: Gemini 2.5 Flash/Pro
- **Anthropic**: Claude 3.5/4 Sonnet

### 2. Tools (The Hands)
Functions the agent can call to interact with the world:
- **Deterministic tools**: Calculator, database queries, API calls
- **Search tools**: Web search, document retrieval
- **System tools**: File I/O, code execution

### 3. Memory (The Notebook)
How the agent retains information across steps or conversations:
- **Short-term**: Conversation history within a single session
- **Long-term**: Persisted knowledge across sessions (databases, vector stores)
- **Working memory**: Scratchpad state during multi-step reasoning

### 4. Planning
How the agent decomposes complex tasks:
- **Zero-shot**: Single reasoning step, no explicit plan
- **Chain-of-thought**: Step-by-step reasoning
- **Plan-and-execute**: Create a plan first, then execute each step

### 5. Orchestration
How multiple agents (or agent steps) are coordinated:
- **Sequential**: Agent A → Agent B → Agent C
- **Parallel**: Agent A + Agent B simultaneously
- **Hierarchical**: Manager agent delegates to workers
- **Handoff**: One agent transfers control to another

## State vs Stateless

| Aspect | Stateless Agent | Stateful Agent |
|--------|----------------|----------------|
| Memory | None between calls | Preserves conversation/task state |
| Use case | Simple Q&A, one-shot tasks | Multi-turn conversations, workflows |
| Complexity | Low | Higher |
| Framework examples | Basic OpenAI Agents | LangGraph (checkpoints), ADK (sessions) |

## Multi-Agent Systems

When a single agent isn't enough, you can compose multiple agents:

- **Supervisor pattern**: One agent manages others (CrewAI hierarchical)
- **Peer-to-peer**: Agents collaborate as equals (Agno teams)
- **Pipeline/DAG**: Agents connected in a directed graph (LangGraph)
- **Handoff chain**: Agent A hands to B when out of scope (OpenAI Agents SDK)

## Common Patterns in Production

1. **Tool-augmented generation**: LLM decides which tool to call
2. **RAG (Retrieval Augmented Generation)**: Retrieve context, then generate
3. **Human-in-the-loop**: Agent pauses for human approval
4. **Guardrails**: Validate inputs/outputs for safety
5. **Structured output**: Force LLM to return Pydantic models
6. **Tracing/observability**: Log every step for debugging
