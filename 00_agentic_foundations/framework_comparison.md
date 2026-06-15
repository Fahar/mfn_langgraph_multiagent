# Framework Comparison

## Quick Reference Table

| Feature | LangGraph | Google ADK | CrewAI | Agno | OpenAI Agents SDK |
|---------|-----------|------------|--------|------|-------------------|
| **Core metaphor** | Graph/State machine | Agent + Tools | Crew of role-based agents | Pythonic agents | Agent + Handoffs |
| **Best for** | Deterministic workflows | Google ecosystem | Business workflows | Quick prototyping | OpenAI-native apps |
| **State management** | TypedDict + checkpoints | Sessions | Flow state | Agent memory | Conversation context |
| **Multi-agent** | Graph composition | SequentialAgent, Teams | Crews (seq/hierarchical) | Teams | Handoffs |
| **Tool definition** | @tool decorator | Python functions | @tool decorator | Python functions | @function_tool |
| **Human-in-the-loop** | interrupt_before | Custom | Human input task | Custom | Custom |
| **Streaming** | Native | Native | Limited | Native | Native |
| **LLM support** | Any (via LangChain) | Gemini native, others via LiteLLM | Any (via LiteLLM) | Any | OpenAI only |
| **Learning curve** | Moderate-high | Moderate | Low | Low | Low |
| **Production maturity** | High | Growing | Moderate | Growing | Moderate |
| **Python version** | ≥3.9 | ≥3.9 | ≥3.10, <3.14 | ≥3.10 | ≥3.10 |

## When to Choose Each

### LangGraph
Choose when you need **fine-grained control** over execution flow, checkpointing, and deterministic routing. Best for complex, stateful workflows where you want to define the exact graph of operations.

### Google ADK
Choose when you're in the **Google/Gemini ecosystem** or need tight integration with Google Cloud services. Good for teams already using Vertex AI.

### CrewAI
Choose when you want to model your system as a **team of role-based collaborators**. Excellent for business-oriented workflows where non-technical stakeholders need to understand the architecture.

### Agno
Choose when you want the **fastest path to a working agent** with minimal boilerplate. Great for prototyping and Pythonic development.

### OpenAI Agents SDK
Choose when you're **all-in on OpenAI** and want the simplest possible multi-agent setup with handoffs, guardrails, and tracing built in.

## Architecture Patterns by Framework

| Pattern | LangGraph | Google ADK | CrewAI | Agno | OpenAI Agents |
|---------|-----------|------------|--------|------|---------------|
| Single agent + tools | ✅ | ✅ | ✅ | ✅ | ✅ |
| Sequential pipeline | ✅ (edges) | ✅ (SequentialAgent) | ✅ (Process.sequential) | ✅ (Team) | ✅ (handoffs) |
| Conditional routing | ✅ (conditional edges) | ⚠️ (custom) | ⚠️ (custom) | ⚠️ (custom) | ✅ (handoffs) |
| Hierarchical | ✅ (subgraphs) | ✅ (agent composition) | ✅ (Process.hierarchical) | ✅ (Team leader) | ⚠️ (manual) |
| Human-in-the-loop | ✅ (interrupt_before) | ⚠️ (custom) | ✅ (human_input) | ⚠️ (custom) | ⚠️ (custom) |
| Structured output | ✅ | ✅ | ✅ | ✅ | ✅ |

✅ = Native support | ⚠️ = Possible with custom code
