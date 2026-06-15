"""
Tests for 01_langgraph — conditional_router
Tests routing logic without any LLM calls.
"""
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def test_classify_and_route_security():
    """Security incidents should route to security handler."""
    from shared.common_tools import classify_incident

    result = classify_incident("Unauthorized access detected. Possible data breach.")
    assert result["category"] == "security"
    assert result["requires_escalation"] is True


def test_classify_and_route_infrastructure():
    """Infrastructure incidents should route to infra handler."""
    from shared.common_tools import classify_incident

    result = classify_incident("Database server is down since 3am.")
    assert result["category"] == "infrastructure"
    assert result["severity"] in ("critical", "high")


def test_classify_general():
    """Low-priority issues should classify as general/low."""
    from shared.common_tools import classify_incident

    result = classify_incident("Minor typo on the about page.")
    assert result["severity"] == "low"
    assert result["requires_escalation"] is False


def test_router_graph_builds():
    """Test that the router graph compiles without errors."""
    pytest.importorskip("langgraph")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from conditional_router import build_router_graph

    app = build_router_graph()
    assert app is not None
