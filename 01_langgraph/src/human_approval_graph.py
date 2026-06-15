"""
============================================================
01_langgraph/src/human_approval_graph.py
============================================================
WHAT THIS TEACHES:
    Human-in-the-loop pattern using LangGraph's interrupt_before.
    The graph pauses before a high-impact action and waits for
    human approval.

KEY CONCEPTS:
    - interrupt_before: Pauses graph at a specific node
    - MemorySaver checkpointer: Persists state for resumption
    - Thread/config: Identifies the conversation for resumption
============================================================
"""
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_utils import setup_logger
from shared.common_tools import create_support_ticket

logger = setup_logger("langgraph_approval")


class ApprovalState(TypedDict):
    """State for the approval workflow."""
    request: str
    ticket: dict | None
    approved: bool
    result: str


def create_ticket_node(state: ApprovalState) -> dict:
    """Create a ticket that needs approval before sending."""
    logger.info(f"Creating ticket for: {state['request']}")
    ticket = create_support_ticket(state["request"], "high")
    return {"ticket": ticket, "result": f"Ticket {ticket['ticket_id']} created — awaiting approval"}


def send_notification_node(state: ApprovalState) -> dict:
    """Send notification (high-impact action requiring approval)."""
    if state.get("approved"):
        logger.info(f"APPROVED — sending notification for {state['ticket']['ticket_id']}")
        return {"result": f"Notification sent for {state['ticket']['ticket_id']}"}
    else:
        logger.warning("NOT APPROVED — skipping notification")
        return {"result": "Notification cancelled — not approved"}


def build_approval_graph():
    """Build graph with human approval checkpoint."""
    from langgraph.graph import StateGraph, END
    from langgraph.checkpoint.memory import MemorySaver

    graph = StateGraph(ApprovalState)
    graph.add_node("create_ticket", create_ticket_node)
    graph.add_node("send_notification", send_notification_node)

    graph.set_entry_point("create_ticket")
    graph.add_edge("create_ticket", "send_notification")
    graph.add_edge("send_notification", END)

    # Compile with interrupt_before on the notification node
    checkpointer = MemorySaver()
    return graph.compile(
        checkpointer=checkpointer,
        interrupt_before=["send_notification"],
    )


if __name__ == "__main__":
    from rich import print as rprint

    rprint("[bold cyan]LangGraph Human Approval Demo[/bold cyan]\n")

    app = build_approval_graph()
    config = {"configurable": {"thread_id": "approval-demo-1"}}

    # Step 1: Start the graph — it will pause before send_notification
    rprint("[yellow]Step 1: Starting workflow...[/yellow]")
    result = app.invoke(
        {"request": "Escalate server outage to VP", "ticket": None, "approved": False, "result": ""},
        config=config,
    )
    rprint(f"  Status: {result['result']}")
    rprint("  [bold red]PAUSED - Graph awaiting human approval[/bold red]\n")

    # Step 2: Human approves
    rprint("[yellow]Step 2: Human approves the action[/yellow]")
    app.update_state(config, {"approved": True})

    # Step 3: Resume the graph
    rprint("[yellow]Step 3: Resuming workflow...[/yellow]")
    result = app.invoke(None, config=config)
    rprint(f"  Final result: {result['result']}")
