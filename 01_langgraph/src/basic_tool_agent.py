"""
============================================================
01_langgraph/src/basic_tool_agent.py
============================================================
WHAT THIS TEACHES:
    How to build a simple agent graph in LangGraph that can
    decide whether to call a tool or respond directly.

KEY CONCEPTS:
    - StateGraph: The core LangGraph abstraction for building graphs
    - TypedDict state: How state flows between nodes
    - Nodes: Functions that transform state
    - Edges: Connections between nodes
    - Conditional edges: Dynamic routing based on state
    - Tool calling: Integrating external functions

ARCHITECTURE:
    User Input → agent_node (LLM decides) → tool_node (if needed) → agent_node → response
============================================================
"""

import sys
import json
from pathlib import Path
from typing import Annotated, TypedDict

# Add repo root to path for shared imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from shared.config import get_openai_api_key, get_default_model
from shared.logging_utils import setup_logger
from shared.common_tools import calculator_tool, search_company_policy

logger = setup_logger("langgraph_basic", log_file="01_langgraph/logs/basic_tool_agent.log")


# ===== Step 1: Define the State ==========================================
# In LangGraph, state is a TypedDict that flows through every node.
# Each node reads from and writes to this shared state.

class AgentState(TypedDict):
    """State that flows through the graph."""
    messages: list[dict]          # Conversation messages
    current_tool_call: dict | None  # Active tool call (if any)
    tool_result: str | None       # Result from tool execution
    final_answer: str | None      # The agent's final response
    step_count: int               # Track number of steps


# ===== Step 2: Define Tool Mapping =======================================
# Map tool names to actual functions. This is how the agent
# "knows" which function to call based on the LLM's decision.

AVAILABLE_TOOLS = {
    "calculator_tool": calculator_tool,
    "search_company_policy": search_company_policy,
}

TOOL_DESCRIPTIONS = [
    {
        "type": "function",
        "function": {
            "name": "calculator_tool",
            "description": "Evaluate a mathematical expression. Use for any math calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Math expression to evaluate, e.g. '2 + 3 * 4'"}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_company_policy",
            "description": "Search the company policy document for information about refunds, escalation, SLAs, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query for the policy document"}
                },
                "required": ["query"]
            }
        }
    }
]


# ===== Step 3: Define Graph Nodes =========================================

def agent_node(state: AgentState) -> dict:
    """
    The agent node: calls the LLM to decide what to do.
    
    This node sends the conversation to the LLM along with
    available tool descriptions. The LLM either:
    1. Returns a final text answer, OR
    2. Returns a tool call request
    """
    from openai import OpenAI

    logger.info(f"Agent node — step {state.get('step_count', 0)}")

    client = OpenAI(api_key=get_openai_api_key())
    messages = state["messages"].copy()

    # If we have a tool result from a previous step, add it
    if state.get("tool_result") and state.get("current_tool_call"):
        messages.append({
            "role": "tool",
            "tool_call_id": state["current_tool_call"].get("id", "call_1"),
            "content": state["tool_result"],
        })

    response = client.chat.completions.create(
        model=get_default_model(),
        messages=messages,
        tools=TOOL_DESCRIPTIONS,
        tool_choice="auto",
    )

    assistant_message = response.choices[0].message

    # Check if the LLM wants to call a tool
    if assistant_message.tool_calls:
        tool_call = assistant_message.tool_calls[0]
        logger.info(f"LLM requested tool: {tool_call.function.name}")

        # Add the assistant message with tool_calls to the conversation
        messages.append({
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [{
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments,
                }
            }]
        })

        return {
            "messages": messages,
            "current_tool_call": {
                "id": tool_call.id,
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
            "tool_result": None,
            "final_answer": None,
            "step_count": state.get("step_count", 0) + 1,
        }
    else:
        # LLM returned a final answer
        logger.info("LLM returned final answer")
        return {
            "messages": messages,
            "current_tool_call": None,
            "tool_result": None,
            "final_answer": assistant_message.content,
            "step_count": state.get("step_count", 0) + 1,
        }


def tool_node(state: AgentState) -> dict:
    """
    The tool node: executes the requested tool.
    
    Reads the tool call from state, executes the corresponding
    function, and stores the result back in state.
    """
    tool_call = state["current_tool_call"]
    tool_name = tool_call["name"]
    tool_args = json.loads(tool_call["arguments"])

    logger.info(f"Executing tool: {tool_name} with args: {tool_args}")

    # Look up and execute the tool
    if tool_name in AVAILABLE_TOOLS:
        result = AVAILABLE_TOOLS[tool_name](**tool_args)
        if isinstance(result, dict):
            result = json.dumps(result)
    else:
        result = f"Error: Unknown tool '{tool_name}'"

    logger.info(f"Tool result: {result[:100]}...")

    return {
        "tool_result": str(result),
    }


# ===== Step 4: Define Routing Logic =======================================

def should_use_tool(state: AgentState) -> str:
    """
    Conditional edge function: decides whether to route to
    the tool node or to END.
    
    Returns:
        "tool_node" if a tool call is pending
        "end" if we have a final answer
    """
    if state.get("current_tool_call"):
        return "tool_node"
    return "end"


# ===== Step 5: Build the Graph ============================================

def build_basic_agent_graph():
    """
    Construct the LangGraph StateGraph.
    
    Graph structure:
        START → agent_node → (conditional) → tool_node → agent_node → ... → END
    """
    from langgraph.graph import StateGraph, END

    # Create the graph with our state schema
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent_node", agent_node)
    graph.add_node("tool_node", tool_node)

    # Set entry point
    graph.set_entry_point("agent_node")

    # Add conditional edge: after agent_node, decide where to go
    graph.add_conditional_edges(
        "agent_node",
        should_use_tool,
        {
            "tool_node": "tool_node",
            "end": END,
        }
    )

    # After tool execution, always go back to the agent
    graph.add_edge("tool_node", "agent_node")

    # Compile the graph into a runnable
    return graph.compile()


# ===== Step 6: Run the Agent ==============================================

def run_agent(user_message: str) -> str:
    """
    Run the basic tool agent with a user message.
    
    Args:
        user_message: The user's question or request.
        
    Returns:
        The agent's final answer.
    """
    logger.info(f"User: {user_message}")

    app = build_basic_agent_graph()

    initial_state = {
        "messages": [
            {"role": "system", "content": "You are a helpful assistant. Use tools when needed."},
            {"role": "user", "content": user_message},
        ],
        "current_tool_call": None,
        "tool_result": None,
        "final_answer": None,
        "step_count": 0,
    }

    # Run the graph
    result = app.invoke(initial_state)

    answer = result.get("final_answer", "No answer produced.")
    logger.info(f"Final answer: {answer}")
    return answer


# ===== Main: Demo =========================================================

if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Basic Tool Agent Demo[/bold cyan]\n")

    # Demo 1: Math question (should use calculator_tool)
    rprint("[yellow]Demo 1: Math question[/yellow]")
    answer = run_agent("What is 42 multiplied by 17?")
    rprint(f"[green]Answer:[/green] {answer}\n")

    # Demo 2: Policy question (should use search_company_policy)
    rprint("[yellow]Demo 2: Policy question[/yellow]")
    answer = run_agent("What is our company's refund policy?")
    rprint(f"[green]Answer:[/green] {answer}\n")

    # Demo 3: Simple question (should NOT use any tool)
    rprint("[yellow]Demo 3: Simple greeting[/yellow]")
    answer = run_agent("Hello, how are you?")
    rprint(f"[green]Answer:[/green] {answer}\n")
