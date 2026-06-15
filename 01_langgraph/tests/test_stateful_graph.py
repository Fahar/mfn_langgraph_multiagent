"""
Tests for 01_langgraph — stateful_research_graph
Tests the research pipeline without LLM calls.
"""
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def test_research_graph_runs():
    """Test that the research graph runs end-to-end."""
    pytest.importorskip("langgraph")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from stateful_research_graph import build_research_graph

    app = build_research_graph()
    result = app.invoke({
        "query": "refund policy",
        "findings": [],
        "analysis": "",
        "recommendation": "",
        "steps_completed": [],
    })

    # Should have accumulated findings
    assert len(result["findings"]) > 0
    # Should have a recommendation
    assert result["recommendation"] != ""
    # Should have completed all steps
    assert "generate_recommendation" in result["steps_completed"]


def test_state_accumulation():
    """Test that findings accumulate across nodes."""
    pytest.importorskip("langgraph")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from stateful_research_graph import build_research_graph

    app = build_research_graph()
    result = app.invoke({
        "query": "escalation",
        "findings": ["Pre-existing finding"],
        "analysis": "",
        "recommendation": "",
        "steps_completed": [],
    })

    # Should have the pre-existing finding plus new ones
    assert len(result["findings"]) >= 2
