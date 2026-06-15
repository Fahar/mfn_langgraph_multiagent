"""
============================================================
01_langgraph/src/conditional_router.py
============================================================
WHAT THIS TEACHES:
    Conditional routing in LangGraph — directing flow to
    different nodes based on the content/state of the input.

KEY CONCEPTS:
    - add_conditional_edges: Dynamic routing based on state
    - Router function: Inspects state and returns next node name
    - Multiple paths: Different processing for different inputs
============================================================
"""
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_utils import setup_logger
from shared.common_tools import classify_incident, create_support_ticket

logger = setup_logger("langgraph_router", log_file="01_langgraph/logs/conditional_router.log")


# ===== State Definition ===================================================

class RouterState(TypedDict):
    """State for the routing demo."""
    input_text: str
    category: str          # classified category
    severity: str          # classified severity
    route_taken: str       # which path was taken
    result: str            # final output


# ===== Node Functions =====================================================

def classify_node(state: RouterState) -> dict:
    """Classify the input using our deterministic classifier."""
    logger.info(f"Classifying input: {state['input_text'][:50]}...")
    classification = classify_incident(state["input_text"])
    logger.info(f"Classification: {classification['category']} / {classification['severity']}")
    return {
        "category": classification["category"],
        "severity": classification["severity"],
    }


def handle_security(state: RouterState) -> dict:
    """Handle security incidents — highest priority path."""
    logger.warning(f"SECURITY incident detected!")
    ticket = create_support_ticket(
        summary=f"SECURITY: {state['input_text'][:100]}",
        priority="critical"
    )
    return {
        "route_taken": "security",
        "result": f"Security team notified. Ticket: {ticket['ticket_id']}",
    }


def handle_infrastructure(state: RouterState) -> dict:
    """Handle infrastructure incidents."""
    logger.info("Infrastructure incident — routing to infra team")
    ticket = create_support_ticket(
        summary=f"INFRA: {state['input_text'][:100]}",
        priority="high"
    )
    return {
        "route_taken": "infrastructure",
        "result": f"Infrastructure team notified. Ticket: {ticket['ticket_id']}",
    }


def handle_general(state: RouterState) -> dict:
    """Handle general/low-priority issues."""
    logger.info("General issue — creating standard ticket")
    ticket = create_support_ticket(
        summary=state["input_text"][:100],
        priority="medium"
    )
    return {
        "route_taken": "general",
        "result": f"Support ticket created. Ticket: {ticket['ticket_id']}",
    }


# ===== Routing Function ===================================================

def route_by_category(state: RouterState) -> str:
    """
    Conditional routing function.
    
    Inspects the classified category and returns the name
    of the next node to execute.
    """
    category = state.get("category", "general")
    if category == "security":
        return "handle_security"
    elif category == "infrastructure":
        return "handle_infrastructure"
    else:
        return "handle_general"


# ===== Build Graph =========================================================

def build_router_graph():
    """Build the conditional routing graph."""
    from langgraph.graph import StateGraph, END

    graph = StateGraph(RouterState)

    # Add all nodes
    graph.add_node("classify", classify_node)
    graph.add_node("handle_security", handle_security)
    graph.add_node("handle_infrastructure", handle_infrastructure)
    graph.add_node("handle_general", handle_general)

    # Entry point
    graph.set_entry_point("classify")

    # Conditional routing after classification
    graph.add_conditional_edges(
        "classify",
        route_by_category,
        {
            "handle_security": "handle_security",
            "handle_infrastructure": "handle_infrastructure",
            "handle_general": "handle_general",
        }
    )

    # All handlers lead to END
    graph.add_edge("handle_security", END)
    graph.add_edge("handle_infrastructure", END)
    graph.add_edge("handle_general", END)

    return graph.compile()


def run_router(text: str) -> dict:
    """Run the router with an incident description."""
    app = build_router_graph()
    result = app.invoke({
        "input_text": text,
        "category": "",
        "severity": "",
        "route_taken": "",
        "result": "",
    })
    return result


# ===== Main ================================================================

if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Conditional Router Demo[/bold cyan]\n")

    test_cases = [
        "Unauthorized access detected on production server. Possible data breach.",
        "Database server is down. All API calls returning 500 errors.",
        "User reports a typo on the settings page.",
    ]

    for text in test_cases:
        rprint(f"[yellow]Input:[/yellow] {text}")
        result = run_router(text)
        rprint(f"  Route: {result['route_taken']}")
        rprint(f"  Result: {result['result']}\n")
