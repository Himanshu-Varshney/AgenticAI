from typing import Dict, List

from ..core.llm import LLMWrapper
from ..core.router import extract_tickers
from ..utils.market import get_quote, get_history, moving_average
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a market education assistant. Describe price movements and indicators "
	"at a high level. Do not recommend trades."
)


def run(query: str, llm: LLMWrapper) -> Dict:
	tickers: List[str] = extract_tickers(query) or []
	if not tickers:
		return {"text": prepend_disclaimer("Provide ticker symbols (e.g., AAPL, MSFT) for a market overview."), "tickers": []}
	notes = []
	for tk in tickers[:5]:
		qt = get_quote(tk)
		if not qt:
			continue
		hist = get_history(tk, period="6mo", interval="1d")
		if hist.empty:
			continue
		ma20 = moving_average(hist, 20).iloc[-1]
		ma50 = moving_average(hist, 50).iloc[-1]
		notes.append(f"{tk}: last={qt['last_price']:.2f} MA20={ma20:.2f} MA50={ma50:.2f}")
	user_prompt = "Summarize these tickers and explain MA context:\n" + "\n".join(notes)
	resp = llm.chat(SYSTEM_PROMPT, user_prompt)
	return {"text": prepend_disclaimer(resp), "tickers": tickers}


