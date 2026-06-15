"""
============================================================
01_langgraph/src/streaming_demo.py
============================================================
WHAT THIS TEACHES:
    How to stream output from a LangGraph graph execution,
    showing real-time progress as nodes execute.

KEY CONCEPTS:
    - graph.stream(): Yields state updates per node
    - Real-time output: See results as they happen
    - stream_mode: Controls what gets yielded
============================================================
"""
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_utils import setup_logger
from shared.common_tools import calculator_tool, search_company_policy

logger = setup_logger("langgraph_streaming")


class StreamState(TypedDict):
    input: str
    step1_result: str
    step2_result: str
    final_output: str


def step1_calculate(state: StreamState) -> dict:
    result = calculator_tool("100 * 1.15")
    logger.info(f"Step 1: {result}")
    return {"step1_result": result}


def step2_search(state: StreamState) -> dict:
    result = search_company_policy("SLA")
    logger.info(f"Step 2: Found policy info")
    return {"step2_result": result[:150]}


def step3_combine(state: StreamState) -> dict:
    output = f"Calculation: {state['step1_result']} | Policy: {state['step2_result'][:80]}..."
    return {"final_output": output}


def build_streaming_graph():
    from langgraph.graph import StateGraph, END

    graph = StateGraph(StreamState)
    graph.add_node("calculate", step1_calculate)
    graph.add_node("search", step2_search)
    graph.add_node("combine", step3_combine)

    graph.set_entry_point("calculate")
    graph.add_edge("calculate", "search")
    graph.add_edge("search", "combine")
    graph.add_edge("combine", END)

    return graph.compile()


if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Streaming Demo[/bold cyan]\n")

    app = build_streaming_graph()
    initial = {"input": "Process request", "step1_result": "", "step2_result": "", "final_output": ""}

    rprint("[yellow]Streaming graph execution:[/yellow]\n")
    for step_output in app.stream(initial):
        for node_name, node_output in step_output.items():
            rprint(f"  [cyan]Node '{node_name}'[/cyan] completed:")
            for key, val in node_output.items():
                rprint(f"    {key}: {str(val)[:100]}")
        rprint()
