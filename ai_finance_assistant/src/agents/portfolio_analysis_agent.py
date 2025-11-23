from typing import Dict

from ..core.llm import LLMWrapper
from ..utils.portfolio import compute_portfolio_metrics
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a portfolio education assistant. You can explain what diversification, allocation, and volatility mean. "
	"Keep explanations educational and avoid specific investment recommendations."
)


def run(query: str, llm: LLMWrapper, holdings: Dict[str, float] | None = None) -> Dict:
	if not holdings:
		text = "Share your holdings as a mapping like {'AAPL': 5000, 'MSFT': 3000} to analyze allocation and risk."
		return {"text": prepend_disclaimer(text), "metrics": None}
	metrics = compute_portfolio_metrics(holdings)
	expl = (
		f"Portfolio weights: {metrics['weights']}\n"
		f"Estimated annualized volatility: {metrics['expected_volatility']}\n"
		f"Sector allocation: {metrics['sector_allocation']}"
	)
	resp = llm.chat(SYSTEM_PROMPT, f"Explain these metrics in simple terms:\n{expl}")
	return {"text": prepend_disclaimer(resp), "metrics": metrics}


