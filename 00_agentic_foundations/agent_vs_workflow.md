# Agent vs Workflow: When to Use Which

## The Spectrum

Agentic systems exist on a spectrum from fully deterministic to fully autonomous:

```
Deterministic Workflow ◄──────────────────────► Autonomous Agent
  (hardcoded steps)        (hybrid)             (LLM decides everything)
     Pipeline            Guided Agent            Free-form Agent
```

## When to Use a Deterministic Workflow

✅ **Use workflows when:**
- Steps are known in advance and don't change
- You need 100% reproducibility
- Compliance/audit requirements exist
- Error handling must be explicit
- The task is a well-defined pipeline (ETL, CI/CD, data processing)

❌ **Don't use workflows when:**
- User input is unpredictable
- The task requires reasoning about ambiguous situations
- You need dynamic tool selection

**Framework fit**: LangGraph (graph-based workflows), CrewAI Flows

## When to Use an Autonomous Agent

✅ **Use agents when:**
- The task is open-ended (research, analysis, creative writing)
- Tool selection depends on context
- Multi-turn interaction is needed
- The system must handle unexpected inputs gracefully

❌ **Don't use agents when:**
- The task has a fixed, known sequence
- You can't tolerate non-determinism
- Cost control is critical (agents make multiple LLM calls)
- Latency must be minimal

**Framework fit**: Agno, OpenAI Agents SDK, CrewAI Crews

## The Hybrid Approach (Most Common in Production)

Most production systems use a **hybrid** approach:

```
User Input → Router (deterministic) → Agent A or Agent B (autonomous)
                                          ↓
                                    Tool calls (deterministic)
                                          ↓
                                    Output validation (deterministic)
```

- **Routing** is deterministic (rules or classifier)
- **Reasoning** is agentic (LLM decides)
- **Tool execution** is deterministic (code runs)
- **Validation** is deterministic (guardrails, schema checks)

## Decision Framework

Ask yourself these questions:

| Question | If Yes → | If No → |
|----------|----------|---------|
| Are the steps known in advance? | Workflow | Agent |
| Does the user input vary wildly? | Agent | Workflow |
| Must the output be deterministic? | Workflow | Agent |
| Do you need dynamic tool selection? | Agent | Workflow |
| Is cost per query a concern? | Workflow | Agent |
| Do you need human approval steps? | Hybrid | Either |

## Interview Tip

> "In production, I rarely use pure agents or pure workflows. I design a
> deterministic skeleton (routing, validation, error handling) and inject
> agentic reasoning only where I need flexibility — like deciding which
> tool to call or how to phrase a response."
