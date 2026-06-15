"""
============================================================
01_langgraph/src/stateful_research_graph.py
============================================================
WHAT THIS TEACHES:
    Building a multi-step research graph that accumulates
    state across nodes — showing how LangGraph excels at
    stateful, deterministic workflows.

KEY CONCEPTS:
    - State accumulation across nodes
    - Multi-step processing pipeline
    - Operator.add for list state (append-only)
============================================================
"""
import sys
from pathlib import Path
from typing import TypedDict, Annotated
import operator

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_utils import setup_logger
from shared.common_tools import search_company_policy, classify_incident

logger = setup_logger("langgraph_research")


class ResearchState(TypedDict):
    """State that accumulates research findings."""
    query: str
    findings: Annotated[list[str], operator.add]  # Append-only list
    analysis: str
    recommendation: str
    steps_completed: Annotated[list[str], operator.add]


def gather_policy_info(state: ResearchState) -> dict:
    """Node 1: Search company policy for relevant info."""
    logger.info(f"Gathering policy info for: {state['query']}")
    result = search_company_policy(state["query"])
    return {
        "findings": [f"Policy Search: {result[:200]}"],
        "steps_completed": ["gather_policy_info"],
    }


def analyze_findings(state: ResearchState) -> dict:
    """Node 2: Analyze accumulated findings."""
    logger.info(f"Analyzing {len(state['findings'])} findings")
    analysis = f"Analysis of {len(state['findings'])} source(s): "
    analysis += "Key themes found in gathered information."
    return {
        "analysis": analysis,
        "findings": [f"Analysis complete — {len(state['findings'])} sources reviewed"],
        "steps_completed": ["analyze_findings"],
    }


def generate_recommendation(state: ResearchState) -> dict:
    """Node 3: Generate final recommendation."""
    logger.info("Generating recommendation")
    rec = f"Based on analysis: '{state['analysis'][:100]}' — "
    rec += "Recommendation: Follow established policy procedures."
    return {
        "recommendation": rec,
        "steps_completed": ["generate_recommendation"],
    }


def build_research_graph():
    """Build a sequential research pipeline graph."""
    from langgraph.graph import StateGraph, END

    graph = StateGraph(ResearchState)
    graph.add_node("gather", gather_policy_info)
    graph.add_node("analyze", analyze_findings)
    graph.add_node("recommend", generate_recommendation)

    graph.set_entry_point("gather")
    graph.add_edge("gather", "analyze")
    graph.add_edge("analyze", "recommend")
    graph.add_edge("recommend", END)

    return graph.compile()


if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Stateful Research Graph Demo[/bold cyan]\n")

    app = build_research_graph()
    result = app.invoke({
        "query": "refund policy and escalation",
        "findings": [],
        "analysis": "",
        "recommendation": "",
        "steps_completed": [],
    })

    rprint(f"[yellow]Query:[/yellow] {result['query']}")
    rprint(f"[yellow]Findings:[/yellow] {len(result['findings'])} entries")
    for f in result["findings"]:
        rprint(f"  - {f[:80]}...")
    rprint(f"[yellow]Recommendation:[/yellow] {result['recommendation']}")
    rprint(f"[yellow]Steps:[/yellow] {result['steps_completed']}")
