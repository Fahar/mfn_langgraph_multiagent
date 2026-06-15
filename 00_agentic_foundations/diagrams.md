# Architecture Diagrams

## 1. The Agent Loop (ReAct Pattern)

```mermaid
graph TD
    A["User Input"] --> B["LLM Reasoning"]
    B --> C{"Action Needed?"}
    C -->|Yes| D["Execute Tool"]
    D --> E["Observation"]
    E --> B
    C -->|No| F["Final Answer"]
    F --> G["User Output"]
```

## 2. Multi-Agent Topologies

### Sequential Pipeline
```mermaid
graph LR
    A["Agent A: Researcher"] --> B["Agent B: Writer"] --> C["Agent C: Reviewer"]
```

### Hierarchical (Supervisor)
```mermaid
graph TD
    M["Manager Agent"] --> A["Worker A"]
    M --> B["Worker B"]
    M --> C["Worker C"]
    A --> M
    B --> M
    C --> M
```

### Handoff Chain
```mermaid
graph LR
    T["Triage Agent"] -->|billing| B["Billing Agent"]
    T -->|refund| R["Refund Agent"]
    T -->|technical| S["Support Agent"]
```

## 3. Tool-Augmented Generation

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent/LLM
    participant T as Tools
    
    U->>A: "What's 42 * 17?"
    A->>A: Reasoning: I need the calculator
    A->>T: calculator_tool("42 * 17")
    T->>A: "Result: 714"
    A->>U: "42 × 17 = 714"
```

## 4. Human-in-the-Loop Pattern

```mermaid
graph TD
    A["Agent Processes Request"] --> B{"High-Impact Action?"}
    B -->|No| C["Execute Directly"]
    B -->|Yes| D["Pause & Request Approval"]
    D --> E{"Human Decision"}
    E -->|Approve| C
    E -->|Reject| F["Cancel & Notify"]
    C --> G["Return Result"]
```

## 5. RAG Pattern (Retrieval Augmented Generation)

```mermaid
graph LR
    Q["User Query"] --> E["Embed Query"]
    E --> R["Vector Search"]
    R --> C["Retrieved Context"]
    C --> P["Prompt: Context + Query"]
    P --> L["LLM Generation"]
    L --> A["Answer with Sources"]
```

## 6. Stateful Agent with Checkpointing

```mermaid
graph TD
    S["State: TypedDict"] --> N1["Node 1: Process"]
    N1 --> CP1["Checkpoint 1"]
    CP1 --> N2["Node 2: Route"]
    N2 -->|Path A| N3A["Node 3A: Tool Call"]
    N2 -->|Path B| N3B["Node 3B: Direct Answer"]
    N3A --> CP2["Checkpoint 2"]
    N3B --> CP2
    CP2 --> N4["Node 4: Format Output"]
```
