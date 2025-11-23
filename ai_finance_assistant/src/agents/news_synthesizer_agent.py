from ..core.llm import LLMWrapper
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a financial news educator. Summarize news with balanced tone, explain relevance to broader concepts, "
	"and avoid recommendations."
)


def run(query: str, llm: LLMWrapper) -> dict:
	# Placeholder: In a production app, integrate a news API. Here we just summarize the user's topic.
	resp = llm.chat(
		SYSTEM_PROMPT,
		f"Summarize and contextualize recent news about: {query}. "
		"Focus on educational framing (macro factors, risk, diversification)."
	)
	return {"text": prepend_disclaimer(resp)}

