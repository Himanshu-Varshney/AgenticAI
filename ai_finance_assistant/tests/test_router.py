from ai_finance_assistant.src.core.router import heuristic_route


def test_router_basic():
	assert heuristic_route("How do IRAs work?") == "tax"
	assert heuristic_route("Show me AAPL price and market trend") == "market"
	assert heuristic_route("Help plan retirement goals") == "goals"
	assert heuristic_route("Analyze my portfolio allocation") == "portfolio"
	assert heuristic_route("Summarize latest stock news") == "news"
	assert heuristic_route("What is diversification?") == "finance_qa"


