"""
============================================================
01_langgraph/src/memory_checkpoint_demo.py
============================================================
WHAT THIS TEACHES:
    How LangGraph's MemorySaver checkpointer preserves state
    across multiple invocations, enabling multi-turn conversations.

KEY CONCEPTS:
    - MemorySaver: In-memory checkpointing for state persistence
    - thread_id: Identifies a conversation thread
    - State continuity: Previous state is available on next invoke
============================================================
"""
import sys
from pathlib import Path
from typing import TypedDict, Annotated
import operator

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_utils import setup_logger

logger = setup_logger("langgraph_memory")


class ConversationState(TypedDict):
    """State with message history."""
    messages: Annotated[list[str], operator.add]
    turn_count: int


def process_message(state: ConversationState) -> dict:
    """Process a message and generate a simple response."""
    last_msg = state["messages"][-1] if state["messages"] else ""
    turn = (len(state["messages"]) + 1) // 2
    response = f"[Turn {turn}] I received: '{last_msg}'. I remember {len(state['messages'])} message(s) total."
    logger.info(f"Turn {turn}: {last_msg[:50]}")
    return {
        "messages": [response],
        "turn_count": turn,
    }


def build_memory_graph():
    """Build a graph with MemorySaver for multi-turn state."""
    from langgraph.graph import StateGraph, END
    from langgraph.checkpoint.memory import MemorySaver

    graph = StateGraph(ConversationState)
    graph.add_node("process", process_message)
    graph.set_entry_point("process")
    graph.add_edge("process", END)

    return graph.compile(checkpointer=MemorySaver())


if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Memory Checkpoint Demo[/bold cyan]\n")

    app = build_memory_graph()
    config = {"configurable": {"thread_id": "memory-demo-1"}}

    messages = ["Hello!", "What's LangGraph?", "Thanks, goodbye!"]
    for msg in messages:
        rprint(f"[yellow]User:[/yellow] {msg}")
        result = app.invoke({"messages": [msg]}, config=config)
        rprint(f"[green]Bot:[/green] {result['messages'][-1]}")
        rprint(f"  (Total messages in state: {len(result['messages'])})\n")
