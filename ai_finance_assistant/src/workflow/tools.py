from typing import Dict, Any

from ..core.llm import LLMWrapper
from ..agents import finance_qa_agent, portfolio_analysis_agent, market_analysis_agent, goal_planning_agent, news_synthesizer_agent, tax_education_agent


def run_agent(route: str, query: str, llm: LLMWrapper, extras: Dict[str, Any] | None = None) -> Dict[str, Any]:
	extras = extras or {}
	if route == "finance_qa":
		return finance_qa_agent.run(query, llm)
	if route == "portfolio":
		return portfolio_analysis_agent.run(query, llm, holdings=extras.get("holdings"))
	if route == "market":
		return market_analysis_agent.run(query, llm)
	if route == "goals":
		return goal_planning_agent.run(query, llm)
	if route == "news":
		return news_synthesizer_agent.run(query, llm)
	if route == "tax":
		return tax_education_agent.run(query, llm)
	return {"text": "Unknown route"}

