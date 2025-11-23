import re
from typing import Literal

from .logging import get_logger


logger = get_logger(__name__)

Route = Literal["finance_qa", "portfolio", "market", "goals", "news", "tax"]


def heuristic_route(user_text: str) -> Route:
	t = user_text.lower()
	if any(k in t for k in ["portfolio", "allocation", "holdings", "rebalance"]):
		return "portfolio"
	if any(k in t for k in ["price", "quote", "ticker", "market", "moving average", "52-week"]):
		return "market"
	if any(k in t for k in ["goal", "retirement", "college", "plan", "target"]):
		return "goals"
	if any(k in t for k in ["news", "headline", "article"]):
		return "news"
	if any(k in t for k in ["tax", "ira", "401k", "roth", "hsa"]):
		return "tax"
	return "finance_qa"


def extract_tickers(text: str) -> list[str]:
	pattern = r"\b[A-Z]{1,5}\b"
	candidates = re.findall(pattern, text)
	# Filter out obvious non-tickers words
	block = {"IRA", "HSA", "ROTH", "THE", "AND", "FOR", "WITH", "ETF"}
	return [c for c in candidates if c not in block]


