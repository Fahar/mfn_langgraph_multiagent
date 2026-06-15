# 01 — LangGraph Tutorial

> **LangGraph** is a framework for building stateful, multi-step agent workflows as directed graphs.
> It gives you fine-grained control over execution flow, making it ideal for deterministic,
> production-grade agentic systems.

## Mental Model

Think of LangGraph as building a **flowchart** for your AI agent:
- Each **box** is a node (a function that processes state)
- Each **arrow** is an edge (a connection between nodes)
- **Conditional arrows** let you route to different boxes based on state
- The **state** (a TypedDict) flows through every box

```mermaid
graph TD
    A["START"] --> B["Agent Node"]
    B --> C{"Tool needed?"}
    C -->|Yes| D["Tool Node"]
    D --> B
    C -->|No| E["END"]
```

## Core Abstractions

| Concept | What it is | Analogy |
|---------|-----------|---------|
| `StateGraph` | The graph builder | Blueprint |
| `TypedDict` state | Shared data flowing through nodes | Clipboard passed between workers |
| Node | A function that reads/writes state | A worker at a desk |
| Edge | Connection between nodes | Hallway between desks |
| Conditional edge | Dynamic routing based on state | A decision gate |
| `compile()` | Turns the graph into a runnable | Building the factory |
| `MemorySaver` | Checkpoints state for persistence | Save game |
| `interrupt_before` | Pauses for human approval | Security checkpoint |

## When to Use LangGraph

✅ **Use when:**
- You need deterministic, reproducible workflows
- Complex routing logic with multiple paths
- Human-in-the-loop approval gates
- State must be checkpointed and resumed
- You want fine-grained control over every step

❌ **Don't use when:**
- You just need a simple single-agent chatbot
- Rapid prototyping (higher learning curve)
- Team doesn't know graph-based thinking

## Project Files

| File | What it teaches |
|------|----------------|
| `src/basic_tool_agent.py` | StateGraph + tool calling + conditional routing |
| `src/stateful_research_graph.py` | Multi-step pipeline with state accumulation |
| `src/conditional_router.py` | Dynamic routing based on classification |
| `src/human_approval_graph.py` | interrupt_before for human-in-the-loop |
| `src/memory_checkpoint_demo.py` | MemorySaver for multi-turn state |
| `src/streaming_demo.py` | Streaming node-by-node output |

## How to Run

```powershell
# Install LangGraph dependencies
pip install -r 01_langgraph/requirements.txt

# Run individual demos
python 01_langgraph/src/basic_tool_agent.py
python 01_langgraph/src/conditional_router.py
python 01_langgraph/src/streaming_demo.py
```

## How Tests Work

Tests use shared tools directly (no LLM mocking needed for routing tests):
```powershell
pytest 01_langgraph/tests/ -q
```

## Interview Questions

**Q: What is a StateGraph in LangGraph?**
A: A StateGraph is a directed graph where nodes are functions that read/write to a shared TypedDict state. It's compiled into a runnable that executes nodes in the defined order.

**Q: How does LangGraph handle conditional routing?**
A: Using `add_conditional_edges()`, you provide a routing function that inspects state and returns the name of the next node. This enables dynamic workflows.

**Q: How does LangGraph implement human-in-the-loop?**
A: Using `interrupt_before=["node_name"]` during compilation. The graph pauses before that node, saves state via a checkpointer, and resumes when `invoke(None, config)` is called.

**Q: Why choose LangGraph over CrewAI or Agno?**
A: LangGraph excels when you need fine-grained control over execution flow, deterministic routing, and checkpointing. CrewAI is better for role-based collaboration; Agno for quick prototyping.

## Common Mistakes

1. **Forgetting to set entry point** — Graph won't compile without `set_entry_point()`
2. **Mutable state** — Always return new dicts from nodes, don't mutate state in-place
3. **Missing edges** — Every node must have at least one outgoing edge (or go to END)
4. **Not using Annotated for lists** — Use `Annotated[list, operator.add]` for append-only lists
