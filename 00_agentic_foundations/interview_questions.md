# General Agentic Architecture — Interview Questions

## Q1: What is an AI agent and how does it differ from a chatbot?

**Answer:** An AI agent is a system that uses an LLM as a reasoning engine to observe, think, act, and reflect in a loop. Unlike a chatbot that produces a single response per input, an agent can:
- Call external tools (APIs, databases, search)
- Maintain state across multiple steps
- Make decisions about what action to take next
- Iterate until the task is complete

## Q2: Explain the ReAct pattern.

**Answer:** ReAct (Reasoning + Acting) is the foundational agent loop:
1. The LLM receives the user query + conversation history
2. It reasons about what to do (chain-of-thought)
3. It selects and calls a tool (action)
4. The tool result is fed back as an observation
5. The LLM reasons again based on the new information
6. Loop continues until the agent produces a final answer

## Q3: What are the key challenges of deploying agents in production?

**Answer:**
- **Cost control**: Each agent step = LLM call = money. Need max-step limits
- **Latency**: Multi-step agents are slow. Use streaming, parallel tool calls
- **Reliability**: LLMs can hallucinate tool calls. Need validation/guardrails
- **Observability**: Must trace every step for debugging
- **Testing**: Hard to test non-deterministic behavior. Use mocks + property-based tests
- **Security**: Tool calls can have side effects. Need sandboxing + approval gates

## Q4: How do you test agentic systems?

**Answer:**
1. **Unit tests**: Mock the LLM, test individual tools
2. **Integration tests**: Mock external APIs, test the full agent loop
3. **Evaluation sets**: Pre-built input/expected-output pairs
4. **Property-based tests**: Assert properties (e.g., "always calls search before answering")
5. **Tracing review**: Log every step, review traces for unexpected behavior

## Q5: When would you choose a multi-agent system over a single agent?

**Answer:** Use multi-agent when:
- Different tasks require different system prompts or tools
- You want to separate concerns (researcher vs writer vs reviewer)
- A single agent's context window gets overloaded
- You need parallel execution of independent sub-tasks
- Different agents need different LLM models or configurations

## Q6: What is human-in-the-loop and why does it matter?

**Answer:** Human-in-the-loop is a pattern where the agent pauses before taking a high-impact action and waits for human approval. Critical for:
- Sending emails or messages
- Making financial transactions
- Modifying production data
- Any action that can't be easily undone

## Q7: How do you handle agent failures gracefully?

**Answer:**
- Set maximum iteration limits
- Implement timeout mechanisms
- Use fallback responses ("I couldn't complete this task")
- Log the full trace for debugging
- Retry with different prompts or models
- Use guardrails to catch malformed outputs
