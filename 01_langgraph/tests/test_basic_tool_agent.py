"""
Tests for 01_langgraph — basic_tool_agent
Uses mocks so no real LLM calls are made.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from shared.common_tools import calculator_tool, search_company_policy


def test_calculator_tool_basic():
    """Test that calculator_tool evaluates expressions correctly."""
    result = calculator_tool("2 + 3")
    assert result == "Result: 5"


def test_calculator_tool_complex():
    """Test complex math expression."""
    result = calculator_tool("(10 + 5) * 3")
    assert result == "Result: 45"


def test_calculator_division_by_zero():
    """Test that division by zero is handled gracefully."""
    result = calculator_tool("1 / 0")
    assert "Error" in result


def test_should_use_tool_routing():
    """Test the routing logic without calling LLM."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from conditional_router import route_by_category

    # Security should route to handle_security
    assert route_by_category({"category": "security"}) == "handle_security"
    # Infrastructure should route to handle_infrastructure
    assert route_by_category({"category": "infrastructure"}) == "handle_infrastructure"
    # Unknown should route to handle_general
    assert route_by_category({"category": "unknown"}) == "handle_general"
